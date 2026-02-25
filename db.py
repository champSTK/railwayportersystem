"""
db.py  –  Database layer  v4
• Plain-text passwords
• Multi-porter price proposals (price_proposals table)
• Booking status: pending → price_proposed → accepted → in_progress → completed
"""

import mysql.connector
from mysql.connector import pooling, Error

DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "sqlserver@123",          # ← your MySQL password (blank if none)
    "database": "railway_porter_system",
}
_pool = None

# ── Pool ────────────────────────────────────────────────────────────────────────
def _get_pool():
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            **DB_CONFIG, pool_name="rps_pool", pool_size=10)
    return _pool

def get_connection():
    return _get_pool().get_connection()

def initialize():
    try:
        _get_pool()
        c = get_connection(); c.close()
        return True, "OK"
    except Error as e:
        return False, str(e)

# ── Central runner ──────────────────────────────────────────────────────────────
def _run(sql, params=(), *, fetch_all=False, fetch_one=False, commit=False):
    conn = cur = None
    try:
        conn = get_connection()
        cur  = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        if fetch_all:  return cur.fetchall() or []
        if fetch_one:  return cur.fetchone()
        if commit:
            conn.commit()
            return cur.lastrowid   # int ≥ 1 on success; 0 if no insert
        return None
    except Error as e:
        print(f"[DB] {e}")
        if commit and conn: conn.rollback()
        return [] if fetch_all else None
    finally:
        if cur:  cur.close()
        if conn: conn.close()

# ── Auth ────────────────────────────────────────────────────────────────────────
def authenticate_user(username, password, role):
    user = _run(
        "SELECT user_id, username, full_name, phone, role, status "
        "FROM users WHERE username=%s AND password=%s AND role=%s",
        (username, password, role), fetch_one=True)
    if user and user["status"] == "active":
        _run("UPDATE users SET last_login=NOW() WHERE user_id=%s",
             (user["user_id"],), commit=True)
        return user
    return None

# ── Stations ─────────────────────────────────────────────────────────────────────
def get_all_stations():
    return _run(
        "SELECT station_id, station_name, city, num_platforms, num_gates "
        "FROM stations ORDER BY station_name", fetch_all=True)

# ── Bookings – passenger ─────────────────────────────────────────────────────────
def create_booking(passenger_id, station_id, train_number,
                   num_bags, booking_type, pickup_ref):
    return _run(
        "INSERT INTO bookings "
        "(passenger_id, station_id, train_number, num_bags, booking_type, pickup_ref) "
        "VALUES (%s,%s,%s,%s,%s,%s)",
        (passenger_id, station_id, train_number, num_bags, booking_type, pickup_ref),
        commit=True)

def get_user_bookings(passenger_id):
    """All bookings for a passenger, including the winning porter name if accepted."""
    return _run("""
        SELECT b.booking_id, b.train_number, s.station_name,
               b.num_bags, b.booking_type, b.pickup_ref,
               b.status, b.porter_price, b.booking_date,
               u.full_name AS porter_name,
               (SELECT COUNT(*) FROM price_proposals pp 
                WHERE pp.booking_id = b.booking_id 
                  AND pp.status = 'pending') AS pending_proposals
        FROM   bookings b
        JOIN   stations s ON s.station_id = b.station_id
        LEFT JOIN users u ON u.user_id    = b.porter_id
        WHERE  b.passenger_id = %s
        ORDER  BY b.booking_date DESC
    """, (passenger_id,), fetch_all=True)

def get_proposals_for_passenger(booking_id):
    """All pending proposals on a booking so passenger can compare and pick one."""
    return _run("""
        SELECT pp.proposal_id, pp.porter_id, pp.price, pp.proposed_at,
               u.full_name AS porter_name, u.phone AS porter_phone
        FROM   price_proposals pp
        JOIN   users u ON u.user_id = pp.porter_id
        WHERE  pp.booking_id = %s AND pp.status = 'pending'
        ORDER  BY pp.price ASC
    """, (booking_id,), fetch_all=True)

def passenger_accept_proposal(booking_id, proposal_id, porter_id, price):
    """
    Passenger accepts one proposal:
      1. Set accepted proposal to 'accepted'
      2. Reject all other proposals on that booking
      3. Update booking: porter_id, porter_price, status='accepted'
    All in one transaction.
    """
    conn = cur = None
    try:
        conn = get_connection()
        cur  = conn.cursor(dictionary=True)
        # Accept chosen proposal
        cur.execute(
            "UPDATE price_proposals SET status='accepted' "
            "WHERE proposal_id=%s AND booking_id=%s",
            (proposal_id, booking_id))
        # Reject all others
        cur.execute(
            "UPDATE price_proposals SET status='rejected' "
            "WHERE booking_id=%s AND proposal_id != %s",
            (booking_id, proposal_id))
        # Update booking
        cur.execute(
            "UPDATE bookings SET porter_id=%s, porter_price=%s, status='accepted' "
            "WHERE booking_id=%s",
            (porter_id, price, booking_id))
        conn.commit()
        return True
    except Error as e:
        print(f"[DB accept_proposal] {e}")
        if conn: conn.rollback()
        return False
    finally:
        if cur:  cur.close()
        if conn: conn.close()

def passenger_reject_all_proposals(booking_id):
    """Passenger rejects everything – booking stays/returns to pending."""
    conn = cur = None
    try:
        conn = get_connection()
        cur  = conn.cursor(dictionary=True)
        cur.execute(
            "UPDATE price_proposals SET status='rejected' WHERE booking_id=%s",
            (booking_id,))
        cur.execute(
            "UPDATE bookings SET status='pending', porter_id=NULL, porter_price=NULL "
            "WHERE booking_id=%s",
            (booking_id,))
        conn.commit()
        return True
    except Error as e:
        print(f"[DB reject_all] {e}")
        if conn: conn.rollback()
        return False
    finally:
        if cur:  cur.close()
        if conn: conn.close()

# ── Bookings – porter ────────────────────────────────────────────────────────────
def get_available_bookings(porter_id):
    """
    Bookings a porter can still bid on:
      status IN ('pending', 'price_proposed')
      AND this porter has NOT already submitted a proposal
    """
    return _run("""
        SELECT b.booking_id, b.train_number, s.station_name,
               b.num_bags, b.booking_type, b.pickup_ref, b.booking_date,
               u.full_name AS passenger_name, u.phone AS passenger_phone,
               (SELECT COUNT(*) FROM price_proposals pp2
                WHERE pp2.booking_id = b.booking_id AND pp2.status='pending') AS proposal_count
        FROM   bookings b
        JOIN   stations s ON s.station_id = b.station_id
        JOIN   users    u ON u.user_id    = b.passenger_id
        WHERE  b.status IN ('pending','price_proposed')
          AND  b.booking_id NOT IN (
                 SELECT pp.booking_id FROM price_proposals pp
                 WHERE  pp.porter_id = %s
               )
        ORDER  BY b.booking_date DESC
    """, (porter_id,), fetch_all=True)

def get_porter_proposals(porter_id):
    """Proposals this porter submitted that are still pending (awaiting passenger)."""
    return _run("""
        SELECT pp.proposal_id, pp.booking_id, pp.price, pp.proposed_at,
               b.train_number, s.station_name,
               b.num_bags, b.booking_type, b.pickup_ref,
               u.full_name AS passenger_name, u.phone AS passenger_phone,
               pp.status   AS proposal_status
        FROM   price_proposals pp
        JOIN   bookings  b ON b.booking_id  = pp.booking_id
        JOIN   stations  s ON s.station_id  = b.station_id
        JOIN   users     u ON u.user_id     = b.passenger_id
        WHERE  pp.porter_id = %s
        ORDER  BY pp.proposed_at DESC
    """, (porter_id,), fetch_all=True)

def get_porter_active_jobs(porter_id):
    """Jobs this porter won (accepted / in_progress / completed)."""
    return _run("""
        SELECT b.booking_id, b.train_number, s.station_name,
               b.num_bags, b.booking_type, b.pickup_ref,
               b.status, b.porter_price, b.booking_date,
               u.full_name AS passenger_name, u.phone AS passenger_phone
        FROM   bookings b
        JOIN   stations s ON s.station_id = b.station_id
        JOIN   users    u ON u.user_id    = b.passenger_id
        WHERE  b.porter_id = %s
          AND  b.status IN ('accepted','in_progress','completed')
        ORDER  BY b.booking_date DESC
    """, (porter_id,), fetch_all=True)

def porter_propose_price(booking_id, porter_id, price):
    """
    Insert/replace a proposal. Booking must be pending or price_proposed.
    Also flips booking status to 'price_proposed' if it was 'pending'.
    Returns True on success.
    """
    conn = cur = None
    try:
        conn = get_connection()
        cur  = conn.cursor(dictionary=True)
        # Insert proposal (will fail if duplicate due to UNIQUE key — use INSERT IGNORE then update)
        cur.execute("""
            INSERT INTO price_proposals (booking_id, porter_id, price)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE price=%s, status='pending', proposed_at=NOW()
        """, (booking_id, porter_id, price, price))
        # Move booking to price_proposed if still pending
        cur.execute("""
            UPDATE bookings SET status='price_proposed'
            WHERE booking_id=%s AND status='pending'
        """, (booking_id,))
        conn.commit()
        return True
    except Error as e:
        print(f"[DB propose] {e}")
        if conn: conn.rollback()
        return False
    finally:
        if cur:  cur.close()
        if conn: conn.close()

def update_booking_status(booking_id, new_status):
    if new_status == "completed":
        sql = "UPDATE bookings SET status=%s, completed_at=NOW() WHERE booking_id=%s"
    else:
        sql = "UPDATE bookings SET status=%s WHERE booking_id=%s"
    return _run(sql, (new_status, booking_id), commit=True)

# ── Admin ─────────────────────────────────────────────────────────────────────────
def get_all_users():
    return _run(
        "SELECT user_id, username, full_name, phone, role, status, created_at, last_login "
        "FROM users ORDER BY created_at DESC", fetch_all=True)

def get_all_bookings():
    return _run("""
        SELECT b.booking_id, b.train_number, s.station_name,
               b.num_bags, b.booking_type, b.pickup_ref,
               b.status, b.porter_price, b.booking_date,
               p.full_name   AS passenger_name,
               por.full_name AS porter_name
        FROM   bookings b
        JOIN   stations s    ON s.station_id = b.station_id
        JOIN   users    p    ON p.user_id    = b.passenger_id
        LEFT JOIN users por  ON por.user_id  = b.porter_id
        ORDER  BY b.booking_date DESC
    """, fetch_all=True)

def update_user_status(user_id, new_status):
    r = _run("UPDATE users SET status=%s WHERE user_id=%s AND role != 'admin'",
             (new_status, user_id), commit=True)
    return r is not None

def delete_booking(booking_id):
    r = _run("DELETE FROM bookings WHERE booking_id=%s", (booking_id,), commit=True)
    return r is not None

def get_all_proposals():
    """Admin view: every proposal across all bookings."""
    return _run("""
        SELECT pp.proposal_id, pp.booking_id, pp.price, pp.status, pp.proposed_at,
               porter.full_name   AS porter_name,
               passenger.full_name AS passenger_name,
               s.station_name
        FROM   price_proposals pp
        JOIN   users    porter    ON porter.user_id    = pp.porter_id
        JOIN   bookings b         ON b.booking_id      = pp.booking_id
        JOIN   users    passenger ON passenger.user_id = b.passenger_id
        JOIN   stations s         ON s.station_id      = b.station_id
        ORDER  BY pp.proposed_at DESC
    """, fetch_all=True)

def get_dashboard_stats():
    stats = {}
    for row in _run("SELECT role, COUNT(*) AS n FROM users GROUP BY role", fetch_all=True):
        stats[f"total_{row['role']}s"] = row["n"]
    for row in _run("SELECT status, COUNT(*) AS n FROM bookings GROUP BY status", fetch_all=True):
        stats[f"{row['status']}_bookings"] = row["n"]
    row = _run("SELECT COALESCE(SUM(porter_price),0) AS rev FROM bookings WHERE status='completed'",
               fetch_one=True)
    stats["total_revenue"] = float(row["rev"]) if row else 0.0
    return stats
"""
dummy_data.py - Mock database with hardcoded data
No MySQL required - all data stored in memory
"""

from datetime import datetime, timedelta
import copy

# ============================================================================
# IN-MEMORY DATA STORAGE
# ============================================================================

_users = [
    {"user_id": 1, "username": "admin", "password": "admin123", "full_name": "System Administrator", 
     "phone": "9999999999", "role": "admin", "status": "active", 
     "created_at": datetime.now() - timedelta(days=100), "last_login": datetime.now()},
    {"user_id": 2, "username": "passenger1", "password": "pass123", "full_name": "Rajesh Kumar", 
     "phone": "9876543210", "role": "passenger", "status": "active", 
     "created_at": datetime.now() - timedelta(days=50), "last_login": datetime.now() - timedelta(hours=2)},
    {"user_id": 3, "username": "passenger2", "password": "pass123", "full_name": "Priya Sharma", 
     "phone": "9876543211", "role": "passenger", "status": "active", 
     "created_at": datetime.now() - timedelta(days=45), "last_login": datetime.now() - timedelta(days=1)},
    {"user_id": 4, "username": "porter1", "password": "port123", "full_name": "Ramesh Singh", 
     "phone": "9876543220", "role": "porter", "status": "active", 
     "created_at": datetime.now() - timedelta(days=40), "last_login": datetime.now() - timedelta(hours=1)},
    {"user_id": 5, "username": "porter2", "password": "port123", "full_name": "Suresh Yadav", 
     "phone": "9876543221", "role": "porter", "status": "active", 
     "created_at": datetime.now() - timedelta(days=35), "last_login": datetime.now() - timedelta(hours=3)},
]

_stations = [
    {"station_id": 1, "station_name": "New Delhi Railway Station", "city": "New Delhi", "num_platforms": 16, "num_gates": 6},
    {"station_id": 2, "station_name": "Mumbai Central", "city": "Mumbai", "num_platforms": 10, "num_gates": 4},
    {"station_id": 3, "station_name": "Chennai Central", "city": "Chennai", "num_platforms": 12, "num_gates": 5},
    {"station_id": 4, "station_name": "Howrah Junction", "city": "Kolkata", "num_platforms": 15, "num_gates": 7},
    {"station_id": 5, "station_name": "Bangalore City Junction", "city": "Bangalore", "num_platforms": 10, "num_gates": 4},
]

_bookings = [
    {"booking_id": 1, "passenger_id": 2, "porter_id": 4, "station_id": 1, 
     "train_number": "12301", "num_bags": 3, "booking_type": "platform", "pickup_ref": 5,
     "status": "accepted", "porter_price": 180.00, 
     "booking_date": datetime.now() - timedelta(hours=3), "completed_at": None},
    {"booking_id": 2, "passenger_id": 3, "porter_id": None, "station_id": 2,
     "train_number": "12951", "num_bags": 2, "booking_type": "gate", "pickup_ref": 2,
     "status": "price_proposed", "porter_price": None,
     "booking_date": datetime.now() - timedelta(hours=2), "completed_at": None},
    {"booking_id": 3, "passenger_id": 2, "porter_id": 5, "station_id": 1,
     "train_number": "12621", "num_bags": 4, "booking_type": "platform", "pickup_ref": 8,
     "status": "in_progress", "porter_price": 200.00,
     "booking_date": datetime.now() - timedelta(hours=1), "completed_at": None},
    {"booking_id": 4, "passenger_id": 3, "porter_id": 4, "station_id": 3,
     "train_number": "12163", "num_bags": 1, "booking_type": "gate", "pickup_ref": 1,
     "status": "completed", "porter_price": 80.00,
     "booking_date": datetime.now() - timedelta(days=1), "completed_at": datetime.now() - timedelta(hours=20)},
]

_proposals = [
    {"proposal_id": 1, "booking_id": 2, "porter_id": 4, "price": 120.00, 
     "status": "pending", "proposed_at": datetime.now() - timedelta(minutes=30)},
    {"proposal_id": 2, "booking_id": 2, "porter_id": 5, "price": 100.00,
     "status": "pending", "proposed_at": datetime.now() - timedelta(minutes=25)},
]

# Auto-increment counters
_next_booking_id = 5
_next_proposal_id = 3

# ============================================================================
# MOCK DATABASE FUNCTIONS
# ============================================================================

def initialize():
    """Mock DB initialization - always succeeds"""
    return True, "OK"

# ── Auth ────────────────────────────────────────────────────────────────────
def authenticate_user(username, password, role):
    """Plain-text password check"""
    for u in _users:
        if u["username"] == username and u["password"] == password and u["role"] == role:
            if u["status"] == "active":
                u["last_login"] = datetime.now()
                return copy.deepcopy(u)
    return None

# ── Stations ─────────────────────────────────────────────────────────────────
def get_all_stations():
    return copy.deepcopy(_stations)

# ── Bookings – Passenger ─────────────────────────────────────────────────────
def create_booking(passenger_id, station_id, train_number, num_bags, booking_type, pickup_ref):
    global _next_booking_id
    booking = {
        "booking_id": _next_booking_id,
        "passenger_id": passenger_id,
        "porter_id": None,
        "station_id": station_id,
        "train_number": train_number,
        "num_bags": num_bags,
        "booking_type": booking_type,
        "pickup_ref": pickup_ref,
        "status": "pending",
        "porter_price": None,
        "booking_date": datetime.now(),
        "completed_at": None,
    }
    _bookings.append(booking)
    _next_booking_id += 1
    return booking["booking_id"]

def get_user_bookings(passenger_id):
    result = []
    for b in _bookings:
        if b["passenger_id"] == passenger_id:
            station = next((s for s in _stations if s["station_id"] == b["station_id"]), None)
            porter = next((u for u in _users if u["user_id"] == b.get("porter_id")), None)
            
            # Count pending proposals
            pending_proposals = sum(1 for p in _proposals 
                                   if p["booking_id"] == b["booking_id"] and p["status"] == "pending")
            
            row = copy.deepcopy(b)
            row["station_name"] = station["station_name"] if station else "Unknown"
            row["porter_name"] = porter["full_name"] if porter else None
            row["pending_proposals"] = pending_proposals
            result.append(row)
    return sorted(result, key=lambda x: x["booking_date"], reverse=True)

def get_proposals_for_passenger(booking_id):
    result = []
    for p in _proposals:
        if p["booking_id"] == booking_id and p["status"] == "pending":
            porter = next((u for u in _users if u["user_id"] == p["porter_id"]), None)
            if porter:
                row = copy.deepcopy(p)
                row["porter_name"] = porter["full_name"]
                row["porter_phone"] = porter["phone"]
                result.append(row)
    return sorted(result, key=lambda x: x["price"])

def passenger_accept_proposal(booking_id, proposal_id, porter_id, price):
    # Accept the chosen proposal
    for p in _proposals:
        if p["proposal_id"] == proposal_id:
            p["status"] = "accepted"
        elif p["booking_id"] == booking_id:
            p["status"] = "rejected"
    
    # Update booking
    for b in _bookings:
        if b["booking_id"] == booking_id:
            b["porter_id"] = porter_id
            b["porter_price"] = price
            b["status"] = "accepted"
            return True
    return False

def passenger_reject_all_proposals(booking_id):
    for p in _proposals:
        if p["booking_id"] == booking_id:
            p["status"] = "rejected"
    
    for b in _bookings:
        if b["booking_id"] == booking_id:
            b["porter_id"] = None
            b["porter_price"] = None
            b["status"] = "pending"
            return True
    return False

# ── Bookings – Porter ────────────────────────────────────────────────────────
def get_available_bookings(porter_id):
    result = []
    for b in _bookings:
        if b["status"] in ("pending", "price_proposed"):
            # Check if this porter already proposed
            already_proposed = any(p["booking_id"] == b["booking_id"] and p["porter_id"] == porter_id 
                                  for p in _proposals)
            if not already_proposed:
                station = next((s for s in _stations if s["station_id"] == b["station_id"]), None)
                passenger = next((u for u in _users if u["user_id"] == b["passenger_id"]), None)
                proposal_count = sum(1 for p in _proposals 
                                    if p["booking_id"] == b["booking_id"] and p["status"] == "pending")
                
                row = copy.deepcopy(b)
                row["station_name"] = station["station_name"] if station else "Unknown"
                row["passenger_name"] = passenger["full_name"] if passenger else "Unknown"
                row["passenger_phone"] = passenger["phone"] if passenger else ""
                row["proposal_count"] = proposal_count
                result.append(row)
    return sorted(result, key=lambda x: x["booking_date"], reverse=True)

def get_porter_proposals(porter_id):
    result = []
    for p in _proposals:
        if p["porter_id"] == porter_id:
            booking = next((b for b in _bookings if b["booking_id"] == p["booking_id"]), None)
            if booking:
                station = next((s for s in _stations if s["station_id"] == booking["station_id"]), None)
                passenger = next((u for u in _users if u["user_id"] == booking["passenger_id"]), None)
                
                row = copy.deepcopy(p)
                row["train_number"] = booking["train_number"]
                row["station_name"] = station["station_name"] if station else "Unknown"
                row["num_bags"] = booking["num_bags"]
                row["booking_type"] = booking["booking_type"]
                row["pickup_ref"] = booking["pickup_ref"]
                row["passenger_name"] = passenger["full_name"] if passenger else "Unknown"
                row["passenger_phone"] = passenger["phone"] if passenger else ""
                row["proposal_status"] = p["status"]
                result.append(row)
    return sorted(result, key=lambda x: x["proposed_at"], reverse=True)

def get_porter_active_jobs(porter_id):
    result = []
    for b in _bookings:
        if b.get("porter_id") == porter_id and b["status"] in ("accepted", "in_progress", "completed"):
            station = next((s for s in _stations if s["station_id"] == b["station_id"]), None)
            passenger = next((u for u in _users if u["user_id"] == b["passenger_id"]), None)
            
            row = copy.deepcopy(b)
            row["station_name"] = station["station_name"] if station else "Unknown"
            row["passenger_name"] = passenger["full_name"] if passenger else "Unknown"
            row["passenger_phone"] = passenger["phone"] if passenger else ""
            result.append(row)
    return sorted(result, key=lambda x: x["booking_date"], reverse=True)

def porter_propose_price(booking_id, porter_id, price):
    global _next_proposal_id
    # Check if already proposed
    for p in _proposals:
        if p["booking_id"] == booking_id and p["porter_id"] == porter_id:
            p["price"] = price
            p["status"] = "pending"
            p["proposed_at"] = datetime.now()
            # Update booking status
            for b in _bookings:
                if b["booking_id"] == booking_id and b["status"] == "pending":
                    b["status"] = "price_proposed"
            return True
    
    # New proposal
    proposal = {
        "proposal_id": _next_proposal_id,
        "booking_id": booking_id,
        "porter_id": porter_id,
        "price": price,
        "status": "pending",
        "proposed_at": datetime.now(),
    }
    _proposals.append(proposal)
    _next_proposal_id += 1
    
    # Update booking status
    for b in _bookings:
        if b["booking_id"] == booking_id and b["status"] == "pending":
            b["status"] = "price_proposed"
    return True

def update_booking_status(booking_id, new_status):
    for b in _bookings:
        if b["booking_id"] == booking_id:
            b["status"] = new_status
            if new_status == "completed":
                b["completed_at"] = datetime.now()
            return True
    return False

# ── Admin ─────────────────────────────────────────────────────────────────────
def get_all_users():
    return copy.deepcopy(_users)

def get_all_bookings():
    result = []
    for b in _bookings:
        station = next((s for s in _stations if s["station_id"] == b["station_id"]), None)
        passenger = next((u for u in _users if u["user_id"] == b["passenger_id"]), None)
        porter = next((u for u in _users if u["user_id"] == b.get("porter_id")), None) if b.get("porter_id") else None
        
        row = copy.deepcopy(b)
        row["station_name"] = station["station_name"] if station else "Unknown"
        row["passenger_name"] = passenger["full_name"] if passenger else "Unknown"
        row["porter_name"] = porter["full_name"] if porter else None
        result.append(row)
    return sorted(result, key=lambda x: x["booking_date"], reverse=True)

def update_user_status(user_id, new_status):
    for u in _users:
        if u["user_id"] == user_id and u["role"] != "admin":
            u["status"] = new_status
            return True
    return False

def delete_booking(booking_id):
    global _bookings, _proposals
    _bookings = [b for b in _bookings if b["booking_id"] != booking_id]
    _proposals = [p for p in _proposals if p["booking_id"] != booking_id]
    return True

def get_all_proposals():
    result = []
    for p in _proposals:
        booking = next((b for b in _bookings if b["booking_id"] == p["booking_id"]), None)
        if booking:
            porter = next((u for u in _users if u["user_id"] == p["porter_id"]), None)
            passenger = next((u for u in _users if u["user_id"] == booking["passenger_id"]), None)
            station = next((s for s in _stations if s["station_id"] == booking["station_id"]), None)
            
            row = copy.deepcopy(p)
            row["porter_name"] = porter["full_name"] if porter else "Unknown"
            row["passenger_name"] = passenger["full_name"] if passenger else "Unknown"
            row["station_name"] = station["station_name"] if station else "Unknown"
            result.append(row)
    return sorted(result, key=lambda x: x["proposed_at"], reverse=True)

def get_dashboard_stats():
    stats = {}
    for role in ["passenger", "porter", "admin"]:
        count = sum(1 for u in _users if u["role"] == role)
        stats[f"total_{role}s"] = count
    
    for status in ["pending", "price_proposed", "accepted", "in_progress", "completed", "cancelled"]:
        count = sum(1 for b in _bookings if b["status"] == status)
        stats[f"{status}_bookings"] = count
    
    revenue = sum(b.get("porter_price", 0) or 0 for b in _bookings if b["status"] == "completed")
    stats["total_revenue"] = float(revenue)
    
    return stats
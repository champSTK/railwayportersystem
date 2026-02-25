"""
porter.py – Porter dashboard (Toplevel, multi-window safe)
• Available jobs = pending OR price_proposed (but not already bid on by THIS porter)
• Porter enters price and proposes — booking moves to price_proposed
• Multiple porters can all propose; passenger picks one
• My Proposals tab shows pending/accepted/rejected status of own bids
• My Active Jobs tab for accepted/in_progress/completed
"""
import tkinter as tk
from tkinter import ttk, messagebox
import dummy_data as db


class PorterDashboard:
    def __init__(self, win, user):
        self.win  = win
        self.user = user

        win.title(f"Porter – {user['full_name']}")
        win.configure(bg="#f0f2f5")
        W, H = 1300, 820
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        win.geometry(f"{W}x{H}+{(sw-W)//2}+{(sh-H)//2}")
        win.minsize(980, 660)
        win.protocol("WM_DELETE_WINDOW", win.destroy)

        self._build()
        self._refresh_available()
        self._refresh_my_proposals()
        self._refresh_active_jobs()

    # ── UI ──────────────────────────────────────────────────────────
    def _build(self):
        w = self.win

        # Header
        hdr = tk.Frame(w, bg="#e65100", height=58)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)
        tk.Label(hdr, text=f"  Porter – {self.user['full_name']}",
                 font=("Arial", 13, "bold"), bg="#e65100", fg="white").pack(side=tk.LEFT, pady=15)
        btn_frame = tk.Frame(hdr, bg="#e65100")
        btn_frame.pack(side=tk.RIGHT, padx=10)
        tk.Button(btn_frame, text="New Login Window",
                  font=("Arial", 9), bg="#bf360c", fg="white", bd=0, cursor="hand2",
                  command=self._open_login).pack(side=tk.LEFT, padx=6, pady=14, ipadx=10)
        tk.Button(btn_frame, text="Logout", font=("Arial", 10, "bold"),
                  bg="#c62828", fg="white", bd=0, cursor="hand2",
                  command=self.win.destroy).pack(side=tk.LEFT, pady=14, ipadx=14)

        # Notebook for three sections
        nb = ttk.Notebook(w)
        nb.pack(fill=tk.BOTH, expand=True, padx=14, pady=14)

        # ── TAB 1: Available jobs ────────────────────────────────────
        tab1 = tk.Frame(nb, bg="white")
        nb.add(tab1, text="  Available Jobs  ")

        bar1 = tk.Frame(tab1, bg="white")
        bar1.pack(fill=tk.X, padx=10, pady=10)
        tk.Button(bar1, text="Refresh", font=("Arial", 10),
                  bg="#e65100", fg="white", bd=0, cursor="hand2",
                  command=self._refresh_available).pack(side=tk.LEFT, ipadx=14, ipady=5)
        tk.Label(bar1, text="   Enter your price then click Propose:",
                 font=("Arial", 10, "bold"), bg="white", fg="#333").pack(side=tk.LEFT, padx=(20,6))
        self.ent_price = tk.Entry(bar1, font=("Arial", 12), width=10,
                                   bd=1, relief=tk.SOLID, bg="#fafafa")
        self.ent_price.pack(side=tk.LEFT, ipady=5)
        tk.Label(bar1, text=" Rs.", font=("Arial", 10), bg="white").pack(side=tk.LEFT)
        tk.Button(bar1, text="Propose Price",
                  font=("Arial", 10, "bold"),
                  bg="#2e7d32", fg="white", bd=0, cursor="hand2",
                  command=self._propose).pack(side=tk.LEFT, padx=10, ipadx=14, ipady=5)

        info1 = tk.Label(tab1,
            text="  Jobs shown here are still open for proposals "
                 "(pending or price_proposed but not yet bid on by you).",
            font=("Arial", 9, "italic"), bg="white", fg="#777")
        info1.pack(anchor=tk.W, padx=10, pady=(0, 6))

        a_cols   = ("ID","Passenger","Phone","Station","Train","Bags","Type","Pickup","Proposals so far","Date")
        a_widths = (50,  130,       110,    170,      85,    50,   90,    80,    120,                  135)
        self.tree_avail = self._make_tree(tab1, a_cols, a_widths)

        # ── TAB 2: My Proposals ──────────────────────────────────────
        tab2 = tk.Frame(nb, bg="white")
        nb.add(tab2, text="  My Proposals  ")

        bar2 = tk.Frame(tab2, bg="white")
        bar2.pack(fill=tk.X, padx=10, pady=10)
        tk.Button(bar2, text="Refresh", font=("Arial", 10),
                  bg="#e65100", fg="white", bd=0, cursor="hand2",
                  command=self._refresh_my_proposals).pack(side=tk.LEFT, ipadx=14, ipady=5)

        # Legend
        for label, color in [("PENDING (waiting)","#fff9c4"),
                               ("ACCEPTED","#c8e6c9"),
                               ("REJECTED","#ffcdd2")]:
            f = tk.Frame(bar2, bg=color, bd=1, relief=tk.SOLID)
            f.pack(side=tk.LEFT, padx=6)
            tk.Label(f, text=f" {label} ", font=("Arial", 8),
                     bg=color, fg="#333").pack()

        p_cols   = ("Proposal ID","Booking ID","Train","Station","Bags","Type","Pickup",
                    "Your Price","Status","Passenger","Date")
        p_widths = (90,          80,          80,     160,      50,   90,    80,
                    90,          90,          130,    135)
        self.tree_proposals = self._make_tree(tab2, p_cols, p_widths)
        self.tree_proposals.tag_configure("pending",  background="#fff9c4")
        self.tree_proposals.tag_configure("accepted", background="#c8e6c9")
        self.tree_proposals.tag_configure("rejected", background="#ffcdd2")

        # ── TAB 3: Active jobs ───────────────────────────────────────
        tab3 = tk.Frame(nb, bg="white")
        nb.add(tab3, text="  My Active Jobs  ")

        bar3 = tk.Frame(tab3, bg="white")
        bar3.pack(fill=tk.X, padx=10, pady=10)
        tk.Button(bar3, text="Refresh", font=("Arial", 10),
                  bg="#e65100", fg="white", bd=0, cursor="hand2",
                  command=self._refresh_active_jobs).pack(side=tk.LEFT, ipadx=14, ipady=5)
        tk.Button(bar3, text="Mark In Progress",
                  font=("Arial", 10), bg="#f57c00", fg="white", bd=0, cursor="hand2",
                  command=lambda: self._set_status("in_progress")
                  ).pack(side=tk.LEFT, padx=8, ipadx=12, ipady=5)
        tk.Button(bar3, text="Mark Completed",
                  font=("Arial", 10, "bold"), bg="#2e7d32", fg="white", bd=0, cursor="hand2",
                  command=lambda: self._set_status("completed")
                  ).pack(side=tk.LEFT, ipadx=12, ipady=5)

        j_cols   = ("ID","Passenger","Phone","Station","Train","Bags","Type","Pickup",
                    "Status","Price","Date")
        j_widths = (50,  130,       110,    160,      85,    50,   90,    80,
                    110, 80,        135)
        self.tree_jobs = self._make_tree(tab3, j_cols, j_widths)
        self.tree_jobs.tag_configure("accepted",    background="#bbdefb")
        self.tree_jobs.tag_configure("in_progress", background="#fff9c4")
        self.tree_jobs.tag_configure("completed",   background="#c8e6c9")

    # ── Tree helper ──────────────────────────────────────────────────
    def _make_tree(self, parent, cols, widths):
        frame = tk.Frame(parent, bg="white")
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        vsb = ttk.Scrollbar(frame, orient=tk.VERTICAL)
        hsb = ttk.Scrollbar(frame, orient=tk.HORIZONTAL)
        tree = ttk.Treeview(frame, columns=cols, show="headings",
                             yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.config(command=tree.yview)
        hsb.config(command=tree.xview)
        for col, w in zip(cols, widths):
            tree.heading(col, text=col, anchor=tk.CENTER)
            tree.column(col, width=w, minwidth=40, stretch=False, anchor=tk.CENTER)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        return tree

    # ── Data ─────────────────────────────────────────────────────────
    def _refresh_available(self):
        for r in self.tree_avail.get_children():
            self.tree_avail.delete(r)
        rows = db.get_available_bookings(self.user["user_id"])
        if not rows:
            self.tree_avail.insert("", tk.END,
                values=("—","No available jobs","","","","","","","",""))
            return
        for b in rows:
            date   = b["booking_date"].strftime("%d-%m-%Y %H:%M") if b["booking_date"] else ""
            ptype  = "Inside" if b["booking_type"] == "platform" else "Outside"
            pickup = (f"Platform {b['pickup_ref']}" if b["booking_type"] == "platform"
                      else f"Gate {b['pickup_ref']}")
            n_prop = b.get("proposal_count", 0)
            self.tree_avail.insert("", tk.END,
                values=(b["booking_id"], b["passenger_name"], b["passenger_phone"],
                        b["station_name"], b["train_number"], b["num_bags"],
                        ptype, pickup,
                        f"{n_prop} proposal(s) so far", date))

    def _refresh_my_proposals(self):
        for r in self.tree_proposals.get_children():
            self.tree_proposals.delete(r)
        rows = db.get_porter_proposals(self.user["user_id"])
        if not rows:
            self.tree_proposals.insert("", tk.END,
                values=("—","","","","","","","","","",""))
            return
        for p in rows:
            date   = p["proposed_at"].strftime("%d-%m-%Y %H:%M") if p["proposed_at"] else ""
            ptype  = "Inside" if p["booking_type"] == "platform" else "Outside"
            pickup = (f"Platform {p['pickup_ref']}" if p["booking_type"] == "platform"
                      else f"Gate {p['pickup_ref']}")
            self.tree_proposals.insert("", tk.END,
                values=(p["proposal_id"], p["booking_id"], p["train_number"],
                        p["station_name"], p["num_bags"], ptype, pickup,
                        f"Rs.{p['price']:.0f}",
                        p["proposal_status"].upper(),
                        p["passenger_name"], date),
                tags=(p["proposal_status"],))

    def _refresh_active_jobs(self):
        for r in self.tree_jobs.get_children():
            self.tree_jobs.delete(r)
        rows = db.get_porter_active_jobs(self.user["user_id"])
        if not rows:
            self.tree_jobs.insert("", tk.END,
                values=("—","No active jobs","","","","","","","","",""))
            return
        for b in rows:
            date   = b["booking_date"].strftime("%d-%m-%Y %H:%M") if b["booking_date"] else ""
            ptype  = "Inside" if b["booking_type"] == "platform" else "Outside"
            pickup = (f"Platform {b['pickup_ref']}" if b["booking_type"] == "platform"
                      else f"Gate {b['pickup_ref']}")
            price  = f"Rs.{b['porter_price']:.0f}" if b["porter_price"] else "—"
            self.tree_jobs.insert("", tk.END,
                values=(b["booking_id"], b["passenger_name"], b["passenger_phone"],
                        b["station_name"], b["train_number"], b["num_bags"],
                        ptype, pickup,
                        b["status"].replace("_"," ").upper(),
                        price, date),
                tags=(b["status"],))

    def _propose(self):
        sel = self.tree_avail.selection()
        if not sel:
            messagebox.showwarning("Select Job",
                "Click a row in Available Jobs first.", parent=self.win); return
        vals = self.tree_avail.item(sel[0])["values"]
        if str(vals[0]) == "—":
            return
        bid = vals[0]
        try:
            price = float(self.ent_price.get().strip())
            assert price > 0
        except Exception:
            messagebox.showwarning("Invalid Price",
                "Enter a valid positive price.", parent=self.win); return

        ok = db.porter_propose_price(bid, self.user["user_id"], price)
        if ok:
            messagebox.showinfo("Proposed",
                f"Price Rs.{price:.0f} sent for Booking #{bid}.\n"
                "Check 'My Proposals' tab for status.",
                parent=self.win)
            self.ent_price.delete(0, tk.END)
            self._refresh_available()
            self._refresh_my_proposals()
        else:
            messagebox.showerror("Failed",
                "Could not propose. The job may no longer be available.",
                parent=self.win)

    def _set_status(self, new_status):
        sel = self.tree_jobs.selection()
        if not sel:
            messagebox.showwarning("Select Job",
                "Click a row in My Active Jobs first.", parent=self.win); return
        vals    = self.tree_jobs.item(sel[0])["values"]
        if str(vals[0]) == "—":
            return
        bid     = vals[0]
        current = vals[8].lower().replace(" ", "_")

        allowed = {"accepted": "in_progress", "in_progress": "completed"}
        if current not in allowed or allowed[current] != new_status:
            messagebox.showwarning("Invalid",
                f"Cannot change from {current.upper()} to {new_status.upper()}.\n\n"
                "Flow: ACCEPTED → IN PROGRESS → COMPLETED", parent=self.win); return

        ok = db.update_booking_status(bid, new_status)
        if ok is not None:
            label = "In Progress" if new_status == "in_progress" else "Completed"
            messagebox.showinfo("Updated", f"Job #{bid} is now {label}!", parent=self.win)
            self._refresh_active_jobs()
        else:
            messagebox.showerror("Error", "Update failed.", parent=self.win)

    def _open_login(self):
        from login import open_login
        open_login(self.win.master)
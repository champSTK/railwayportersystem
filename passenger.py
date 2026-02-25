"""
passenger.py – Passenger dashboard (Toplevel, multi-window safe)
• Platform / Gate dropdowns from DB
• Shows all proposals for a booking; passenger picks one or rejects all
"""
import tkinter as tk
from tkinter import ttk, messagebox
import dummy_data as db

STATUS_BG = {
    "pending":        "#fff9c4",
    "price_proposed": "#ffe0b2",
    "accepted":       "#bbdefb",
    "in_progress":    "#c8e6c9",
    "completed":      "#a5d6a7",
    "cancelled":      "#ffcdd2",
}


class PassengerDashboard:
    def __init__(self, win, user):
        self.win   = win
        self.user  = user
        self._stations = []

        win.title(f"Passenger – {user['full_name']}")
        win.configure(bg="#f0f2f5")
        W, H = 1220, 800
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        win.geometry(f"{W}x{H}+{(sw-W)//2}+{(sh-H)//2}")
        win.minsize(960, 640)
        win.protocol("WM_DELETE_WINDOW", win.destroy)

        self._build()
        self._load_stations()
        self._refresh_bookings()

    # ── UI ──────────────────────────────────────────────────────────
    def _build(self):
        w = self.win

        # Header
        hdr = tk.Frame(w, bg="#1565c0", height=58)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)
        tk.Label(hdr, text=f"  Passenger – {self.user['full_name']}",
                 font=("Arial", 13, "bold"), bg="#1565c0", fg="white").pack(side=tk.LEFT, pady=15)

        btn_frame = tk.Frame(hdr, bg="#1565c0")
        btn_frame.pack(side=tk.RIGHT, padx=10)
        tk.Button(btn_frame, text="New Login Window",
                  font=("Arial", 9), bg="#283593", fg="white", bd=0, cursor="hand2",
                  command=self._open_login).pack(side=tk.LEFT, padx=6, pady=14, ipadx=10)
        tk.Button(btn_frame, text="Logout", font=("Arial", 10, "bold"),
                  bg="#c62828", fg="white", bd=0, cursor="hand2",
                  command=self.win.destroy).pack(side=tk.LEFT, pady=14, ipadx=14)

        body = tk.Frame(w, bg="#f0f2f5")
        body.pack(fill=tk.BOTH, expand=True, padx=14, pady=14)

        # ── LEFT: booking form ──────────────────────────────────────
        left = tk.LabelFrame(body, text="  Book a Porter  ",
                              font=("Arial", 11, "bold"),
                              bg="white", fg="#1565c0", bd=2, relief=tk.GROOVE)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 12), ipadx=8, ipady=8)

        def lbl(text):
            tk.Label(left, text=text, font=("Arial", 10, "bold"),
                     bg="white", fg="#333").pack(anchor=tk.W, padx=18, pady=(10, 3))

        lbl("Station")
        self.cmb_station = ttk.Combobox(left, font=("Arial", 10), width=32, state="readonly")
        self.cmb_station.pack(padx=18, pady=(0, 4))
        self.cmb_station.bind("<<ComboboxSelected>>", lambda e: self._sync_pickup())

        lbl("Train Number")
        self.ent_train = tk.Entry(left, font=("Arial", 10), bd=1, relief=tk.SOLID,
                                   bg="#fafafa", width=35)
        self.ent_train.pack(padx=18, pady=(0, 4), ipady=5)

        lbl("Number of Bags")
        self.spin_bags = tk.Spinbox(left, from_=1, to=20, width=8,
                                     font=("Arial", 11), bd=1, relief=tk.SOLID)
        self.spin_bags.pack(anchor=tk.W, padx=18, pady=(0, 4), ipady=4)

        lbl("Booking Type")
        tog = tk.Frame(left, bg="white")
        tog.pack(anchor=tk.W, padx=18, pady=(0, 4))
        self.btype_var = tk.StringVar(value="platform")
        self.btype_var.trace_add("write", lambda *_: self._sync_pickup())
        tk.Radiobutton(tog, text="Inside Train  (Platform #)",
                       variable=self.btype_var, value="platform",
                       font=("Arial", 10), bg="white", fg="#1565c0",
                       activebackground="white",
                       selectcolor="#e3f2fd").pack(anchor=tk.W)
        tk.Radiobutton(tog, text="Outside Train  (Gate #)",
                       variable=self.btype_var, value="gate",
                       font=("Arial", 10), bg="white", fg="#e65100",
                       activebackground="white",
                       selectcolor="#fbe9e7").pack(anchor=tk.W, pady=(4, 0))

        self.pickup_lbl = tk.Label(left, text="Platform Number",
                                    font=("Arial", 10, "bold"), bg="white", fg="#333")
        self.pickup_lbl.pack(anchor=tk.W, padx=18, pady=(10, 3))
        self.cmb_pickup = ttk.Combobox(left, font=("Arial", 10), width=22, state="readonly")
        self.cmb_pickup.pack(anchor=tk.W, padx=18, pady=(0, 6))

        note = tk.Frame(left, bg="#fffde7", bd=1, relief=tk.SOLID)
        note.pack(fill=tk.X, padx=18, pady=(8, 4))
        tk.Label(note,
                 text=" Porter(s) will propose prices.\n"
                      " You choose which one to accept.",
                 font=("Arial", 9, "italic"), bg="#fffde7", fg="#f57f17",
                 justify=tk.LEFT).pack(padx=6, pady=6)

        tk.Button(left, text="BOOK PORTER",
                  font=("Arial", 11, "bold"),
                  bg="#1565c0", fg="white", bd=0, cursor="hand2",
                  activebackground="#0d47a1",
                  command=self._book).pack(padx=18, pady=(10, 6), ipadx=28, ipady=10)

        # ── RIGHT: my bookings + proposals panel ───────────────────
        right = tk.Frame(body, bg="#f0f2f5")
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Top-right: my bookings
        book_frame = tk.LabelFrame(right, text="  My Bookings  ",
                                    font=("Arial", 11, "bold"),
                                    bg="white", fg="#1565c0", bd=2, relief=tk.GROOVE)
        book_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        bbar = tk.Frame(book_frame, bg="white")
        bbar.pack(fill=tk.X, padx=10, pady=8)
        tk.Button(bbar, text="Refresh", font=("Arial", 10),
                  bg="#1565c0", fg="white", bd=0, cursor="hand2",
                  command=self._refresh_bookings).pack(side=tk.LEFT, ipadx=14, ipady=5)
        tk.Label(bbar, text="  Select a booking with offers to see proposals →",
                 font=("Arial", 9, "italic"), bg="white", fg="#888").pack(side=tk.LEFT)

        b_cols   = ("ID","Train","Station","Bags","Type","Pickup","Status","Offers","Accepted Price","Porter","Date")
        b_widths = (45,  80,    160,      50,    80,    70,     110,    60,      110,              130,    135)
        bft = tk.Frame(book_frame, bg="white")
        bft.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0,10))
        vsb = ttk.Scrollbar(bft, orient=tk.VERTICAL)
        hsb = ttk.Scrollbar(bft, orient=tk.HORIZONTAL)
        self.tree_bookings = ttk.Treeview(bft, columns=b_cols, show="headings",
                                           yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.config(command=self.tree_bookings.yview)
        hsb.config(command=self.tree_bookings.xview)
        for col, w in zip(b_cols, b_widths):
            self.tree_bookings.heading(col, text=col)
            self.tree_bookings.column(col, width=w, minwidth=40,
                                       stretch=False, anchor=tk.CENTER)
        for tag, bg in STATUS_BG.items():
            self.tree_bookings.tag_configure(tag, background=bg)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree_bookings.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.tree_bookings.bind("<<TreeviewSelect>>", self._on_booking_select)

        # Bottom-right: proposals panel
        self.prop_frame = tk.LabelFrame(right, text="  Price Proposals for Selected Booking  ",
                                         font=("Arial", 11, "bold"),
                                         bg="white", fg="#e65100", bd=2, relief=tk.GROOVE,
                                         height=220)
        self.prop_frame.pack(fill=tk.X)
        self.prop_frame.pack_propagate(False)

        pbar = tk.Frame(self.prop_frame, bg="white")
        pbar.pack(fill=tk.X, padx=10, pady=6)
        tk.Button(pbar, text="Refresh Proposals",
                  font=("Arial", 10), bg="#1565c0", fg="white", bd=0, cursor="hand2",
                  command=self._refresh_proposals_manual).pack(side=tk.LEFT, ipadx=12, ipady=4)
        tk.Label(pbar,
                 text="  Sorted cheapest first. Click a proposal and hit Accept.",
                 font=("Arial", 9, "italic"), bg="white", fg="#888").pack(side=tk.LEFT, padx=10)
        tk.Button(pbar, text="Reject ALL Proposals",
                  font=("Arial", 10), bg="#c62828", fg="white", bd=0, cursor="hand2",
                  command=self._reject_all).pack(side=tk.RIGHT, ipadx=12, ipady=4)

        p_cols   = ("Proposal ID","Porter","Phone","Price","Proposed At")
        p_widths = (90,          150,     120,    90,    150)
        pft = tk.Frame(self.prop_frame, bg="white")
        pft.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 6))
        pvsb = ttk.Scrollbar(pft, orient=tk.VERTICAL)
        phsb = ttk.Scrollbar(pft, orient=tk.HORIZONTAL)
        self.tree_proposals = ttk.Treeview(pft, columns=p_cols, show="headings",
                                            yscrollcommand=pvsb.set, xscrollcommand=phsb.set)
        pvsb.config(command=self.tree_proposals.yview)
        phsb.config(command=self.tree_proposals.xview)
        for col, w in zip(p_cols, p_widths):
            self.tree_proposals.heading(col, text=col)
            self.tree_proposals.column(col, width=w, minwidth=40,
                                        stretch=False, anchor=tk.CENTER)
        pvsb.pack(side=tk.RIGHT, fill=tk.Y)
        phsb.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree_proposals.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Button(self.prop_frame, text="✓  Accept Selected Proposal",
                  font=("Arial", 10, "bold"),
                  bg="#2e7d32", fg="white", bd=0, cursor="hand2",
                  command=self._accept_proposal).pack(pady=(0, 8), ipadx=20, ipady=6)

        self._selected_booking_id = None

    # ── Helpers ─────────────────────────────────────────────────────
    def _open_login(self):
        from login import open_login
        open_login(self.win.master)

    def _load_stations(self):
        self._stations = db.get_all_stations()
        names = [f"{s['station_name']} ({s['city']})" for s in self._stations]
        self.cmb_station["values"] = names
        if names:
            self.cmb_station.current(0)
        self._sync_pickup()

    def _sync_pickup(self, *_):
        idx = self.cmb_station.current()
        st  = self._stations[idx] if idx >= 0 else None
        bt  = self.btype_var.get()
        if bt == "platform":
            self.pickup_lbl.config(text="Platform Number")
            n = st["num_platforms"] if st else 1
            choices = [f"Platform {i}" for i in range(1, n + 1)]
        else:
            self.pickup_lbl.config(text="Gate Number")
            n = st["num_gates"] if st else 1
            choices = [f"Gate {i}" for i in range(1, n + 1)]
        self.cmb_pickup["values"] = choices
        if choices:
            self.cmb_pickup.current(0)

    def _refresh_bookings(self):
        for row in self.tree_bookings.get_children():
            self.tree_bookings.delete(row)
        self._clear_proposals()
        rows = db.get_user_bookings(self.user["user_id"])
        if not rows:
            self.tree_bookings.insert("", tk.END,
                values=("—","No bookings","","","","","","","",""))
            return
        for b in rows:
            porter = b["porter_name"] or "—"
            date   = b["booking_date"].strftime("%d-%m-%Y %H:%M") if b["booking_date"] else ""
            ptype  = "Inside" if b["booking_type"] == "platform" else "Outside"
            pickup = (f"Platform {b['pickup_ref']}" if b["booking_type"] == "platform"
                      else f"Gate {b['pickup_ref']}")
            price  = f"Rs.{b['porter_price']:.0f}" if b["porter_price"] else "—"
            offers = b.get("pending_proposals", 0)
            offer_text = f"{offers}" if offers > 0 else "—"
            self.tree_bookings.insert("", tk.END,
                values=(b["booking_id"], b["train_number"], b["station_name"],
                        b["num_bags"], ptype, pickup,
                        b["status"].replace("_", " ").upper(),
                        offer_text, price, porter, date),
                tags=(b["status"],))

    def _on_booking_select(self, _=None):
        sel = self.tree_bookings.selection()
        if not sel:
            self._clear_proposals(); return
        vals = self.tree_bookings.item(sel[0])["values"]
        bid  = vals[0]
        if str(bid) == "—":
            self._clear_proposals(); return
        self._selected_booking_id = bid
        status = vals[6].lower().replace(" ", "_")
        # Show proposals for BOTH pending and price_proposed status
        if status in ("pending", "price_proposed"):
            self._load_proposals(bid)
        else:
            self._clear_proposals()

    def _refresh_proposals_manual(self):
        """Manual refresh button for proposals panel"""
        if self._selected_booking_id:
            self._load_proposals(self._selected_booking_id)
        else:
            messagebox.showinfo("No Selection",
                "Please select a booking from 'My Bookings' first.",
                parent=self.win)

    def _load_proposals(self, booking_id):
        for row in self.tree_proposals.get_children():
            self.tree_proposals.delete(row)
        proposals = db.get_proposals_for_passenger(booking_id)
        
        # Update panel title with count
        count = len(proposals) if proposals else 0
        self.prop_frame.config(text=f"  Price Proposals for Booking #{booking_id} — {count} offer(s)  ")
        
        if not proposals:
            self.tree_proposals.insert("", tk.END,
                values=("—", "No proposals yet", "", "", ""))
            return
        for p in proposals:
            pat = p["proposed_at"].strftime("%d-%m-%Y %H:%M") if p["proposed_at"] else ""
            self.tree_proposals.insert("", tk.END,
                values=(p["proposal_id"], p["porter_name"],
                        p["porter_phone"], f"Rs.{p['price']:.0f}", pat))

    def _clear_proposals(self):
        for row in self.tree_proposals.get_children():
            self.tree_proposals.delete(row)
        self.prop_frame.config(text="  Price Proposals for Selected Booking  ")
        self._selected_booking_id = None

    def _accept_proposal(self):
        psel = self.tree_proposals.selection()
        if not psel:
            messagebox.showwarning("Select Proposal",
                "Click a proposal row to select it first.", parent=self.win); return
        pvals = self.tree_proposals.item(psel[0])["values"]
        if str(pvals[0]) == "—":
            return
        proposal_id = pvals[0]
        porter_name = pvals[1]
        price_str   = str(pvals[3]).replace("Rs.", "")
        bid         = self._selected_booking_id

        if not messagebox.askyesno("Confirm",
                f"Accept {porter_name}'s proposal of Rs.{price_str}?",
                parent=self.win):
            return

        # Find porter_id from proposals table via re-fetch
        proposals = db.get_proposals_for_passenger(bid)
        porter_id = next((p["porter_id"] for p in proposals
                          if p["proposal_id"] == proposal_id), None)
        if porter_id is None:
            messagebox.showerror("Error", "Proposal no longer available.", parent=self.win)
            self._refresh_bookings(); return

        ok = db.passenger_accept_proposal(bid, proposal_id, porter_id, float(price_str))
        if ok:
            messagebox.showinfo("Accepted",
                f"You accepted {porter_name}'s offer of Rs.{price_str}!\n"
                "The porter will start soon.", parent=self.win)
            self._refresh_bookings()
        else:
            messagebox.showerror("Error", "Could not accept. Try refreshing.",
                                  parent=self.win)

    def _reject_all(self):
        if self._selected_booking_id is None:
            messagebox.showwarning("Select Booking",
                "Select a 'PRICE PROPOSED' booking first.", parent=self.win); return
        if not messagebox.askyesno("Confirm",
                "Reject ALL proposals for this booking?\n"
                "It will return to pending for new proposals.", parent=self.win):
            return
        ok = db.passenger_reject_all_proposals(self._selected_booking_id)
        if ok:
            messagebox.showinfo("Rejected", "All proposals rejected. Booking is pending again.",
                                 parent=self.win)
            self._refresh_bookings()
        else:
            messagebox.showerror("Error", "Operation failed.", parent=self.win)

    def _book(self):
        st = self._stations[self.cmb_station.current()] \
             if self.cmb_station.current() >= 0 else None
        if not st:
            messagebox.showwarning("Missing", "Select a station.", parent=self.win); return
        train = self.ent_train.get().strip()
        if not train:
            messagebox.showwarning("Missing", "Enter train number.", parent=self.win); return
        try:
            bags = int(self.spin_bags.get()); assert bags >= 1
        except Exception:
            messagebox.showwarning("Invalid", "Bags must be ≥ 1.", parent=self.win); return
        if self.cmb_pickup.current() < 0:
            messagebox.showwarning("Missing", "Select platform/gate.", parent=self.win); return

        btype      = self.btype_var.get()
        pickup_ref = self.cmb_pickup.current() + 1
        bid = db.create_booking(self.user["user_id"], st["station_id"],
                                 train, bags, btype, pickup_ref)
        if bid:
            pword = "Platform" if btype == "platform" else "Gate"
            messagebox.showinfo("Booked!",
                f"Booking #{bid} created!\n\n"
                f"Station : {st['station_name']}\n"
                f"Train   : {train}   Bags: {bags}\n"
                f"Pickup  : {pword} {pickup_ref}\n\n"
                "Porters will propose prices – check 'My Bookings'.",
                parent=self.win)
            self.ent_train.delete(0, tk.END)
            self.spin_bags.delete(0, tk.END); self.spin_bags.insert(0, "1")
            self._refresh_bookings()
        else:
            messagebox.showerror("Error", "Booking failed.", parent=self.win)
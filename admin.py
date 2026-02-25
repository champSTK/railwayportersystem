"""
admin.py - Admin panel - ULTRA SAFE VERSION (no color tags)
"""
import tkinter as tk
from tkinter import ttk, messagebox
import dummy_data as db
import traceback


class AdminPanel:
    def __init__(self, win, user):
        self.win = win
        self.user = user
        
        win.title(f"Admin - {user['full_name']}")
        win.configure(bg="white")
        W, H = 1400, 850
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        win.geometry(f"{W}x{H}+{(sw-W)//2}+{(sh-H)//2}")
        win.minsize(1000, 600)
        win.protocol("WM_DELETE_WINDOW", win.destroy)
        
        try:
            self._build()
            self._refresh_all()
            print("[Admin] Successfully initialized")
        except Exception as e:
            print(f"[Admin] INIT ERROR: {e}")
            traceback.print_exc()
            messagebox.showerror("Error", f"Admin panel failed:\n{e}", parent=win)
    
    def _build(self):
        w = self.win
        
        # Header
        hdr = tk.Frame(w, bg="purple", height=50)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)
        tk.Label(hdr, text=f"  ADMIN - {self.user['full_name']}", 
                 font=("Arial", 12, "bold"), bg="purple", fg="white"
                 ).pack(side=tk.LEFT, pady=15)
        
        btn_bar = tk.Frame(hdr, bg="purple")
        btn_bar.pack(side=tk.RIGHT, padx=10)
        tk.Button(btn_bar, text="🔄 Refresh All Stats", font=("Arial", 10, "bold"),
                  bg="gold", fg="black", command=self._refresh_all
                  ).pack(side=tk.LEFT, padx=5, pady=12, ipadx=10)
        tk.Button(btn_bar, text="New Login", font=("Arial", 9),
                  bg="darkviolet", fg="white", command=self._open_login
                  ).pack(side=tk.LEFT, padx=5, pady=12, ipadx=8)
        tk.Button(btn_bar, text="Logout", font=("Arial", 10, "bold"),
                  bg="red", fg="white", command=self.win.destroy
                  ).pack(side=tk.LEFT, pady=12, ipadx=12)
        
        # Stats
        stats_container = tk.Frame(w, bg="lightgray")
        stats_container.pack(fill=tk.X, padx=10, pady=10)
        
        # Refresh button above stats
        refresh_bar = tk.Frame(stats_container, bg="lightgray", height=30)
        refresh_bar.pack(fill=tk.X)
        tk.Label(refresh_bar, text="Dashboard Statistics:", 
                 font=("Arial", 10, "bold"), bg="lightgray").pack(side=tk.LEFT, padx=5)
        tk.Button(refresh_bar, text="🔄 Refresh All Data", 
                  font=("Arial", 9, "bold"),
                  bg="gold", fg="black", cursor="hand2",
                  command=self._refresh_all).pack(side=tk.RIGHT, padx=5, ipadx=15, ipady=3)
        
        stats_frame = tk.Frame(stats_container, bg="lightgray", height=70)
        stats_frame.pack(fill=tk.X)
        stats_frame.pack_propagate(False)
        
        self._stat_vars = {}
        for i, (label, key, color) in enumerate([
            ("Passengers", "total_passengers", "blue"),
            ("Porters", "total_porters", "orange"),
            ("Pending", "pending_bookings", "gold"),
            ("Completed", "completed_bookings", "green"),
            ("Revenue", "total_revenue", "purple"),
        ]):
            card = tk.Frame(stats_frame, bg=color, width=170, height=55)
            card.pack(side=tk.LEFT, padx=8, pady=8)
            card.pack_propagate(False)
            v = tk.StringVar(value="...")
            tk.Label(card, textvariable=v, font=("Arial", 18, "bold"),
                     bg=color, fg="white").pack(pady=(5,0))
            tk.Label(card, text=label, font=("Arial", 8),
                     bg=color, fg="white").pack()
            self._stat_vars[key] = v
        
        # Notebook
        nb = ttk.Notebook(w)
        nb.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # TAB 1: Users
        tab1 = tk.Frame(nb, bg="white")
        nb.add(tab1, text="  Users  ")
        
        bar1 = tk.Frame(tab1, bg="white")
        bar1.pack(fill=tk.X, padx=10, pady=8)
        tk.Button(bar1, text="Refresh", bg="purple", fg="white",
                  command=lambda: self._refresh_users()).pack(side=tk.LEFT, padx=5, ipadx=10)
        tk.Button(bar1, text="Activate", bg="green", fg="white",
                  command=lambda: self._set_status("active")).pack(side=tk.LEFT, padx=5, ipadx=10)
        tk.Button(bar1, text="Suspend", bg="red", fg="white",
                  command=lambda: self._set_status("suspended")).pack(side=tk.LEFT, padx=5, ipadx=10)
        
        u_cols = ("ID", "Username", "Name", "Phone", "Role", "Status", "Created")
        u_widths = (50, 100, 150, 120, 80, 90, 130)
        self.tree_users = self._make_tree(tab1, u_cols, u_widths)
        
        # TAB 2: Bookings
        tab2 = tk.Frame(nb, bg="white")
        nb.add(tab2, text="  Bookings  ")
        
        bar2 = tk.Frame(tab2, bg="white")
        bar2.pack(fill=tk.X, padx=10, pady=8)
        tk.Button(bar2, text="Refresh", bg="purple", fg="white",
                  command=lambda: self._refresh_bookings()).pack(side=tk.LEFT, padx=5, ipadx=10)
        tk.Button(bar2, text="Delete", bg="red", fg="white",
                  command=self._delete_booking).pack(side=tk.LEFT, padx=5, ipadx=10)
        
        b_cols = ("ID", "Passenger", "Porter", "Station", "Train", "Bags", "Type", 
                  "Pickup", "Status", "Price", "Date")
        b_widths = (50, 120, 120, 160, 80, 50, 80, 80, 110, 80, 130)
        self.tree_bookings = self._make_tree(tab2, b_cols, b_widths)
        
        # TAB 3: Proposals
        tab3 = tk.Frame(nb, bg="white")
        nb.add(tab3, text="  Proposals  ")
        
        bar3 = tk.Frame(tab3, bg="white")
        bar3.pack(fill=tk.X, padx=10, pady=8)
        tk.Button(bar3, text="Refresh", bg="purple", fg="white",
                  command=lambda: self._refresh_proposals()).pack(side=tk.LEFT, padx=5, ipadx=10)
        
        p_cols = ("Proposal ID", "Booking ID", "Porter", "Price", "Status", 
                  "Passenger", "Station", "Date")
        p_widths = (90, 90, 140, 90, 90, 140, 160, 140)
        self.tree_proposals = self._make_tree(tab3, p_cols, p_widths)
    
    def _make_tree(self, parent, cols, widths):
        frame = tk.Frame(parent, bg="white")
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        vsb = ttk.Scrollbar(frame, orient=tk.VERTICAL)
        hsb = ttk.Scrollbar(frame, orient=tk.HORIZONTAL)
        
        tree = ttk.Treeview(frame, columns=cols, show="headings",
                            yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.config(command=tree.yview)
        hsb.config(command=tree.xview)
        
        for col, w in zip(cols, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w, minwidth=50, stretch=False, anchor=tk.CENTER)
        
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        return tree
    
    def _refresh_all(self):
        """Refresh all stats, users, bookings, and proposals"""
        try:
            print("[Admin] Refreshing ALL data...")
            self._refresh_stats()
            self._refresh_users()
            self._refresh_bookings()
            self._refresh_proposals()
            print("[Admin] ✓ All data refreshed successfully")
            # Show quick feedback to user
            self.win.after(100, lambda: messagebox.showinfo(
                "Refreshed", 
                "All statistics and tables updated!", 
                parent=self.win))
        except Exception as e:
            print(f"[Admin] Refresh all error: {e}")
            messagebox.showerror("Error", f"Could not refresh all data:\n{e}", parent=self.win)
    
    def _refresh_stats(self):
        try:
            s = db.get_dashboard_stats()
            self._stat_vars["total_passengers"].set(s.get("total_passengers", 0))
            self._stat_vars["total_porters"].set(s.get("total_porters", 0))
            self._stat_vars["pending_bookings"].set(s.get("pending_bookings", 0))
            self._stat_vars["completed_bookings"].set(s.get("completed_bookings", 0))
            self._stat_vars["total_revenue"].set(f"Rs.{s.get('total_revenue', 0):.0f}")
            print(f"[Admin] Stats OK")
        except Exception as e:
            print(f"[Admin] Stats error: {e}")
    
    def _refresh_users(self):
        try:
            for r in self.tree_users.get_children():
                self.tree_users.delete(r)
            
            users = db.get_all_users()
            print(f"[Admin] Got {len(users)} users")
            
            if not users:
                self.tree_users.insert("", tk.END, values=("", "No users", "", "", "", "", ""))
                return
            
            for u in users:
                created = u.get("created_at", "").strftime("%d-%m-%Y") if u.get("created_at") else ""
                self.tree_users.insert("", tk.END, values=(
                    u.get("user_id", ""),
                    u.get("username", ""),
                    u.get("full_name", ""),
                    u.get("phone", ""),
                    u.get("role", "").upper(),
                    u.get("status", "").upper(),
                    created
                ))
            print(f"[Admin] Users loaded")
        except Exception as e:
            print(f"[Admin] Users error: {e}")
            traceback.print_exc()
            messagebox.showerror("Error", str(e), parent=self.win)
    
    def _refresh_bookings(self):
        try:
            for r in self.tree_bookings.get_children():
                self.tree_bookings.delete(r)
            
            bookings = db.get_all_bookings()
            print(f"[Admin] Got {len(bookings) if bookings else 0} bookings")
            
            if not bookings:
                self.tree_bookings.insert("", tk.END, values=("", "No bookings", "", "", "", "", "", "", "", "", ""))
                return
            
            for b in bookings:
                porter = b.get("porter_name") or "Unassigned"
                date = b.get("booking_date", "").strftime("%d-%m-%Y %H:%M") if b.get("booking_date") else ""
                ptype = "Inside" if b.get("booking_type") == "platform" else "Outside"
                pickup_num = b.get("pickup_ref", "?")
                pickup = f"Platform {pickup_num}" if b.get("booking_type") == "platform" else f"Gate {pickup_num}"
                price = f"Rs.{b.get('porter_price', 0):.0f}" if b.get("porter_price") else "-"
                
                self.tree_bookings.insert("", tk.END, values=(
                    b.get("booking_id", ""),
                    b.get("passenger_name", ""),
                    porter,
                    b.get("station_name", ""),
                    b.get("train_number", ""),
                    b.get("num_bags", ""),
                    ptype,
                    pickup,
                    b.get("status", "").replace("_", " ").upper(),
                    price,
                    date
                ))
            print(f"[Admin] Bookings loaded")
        except Exception as e:
            print(f"[Admin] Bookings error: {e}")
            traceback.print_exc()
            messagebox.showerror("Error", str(e), parent=self.win)
    
    def _refresh_proposals(self):
        try:
            for r in self.tree_proposals.get_children():
                self.tree_proposals.delete(r)
            
            proposals = db.get_all_proposals()
            print(f"[Admin] Got {len(proposals) if proposals else 0} proposals")
            
            if not proposals:
                self.tree_proposals.insert("", tk.END, values=("", "No proposals", "", "", "", "", "", ""))
                return
            
            for p in proposals:
                date = p.get("proposed_at", "").strftime("%d-%m-%Y %H:%M") if p.get("proposed_at") else ""
                self.tree_proposals.insert("", tk.END, values=(
                    p.get("proposal_id", ""),
                    p.get("booking_id", ""),
                    p.get("porter_name", ""),
                    f"Rs.{p.get('price', 0):.0f}",
                    p.get("status", "").upper(),
                    p.get("passenger_name", ""),
                    p.get("station_name", ""),
                    date
                ))
            print(f"[Admin] Proposals loaded")
        except Exception as e:
            print(f"[Admin] Proposals error: {e}")
            traceback.print_exc()
    
    def _set_status(self, new_status):
        try:
            sel = self.tree_users.selection()
            if not sel:
                messagebox.showwarning("Select User", "Click a user first", parent=self.win)
                return
            
            vals = self.tree_users.item(sel[0])["values"]
            uid = vals[0]
            uname = vals[1]
            role = vals[4].lower()
            
            if role == "admin":
                messagebox.showwarning("Not Allowed", "Cannot modify admin accounts", parent=self.win)
                return
            
            if uid == self.user["user_id"]:
                messagebox.showwarning("Not Allowed", "Cannot modify your own account", parent=self.win)
                return
            
            action = "activate" if new_status == "active" else "suspend"
            if not messagebox.askyesno("Confirm", f"{action.title()} user '{uname}'?", parent=self.win):
                return
            
            ok = db.update_user_status(uid, new_status)
            if ok:
                messagebox.showinfo("Done", f"User {action}d", parent=self.win)
                self._refresh_users()
            else:
                messagebox.showerror("Error", "Update failed", parent=self.win)
        except Exception as e:
            print(f"[Admin] Set status error: {e}")
            messagebox.showerror("Error", str(e), parent=self.win)
    
    def _delete_booking(self):
        try:
            sel = self.tree_bookings.selection()
            if not sel:
                messagebox.showwarning("Select Booking", "Click a booking first", parent=self.win)
                return
            
            vals = self.tree_bookings.item(sel[0])["values"]
            bid = vals[0]
            if not bid:
                return
            
            if not messagebox.askyesno("Confirm", f"Delete booking #{bid}?", parent=self.win):
                return
            
            ok = db.delete_booking(bid)
            if ok:
                messagebox.showinfo("Deleted", f"Booking #{bid} deleted", parent=self.win)
                self._refresh_bookings()
            else:
                messagebox.showerror("Error", "Delete failed", parent=self.win)
        except Exception as e:
            print(f"[Admin] Delete error: {e}")
            messagebox.showerror("Error", str(e), parent=self.win)
    
    def _open_login(self):
        from login import open_login
        open_login(self.win.master)
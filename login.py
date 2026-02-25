"""
login.py – Login window (Toplevel so multiple can open simultaneously)
"""
import tkinter as tk
from tkinter import messagebox
import dummy_data as db


def open_login(master=None):
    """Open a new login window. Call this from anywhere."""
    win = tk.Toplevel(master) if master else tk.Tk()
    LoginWindow(win)
    if not master:
        win.mainloop()


class LoginWindow:
    def __init__(self, win):
        self.win = win
        win.title("Login – Railway Porter Booking System")
        win.resizable(False, False)
        win.configure(bg="#f0f2f5")
        W, H = 480, 560
        sw = win.winfo_screenwidth()
        sh = win.winfo_screenheight()
        # stagger slightly so multiple logins don't stack exactly
        import random
        ox = random.randint(-60, 60)
        oy = random.randint(-40, 40)
        win.geometry(f"{W}x{H}+{(sw-W)//2+ox}+{(sh-H)//2+oy}")
        win.protocol("WM_DELETE_WINDOW", win.destroy)
        self._build()

    def _build(self):
        w = self.win

        # Header
        hdr = tk.Frame(w, bg="#1a237e", height=110)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)
        tk.Label(hdr, text="Railway Porter",
                 font=("Arial", 24, "bold"), bg="#1a237e", fg="white").pack(pady=(20, 2))
        tk.Label(hdr, text="Booking System",
                 font=("Arial", 13), bg="#1a237e", fg="#90caf9").pack()

        # Card
        card = tk.Frame(w, bg="white")
        card.pack(fill=tk.BOTH, expand=True, padx=35, pady=20)

        tk.Label(card, text="Sign in", font=("Arial", 15, "bold"),
                 bg="white", fg="#1a237e").pack(pady=(16, 18))

        tk.Label(card, text="Username", font=("Arial", 11, "bold"),
                 bg="white", fg="#333", anchor="w").pack(fill=tk.X, padx=25)
        self.ent_user = tk.Entry(card, font=("Arial", 12), bd=1,
                                  relief=tk.SOLID, bg="#fafafa")
        self.ent_user.pack(fill=tk.X, padx=25, pady=(4, 14), ipady=7)
        self.ent_user.focus()

        tk.Label(card, text="Password", font=("Arial", 11, "bold"),
                 bg="white", fg="#333", anchor="w").pack(fill=tk.X, padx=25)
        self.ent_pass = tk.Entry(card, font=("Arial", 12), bd=1,
                                  relief=tk.SOLID, bg="#fafafa", show="*")
        self.ent_pass.pack(fill=tk.X, padx=25, pady=(4, 18), ipady=7)

        tk.Label(card, text="Login as", font=("Arial", 11, "bold"),
                 bg="white", fg="#333", anchor="w").pack(fill=tk.X, padx=25)
        row = tk.Frame(card, bg="white")
        row.pack(fill=tk.X, padx=25, pady=(6, 20))
        self.role_var = tk.StringVar(value="passenger")
        for label, val, col in [("Passenger", "passenger", "#1565c0"),
                                  ("Porter",    "porter",    "#e65100"),
                                  ("Admin",     "admin",     "#4a148c")]:
            tk.Radiobutton(row, text=label, variable=self.role_var, value=val,
                           font=("Arial", 11), bg="white", fg=col,
                           activebackground="white",
                           selectcolor="#e8eaf6").pack(side=tk.LEFT, padx=8)

        tk.Button(card, text="  LOGIN  ", font=("Arial", 12, "bold"),
                  bg="#1a237e", fg="white", bd=0, cursor="hand2",
                  activebackground="#283593",
                  command=self._login).pack(fill=tk.X, padx=25, ipady=11)

        self.lbl_err = tk.Label(card, text="", font=("Arial", 10),
                                 bg="white", fg="#c62828")
        self.lbl_err.pack(pady=(8, 0))

        # "Open another login" button
        tk.Button(card, text="Open another login window",
                  font=("Arial", 9), bg="white", fg="#1a237e",
                  bd=0, cursor="hand2",
                  command=lambda: open_login(self.win)).pack(pady=(6, 0))

        # Footer
        ftr = tk.Frame(w, bg="#e8eaf6", height=65)
        ftr.pack(fill=tk.X, side=tk.BOTTOM)
        ftr.pack_propagate(False)
        tk.Label(ftr, text="Default credentials:",
                 font=("Arial", 9, "bold"), bg="#e8eaf6", fg="#3949ab").pack(pady=(10, 2))
        tk.Label(ftr, text="admin/admin123   passenger1/pass123   porter1/port123",
                 font=("Arial", 9), bg="#e8eaf6", fg="#555").pack()

        w.bind("<Return>", lambda e: self._login())

    def _login(self):
        u    = self.ent_user.get().strip()
        p    = self.ent_pass.get().strip()
        role = self.role_var.get()
        if not u or not p:
            self.lbl_err.config(text="Enter username and password."); return
        user = db.authenticate_user(u, p, role)
        if user is None:
            self.lbl_err.config(text="Wrong username, password, or role.")
            self.ent_pass.delete(0, tk.END); return

        # Close this login window, open dashboard as a new Toplevel on the same root
        master = self.win.master   # hidden tk.Tk()
        self.win.destroy()

        if role == "passenger":
            from passenger import PassengerDashboard
            PassengerDashboard(tk.Toplevel(master), user)
        elif role == "porter":
            from porter import PorterDashboard
            PorterDashboard(tk.Toplevel(master), user)
        else:
            from admin import AdminPanel
            AdminPanel(tk.Toplevel(master), user)
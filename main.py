"""
main.py – entry point
Creates a persistent hidden root so multiple Toplevel windows can exist simultaneously.
"""
import tkinter as tk
from tkinter import messagebox
import db


def main():
    ok, msg = db.initialize()

    # The ONE hidden root that owns the event loop
    root = tk.Tk()
    root.title("RPS root")

    if not ok:
        messagebox.showerror("DB Error",
            f"Cannot connect to MySQL:\n\n{msg}\n\n"
            "Fix:\n1. Start MySQL\n2. Run sql/schema.sql\n3. Set password in db.py",
            parent=root)
        root.destroy()
        return

    from login import LoginWindow
    LoginWindow(root)        # opens a Toplevel
    root.mainloop()


if __name__ == "__main__":
    main()
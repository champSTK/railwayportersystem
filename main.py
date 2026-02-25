"""
main.py - Frontend-only version with dummy data
"""
import tkinter as tk
from tkinter import messagebox
import dummy_data as db

def main():
    ok, msg = db.initialize()
    
    # Hidden root
    root = tk.Tk()
    root.title("RPS root")
    
    from login import LoginWindow
    LoginWindow(root)
    root.mainloop()

if __name__ == "__main__":
    main()



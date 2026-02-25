"""
test_app.py - Quick diagnostic test
Run this to check if everything is configured correctly
"""

print("=" * 60)
print("RAILWAY PORTER BOOKING SYSTEM - DIAGNOSTIC TEST")
print("=" * 60)

# Test 1: Python version
import sys
print(f"\n[1/5] Python version: {sys.version}")
if sys.version_info < (3, 7):
    print("     ✗ ERROR: Python 3.7+ required")
    exit(1)
else:
    print("     ✓ OK")

# Test 2: Tkinter
print("\n[2/5] Testing Tkinter...")
try:
    import tkinter as tk
    print("     ✓ Tkinter is installed")
except ImportError as e:
    print(f"     ✗ ERROR: {e}")
    print("     Fix: Install python3-tk")
    exit(1)

# Test 3: MySQL Connector
print("\n[3/5] Testing MySQL connector...")
try:
    import mysql.connector
    print("     ✓ mysql-connector-python is installed")
except ImportError as e:
    print(f"     ✗ ERROR: {e}")
    print("     Fix: pip install mysql-connector-python")
    exit(1)

# Test 4: Database connection
print("\n[4/5] Testing database connection...")
try:
    import db
    ok, msg = db.initialize()
    if ok:
        print("     ✓ Connected to database successfully")
        
        # Try to fetch a user
        test = db.authenticate_user("admin", "admin123", "admin")
        if test:
            print(f"     ✓ Test login successful: {test['full_name']}")
        else:
            print("     ⚠ WARNING: Could not login with default credentials")
            print("       Make sure you ran sql/schema.sql")
    else:
        print(f"     ✗ ERROR: {msg}")
        print("     Check:")
        print("       - MySQL is running")
        print("       - schema.sql has been executed")
        print("       - Password in db.py is correct")
        exit(1)
except Exception as e:
    print(f"     ✗ ERROR: {e}")
    exit(1)

# Test 5: GUI Window
print("\n[5/5] Testing GUI window...")
print("     Opening test window...")

root = tk.Tk()
root.title("✓ TEST SUCCESSFUL")
root.geometry("500x300")
root.configure(bg="#c8e6c9")

tk.Label(root, 
         text="✓ All Systems Operational!",
         font=("Arial", 18, "bold"),
         bg="#c8e6c9",
         fg="#2e7d32").pack(pady=(40, 10))

tk.Label(root,
         text="If you can see this window, everything is configured correctly.",
         font=("Arial", 11),
         bg="#c8e6c9",
         fg="#333").pack(pady=10)

tk.Label(root,
         text="Close this window and run: python main.py",
         font=("Arial", 11, "bold"),
         bg="#c8e6c9",
         fg="#1565c0").pack(pady=10)

tk.Button(root,
          text="Close",
          font=("Arial", 12, "bold"),
          bg="#2e7d32",
          fg="white",
          cursor="hand2",
          command=root.destroy).pack(pady=30, ipadx=30, ipady=10)

print("     ✓ Window opened successfully")
print("\n" + "=" * 60)
print("TEST COMPLETE - Close the window to exit")
print("=" * 60)

root.mainloop()

print("\n✓ All tests passed! You can now run: python main.py")
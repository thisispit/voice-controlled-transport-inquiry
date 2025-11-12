import tkinter as tk
import os
import sys
import subprocess
from create_database import create_database
from optimize_database import optimize_database

def initialize_system():
    """Initialize the system by creating and optimizing the database if needed"""
    database_exists = os.path.exists('transport.db')
    
    if not database_exists:
        print("First-time setup: Creating database...")
        create_database()
        print("Optimizing database...")
        optimize_database()
    else:
        print("Database found. Ready to go.")

def launch_main_app():
    """Launch the main application"""
    print("Starting Delhi Bus Routes application...")
    from app import SimpleBusInquiryApp
    
    root = tk.Tk()
    app = SimpleBusInquiryApp(root)
    root.mainloop()

def launch_admin_panel():
    """Launch the admin panel"""
    print("Starting Admin Panel...")
    from admin_panel import AdminPanel
    
    root = tk.Tk()
    app = AdminPanel(root)
    root.mainloop()

if __name__ == "__main__":
    # Initialize the system
    initialize_system()
    
    # Check command line args
    if len(sys.argv) > 1 and sys.argv[1] == '--admin':
        launch_admin_panel()
    else:
        # Show selection dialog if no arguments
        root = tk.Tk()
        root.title("Delhi Bus Routes System")
        root.geometry("300x200")
        root.resizable(False, False)
        
        tk.Label(root, text="Delhi Bus Routes System", font=("Arial", 14, "bold")).pack(pady=20)
        
        def start_main():
            root.destroy()
            launch_main_app()
            
        def start_admin():
            root.destroy()
            launch_admin_panel()
        
        tk.Button(root, text="Start Main Application", 
                 command=start_main, 
                 width=20, height=2).pack(pady=10)
                 
        tk.Button(root, text="Start Admin Panel", 
                 command=start_admin, 
                 width=20, height=2).pack(pady=10)
        
        # Center the window
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f"{width}x{height}+{x}+{y}")
        
        root.mainloop()

print("Usage:")
print("  python run.py         - Launch selection dialog")
print("  python run.py --admin - Launch the admin panel directly") 
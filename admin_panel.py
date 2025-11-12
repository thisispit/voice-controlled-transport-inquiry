import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
import sys

class AdminPanel:
    def __init__(self, root):
        self.root = root
        self.root.title("Bus Routes Admin Panel")
        self.root.geometry("1000x750")  # Increased dimensions
        self.root.resizable(True, True)
        
        # Define colors - minimal palette to match main app
        self.colors = {
            'primary': '#2c3e50',       # Dark Blue Gray
            'secondary': '#7f8c8d',     # Gray
            'background': '#f9f9f9',    # Off White
            'text': '#34495e',          # Dark Gray
            'accent': '#3498db',        # Blue
            'success': '#2ecc71',       # Green
            'error': '#e74c3c',         # Red
            'warning': '#f39c12',       # Orange
            'light_gray': '#ecf0f1'     # Light Gray
        }
        
        # Configure root
        self.root.configure(bg=self.colors['background'])
        
        # Create UI
        self.create_widgets()
        
        # Load data
        self.load_routes_data()
        
    def create_widgets(self):
        # Apply styles
        self.apply_custom_styles()
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20", style='Main.TFrame')  # Increased padding
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)  # Increased padding
        
        # Title
        title_label = ttk.Label(main_frame, text="Bus Routes Admin Panel", 
                              font=("Segoe UI", 18, "bold"), style='Title.TLabel')
        title_label.pack(pady=(0, 20))  # Increased padding
        
        # Notebook for tabs
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Routes tab
        routes_frame = ttk.Frame(notebook, padding=15)  # Increased padding
        notebook.add(routes_frame, text="Routes")
        
        # Stoppages tab
        stops_frame = ttk.Frame(notebook, padding=15)  # Increased padding
        notebook.add(stops_frame, text="Stoppages")
        
        # Search function
        search_frame = ttk.Frame(routes_frame)
        search_frame.pack(fill=tk.X, pady=10)  # Increased padding
        
        ttk.Label(search_frame, text="Search:", font=("Segoe UI", 11)).pack(side=tk.LEFT, padx=10)  # Increased font and padding
        self.search_entry = ttk.Entry(search_frame, width=35)  # Increased width
        self.search_entry.pack(side=tk.LEFT, padx=10)  # Increased padding
        self.search_entry.bind("<KeyRelease>", self.filter_routes)
        
        # Route list and editor
        list_frame = ttk.Frame(routes_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=15)  # Increased padding
        
        # Routes list
        routes_list_frame = ttk.LabelFrame(list_frame, text="Routes")
        routes_list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))  # Increased padding
        
        # Create Treeview for routes
        columns = ("ID", "Number", "From", "To", "Frequency", "Fare", "Time", "Distance")
        self.routes_tree = ttk.Treeview(routes_list_frame, columns=columns, show="headings", height=20)
        
        # Define headings
        for col in columns:
            self.routes_tree.heading(col, text=col)
            # Adjust column width
            if col == "ID":
                self.routes_tree.column(col, width=40, stretch=tk.NO)
            elif col in ("Fare", "Time", "Distance"):
                self.routes_tree.column(col, width=70, stretch=tk.NO)
            else:
                self.routes_tree.column(col, width=130)  # Increased width
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(routes_list_frame, orient=tk.VERTICAL, command=self.routes_tree.yview)
        self.routes_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.routes_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)  # Added padding
        
        # Bind selection event
        self.routes_tree.bind("<<TreeviewSelect>>", self.on_route_select)
        
        # Route editor
        editor_frame = ttk.LabelFrame(list_frame, text="Route Editor")
        editor_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))  # Increased padding
        
        # Editor fields
        fields_frame = ttk.Frame(editor_frame)
        fields_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)  # Increased padding
        
        # Route ID (hidden)
        self.route_id_var = tk.StringVar()
        
        # Route number
        ttk.Label(fields_frame, text="Route Number:", font=("Segoe UI", 11)).grid(row=0, column=0, sticky=tk.W, pady=8)  # Increased font and padding
        self.route_number_var = tk.StringVar()
        ttk.Entry(fields_frame, textvariable=self.route_number_var, width=25).grid(row=0, column=1, sticky=tk.EW, padx=8, pady=8)  # Increased width and padding
        
        # Start point
        ttk.Label(fields_frame, text="Start Point:", font=("Segoe UI", 11)).grid(row=1, column=0, sticky=tk.W, pady=8)
        self.start_point_var = tk.StringVar()
        ttk.Entry(fields_frame, textvariable=self.start_point_var, width=25).grid(row=1, column=1, sticky=tk.EW, padx=8, pady=8)
        
        # End point
        ttk.Label(fields_frame, text="End Point:", font=("Segoe UI", 11)).grid(row=2, column=0, sticky=tk.W, pady=8)
        self.end_point_var = tk.StringVar()
        ttk.Entry(fields_frame, textvariable=self.end_point_var, width=25).grid(row=2, column=1, sticky=tk.EW, padx=8, pady=8)
        
        # Frequency
        ttk.Label(fields_frame, text="Frequency:", font=("Segoe UI", 11)).grid(row=3, column=0, sticky=tk.W, pady=8)
        self.frequency_var = tk.StringVar()
        ttk.Entry(fields_frame, textvariable=self.frequency_var, width=25).grid(row=3, column=1, sticky=tk.EW, padx=8, pady=8)
        
        # Fare
        ttk.Label(fields_frame, text="Fare (₹):", font=("Segoe UI", 11)).grid(row=4, column=0, sticky=tk.W, pady=8)
        self.fare_var = tk.StringVar()
        ttk.Entry(fields_frame, textvariable=self.fare_var, width=25).grid(row=4, column=1, sticky=tk.EW, padx=8, pady=8)
        
        # Total time
        ttk.Label(fields_frame, text="Total Time (min):", font=("Segoe UI", 11)).grid(row=5, column=0, sticky=tk.W, pady=8)
        self.time_var = tk.StringVar()
        ttk.Entry(fields_frame, textvariable=self.time_var, width=25).grid(row=5, column=1, sticky=tk.EW, padx=8, pady=8)
        
        # Distance
        ttk.Label(fields_frame, text="Distance (km):", font=("Segoe UI", 11)).grid(row=6, column=0, sticky=tk.W, pady=8)
        self.distance_var = tk.StringVar()
        ttk.Entry(fields_frame, textvariable=self.distance_var, width=25).grid(row=6, column=1, sticky=tk.EW, padx=8, pady=8)
        
        # Configure grid column weights
        fields_frame.columnconfigure(1, weight=1)
        
        # Buttons
        btn_frame = ttk.Frame(editor_frame)
        btn_frame.pack(fill=tk.X, pady=15)  # Increased padding
        
        # Increased button width and padding
        ttk.Button(btn_frame, text="New", width=10, command=self.new_route).pack(side=tk.LEFT, padx=10, pady=5)
        ttk.Button(btn_frame, text="Save", width=10, command=self.save_route).pack(side=tk.LEFT, padx=10, pady=5)
        ttk.Button(btn_frame, text="Delete", width=10, command=self.delete_route).pack(side=tk.LEFT, padx=10, pady=5)
        
        # Status label for feedback
        self.route_status_label = ttk.Label(btn_frame, text="", font=("Segoe UI", 10, "italic"))
        self.route_status_label.pack(side=tk.RIGHT, padx=10, pady=5)  # Increased padding
        
        # Stoppages tab content
        # Title
        ttk.Label(stops_frame, text="Manage Stoppages", font=("Segoe UI", 14, "bold")).pack(pady=15)  # Increased padding
        
        # Route selector
        route_selector_frame = ttk.Frame(stops_frame)
        route_selector_frame.pack(fill=tk.X, pady=15)  # Increased padding
        
        ttk.Label(route_selector_frame, text="Select Route:", font=("Segoe UI", 11)).pack(side=tk.LEFT, padx=10)  # Increased font and padding
        
        self.route_selector_var = tk.StringVar()
        self.route_selector = ttk.Combobox(route_selector_frame, textvariable=self.route_selector_var, width=45)  # Increased width
        self.route_selector.pack(side=tk.LEFT, padx=10)  # Increased padding
        self.route_selector.bind("<<ComboboxSelected>>", self.load_stoppages)
        
        # Refresh routes button
        ttk.Button(route_selector_frame, text="Refresh", width=10, command=self.load_routes_data).pack(side=tk.LEFT, padx=10, pady=5)  # Increased width and padding
        
        # Stoppages list
        stoppages_frame = ttk.Frame(stops_frame)
        stoppages_frame.pack(fill=tk.BOTH, expand=True, pady=10)  # Added padding
        
        # Create Treeview for stoppages
        columns = ("ID", "Stop Number", "Stop Name", "Time from Start")
        self.stoppages_tree = ttk.Treeview(stoppages_frame, columns=columns, show="headings", height=15)
        
        # Define headings
        for col in columns:
            self.stoppages_tree.heading(col, text=col)
            if col == "ID":
                self.stoppages_tree.column(col, width=40, stretch=tk.NO)
            elif col == "Stop Number":
                self.stoppages_tree.column(col, width=100, stretch=tk.NO)
            elif col == "Time from Start":
                self.stoppages_tree.column(col, width=120, stretch=tk.NO)
            else:
                self.stoppages_tree.column(col, width=220)  # Increased width
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(stoppages_frame, orient=tk.VERTICAL, command=self.stoppages_tree.yview)
        self.stoppages_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.stoppages_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)  # Added padding
        
        # Bind selection event
        self.stoppages_tree.bind("<<TreeviewSelect>>", self.on_stoppage_select)
        
        # Stoppage editor
        stoppage_editor_frame = ttk.LabelFrame(stops_frame, text="Edit Stoppage")
        stoppage_editor_frame.pack(fill=tk.X, pady=15)  # Increased padding
        
        # Stoppage ID (hidden)
        self.stoppage_id_var = tk.StringVar()
        
        # Editor fields
        stoppage_fields_frame = ttk.Frame(stoppage_editor_frame)
        stoppage_fields_frame.pack(fill=tk.BOTH, padx=15, pady=15)  # Increased padding
        
        ttk.Label(stoppage_fields_frame, text="Stop Number:", font=("Segoe UI", 11)).grid(row=0, column=0, sticky=tk.W, pady=8)
        self.stop_number_var = tk.StringVar()
        ttk.Entry(stoppage_fields_frame, textvariable=self.stop_number_var, width=12).grid(row=0, column=1, sticky=tk.W, padx=8, pady=8)  # Increased width and padding
        
        ttk.Label(stoppage_fields_frame, text="Stop Name:", font=("Segoe UI", 11)).grid(row=0, column=2, sticky=tk.W, pady=8, padx=(25, 0))  # Increased padding
        self.stop_name_var = tk.StringVar()
        ttk.Entry(stoppage_fields_frame, textvariable=self.stop_name_var, width=35).grid(row=0, column=3, sticky=tk.W, padx=8, pady=8)  # Increased width and padding
        
        ttk.Label(stoppage_fields_frame, text="Time from Start (min):", font=("Segoe UI", 11)).grid(row=1, column=0, sticky=tk.W, pady=8, columnspan=2)
        self.time_from_start_var = tk.StringVar()
        ttk.Entry(stoppage_fields_frame, textvariable=self.time_from_start_var, width=12).grid(row=1, column=2, sticky=tk.W, padx=8, pady=8)  # Increased width
        
        # Buttons
        stoppage_btn_frame = ttk.Frame(stoppage_editor_frame)
        stoppage_btn_frame.pack(fill=tk.X, pady=15)  # Increased padding
        
        # Increased button width and padding
        ttk.Button(stoppage_btn_frame, text="New Stoppage", width=15, command=self.new_stoppage).pack(side=tk.LEFT, padx=10, pady=5)
        ttk.Button(stoppage_btn_frame, text="Save Stoppage", width=15, command=self.save_stoppage).pack(side=tk.LEFT, padx=10, pady=5)
        ttk.Button(stoppage_btn_frame, text="Delete Stoppage", width=15, command=self.delete_stoppage).pack(side=tk.LEFT, padx=10, pady=5)
        
        # Status label for stoppages
        self.stoppage_status_label = ttk.Label(stoppage_btn_frame, text="", font=("Segoe UI", 10, "italic"))
        self.stoppage_status_label.pack(side=tk.RIGHT, padx=10, pady=5)  # Increased padding
    
    def apply_custom_styles(self):
        style = ttk.Style()
        
        # Try to set theme
        try:
            style.theme_use('clam')
        except:
            pass
        
        # Configure styles
        style.configure('Main.TFrame', background=self.colors['background'])
        style.configure('Title.TLabel', background=self.colors['background'], 
                       foreground=self.colors['primary'], font=('Segoe UI', 18, 'bold'))
    
    def load_routes_data(self):
        """Load routes data into the treeview"""
        # Clear existing data
        for item in self.routes_tree.get_children():
            self.routes_tree.delete(item)
        
        # Connect to database
        conn = sqlite3.connect('transport.db')
        cursor = conn.cursor()
        
        # Get all routes
        cursor.execute('SELECT * FROM bus_routes ORDER BY route_number')
        routes = cursor.fetchall()
        
        # Insert into treeview
        for route in routes:
            self.routes_tree.insert('', 'end', values=route)
        
        # Populate route selector for stoppages tab
        self.route_selector['values'] = [f"{route[1]}: {route[2]} to {route[3]}" for route in routes]
        
        conn.close()
        
        # Clear status messages
        self.route_status_label.config(text="Routes loaded successfully")
        self.root.after(3000, lambda: self.route_status_label.config(text=""))
    
    def filter_routes(self, event=None):
        """Filter routes based on search entry"""
        search_text = self.search_entry.get().lower()
        
        # Clear existing data
        for item in self.routes_tree.get_children():
            self.routes_tree.delete(item)
        
        # Connect to database
        conn = sqlite3.connect('transport.db')
        cursor = conn.cursor()
        
        # Search query
        cursor.execute('''
        SELECT * FROM bus_routes 
        WHERE route_number LIKE ? 
        OR start_point LIKE ? 
        OR end_point LIKE ?
        ORDER BY route_number
        ''', (f'%{search_text}%', f'%{search_text}%', f'%{search_text}%'))
        
        routes = cursor.fetchall()
        
        # Insert into treeview
        for route in routes:
            self.routes_tree.insert('', 'end', values=route)
        
        conn.close()
    
    def on_route_select(self, event=None):
        """Handle route selection - populate editor fields"""
        selected_items = self.routes_tree.selection()
        if not selected_items:
            return
        
        # Get values of selected item
        item = self.routes_tree.item(selected_items[0])
        values = item['values']
        
        # Set values in editor fields
        self.route_id_var.set(values[0])
        self.route_number_var.set(values[1])
        self.start_point_var.set(values[2])
        self.end_point_var.set(values[3])
        self.frequency_var.set(values[4])
        self.fare_var.set(values[5])
        self.time_var.set(values[6])
        self.distance_var.set(values[7])
    
    def new_route(self):
        """Clear editor fields for a new route"""
        self.route_id_var.set('')
        self.route_number_var.set('')
        self.start_point_var.set('')
        self.end_point_var.set('')
        self.frequency_var.set('')
        self.fare_var.set('')
        self.time_var.set('')
        self.distance_var.set('')
        self.route_status_label.config(text="Ready to create new route")
    
    def save_route(self):
        """Save current route (new or update)"""
        # Get values from editor fields
        route_id = self.route_id_var.get()
        route_number = self.route_number_var.get()
        start_point = self.start_point_var.get()
        end_point = self.end_point_var.get()
        frequency = self.frequency_var.get()
        
        # Validate inputs
        if not route_number or not start_point or not end_point or not frequency:
            self.route_status_label.config(text="Please fill in all required fields")
            messagebox.showerror("Error", "Please fill in all required fields")
            return
        
        try:
            fare = float(self.fare_var.get())
            total_time = int(self.time_var.get())
            distance = float(self.distance_var.get())
        except ValueError:
            self.route_status_label.config(text="Invalid numeric values")
            messagebox.showerror("Error", "Fare, time, and distance must be numbers")
            return
        
        # Connect to database
        conn = sqlite3.connect('transport.db')
        cursor = conn.cursor()
        
        try:
            if route_id:  # Update existing
                cursor.execute('''
                UPDATE bus_routes 
                SET route_number=?, start_point=?, end_point=?, frequency=?, fare=?, total_time=?, distance=?
                WHERE id=?
                ''', (route_number, start_point, end_point, frequency, fare, total_time, distance, route_id))
                self.route_status_label.config(text="Route updated successfully")
                messagebox.showinfo("Success", "Route updated successfully")
            else:  # Insert new
                cursor.execute('''
                INSERT INTO bus_routes (route_number, start_point, end_point, frequency, fare, total_time, distance)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (route_number, start_point, end_point, frequency, fare, total_time, distance))
                self.route_status_label.config(text="New route added successfully")
                messagebox.showinfo("Success", "New route added successfully")
            
            conn.commit()
        except Exception as e:
            self.route_status_label.config(text=f"Error: {str(e)}")
            messagebox.showerror("Error", f"Failed to save route: {str(e)}")
        finally:
            conn.close()
        
        # Reload routes data
        self.load_routes_data()
    
    def delete_route(self):
        """Delete selected route"""
        route_id = self.route_id_var.get()
        if not route_id:
            self.route_status_label.config(text="No route selected")
            messagebox.showerror("Error", "No route selected")
            return
        
        # Confirm deletion
        if not messagebox.askyesno("Confirm", "Are you sure you want to delete this route?\nThis will also delete all stoppages associated with this route."):
            return
        
        # Connect to database
        conn = sqlite3.connect('transport.db')
        cursor = conn.cursor()
        
        try:
            # Delete stoppages first
            cursor.execute('DELETE FROM bus_stoppages WHERE route_id=?', (route_id,))
            
            # Delete route
            cursor.execute('DELETE FROM bus_routes WHERE id=?', (route_id,))
            
            conn.commit()
            self.route_status_label.config(text="Route deleted successfully")
            messagebox.showinfo("Success", "Route and its stoppages deleted successfully")
        except Exception as e:
            self.route_status_label.config(text=f"Error: {str(e)}")
            messagebox.showerror("Error", f"Failed to delete route: {str(e)}")
        finally:
            conn.close()
        
        # Clear editor fields
        self.new_route()
        
        # Reload routes data
        self.load_routes_data()
    
    def load_stoppages(self, event=None):
        """Load stoppages for selected route"""
        selected_route = self.route_selector.get()
        if not selected_route:
            return
        
        route_number = selected_route.split(':')[0]
        
        # Clear existing data
        for item in self.stoppages_tree.get_children():
            self.stoppages_tree.delete(item)
        
        # Connect to database
        conn = sqlite3.connect('transport.db')
        cursor = conn.cursor()
        
        # Get route ID
        cursor.execute('SELECT id FROM bus_routes WHERE route_number=?', (route_number,))
        route_id_result = cursor.fetchone()
        
        if not route_id_result:
            self.stoppage_status_label.config(text="Route not found")
            conn.close()
            return
            
        route_id = route_id_result[0]
        
        # Get stoppages
        cursor.execute('''
        SELECT id, stop_number, stop_name, time_from_start 
        FROM bus_stoppages 
        WHERE route_id=? 
        ORDER BY stop_number
        ''', (route_id,))
        
        stoppages = cursor.fetchall()
        
        # Insert into treeview
        for stop in stoppages:
            self.stoppages_tree.insert('', 'end', values=stop)
        
        conn.close()
        
        self.stoppage_status_label.config(text=f"Loaded {len(stoppages)} stoppages")
        self.root.after(3000, lambda: self.stoppage_status_label.config(text=""))
    
    def on_stoppage_select(self, event=None):
        """Handle stoppage selection"""
        selected_items = self.stoppages_tree.selection()
        if not selected_items:
            return
        
        # Get values of selected item
        item = self.stoppages_tree.item(selected_items[0])
        values = item['values']
        
        # Set values in editor fields
        self.stoppage_id_var.set(values[0])
        self.stop_number_var.set(values[1])
        self.stop_name_var.set(values[2])
        self.time_from_start_var.set(values[3])
    
    def new_stoppage(self):
        """Clear editor fields for a new stoppage"""
        self.stoppage_id_var.set('')
        self.stop_number_var.set('')
        self.stop_name_var.set('')
        self.time_from_start_var.set('')
        self.stoppage_status_label.config(text="Ready to create new stoppage")
    
    def save_stoppage(self):
        """Save current stoppage (new or update)"""
        selected_route = self.route_selector.get()
        if not selected_route:
            self.stoppage_status_label.config(text="No route selected")
            messagebox.showerror("Error", "No route selected")
            return
        
        route_number = selected_route.split(':')[0]
        
        # Get values from editor fields
        stoppage_id = self.stoppage_id_var.get()
        
        try:
            stop_number = int(self.stop_number_var.get())
            time_from_start = int(self.time_from_start_var.get())
        except ValueError:
            self.stoppage_status_label.config(text="Invalid numeric values")
            messagebox.showerror("Error", "Stop number and time must be integers")
            return
        
        stop_name = self.stop_name_var.get()
        
        if not stop_name:
            self.stoppage_status_label.config(text="Stop name is required")
            messagebox.showerror("Error", "Stop name is required")
            return
        
        # Connect to database
        conn = sqlite3.connect('transport.db')
        cursor = conn.cursor()
        
        try:
            # Get route ID
            cursor.execute('SELECT id FROM bus_routes WHERE route_number=?', (route_number,))
            route_id_result = cursor.fetchone()
            
            if not route_id_result:
                self.stoppage_status_label.config(text="Route not found")
                messagebox.showerror("Error", "Route not found")
                conn.close()
                return
                
            route_id = route_id_result[0]
            
            if stoppage_id:  # Update existing
                cursor.execute('''
                UPDATE bus_stoppages 
                SET stop_number=?, stop_name=?, time_from_start=?
                WHERE id=?
                ''', (stop_number, stop_name, time_from_start, stoppage_id))
                self.stoppage_status_label.config(text="Stoppage updated successfully")
                messagebox.showinfo("Success", "Stoppage updated successfully")
            else:  # Insert new
                cursor.execute('''
                INSERT INTO bus_stoppages (route_id, stop_number, stop_name, time_from_start)
                VALUES (?, ?, ?, ?)
                ''', (route_id, stop_number, stop_name, time_from_start))
                self.stoppage_status_label.config(text="New stoppage added successfully")
                messagebox.showinfo("Success", "New stoppage added successfully")
            
            conn.commit()
        except Exception as e:
            self.stoppage_status_label.config(text=f"Error: {str(e)}")
            messagebox.showerror("Error", f"Failed to save stoppage: {str(e)}")
        finally:
            conn.close()
        
        # Reload stoppages
        self.load_stoppages()
    
    def delete_stoppage(self):
        """Delete selected stoppage"""
        stoppage_id = self.stoppage_id_var.get()
        if not stoppage_id:
            self.stoppage_status_label.config(text="No stoppage selected")
            messagebox.showerror("Error", "No stoppage selected")
            return
        
        # Confirm deletion
        if not messagebox.askyesno("Confirm", "Are you sure you want to delete this stoppage?"):
            return
        
        # Connect to database
        conn = sqlite3.connect('transport.db')
        cursor = conn.cursor()
        
        try:
            # Delete stoppage
            cursor.execute('DELETE FROM bus_stoppages WHERE id=?', (stoppage_id,))
            
            conn.commit()
            self.stoppage_status_label.config(text="Stoppage deleted successfully")
            messagebox.showinfo("Success", "Stoppage deleted successfully")
        except Exception as e:
            self.stoppage_status_label.config(text=f"Error: {str(e)}")
            messagebox.showerror("Error", f"Failed to delete stoppage: {str(e)}")
        finally:
            conn.close()
        
        # Clear editor fields
        self.new_stoppage()
        
        # Reload stoppages
        self.load_stoppages()


if __name__ == "__main__":
    root = tk.Tk()
    app = AdminPanel(root)
    root.mainloop() 
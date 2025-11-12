import sqlite3
import os

def optimize_database():
    """
    Add indexes to the database tables to optimize search queries.
    This should be run after the database is created.
    """
    print("Optimizing database...")
    
    if not os.path.exists('transport.db'):
        print("Error: Database not found. Please run create_database.py first.")
        return
    
    # Connect to database
    conn = sqlite3.connect('transport.db')
    cursor = conn.cursor()
    
    try:
        # Add indexes to bus_routes table
        print("Adding indexes to bus_routes table...")
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bus_route_number ON bus_routes(route_number)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bus_start_point ON bus_routes(start_point)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bus_end_point ON bus_routes(end_point)')
        
        # Add indexes to bus_stoppages table
        print("Adding indexes to bus_stoppages table...")
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bus_stoppages_route_id ON bus_stoppages(route_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bus_stoppages_stop_name ON bus_stoppages(stop_name)')
        
        # Create a compound index for route finding
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bus_routes_combined ON bus_routes(start_point, end_point)')
        
        # Calculate statistics for the query optimizer
        print("Analyzing database for query optimization...")
        cursor.execute('ANALYZE')
        
        # Commit changes
        conn.commit()
        print("Database optimization complete.")
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    optimize_database() 
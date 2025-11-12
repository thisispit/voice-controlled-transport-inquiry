import sqlite3
import os

def create_database():
    # Remove existing database if it exists
    if os.path.exists('transport.db'):
        os.remove('transport.db')
    
    # Connect to database (will create it if it doesn't exist)
    conn = sqlite3.connect('transport.db')
    cursor = conn.cursor()
    
    # Create bus routes table with stoppage and timing
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS bus_routes (
        id INTEGER PRIMARY KEY,
        route_number TEXT,
        start_point TEXT,
        end_point TEXT,
        frequency TEXT,
        fare REAL,
        total_time INTEGER,
        distance REAL
    )
    ''')
    
    # Create bus stoppages table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS bus_stoppages (
        id INTEGER PRIMARY KEY,
        route_id INTEGER,
        stop_number INTEGER,
        stop_name TEXT,
        time_from_start INTEGER,
        FOREIGN KEY (route_id) REFERENCES bus_routes(id)
    )
    ''')
    
    # Insert sample data for bus routes
    bus_routes = [
        ('100', 'Shivaji Stadium', 'Connaught Place', 'Every 15 min', 10.0, 30, 5.2),
        ('200', 'Saket', 'Nehru Place', 'Every 20 min', 15.0, 45, 8.5),
        ('333', 'Dwarka', 'Janakpuri', 'Every 10 min', 20.0, 25, 4.0),
        ('404', 'Lajpat Nagar', 'Malviya Nagar', 'Every 30 min', 10.0, 20, 3.5),
        ('500', 'Karol Bagh', 'Chandni Chowk', 'Every 15 min', 15.0, 35, 6.0),
        ('620', 'Hauz Khas', 'IIT Delhi', 'Every 20 min', 10.0, 15, 2.5),
        ('720', 'Rohini', 'Pitampura', 'Every 15 min', 15.0, 30, 5.0),
        ('820', 'Vasant Kunj', 'Delhi Airport', 'Every 30 min', 25.0, 40, 7.5),
    ]
    
    for i, route in enumerate(bus_routes):
        cursor.execute('''
        INSERT INTO bus_routes (route_number, start_point, end_point, frequency, fare, total_time, distance)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', route)
        
        # Get the id of the inserted route
        route_id = i + 1
        
        # Add stoppages for each route
        if route[0] == '100': # Shivaji Stadium to Connaught Place
            stoppages = [
                (route_id, 1, 'Shivaji Stadium', 0),
                (route_id, 2, 'Patel Chowk', 8),
                (route_id, 3, 'Janpath', 15),
                (route_id, 4, 'Rajiv Chowk', 22),
                (route_id, 5, 'Connaught Place', 30)
            ]
        elif route[0] == '200': # Saket to Nehru Place
            stoppages = [
                (route_id, 1, 'Saket', 0),
                (route_id, 2, 'Malviya Nagar', 10),
                (route_id, 3, 'Hauz Khas', 20),
                (route_id, 4, 'Green Park', 30),
                (route_id, 5, 'Nehru Place', 45)
            ]
        elif route[0] == '333': # Dwarka to Janakpuri
            stoppages = [
                (route_id, 1, 'Dwarka', 0),
                (route_id, 2, 'Dwarka Mor', 7),
                (route_id, 3, 'Uttam Nagar', 15),
                (route_id, 4, 'Janakpuri', 25)
            ]
        elif route[0] == '404': # Lajpat Nagar to Malviya Nagar
            stoppages = [
                (route_id, 1, 'Lajpat Nagar', 0),
                (route_id, 2, 'South Extension', 8),
                (route_id, 3, 'AIIMS', 15),
                (route_id, 4, 'Malviya Nagar', 20)
            ]
        elif route[0] == '500': # Karol Bagh to Chandni Chowk
            stoppages = [
                (route_id, 1, 'Karol Bagh', 0),
                (route_id, 2, 'Pahar Ganj', 10),
                (route_id, 3, 'New Delhi Railway Station', 18),
                (route_id, 4, 'Jama Masjid', 28),
                (route_id, 5, 'Chandni Chowk', 35)
            ]
        elif route[0] == '620': # Hauz Khas to IIT Delhi
            stoppages = [
                (route_id, 1, 'Hauz Khas', 0),
                (route_id, 2, 'Hauz Khas Metro', 5),
                (route_id, 3, 'IIT Delhi Main Gate', 12),
                (route_id, 4, 'IIT Delhi', 15)
            ]
        elif route[0] == '720': # Rohini to Pitampura
            stoppages = [
                (route_id, 1, 'Rohini', 0),
                (route_id, 2, 'Rohini Sector 8', 8),
                (route_id, 3, 'Rohini Sector 11', 15),
                (route_id, 4, 'Kohat Enclave', 22),
                (route_id, 5, 'Pitampura', 30)
            ]
        elif route[0] == '820': # Vasant Kunj to Delhi Airport
            stoppages = [
                (route_id, 1, 'Vasant Kunj', 0),
                (route_id, 2, 'Mahipalpur', 12),
                (route_id, 3, 'Delhi Aerocity', 25),
                (route_id, 4, 'IGI Terminal 3', 35),
                (route_id, 5, 'Delhi Airport', 40)
            ]
        
        # Insert stoppages
        for stoppage in stoppages:
            cursor.execute('''
            INSERT INTO bus_stoppages (route_id, stop_number, stop_name, time_from_start)
            VALUES (?, ?, ?, ?)
            ''', stoppage)
    
    # Commit and close
    conn.commit()
    conn.close()
    
    print("Database created and populated successfully with bus routes and stoppages!")

if __name__ == "__main__":
    create_database() 
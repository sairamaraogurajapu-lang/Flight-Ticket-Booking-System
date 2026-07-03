import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'flight_booking.db')

def run_migration():
    print(f"Connecting to database at {db_path}...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(bookings)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if "base_price" not in columns:
            print("Adding column 'base_price' to 'bookings' table...")
            cursor.execute("ALTER TABLE bookings ADD COLUMN base_price FLOAT DEFAULT 0.0")
            
        if "booked_price" not in columns:
            print("Adding column 'booked_price' to 'bookings' table...")
            cursor.execute("ALTER TABLE bookings ADD COLUMN booked_price FLOAT DEFAULT 0.0")
            
        conn.commit()
        print("Database migrations completed successfully.")
    except Exception as e:
        print(f"Migration error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    run_migration()

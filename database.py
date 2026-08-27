"""
database.py
------------
Sets up the SQLite database for the "Empty Classroom Finder" MVP.

Running this file directly will (re)create campus.db with two tables:
  - rooms:    the physical rooms that exist in each building
  - schedule: the time blocks during which a given room is occupied

It also inserts some mock data so the app has something to search
against right away.

Run it once before starting the app:
    python database.py
"""

import sqlite3

DB_NAME = "campus.db"


def create_tables(cursor):
    """Create the 'rooms' and 'schedule' tables if they don't already exist."""

    # A room belongs to exactly one building and has a room number
    # (e.g. building_name="28", room_number="101").
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            building_name TEXT NOT NULL,
            room_number TEXT NOT NULL
        )
    """)

    # A schedule row says: "this room_id is occupied on this day_of_week,
    # from start_time to end_time". Times are stored as "HH:MM" strings,
    # which sort and compare correctly as plain text.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_id INTEGER NOT NULL,
            day_of_week TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            FOREIGN KEY (room_id) REFERENCES rooms (id)
        )
    """)

    # A student who walks into a room can mark it taken right now. One row
    # per room: as long as marked_until is in the future, the room counts
    # as occupied regardless of the recurring `schedule`.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS live_occupancy (
            room_id INTEGER PRIMARY KEY,
            marked_until TEXT NOT NULL,
            FOREIGN KEY (room_id) REFERENCES rooms (id)
        )
    """)


def insert_mock_data(cursor):
    """Insert sample rooms and schedule entries for demo purposes."""

    # Only insert mock data if the rooms table is currently empty,
    # so re-running this script doesn't create duplicate rows.
    cursor.execute("SELECT COUNT(*) FROM rooms")
    if cursor.fetchone()[0] > 0:
        print("Mock data already exists — skipping insert.")
        return

    # Buildings are identified by their campus number, e.g. "28" and "32",
    # each with a couple of rooms.
    cursor.execute(
        "INSERT INTO rooms (building_name, room_number) VALUES (?, ?)",
        ("28", "101"),
    )
    room_28_101_id = cursor.lastrowid

    cursor.execute(
        "INSERT INTO rooms (building_name, room_number) VALUES (?, ?)",
        ("28", "102"),
    )
    room_28_102_id = cursor.lastrowid

    cursor.execute(
        "INSERT INTO rooms (building_name, room_number) VALUES (?, ?)",
        ("32", "201"),
    )
    room_32_201_id = cursor.lastrowid

    cursor.execute(
        "INSERT INTO rooms (building_name, room_number) VALUES (?, ?)",
        ("32", "202"),
    )
    room_32_202_id = cursor.lastrowid

    # Schedule for Sunday ("ראשון"):
    #   Building 28, room 101 has a class from 10:00 to 12:00 -> BUSY at 11:00.
    #   Building 28, room 102 is only busy 08:00-10:00 -> FREE at 11:00.
    #   Building 32, room 201 has a class from 11:00 to 13:00 -> BUSY at 11:00.
    #   Building 32, room 202 has no classes on Sunday -> always FREE.
    schedule_entries = [
        (room_28_101_id, "ראשון", "10:00", "12:00"),
        (room_28_102_id, "ראשון", "08:00", "10:00"),
        (room_28_102_id, "ראשון", "14:00", "15:00"),
        (room_32_201_id, "ראשון", "11:00", "13:00"),
    ]

    cursor.executemany(
        """
        INSERT INTO schedule (room_id, day_of_week, start_time, end_time)
        VALUES (?, ?, ?, ?)
        """,
        schedule_entries,
    )

    print("Mock data inserted successfully.")


def main():
    # Connecting to a file that doesn't exist yet creates it automatically.
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    create_tables(cursor)
    insert_mock_data(cursor)

    connection.commit()
    connection.close()
    print(f"Database '{DB_NAME}' is ready.")


if __name__ == "__main__":
    main()

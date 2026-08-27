"""
logic.py
--------
Contains the search logic for the "Empty Classroom Finder" MVP.

This file has no UI code in it at all — it only knows how to talk to
campus.db and answer one question: "which rooms in this building are
free, on this day, at this time?"

Keeping this separate from app.py means we could swap Streamlit for a
different UI later without touching a single line of the search logic.
"""

import datetime
import sqlite3

DB_NAME = "campus.db"

# How long a student's "I'm in this room" mark counts as occupied for.
MARK_DURATION_MINUTES = 60


def find_available_rooms(building_name, day_of_week, check_time):
    """
    Return a list of room numbers (as strings) in `building_name` that are
    NOT occupied on `day_of_week` at `check_time`, and not currently
    live-marked as taken by a student.

    Parameters
    ----------
    building_name : str   e.g. "28"
    day_of_week   : str   e.g. "ראשון"
    check_time    : str   e.g. "11:00" (24-hour "HH:MM" format)

    Returns
    -------
    list[str]  room numbers that are free, e.g. ["102"]
    """

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    # The idea: start from every room in the building, then exclude any
    # room whose id shows up in a schedule row that covers check_time
    # on that day_of_week (start_time <= check_time < end_time), and any
    # room that's live-marked taken and hasn't expired yet.
    query = """
        SELECT room_number
        FROM rooms
        WHERE building_name = ?
        AND id NOT IN (
            SELECT room_id
            FROM schedule
            WHERE day_of_week = ?
            AND start_time <= ?
            AND end_time > ?
        )
        AND id NOT IN (
            SELECT room_id
            FROM live_occupancy
            WHERE marked_until > ?
        )
        ORDER BY room_number
    """

    now = datetime.datetime.now().isoformat()
    cursor.execute(query, (building_name, day_of_week, check_time, check_time, now))
    rows = cursor.fetchall()

    connection.close()

    # Each row is a tuple like ("102",) — flatten it to a plain list of strings.
    return [row[0] for row in rows]


def get_room_id(building_name, room_number):
    """Look up the internal id for a given (building, room_number) pair."""

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id FROM rooms WHERE building_name = ? AND room_number = ?",
        (building_name, room_number),
    )
    row = cursor.fetchone()

    connection.close()

    return row[0] if row else None


def mark_room_taken(room_id, duration_minutes=MARK_DURATION_MINUTES):
    """Mark a room as occupied starting now, for `duration_minutes`."""

    marked_until = (
        datetime.datetime.now() + datetime.timedelta(minutes=duration_minutes)
    ).isoformat()

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO live_occupancy (room_id, marked_until)
        VALUES (?, ?)
        ON CONFLICT (room_id) DO UPDATE SET marked_until = excluded.marked_until
        """,
        (room_id, marked_until),
    )

    connection.commit()
    connection.close()


def get_all_buildings():
    """Return a sorted list of distinct building names currently in the database."""

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("SELECT DISTINCT building_name FROM rooms ORDER BY building_name")
    rows = cursor.fetchall()

    connection.close()

    return [row[0] for row in rows]

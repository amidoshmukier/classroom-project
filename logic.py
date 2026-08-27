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

import sqlite3

DB_NAME = "campus.db"


def find_available_rooms(building_name, day_of_week, check_time):
    """
    Return a list of room numbers (as strings) in `building_name` that are
    NOT occupied on `day_of_week` at `check_time`.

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
    # on that day_of_week. A schedule row covers check_time when
    # start_time <= check_time < end_time.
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
        ORDER BY room_number
    """

    cursor.execute(query, (building_name, day_of_week, check_time, check_time))
    rows = cursor.fetchall()

    connection.close()

    # Each row is a tuple like ("102",) — flatten it to a plain list of strings.
    return [row[0] for row in rows]


def get_all_buildings():
    """Return a sorted list of distinct building names currently in the database."""

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("SELECT DISTINCT building_name FROM rooms ORDER BY building_name")
    rows = cursor.fetchall()

    connection.close()

    return [row[0] for row in rows]

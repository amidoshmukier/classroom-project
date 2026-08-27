"""
app.py
------
The Streamlit web interface for the "Empty Classroom Finder" MVP.

This file is ONLY responsible for:
  1. Showing input widgets (building, day, time).
  2. Calling logic.find_available_rooms() when the user clicks "Search".
  3. Displaying the results.

All the actual database/search work lives in logic.py.

Run with:
    streamlit run app.py
"""

import os

import streamlit as st

import database
from logic import (
    DB_NAME,
    find_available_rooms,
    get_all_buildings,
    get_room_id,
    mark_room_taken,
)

# When this app runs on a fresh host (like Streamlit Community Cloud),
# campus.db won't exist yet because we don't commit it to git. Build it
# once, automatically, on first launch.
if not os.path.exists(DB_NAME):
    database.main()

# Hebrew names for the days of the week, in their natural order.
DAYS_OF_WEEK = ["ראשון", "שני", "שלישי", "רביעי", "חמישי", "שישי", "שבת"]

st.set_page_config(page_title="מציאת כיתה פנויה", page_icon="🏫")

# Streamlit doesn't support RTL out of the box, so we inject a small
# CSS override that flips text direction and alignment to the right
# for the whole app — this makes the Hebrew text read naturally.
st.markdown(
    """
    <style>
        html, body, [class*="css"] {
            direction: rtl;
            text-align: right;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🏫 מציאת כיתה פנויה")
st.write("בחרו בניין, יום ושעה כדי לראות אילו כיתות פנויות.")

# --- Input widgets ---------------------------------------------------

buildings = get_all_buildings()
selected_building = st.selectbox("בניין", buildings)

selected_day = st.selectbox("יום בשבוע", DAYS_OF_WEEK)

selected_time = st.time_input("שעה")

# --- Search -----------------------------------------------------------

if st.button("חיפוש"):
    # time_input gives us a datetime.time object; the database stores
    # times as "HH:MM" strings, so we convert before storing the search.
    st.session_state.search_params = (
        selected_building,
        selected_day,
        selected_time.strftime("%H:%M"),
    )

# Results (and the mark-taken buttons below) live outside the button's
# `if`, keyed off session_state instead. A button only reads True on the
# one rerun where it was clicked — nesting the mark buttons inside
# `if st.button("חיפוש")` meant clicking one triggered a rerun where the
# search button was False again, so the whole block (mark button
# included) never ran and the click was silently lost.
if "search_params" in st.session_state:
    building, day, time_str = st.session_state.search_params
    available_rooms = find_available_rooms(building, day, time_str)

    if available_rooms:
        st.success(f"נמצאו {len(available_rooms)} כיתות פנויות בבניין {building}:")
        for room_number in available_rooms:
            room_col, mark_col = st.columns([3, 1])
            room_col.write(f"✅ כיתה {room_number}")
            if mark_col.button("🔒 תפוסה", key=f"mark_{room_number}"):
                room_id = get_room_id(building, room_number)
                if room_id is not None:
                    mark_room_taken(room_id)
                    st.rerun()
    else:
        st.warning("לא נמצאו כיתות פנויות בזמן זה.")

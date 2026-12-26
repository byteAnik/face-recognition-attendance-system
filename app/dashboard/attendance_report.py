from datetime import date, datetime, time, timedelta

import pandas as pd
import streamlit as st

from app.database.connection import SessionLocal
from app.database.room_log_model import RoomLog
from app.services.employee_service import EmployeeService


def format_duration(start, end):
    seconds = int((end - start).total_seconds())
    hours, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


st.set_page_config(page_title="Room In/Out Report", layout="wide")
st.title("Room In/Out Report")

selected = st.date_input("Date", date.today())
day_start = datetime.combine(selected, time.min)
day_end = day_start + timedelta(days=1)

db = SessionLocal()
try:
    names = {
        e.employee_code: e.full_name
        for e in EmployeeService.get_all_employees(db)
    }
    logs = (
        db.query(RoomLog)
        .filter(RoomLog.in_time >= day_start, RoomLog.in_time < day_end)
        .order_by(RoomLog.in_time)
        .all()
    )
finally:
    db.close()

rows = [
    {
        "Employee ID": log.employee_code,
        "Name": names.get(log.employee_code, "-"),
        "Room": log.room_name,
        "In": log.in_time.strftime("%I:%M:%S %p"),
        "Out": log.out_time.strftime("%I:%M:%S %p") if log.out_time else "-",
        "Duration": (
            format_duration(log.in_time, log.out_time) if log.out_time else "No OUT yet"
        ),
    }
    for log in logs
]

if rows:
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
else:
    st.info("No records for this date")

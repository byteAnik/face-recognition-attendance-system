from sqlalchemy import Column, DateTime, Integer, String

from app.database.connection import Base


class RoomLog(Base):
    __tablename__ = "room_logs"

    id = Column(Integer, primary_key=True, index=True)
    employee_code = Column(String, nullable=False, index=True)
    room_name = Column(String, nullable=False)
    in_time = Column(DateTime, nullable=False)
    out_time = Column(DateTime, nullable=True)


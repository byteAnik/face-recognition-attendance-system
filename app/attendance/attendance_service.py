from datetime import datetime

from app.database.room_log_model import RoomLog


class AttendanceService:

    @staticmethod
    def get_open_log(db, employee_code):
        return (
            db.query(RoomLog)
            .filter(
                RoomLog.employee_code == employee_code,
                RoomLog.out_time.is_(None),
            )
            .order_by(RoomLog.id.desc())
            .first()
        )

    @staticmethod
    def mark_in(db, employee_code, room_name):
        open_log = AttendanceService.get_open_log(db, employee_code)
        if open_log and open_log.room_name == room_name:
            return None

        log = RoomLog(
            employee_code=employee_code,
            room_name=room_name,
            in_time=datetime.now(),
        )
        db.add(log)
        db.commit()
        return log

    @staticmethod
    def mark_out(db, employee_code, room_name):
        open_log = AttendanceService.get_open_log(db, employee_code)
        if open_log is None or open_log.room_name != room_name:
            return None

        open_log.out_time = datetime.now()
        db.commit()
        return open_log

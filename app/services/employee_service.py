from sqlalchemy.orm import Session

from app.database.employee_model import Employee


class EmployeeService:

    @staticmethod
    def register_employee(
        db: Session,
        employee_code: str,
        full_name: str,
        department: str = None,
        designation: str = None,
        face_image_path: str = None
    ):
        employee = Employee(
            employee_code=employee_code,
            full_name=full_name,
            department=department,
            designation=designation,
            face_image_path=face_image_path
        )

        db.add(employee)
        db.commit()
        db.refresh(employee)

        return employee

    @staticmethod
    def get_all_employees(db: Session):
        return db.query(Employee).all()

    @staticmethod
    def get_employee_by_code(db: Session, employee_code: str):
        return db.query(Employee).filter(
            Employee.employee_code == employee_code
        ).first()

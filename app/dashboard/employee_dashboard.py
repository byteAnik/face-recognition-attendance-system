import streamlit as st

from app.database.connection import SessionLocal
from app.services.employee_service import EmployeeService


st.set_page_config(
    page_title="Employee Registration",
    page_icon="👨‍💼",
    layout="wide"
)

st.title("AI Employee Monitoring System")
st.subheader("Employee Registration")

with st.form("employee_registration_form"):

    employee_code = st.text_input("Employee ID")
    full_name = st.text_input("Employee Name")
    department = st.text_input("Department")
    designation = st.text_input("Designation")

    submitted = st.form_submit_button("Register Employee")

    if submitted:

        if not employee_code.strip() or not full_name.strip():
            st.error("Employee ID and Name are required.")

        else:
            with SessionLocal() as db:
                try:
                    existing = EmployeeService.get_employee_by_code(
                        db, employee_code.strip()
                    )

                    if existing:
                        st.warning("Employee ID already exists.")

                    else:
                        EmployeeService.register_employee(
                            db=db,
                            employee_code=employee_code.strip(),
                            full_name=full_name.strip(),
                            department=department.strip() or None,
                            designation=designation.strip() or None
                        )

                        st.success("Employee registered successfully!")

                except Exception as e:
                    db.rollback()
                    st.error(f"Registration failed: {e}")


st.divider()

st.subheader("Registered Employees")

with SessionLocal() as db:
    employees = EmployeeService.get_all_employees(db)

    if employees:
        employee_data = [
            {
                "Employee ID": emp.employee_code,
                "Name": emp.full_name,
                "Department": emp.department,
                "Designation": emp.designation,
                "Status": emp.status
            }
            for emp in employees
        ]

        st.dataframe(
            employee_data,
            use_container_width=True
        )

    else:
        st.info("No employees registered yet.")


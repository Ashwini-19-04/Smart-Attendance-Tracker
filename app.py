
import streamlit as st
import database
import pandas as pd

st.set_page_config(
    page_title="Smart Attendance Tracker",
    page_icon="📚",
    layout="wide"
)

# Create Database Tables
database.create_table()
database.create_attendance_table()

st.title("📚 Smart Attendance Tracker")
st.write("Manage Student Details and Attendance Easily")

# Sidebar Navigation
st.sidebar.title("📚 Smart Attendance")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Student",
        "Students",
        "Mark Attendance",
        "Attendance History",
        "Attendance Summary"
    ]
)

st.divider()

# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.header("📊 Dashboard")

    dashboard_summary = database.get_attendance_summary()
    students = database.get_students()

    total_students = len(students)

    total_classes = sum(row[2] for row in dashboard_summary)
    total_present = sum(row[3] or 0 for row in dashboard_summary)

    average_attendance = (
        (total_present / total_classes) * 100
        if total_classes > 0 else 0
    )

    eligible_students = sum(
        1 for row in dashboard_summary
        if row[2] > 0 and (row[3] or 0) / row[2] * 100 >= 75
    )

    not_eligible = sum(
        1 for row in dashboard_summary
        if row[2] > 0 and (row[3] or 0) / row[2] * 100 < 75
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Students", total_students)
    col2.metric("Attendance Records", total_classes)
    col3.metric("Average Attendance", f"{average_attendance:.2f}%")

    col4, col5 = st.columns(2)

    col4.metric("Eligible Students", eligible_students)
    col5.metric("Not Eligible Students", not_eligible)


# ---------------- ADD STUDENT ----------------

elif page == "Add Student":

    st.header("➕ Add New Student")

    with st.form("student_form"):

        name = st.text_input("Student Name")
        roll_number = st.text_input("Roll Number")

        branch = st.selectbox(
            "Select Branch",
            ["CSE", "ECE", "EEE", "CIVIL", "MECH"]
        )

        year = st.selectbox(
            "Select Year",
            ["1st Year", "2nd Year", "3rd Year", "4th Year"]
        )

        submit = st.form_submit_button("Add Student")

        if submit:

            if name.strip() and roll_number.strip():

                try:
                    database.add_student(
                        name, roll_number, branch, year
                    )

                    st.success("Student Added Successfully!")

                except Exception as e:
                    st.error(f"Error: {e}")

            else:
                st.warning("Please enter Name and Roll Number.")


# ---------------- STUDENTS PAGE ----------------

elif page == "Students":

    st.header("👩‍🎓 Registered Students")

    students = database.get_students()

    if students:

        df_students = pd.DataFrame(
            students,
            columns=[
                "ID",
                "Student Name",
                "Roll Number",
                "Branch",
                "Year"
            ]
        )

        search = st.text_input("🔍 Search Student")

        if search:
            df_students = df_students[
                df_students["Student Name"].str.contains(
                    search, case=False, na=False
                )
                |
                df_students["Roll Number"].str.contains(
                    search, case=False, na=False
                )
            ]

        st.dataframe(
            df_students,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No students registered yet.")


# ---------------- MARK ATTENDANCE ----------------

elif page == "Mark Attendance":

    st.header("📝 Mark Attendance")

    students = database.get_students()

    if students:

        student_options = {
            f"{student[1]} ({student[2]})": student[0]
            for student in students
        }

        selected_student = st.selectbox(
            "Select Student",
            list(student_options.keys())
        )

        attendance_date = st.date_input(
            "Select Attendance Date"
        )

        status = st.radio(
            "Attendance Status",
            ["Present", "Absent"],
            horizontal=True
        )

        if st.button("Submit Attendance"):

            database.mark_attendance(
                student_options[selected_student],
                str(attendance_date),
                status
            )

            st.success("Attendance Marked Successfully!")

    else:
        st.info("Please add a student first.")


# ---------------- ATTENDANCE HISTORY ----------------

elif page == "Attendance History":

    st.header("📅 Attendance History")

    records = database.get_attendance()

    if records:

        df = pd.DataFrame(
            records,
            columns=[
                "Student Name",
                "Roll Number",
                "Date",
                "Attendance Status"
            ]
        )

        st.dataframe(df, width="stretch")

        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="📥 Download Attendance Report",
            data=csv_data,
            file_name="attendance_report.csv",
            mime="text/csv"
        )

    else:
        st.info("No attendance records found.")


# ---------------- ATTENDANCE SUMMARY ----------------

elif page == "Attendance Summary":

    st.header("📊 Attendance Summary")

    summary = database.get_attendance_summary()

    if summary:

        df = pd.DataFrame(
            summary,
            columns=[
                "Student Name",
                "Roll Number",
                "Total Classes",
                "Present Days",
                "Absent Days"
            ]
        )

        df["Attendance Percentage"] = (
            df["Present Days"] /
            df["Total Classes"].replace(0, 1) * 100
        ).round(2)

        df.loc[
            df["Total Classes"] == 0,
            "Attendance Percentage"
        ] = 0

        df["Eligibility"] = df["Attendance Percentage"].apply(
            lambda percentage:
            "Eligible" if percentage >= 75 else "Not Eligible"
        )

        df.loc[
            df["Total Classes"] == 0,
            "Eligibility"
        ] = "No Attendance Yet"

        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No attendance data available.")

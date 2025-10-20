import streamlit as st
import sqlite3
from datetime import date

# === MODULE IMPORTS ===
from auth.authenticator import login_user, register_user
from modules.students import view_students, add_student, view_students
from modules.teachers import view_teachers, add_teacher
from modules.attendance import view_attendance, mark_attendance
from modules.results import view_results, add_result

# ======================
# DATABASE SETUP (SAFETY CHECK)
# ======================
def create_tables():
    conn = sqlite3.connect("data.db")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            gender TEXT,
            class_name TEXT,
            guardian TEXT,
            contact TEXT,
            teacher TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            date TEXT,
            status TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT,
            marks INTEGER,
            term TEXT
        )
    """)

    conn.commit()
    conn.close()


# ======================
# MAIN APP LOGIC
# ======================
create_tables()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "role" not in st.session_state:
    st.session_state.role = None
if "username" not in st.session_state:
    st.session_state.username = None

st.title("🏫 Student Management ERP System")

# LOGIN & REGISTER SCREEN
if not st.session_state.logged_in:
    menu = ["Login", "Register"]
    choice = st.sidebar.selectbox("Menu", menu)

    if choice == "Login":
        st.subheader("🔐 Login to Your Account")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            user = login_user(username, password)
            if user:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.role = user[3] if len(user) > 3 else "Student"
                st.success(f"✅ Welcome {username} ({st.session_state.role})")
                st.write("DEBUG ROLE VALUE:", st.session_state.role)
                st.rerun()
            else:
                st.error("❌ Invalid username or password")

    elif choice == "Register":
        st.subheader("📝 Create a New Account")
        new_username = st.text_input("Create Username")
        new_password = st.text_input("Create Password", type="password")
        role = st.selectbox("Select Role", ["Admin", "Teacher", "Student"])

        if st.button("Register"):
            if new_username and new_password:
                success = register_user(new_username, new_password, role)
                if success:
                    st.success("✅ Account created successfully! You can now log in.")
                else:
                    st.error("❌ Username already exists.")
            else:
                st.warning("⚠️ Please enter a username and password.")

else:
    # SIDEBAR NAVIGATION
    st.sidebar.success(f"Welcome, {st.session_state.username} ({st.session_state.role})")
    st.sidebar.write("---")

    role = st.session_state.role.lower() if st.session_state.role else "student"

    # --- ROLE-BASED MENU ---
    if role == "admin":
        pages = ["Dashboard", "Students", "Teachers", "Attendance", "Results", "Performance Review"]
    elif role == "teacher":
        pages = ["Attendance", "Test Marks", "Results", "Performance Review"]
    elif role == "student":
        pages = ["Results", "Performance Review"]
    else:
        pages = ["Dashboard"]

    page = st.sidebar.radio("📚 Menu", pages)

    # LOGOUT BUTTON
    if st.sidebar.button("🚪 Logout"):
        st.session_state.logged_in = False
        st.session_state.username = None
        st.session_state.role = None
        st.success("✅ You have been logged out.")
        st.rerun()


    # === PAGE LOGIC ===
    if page == "Dashboard":
        st.header("📊 Admin Dashboard")
        st.info("Overview of school performance, teachers, and student stats.")

    elif page == "Students":
        st.header("👨‍🎓 Manage Students")
        add_student()
        view_students()

    elif page == "Teachers":
        st.header("👩‍🏫 Manage Teachers")
        add_teacher()
        view_teachers()

    elif page == "Attendance":
        st.header("📋 Attendance Entry")
        student_list = view_students()

        if student_list:
            # FIX: tuple-based data
            student_names = [s[1] for s in student_list]  # assuming column 1 = name
            student_name = st.selectbox("Select Student", student_names)
            status = st.selectbox("Status", ["Present", "Absent", "Late"])

            if st.button("Mark Attendance"):
                student_obj = next(s for s in student_list if s[1] == student_name)
                mark_attendance(student_obj[0], str(date.today()), status)
                st.success(f"Attendance marked for {student_name} ({status})")

            st.write("📅 Attendance Records")
            view_attendance()
        else:
            st.warning("No students found in the system!")

    elif page == "Results":
        st.header("🧮 Exam / Term Results")
        student_list = view_students()

        if student_list:
            student_names = [s[1] for s in student_list]
            student_name = st.selectbox("Select Student", student_names)
            subject = st.text_input("Subject")
            marks = st.number_input("Marks", 0, 100)
            term = st.selectbox("Term", ["Term 1", "Term 2", "Term 3"])

            if st.button("Save Result"):
                student_obj = next(s for s in student_list if s[1] == student_name)
                add_result(student_obj[0], subject, marks, term)
                st.success(f"Result added for {student_name}")

            st.write("📊 View Results")
            view_results()
        else:
            st.warning("No students available to show results.")

    elif page == "Performance Review":
        st.header("📈 Performance Review")
        st.info("Performance charts and trends will be shown here.")

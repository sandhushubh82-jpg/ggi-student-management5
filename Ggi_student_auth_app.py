# auth_app.py
import streamlit as st
import json
import os
import hashlib
from datetime import datetime

# ---------------- CONFIG ----------------
APP_TITLE = "GGI ADVANCED STUDENT MANAGEMENT (AUTH)"
DATA_FILE = "students_auth.json"

# Admin credentials (change here if needed)
ADMIN_USERNAME = "Shubh"
ADMIN_PASSWORD = "1234"
ADMIN_PASSWORD_HASH = hashlib.sha256(ADMIN_PASSWORD.encode()).hexdigest()

# ---------------- Helpers ----------------
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except:
            return []
    return []

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

# ---------------- Page config & CSS (Royal Blue + Gold + Glass sidebar) ----------------
st.set_page_config(page_title=APP_TITLE, layout="wide")

st.markdown(
    """
    <style>
    /* page background */
    .stApp {
      background: linear-gradient(180deg,#0b2340 0%, #071a2f 100%);
      color: #ffffff;
    }

    /* glassy sidebar */
    .css-1d391kg { /* wrapper may vary by Streamlit version */
      backdrop-filter: blur(6px);
    }

    /* attempt to style the sidebar area */
    section[data-testid="stSidebar"] {
      background: rgba(255,255,255,0.06);
      backdrop-filter: blur(8px);
      border-radius: 12px;
      padding: 12px;
    }

    /* header box */
    .title-box {
      background: linear-gradient(90deg, #0f4c81, #1b6fb3);
      padding: 12px;
      border-radius: 8px;
      text-align: center;
      color: white;
      font-weight: 700;
      font-size: 20px;
    }

    /* gold buttons */
    .gold-button>button {
      background-color: #C79A00 !important;
      color: #01203a !important;
      border-radius: 8px;
      padding: 8px 16px;
    }

    /* neon-blue primary buttons */
    .primary-button>button {
      background-color: #0A6EFF !important;
      color: white !important;
      border-radius: 8px;
      padding: 8px 16px;
    }

    /* footer fixed */
    .app-footer {
      position: fixed;
      left: 0;
      bottom: 0;
      width: 100%;
      text-align: center;
      color: #cfd8e3;
      font-size: 13px;
      padding: 6px 0;
      background: linear-gradient(90deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01));
      border-top: 1px solid rgba(255,255,255,0.02);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(f"<div class='title-box'>{APP_TITLE}</div>", unsafe_allow_html=True)
st.write("### Secure access — Admin (edit) / Student (view only)")

# ---------------- session ----------------
if "role" not in st.session_state:
    st.session_state.role = None
if "user" not in st.session_state:
    st.session_state.user = None

students = load_data()

# ---------------- Sidebar (glass) ----------------
with st.sidebar:
    st.markdown("## Menu")
    if st.session_state.role is None:
        login_choice = st.radio("Login as", ("Select", "Admin", "Student"))
    elif st.session_state.role == "admin":
        login_choice = "Admin"
    else:
        login_choice = "Student"

    # When logged in show quick links in sidebar
    if st.session_state.role == "admin":
        st.markdown("---")
        st.markdown("### Admin Actions")
        admin_action = st.radio("", ["Add Student", "View Students", "Edit Student", "Delete Student", "Search Student"])
        st.markdown("---")
        if st.button("Logout"):
            st.session_state.role = None
            st.session_state.user = None
            st.rerun()
    elif st.session_state.role == "student":
        st.markdown("---")
        st.markdown("### Student Panel")
        st.markdown("You are logged in as student.")
        if st.button("Logout"):
            st.session_state.role = None
            st.session_state.user = None
            st.rerun()
    else:
        admin_action = None

# ---------------- Main content - Login ----------------
if st.session_state.role is None:
    st.header("Login Panel")
    if login_choice == "Admin":
        uname = st.text_input("Username", key="admin_user")
        pwd = st.text_input("Password", type="password", key="admin_pwd")
        if st.button("Login as Admin"):
            if uname == ADMIN_USERNAME and hash_password(pwd) == ADMIN_PASSWORD_HASH:
                st.session_state.role = "admin"
                st.session_state.user = uname
                st.success("Admin Login Successful ✅")
                st.rerun()
            else:
                st.error("Invalid Admin Credentials ❌")
    elif login_choice == "Student":
        roll_in = st.text_input("Enter your Roll Number", key="student_roll")
        if st.button("Login as Student"):
            found = [s for s in students if s.get("roll") == roll_in]
            if found:
                st.session_state.role = "student"
                st.session_state.user = roll_in
                st.success("Student Login Successful ✅")
                st.rerun()
            else:
                st.error("Roll number not found. Contact admin.")
    else:
        st.info("Select Admin or Student from the left sidebar to login.")

# ---------------- Admin Dashboard ----------------
elif st.session_state.role == "admin":
    st.subheader("🛠 Admin Dashboard")
    # admin_action may be set via sidebar radio or fallback to selectbox
    action = admin_action if admin_action else st.selectbox("Choose Action", ["Add Student", "View Students", "Edit Student", "Delete Student", "Search Student"])

    # Add Student
    if action == "Add Student":
        st.markdown("### ➕ Add Student")
        with st.form("form_add"):
            cname = st.text_input("Full Name")
            croll = st.text_input("Roll Number")
            ccourse = st.text_input("Course (CSE/IT/AIML/CE/ME)")
            cyear = st.selectbox("Year", ["1st", "2nd", "3rd", "4th"])
            cphone = st.text_input("Phone")
            cemail = st.text_input("Email")
            cmarks = st.number_input("Marks", min_value=0, max_value=100, value=0)
            submitted = st.form_submit_button("Save Student", key="save_student")
        if submitted:
            if not cname or not croll:
                st.error("Name and Roll are required.")
            elif any(s['roll'] == croll for s in students):
                st.error("Roll already exists.")
            else:
                students.append({
                    "name": cname,
                    "roll": croll,
                    "course": ccourse,
                    "year": cyear,
                    "phone": cphone,
                    "email": cemail,
                    "marks": int(cmarks),
                    "created_at": datetime.now().isoformat()
                })
                save_data(students)
                st.success("Student added successfully ✅")

    # View Students
    elif action == "View Students":
        st.markdown("### 📋 All Students")
        if students:
            st.table(students)
        else:
            st.info("No records yet. Add students first.")

    # Edit Student
    elif action == "Edit Student":
        st.markdown("### ✏️ Edit Student")
        eroll = st.text_input("Enter Roll Number to Edit")
        if st.button("Load Record"):
            rec = next((s for s in students if s["roll"] == eroll), None)
            if rec:
                st.session_state["editing"] = rec
            else:
                st.error("Record not found.")
        if "editing" in st.session_state:
            rec = st.session_state["editing"]
            with st.form("form_edit"):
                rec["name"] = st.text_input("Full Name", value=rec.get("name",""))
                rec["course"] = st.text_input("Course", value=rec.get("course",""))
                rec["year"] = st.selectbox("Year", ["1st","2nd","3rd","4th"], index=["1st","2nd","3rd","4th"].index(rec.get("year","1st")))
                rec["phone"] = st.text_input("Phone", value=rec.get("phone",""))
                rec["email"] = st.text_input("Email", value=rec.get("email",""))
                rec["marks"] = st.number_input("Marks", min_value=0, max_value=100, value=int(rec.get("marks",0)))
                saved = st.form_submit_button("Save Changes")
            if saved:
                for i, s in enumerate(students):
                    if s["roll"] == rec["roll"]:
                        students[i] = rec
                        save_data(students)
                        st.success("Record updated ✅")
                        st.session_state.pop("editing", None)
                        break

    # Delete Student
    elif action == "Delete Student":
        st.markdown("### 🗑️ Delete Student")
        droll = st.text_input("Enter Roll Number to Delete")
        if st.button("Delete"):
            before = len(students)
            students = [s for s in students if s["roll"] != droll]
            if len(students) < before:
                save_data(students)
                st.success("Deleted successfully ✅")
            else:
                st.error("Roll number not found.")

    # Search Student
    elif action == "Search Student":
        st.markdown("### 🔎 Search Student")
        q = st.text_input("Enter Roll Number")
        if st.button("Search"):
            res = [s for s in students if s["roll"] == q]
            if res:
                st.json(res[0])
            else:
                st.error("No record found.")

# ---------------- Student Dashboard ----------------
elif st.session_state.role == "student":
    st.subheader("👨‍🎓 Student Dashboard (View Only)")
    myroll = st.session_state.user
    rec = next((s for s in students if s["roll"] == myroll), None)
    if rec:
        st.write("### Your Record")
        st.table([rec])
        st.info("You can view your record only. Contact admin for changes.")
    else:
        st.error("Record not found. Contact admin.")

# ---------------- Footer ----------------
st.markdown(
    """
    <div class="app-footer">
      Created by: <strong>Shubhdeep Singh (2430331)</strong> &nbsp; | &nbsp; <strong>Vishaldeep Singh (2430349)</strong>
    </div>
    """,
    unsafe_allow_html=True,
)
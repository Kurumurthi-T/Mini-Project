import streamlit as st
from datetime import datetime, timedelta
import sqlite3
import smtplib
from email.message import EmailMessage
import time

# ---------------- DATABASE SETUP ----------------
conn = sqlite3.connect("estate.db", check_same_thread=False)
cursor = conn.cursor()

def init_db():
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='estate_plan'")
    table_exists = cursor.fetchone()

    if not table_exists:
        cursor.execute("""
            CREATE TABLE estate_plan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                assets TEXT,
                security INTEGER,
                beneficiary TEXT,
                inactivity_months INTEGER,
                last_active TEXT,
                status TEXT,
                beneficiary_email TEXT
            )
        """)
        conn.commit()
    else:
        cursor.execute("PRAGMA table_info(estate_plan)")
        columns = [col[1] for col in cursor.fetchall()]
        if "beneficiary_email" not in columns:
            cursor.execute("ALTER TABLE estate_plan ADD COLUMN beneficiary_email TEXT")
            conn.commit()

def save_plan(assets, security, beneficiary, inactivity_months, beneficiary_email):
    cursor.execute("""
        INSERT INTO estate_plan (assets, security, beneficiary, inactivity_months, last_active, status, beneficiary_email)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        ",".join(assets),
        int(security),
        beneficiary,
        inactivity_months,
        datetime.now().isoformat(),
        "ACTIVE",
        beneficiary_email
    ))
    conn.commit()

def update_activity():
    cursor.execute("""
        UPDATE estate_plan
        SET last_active=?
        WHERE status='ACTIVE'
    """, (datetime.now().isoformat(),))
    conn.commit()

def get_latest_plan():
    cursor.execute("""
        SELECT * FROM estate_plan
        ORDER BY id DESC LIMIT 1
    """)
    return cursor.fetchone()

# ---------------- EMAIL NOTIFICATION ----------------
def notify_beneficiary(beneficiary_name, beneficiary_email, plan_details, demo_mode=False):
    if demo_mode:
        st.info(f"📧 Demo Email Preview:\n\nTo: {beneficiary_email}\nPlan details:\n{plan_details}")
    else:
        try:
            msg = EmailMessage()
            msg['Subject'] = "Digital Estate Plan Executed"
            msg['From'] = "abc123@gmail.com"  # Your Gmail
            msg['To'] = beneficiary_email

            msg.set_content(f"""
Hello {beneficiary_name},

Your digital estate plan has been executed.

Plan details:
{plan_details}

Best regards,
Digital Estate Planner
""")
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                smtp.login("abc123@gmail.com", "abc123")  # Your App Password
                smtp.send_message(msg)

            st.success(f"✅ Notification sent to {beneficiary_email}")
        except Exception as e:
            st.error(f"❌ Failed to send email: {e}")

# ---------------- SESSION STATE ----------------
def init_state():
    if "step" not in st.session_state:
        st.session_state.step = 1
        st.session_state.assets = []
        st.session_state.security = False
        st.session_state.beneficiary = ""
        st.session_state.beneficiary_email = ""
        st.session_state.inactivity_months = 0
        st.session_state.refresh_count = 0

# ---------------- INITIALIZE ----------------
st.set_page_config(page_title="Digital Estate Planner", layout="centered")
init_db()
init_state()
update_activity()

# ---------------- SIDEBAR ----------------
def active_agent(step):
    return {
        1: "🧠 Planning Agent",
        2: "📂 Asset Agent",
        3: "🔐 Security Agent",
        4: "👤 Rule Agent",
        5: "⏱️ Timing Agent",
        6: "🧠 Planning Agent",
        7: "⚙️ Monitoring & Execution Agent"
    }.get(step, "—")

with st.sidebar:
    st.title("🤖 Active Agent")
    st.markdown(f"### {active_agent(st.session_state.step)}")
    st.progress(st.session_state.step / 7)

# ---------------- MAIN UI ----------------
st.title("🧬 Digital Estate Planner")

# ---------------- STEP 1 ----------------
if st.session_state.step == 1:
    st.write("Plan what happens to your digital assets if you become inactive.")
    if st.button("Start Planning"):
        st.session_state.step = 2

# ---------------- STEP 2 ----------------
elif st.session_state.step == 2:
    assets = st.multiselect(
        "Select digital assets:",
        ["Email", "Bank Account", "Cloud Storage", "Social Media"]
    )
    if st.button("Next") and assets:
        st.session_state.assets = assets
        st.session_state.step = 3

# ---------------- STEP 3 ----------------
elif st.session_state.step == 3:
    sec = st.radio("Enable extra security?", ["Yes", "No"])
    if st.button("Next"):
        st.session_state.security = sec == "Yes"
        st.session_state.step = 4

# ---------------- STEP 4 ----------------
elif st.session_state.step == 4:
    ben = st.text_input("Beneficiary name")
    ben_email = st.text_input("Beneficiary Email")
    if st.button("Next") and ben and ben_email:
        st.session_state.beneficiary = ben
        st.session_state.beneficiary_email = ben_email
        st.session_state.step = 5

# ---------------- STEP 5 ----------------
elif st.session_state.step == 5:
    months = st.number_input("Inactivity period (months)", 1, 60, 6)
    if st.button("Next"):
        st.session_state.inactivity_months = months
        st.session_state.step = 6

# ---------------- STEP 6 ----------------
elif st.session_state.step == 6:
    st.subheader("Review Plan")
    st.write("Assets:", st.session_state.assets)
    st.write("Security:", "High" if st.session_state.security else "Standard")
    st.write("Beneficiary:", st.session_state.beneficiary)
    st.write("Beneficiary Email:", st.session_state.beneficiary_email)
    st.write("Trigger:", st.session_state.inactivity_months, "months")

    if st.button("Confirm & Save"):
        save_plan(
            st.session_state.assets,
            st.session_state.security,
            st.session_state.beneficiary,
            st.session_state.inactivity_months,
            st.session_state.beneficiary_email
        )
        # ------------------- SEND EMAIL IMMEDIATELY -------------------
        plan_details = f"Assets: {', '.join(st.session_state.assets)}\n" \
                       f"Security: {'High' if st.session_state.security else 'Standard'}\n" \
                       f"Beneficiary: {st.session_state.beneficiary}\n" \
                       f"Inactivity Months: {st.session_state.inactivity_months}"
        notify_beneficiary(
            st.session_state.beneficiary,
            st.session_state.beneficiary_email,
            plan_details,
            demo_mode=False
        )
        st.session_state.step = 7
        st.success("✅ Estate Plan saved and email sent!")

    # Demo Notification
    if st.button("Send Demo Notification Email"):
        demo_plan_details = f"Assets: {', '.join(st.session_state.assets)}\n" \
                            f"Security: {'High' if st.session_state.security else 'Standard'}\n" \
                            f"Beneficiary: {st.session_state.beneficiary}\n" \
                            f"Inactivity Months: {st.session_state.inactivity_months}"
        notify_beneficiary(
            st.session_state.beneficiary,
            st.session_state.beneficiary_email,
            demo_plan_details,
            demo_mode=True
        )

# ---------------- STEP 7 ----------------
elif st.session_state.step == 7:
    st.subheader("Monitoring & Execution")
    st.session_state.refresh_count += 1

    plan = get_latest_plan()
    if plan:
        last_active = datetime.fromisoformat(plan[5])
        months = plan[4]

        # Auto-execute if inactive
        if plan[6] == "ACTIVE" and datetime.now() - last_active > timedelta(days=30 * months):
            cursor.execute(
                "UPDATE estate_plan SET status='EXECUTED' WHERE id=?",
                (plan[0],)
            )
            conn.commit()

            plan_details = f"Assets: {plan[1]}\nSecurity: {'High' if plan[2] else 'Standard'}\nBeneficiary: {plan[3]}\nInactivity Months: {plan[4]}"
            notify_beneficiary(plan[3], plan[7], plan_details, demo_mode=False)

            plan = get_latest_plan()

        status_placeholder = st.empty()
        if plan[6] == "ACTIVE":
            status_placeholder.info(f"📡 Monitoring inactivity in real time...\nLast activity: {last_active}")
        else:
            status_placeholder.success("🎉 Estate Plan EXECUTED automatically!")
            status_placeholder.success(f"Beneficiary **{plan[3]}** notified.")

    # Auto-refresh every 10 seconds
    time.sleep(10)
    st.session_state.step += 0

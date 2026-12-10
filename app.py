
import streamlit as st
import subprocess
import sys

st.set_page_config(
    page_title="PosePro | AI Fitness",
    layout="wide"
)

# Session settings
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_name" not in st.session_state:
    st.session_state.user_name = ""

if "page" not in st.session_state:
    st.session_state.page = "Home"

# Styling
st.markdown("""
<style>
.stApp {
    background: #0b1018;
    color: #f4f7fb;
}
header[data-testid="stHeader"] {
    background: transparent;
}
.block-container {
    padding-top: 2rem;
    max-width: 1200px;
}
h1, h2, h3, p, label {
    color: #f4f7fb;
}
.hero {
    background: linear-gradient(120deg,#142b28,#172b40,#101827);
    padding: 65px 45px;
    border-radius: 22px;
    border: 1px solid #29433d;
    margin: 20px 0;
}
.hero h1 {
    font-size: 54px;
    font-weight: 800;
}
.hero p {
    color: #c3d0d0;
    font-size: 18px;
}
.feature {
    background: #151f2c;
    border: 1px solid #283646;
    border-radius: 16px;
    padding: 24px;
    min-height: 155px;
}
.feature h3 {
    color: #38d99b;
}
.stButton > button {
    background: #16c784;
    color: #07130f;
    border: none;
    border-radius: 9px;
    font-weight: 700;
    padding: 10px 18px;
    min-height: 43px;
}
.stButton > button:hover {
    background: #36e5a5;
    color: #07130f;
}
div[data-testid="stForm"] {
    background: #151f2c;
    border: 1px solid #283646;
    border-radius: 15px;
    padding: 25px;
}
hr {
    border-color: #293748;
}
</style>
""", unsafe_allow_html=True)

def go(page):
    st.session_state.page = page

# Navigation

# Navigation
nav1, nav2, nav3, nav4, nav5, nav6 = st.columns(
    [2.2, 1, 1, 1.2, 1, 1.3]
)

with nav1:
    st.markdown("""
    <h2 style="letter-spacing:1px;">
    <span style="color:white;">POSE</span><span style="color:#36D99B;">PRO</span>
    </h2>
    """, unsafe_allow_html=True)

with nav2:
    if st.button("Home"):
        go("Home")

with nav3:
    if st.button("About"):
        go("About")

with nav4:
    if st.button("Exercises"):
        go("Dashboard" if st.session_state.logged_in else "Login")

with nav5:
    if st.button("Contact"):
        go("Contact")

with nav6:
    if st.session_state.logged_in:
        if st.button("Dashboard"):
            go("Dashboard")
    else:
        if st.button("Login / Sign up"):
            go("Login")

st.divider()

# HOME PAGE
if st.session_state.page == "Home":

    
    st.markdown("""
<style>
.home-hero {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 30px;
    padding: 55px 35px;
    border-radius: 20px;
    background: linear-gradient(120deg, #101C2C, #173B3B);
    border: 1px solid #294B4A;
}
.hero-content {
    flex: 1;
}
.hero-content h1 {
    font-size: 43px;
    color: white;
    line-height: 1.2;
}
.hero-content h1 span {
    color: #35D6A0;
}
.hero-content p {
    color: #C2D0D8;
    font-size: 17px;
    line-height: 1.7;
}
.hero-image {
    flex: 1;
    min-width: 0;
}
.hero-image img {
    width: 100%;
    border-radius: 15px;
    object-fit: cover;
}
@media (max-width: 700px) {
    .home-hero {
        flex-direction: column;
        padding: 25px 18px;
    }
    .hero-content h1 {
        font-size: 32px;
    }
}
</style>

<div class="home-hero">
    <div class="hero-content">
        <h1>Train Smarter.<br><span>Move Better.</span></h1>
        <p>
            Your personal AI fitness assistant.
            Track your workouts, monitor your posture
            and improve your exercise technique.
        </p>
        <p><strong>AI Powered Exercise Monitoring</strong></p>
    </div>

<div class="hero-image"><img src="https://images.unsplash.com/photo-1534438327276-14e5300c3a48" alt="Modern fitness gym"></div>
</div>
""", unsafe_allow_html=True)

    if st.button("GET STARTED →", use_container_width=True):
        go("Login")
        st.rerun()

    st.markdown("## Why Choose PosePro?")
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="feature">
        <h3>
        <svg width="25" height="25" viewBox="0 0 24 24"
        fill="none" stroke="#35D6A0" stroke-width="1.8"
        stroke-linecap="round" stroke-linejoin="round"
        style="vertical-align:middle; margin-right:8px;">
        <rect x="3" y="6" width="18" height="14" rx="3"/>
        <circle cx="12" cy="13" r="3"/>
        <path d="M8 6l1.5-2h5L16 6"/>
        </svg>
        AI Detection</h3>
        <p>Monitor your body movements
        using computer vision.</p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="feature">
        <h3>
        <svg width="25" height="25" viewBox="0 0 24 24"
        fill="none" stroke="#35D6A0" stroke-width="1.8"
        stroke-linecap="round" stroke-linejoin="round"
        style="vertical-align:middle; margin-right:8px;">
        <path d="M3 20L20 3"/>
        <path d="M3 14v6h6"/>
        <path d="M8 15l2 2M12 11l2 2M16 7l2 2"/>
        </svg>
        Posture Analysis</h3>
        <p>Measure body angles and
        improve exercise posture.</p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="feature">
        <h3>
        <svg width="25" height="25" viewBox="0 0 24 24"
        fill="none" stroke="#35D6A0" stroke-width="1.8"
        stroke-linecap="round" stroke-linejoin="round"
        style="vertical-align:middle; margin-right:8px;">
        <path d="M4 7h3v10H4M17 7h3v10h-3"/>
        <path d="M7 12h10M10 9l-3 3 3 3"/>
        </svg>
        Rep Counter</h3>
        <p>Track repetitions while
        performing your workouts.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("## Start Your Fitness Journey")
    st.write("Experience intelligent workout monitoring with PosePro.")

    if st.button("Create Your Account"):
        go("Sign Up")
        st.rerun()

# LOGIN PAGE

elif st.session_state.page == "Login":

    st.markdown("""
        <style>
        .login-heading {
            text-align: center;
            font-size: 36px;
            font-weight: 800;
            color: #35D6B0;
            margin-bottom: 5px;
        }
        .login-subtitle {
            text-align: center;
            color: #B8C7D9;
            font-size: 16px;
            margin-bottom: 30px;
        }
        </style>
        
        <div class="login-heading">Welcome Back</div>
        <div class="login-subtitle">
            Login to continue your fitness journey with PosePro
        </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.markdown("### LOGIN TO YOUR ACCOUNT ")

        st.write("Enter your credentials below to continue.")

        show_password = st.checkbox("Show password")

        with st.form("login_form"):

            email = st.text_input(
                "Email Address",
                placeholder="example@gmail.com"
            )

            password = st.text_input(
                "Password",
                type="default" if show_password else "password",
                placeholder="Enter your password"
            )

            submitted = st.form_submit_button(
                "Login →",
                use_container_width=True
            )

            if submitted:

                if email and password and "@" in email:
                    st.session_state.logged_in = True
                    st.session_state.user_name = email.split("@")[0]

                    go("Dashboard")
                    st.rerun()

                else:
                    st.error("Please enter a valid email and password.")

        st.divider()

        st.markdown(
            "<p style='text-align:center;'>"
            "Don't have an account yet?</p>",
            unsafe_allow_html=True
        )

        if st.button("Create an Account →", use_container_width=True):
            go("Sign Up")
            st.rerun()

        if st.button("← Back to Home", use_container_width=True):
            go("Home")
            st.rerun()


# SIGNUP PAGE

elif st.session_state.page == "Sign Up":

    st.markdown("""
    <div style="text-align:center; padding:15px;">
        <h1 style="color:#36D99B;">Create Your Account</h1>
        <p style="color:#B8C7D9;">
            Join PosePro and start your fitness journey
        </p>
    </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.markdown("### Register with PosePro")

        with st.form("signup_form"):

            name = st.text_input(
                "Full Name",
                placeholder="Enter your name"
            )

            email = st.text_input(
                "Email Address",
                placeholder="example@gmail.com"
            )

            password = st.text_input(
                "Create Password",
                type="password"
            )

            confirm = st.text_input(
                "Confirm Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Create Account →",
                use_container_width=True
            )

            if submitted:

                if not name or not email or not password or not confirm:
                    st.error("Please fill in all fields.")

                elif "@" not in email:
                    st.error("Enter a valid email address.")

                elif len(password) < 6:
                    st.error("Password must contain at least 6 characters.")

                elif password != confirm:
                    st.error("Passwords do not match.")

                else:
                    st.session_state.logged_in = True
                    st.session_state.user_name = name
                    go("Dashboard")
                    st.rerun()

        st.divider()

        if st.button("Already have an account? Login", use_container_width=True):
            go("Login")
            st.rerun()

        if st.button("← Back to Home", use_container_width=True):
            go("Home")
            st.rerun()


# DASHBOARD
elif st.session_state.page == "Dashboard":

    if not st.session_state.logged_in:
        st.warning("Please login first.")
        go("Login")
        st.stop()

    st.title("Your Fitness Dashboard")
    st.subheader("Welcome, " + st.session_state.user_name + " 👋")
    st.write("Ready for today's workout?")

    a, b, c = st.columns(3)

    a.metric("Available Exercises", "02")
    b.metric("AI Monitoring", "Active")
    c.metric("Workout Mode", "Live")

    st.markdown("---")
    st.markdown("## Choose Your Workout")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🏋️ Squat Checker")
        st.write("Track squat repetitions and monitor your movement.")

        if st.button("Start Squat Workout"):
            go("Squat Workout")
            st.rerun()

    with col2:
        st.markdown("### 🧍 Posture Detection")
        st.write("Monitor your body posture using AI pose detection.")

        if st.button("Start Posture Monitoring"):
            try:
                subprocess.Popen(
                    [sys.executable, "pose_detection.py"]
                )
                st.success("Posture detection launched!")
            except Exception as e:
                st.error(str(e))

    st.markdown("---")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user_name = ""
        go("Home")
        st.rerun()

# SQUAT WORKOUT PAGE
elif st.session_state.page == "Squat Workout":

    st.title("PosePro - Squat Checker")

    if st.button("← Back to Dashboard"):
        go("Dashboard")
        st.rerun()

    from squat_web import run_squat_checker

    run_squat_checker()
# ABOUT PAGE
elif st.session_state.page == "About":

    st.title("About PosePro")
    st.write("""
    PosePro is an AI-powered exercise and posture
    monitoring prototype developed using Python
    and computer vision.

    Our system uses MediaPipe and OpenCV to detect
    body landmarks, measure angles and monitor
    exercise movements.
    """)

    st.markdown("### Technologies Used")
    st.write("- Python")
    st.write("- OpenCV")
    st.write("- MediaPipe")
    st.write("- NumPy")
    st.write("- Streamlit")

# FOOTER
st.markdown("---")
st.caption(
    "© 2026 PosePro | AI Exercise & Posture Monitoring | College Prototype"
)
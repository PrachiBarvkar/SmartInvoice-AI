import streamlit as st

from config import BASE_DIR
from src import database as db

st.set_page_config(page_title="SmartInvoice AI", page_icon="🧾", layout="wide")
css = (BASE_DIR / "assets" / "style.css").read_text()
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

LOGIN_CSS = """
<style>
.stApp {background: radial-gradient(circle at 12% 18%, rgba(108,99,255,.32), transparent 40%),
        radial-gradient(circle at 88% 82%, rgba(0,194,168,.26), transparent 40%), #0E1117;}
[data-testid="stForm"] {border: none; background: transparent; padding: 0;}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {display: none;}
.login-title {font-size: 1.6rem; font-weight: 800; margin-bottom: .1rem;}
.login-foot {text-align: center; color: #6B7388; font-size: .8rem; margin-top: 2rem;}
</style>
"""


@st.cache_resource
def init() -> None:
    db.init_db()


try:
    init()
except Exception as exc:
    st.error(f"Cannot connect to MySQL: {exc}\n\nCheck your MySQL password in config.py and restart.")
    st.stop()


def auth_page() -> None:
    st.markdown(LOGIN_CSS, unsafe_allow_html=True)
    st.write("")
    st.write("")
    _, middle, _ = st.columns([1, 1.1, 1])
    with middle:
        st.markdown("<h1 class='brand'>🧾 SmartInvoice AI</h1>"
                    "<p class='tagline' style='margin-bottom:1.2rem'>Intelligent invoice management, powered by AI</p>",
                    unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown("<div class='login-title'>Welcome 👋</div>"
                        "<p class='tagline' style='text-align:left;margin-bottom:.8rem'>"
                        "Log in or create a new account</p>", unsafe_allow_html=True)
            login_tab, register_tab = st.tabs(["🔑 Login", "✨ Register"])
            with login_tab, st.form("login"):
                email = st.text_input("Email", placeholder="you@example.com")
                password = st.text_input("Password", type="password", placeholder="Your password")
                if st.form_submit_button("Login", use_container_width=True, type="primary"):
                    user = db.verify_user(email, password)
                    if user:
                        st.session_state.user = user
                        st.rerun()
                    st.error("Wrong email or password.")
            with register_tab, st.form("register"):
                name = st.text_input("Full name", placeholder="Your name")
                email = st.text_input("Email", key="reg_email", placeholder="you@example.com")
                password = st.text_input("Password", type="password", key="reg_pw",
                                         placeholder="At least 8 characters")
                if st.form_submit_button("Create account", use_container_width=True, type="primary"):
                    if not (name and "@" in email and len(password) >= 8):
                        st.error("Enter your name, a valid email and a password with at least 8 characters.")
                    elif db.create_user(name, email, password):
                        st.success("Account created. Now open the Login tab.")
                    else:
                        st.error("This email is already registered.")
        st.markdown("<div class='login-foot'>Built with Python · Streamlit · MySQL · scikit-learn</div>",
                    unsafe_allow_html=True)


if "user" not in st.session_state:
    auth_page()
    st.stop()

navigation = st.navigation([
    st.Page("views/dashboard.py", title="Dashboard", icon="📊", default=True),
    st.Page("views/upload.py", title="Upload Invoice", icon="📤"),
    st.Page("views/invoices.py", title="All Invoices", icon="🗂️"),
    st.Page("views/analytics.py", title="Analytics", icon="📈"),
    st.Page("views/assistant.py", title="AI Assistant", icon="🤖"),
])
with st.sidebar:
    st.divider()
    st.caption(f"👤 {st.session_state.user['name']}")
    if st.button("Logout", use_container_width=True):
        st.session_state.clear()
        st.rerun()
navigation.run()
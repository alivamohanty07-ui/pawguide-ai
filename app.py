import datetime
import hashlib
import json
import os
import re
import urllib.request
import uuid
import streamlit as st
import ssl
import urllib.request
from agent import get_granite_response

# ---------------------------------------------------------
# 1. PAGE CONFIG & STORAGE PATHS
# ---------------------------------------------------------
st.set_page_config(
    page_title="PawGuide — Friendly Dog Care Companion",
    page_icon="🐾",
    layout="centered",
    initial_sidebar_state="collapsed",
)

USERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")

# ---------------------------------------------------------
# 2. PLAYFUL, CALM LIGHT-THEME CSS & PAW BACKGROUND
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&display=swap');

    /* Hide sidebar & default dark top header bar */
    [data-testid="stSidebar"],
    [data-testid="collapsedControl"],
    header[data-testid="stHeader"],
    [data-testid="stToolbar"] {
        display: none !important;
    }

    /* Warm cream background with subtle playful paw pattern */
    .stApp {
        background-color: #FAF7F2 !important;
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120' viewBox='0 0 120 120'%3E%3Cg fill='%23E5985A' fill-opacity='0.09'%3E%3Ccircle cx='28' cy='26' r='5'/%3E%3Ccircle cx='40' cy='22' r='5'/%3E%3Ccircle cx='50' cy='29' r='5'/%3E%3Ccircle cx='39' cy='38' r='9'/%3E%3Ccircle cx='88' cy='82' r='4.5'/%3E%3Ccircle cx='99' cy='78' r='4.5'/%3E%3Ccircle cx='108' cy='85' r='4.5'/%3E%3Ccircle cx='98' cy='93' r='8'/%3E%3C/g%3E%3C/svg%3E");
        font-family: 'Nunito', sans-serif !important;
        color: #2B302C !important;
    }

    /* Main container spacing */
    .block-container {
        max-width: 860px !important;
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
    }

    /* Typography (keep Material icon font intact for password eye icon) */
    h1, h2, h3, h4, p, label, div,
    span:not([data-testid="stIconMaterial"]):not(.material-symbols-rounded) {
        font-family: 'Nunito', sans-serif !important;
    }
    [data-testid="stIconMaterial"],
    .material-symbols-rounded,
    [data-testid="stTextInput"] button span {
        font-family: "Material Symbols Rounded", "Material Icons" !important;
        color: #6E5860 !important;
    }
    h1, h2, h3, h4 {
        color: #264B38 !important;
    }
    strong, b {
        color: #1F3D2D !important;
        font-weight: 800 !important;
    }
    label, [data-testid="stWidgetLabel"] p, [data-testid="stRadio"] label p {
        color: #2B302C !important;
        font-weight: 700 !important;
        font-size: 0.98rem !important;
    }

    /* Clean spacing for Markdown inside result & chat cards */
    [data-testid="stMarkdownContainer"] p {
        font-size: 1.03rem !important;
        line-height: 1.65 !important;
        margin-bottom: 0.65rem !important;
        color: #2B302C !important;
    }
    [data-testid="stMarkdownContainer"] ul,
    [data-testid="stMarkdownContainer"] ol {
        margin-top: 0.25rem !important;
        margin-bottom: 0.75rem !important;
        padding-left: 1.35rem !important;
    }
    [data-testid="stMarkdownContainer"] li {
        font-size: 1.02rem !important;
        line-height: 1.6 !important;
        margin-bottom: 0.35rem !important;
        color: #2B302C !important;
    }

    /* FORCE SOFT LIGHT PINK ON ALL INPUTS, TEXTAREAS & DROPDOWNS ACROSS EVERY TAB */
    .stTextArea textarea,
    .stTextInput input,
    div[data-baseweb="textarea"],
    div[data-baseweb="textarea"] > div,
    div[data-baseweb="input"],
    div[data-baseweb="input"] > div,
    div[data-baseweb="base-input"],
    div[data-baseweb="select"] > div,
    div[data-baseweb="select"] > div > div {
        background-color: #FFF2F5 !important;
        background: #FFF2F5 !important;
        color: #2B302C !important;
        -webkit-text-fill-color: #2B302C !important;
        font-size: 1.02rem !important;
    }

    div[data-baseweb="textarea"],
    div[data-baseweb="input"],
    div[data-baseweb="select"] > div {
        border: 1.5px solid #F0CED8 !important;
        border-radius: 14px !important;
    }

    textarea {
        line-height: 1.5 !important;
    }

    .stTextArea textarea::placeholder,
    .stTextInput input::placeholder {
        color: #8C737B !important;
        -webkit-text-fill-color: #8C737B !important;
        opacity: 1 !important;
    }

    div[data-baseweb="select"] svg {
        fill: #5C434B !important;
    }

    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div,
    ul[role="listbox"],
    li[role="option"] {
        background-color: #FFF8FA !important;
        color: #2B302C !important;
    }

    li[role="option"]:hover,
    li[role="option"][aria-selected="true"] {
        background-color: #FCE4EC !important;
        color: #264B38 !important;
    }

    /* Tabs styling to match light sage & cream palette */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem !important;
        background-color: #F3EFE6 !important;
        padding: 0.35rem !important;
        border-radius: 14px !important;
        border: 1px solid #E4DDD0 !important;
        margin-bottom: 1rem !important;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px !important;
        padding: 0.55rem 1.1rem !important;
        font-weight: 800 !important;
        color: #4B5B51 !important;
        background-color: transparent !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF !important;
        color: #264B38 !important;
        box-shadow: 0 2px 8px rgba(38, 75, 56, 0.08) !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        background-color: #3F6F54 !important;
    }

    /* Hero banner (Home) */
    .paw-hero {
        background: linear-gradient(135deg, #FFFFFF 0%, #FFF7EC 100%);
        border: 1.5px solid #EFE4D4;
        border-radius: 22px;
        padding: 2rem 1.8rem;
        text-align: center;
        box-shadow: 0 8px 24px rgba(63, 111, 84, 0.06);
        margin-bottom: 1.6rem;
    }
    .paw-hero-emojis {
        font-size: 2.1rem;
        letter-spacing: 0.35rem;
        margin-bottom: 0.4rem;
        display: inline-block;
        animation: floatBounce 3.2s ease-in-out infinite;
    }
    @keyframes floatBounce {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-5px); }
    }
    .paw-hero h1 {
        color: #264B38 !important;
        font-weight: 800 !important;
        font-size: 2.2rem !important;
        margin: 0.2rem 0 0.4rem 0 !important;
    }
    .paw-hero p {
        color: #5C665E !important;
        font-size: 1.05rem !important;
        margin: 0 !important;
    }

    /* Personalized Welcome Banner (Hub & Setup) */
    .welcome-strip {
        background: linear-gradient(135deg, #FFFFFF 0%, #F2F9F4 100%);
        border: 1.5px solid #D8EBE0;
        border-radius: 18px;
        padding: 1.2rem 1.4rem;
        margin: 0.7rem 0 1.2rem 0;
        box-shadow: 0 4px 14px rgba(63, 111, 84, 0.05);
    }
    .welcome-strip-title {
        font-size: 1.35rem;
        font-weight: 800;
        color: #264B38;
        margin-bottom: 0.25rem;
    }
    .welcome-strip-sub {
        font-size: 0.96rem;
        color: #54635A;
        margin: 0;
    }

    /* Saved dog profile pill strip inside tools */
    .saved-profile-pill {
        background: #F2F9F4;
        border: 1.5px solid #CFE5D7;
        border-radius: 14px;
        padding: 0.75rem 1rem;
        margin-bottom: 1rem;
        color: #264B38;
        font-size: 0.95rem;
        font-weight: 700;
    }

    /* Light Welcome Centerpiece in Ask PawGuide */
    .chat-welcome {
        background: linear-gradient(135deg, #FFFFFF 0%, #F3F9F5 100%);
        border: 1.5px solid #E1EFE6;
        border-radius: 22px;
        padding: 2.1rem 1.8rem;
        text-align: center;
        margin: 0.9rem 0 1.2rem 0;
        box-shadow: 0 6px 20px rgba(63, 111, 84, 0.05);
    }
    .chat-welcome-brand {
        font-size: 2.05rem;
        font-weight: 800;
        color: #5D8B71;
        margin-bottom: 0.35rem;
    }
    .chat-welcome-sub {
        font-size: 1.06rem;
        color: #6B756D;
        margin: 0;
    }

    .chat-sender-badge {
        font-size: 0.86rem;
        font-weight: 800;
        color: #3F6F54;
        margin-bottom: 0.3rem;
        letter-spacing: 0.01rem;
    }

    /* Cards */
    .paw-card {
        background: #FFFFFF;
        border: 1.5px solid #EBE2D5;
        border-radius: 18px;
        padding: 1.35rem 1.3rem 1.1rem 1.3rem;
        box-shadow: 0 4px 14px rgba(43, 48, 44, 0.04);
        margin-bottom: 0.7rem;
        transition: transform 0.15s ease, border-color 0.15s ease;
    }
    .paw-card:hover {
        border-color: #3F6F54;
        transform: translateY(-2px);
    }
    .paw-card-emoji {
        font-size: 2rem;
        margin-bottom: 0.35rem;
    }
    .paw-card-title {
        font-size: 1.2rem;
        font-weight: 800;
        color: #264B38;
        margin-bottom: 0.25rem;
    }
    .paw-card-desc {
        font-size: 0.94rem;
        color: #5E6860;
        margin-bottom: 0.2rem;
        line-height: 1.45;
    }

    /* Mode pill badge */
    .mode-badge {
        display: inline-block;
        background: #EAF4EE;
        color: #2B5940;
        border: 1px solid #C8E2D2;
        padding: 0.28rem 0.85rem;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.88rem;
        margin-bottom: 0.6rem;
    }

    .top-login-note {
        font-size: 0.86rem;
        font-weight: 700;
        color: #6B756D;
        text-align: right;
        line-height: 1.25;
        padding-top: 0.35rem;
    }

    /* Gentle vet red-flag notice */
    .vet-alert {
        background: #FFF6E8;
        border: 1.5px solid #F2C98A;
        border-left: 5px solid #E5985A;
        border-radius: 14px;
        padding: 0.95rem 1.1rem;
        color: #5C3D18;
        font-size: 0.96rem;
        margin-bottom: 1.1rem;
    }

    /* Prevent wide tables from ever overflowing containers */
    [data-testid="stMarkdownContainer"] table {
        display: block;
        max-width: 100%;
        overflow-x: auto;
    }

    /* Primary & Form Submit Buttons */
    div.stButton > button[kind="primary"],
    div.stFormSubmitButton > button {
        background-color: #3F6F54 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        padding: 0.62rem 1.15rem !important;
        transition: background-color 0.15s ease !important;
    }
    div.stButton > button[kind="primary"] p,
    div.stFormSubmitButton > button p {
        color: #FFFFFF !important;
    }
    div.stButton > button[kind="primary"]:hover,
    div.stFormSubmitButton > button:hover {
        background-color: #315943 !important;
        color: #FFFFFF !important;
    }

    /* Secondary & Download Buttons */
    div.stButton > button[kind="secondary"],
    div.stDownloadButton > button {
        background-color: #FFFFFF !important;
        color: #2B4C3B !important;
        border: 1.5px solid #DDD2C3 !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        padding: 0.52rem 0.95rem !important;
    }
    div.stButton > button[kind="secondary"]:hover,
    div.stDownloadButton > button:hover {
        border-color: #3F6F54 !important;
        background-color: #F3F8F5 !important;
    }

    /* Subtle Grayish "Continue as Guest" Button */
    div.stButton > button[kind="tertiary"] {
        background-color: #ECEAE4 !important;
        color: #5A615B !important;
        border: 1px solid #D6D2C8 !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        padding: 0.52rem 1.1rem !important;
    }
    div.stButton > button[kind="tertiary"] p {
        color: #5A615B !important;
    }
    div.stButton > button[kind="tertiary"]:hover {
        background-color: #E2DFD5 !important;
        color: #3B413C !important;
        border-color: #C4BFB3 !important;
    }

    /* Forms & Bordered Containers */
    [data-testid="stForm"],
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF !important;
        border: 1.5px solid #EBE2D5 !important;
        border-radius: 20px !important;
        padding: 1.35rem 1.45rem !important;
        box-shadow: 0 6px 18px rgba(43, 48, 44, 0.04) !important;
    }

    /* Footer disclaimer */
    .paw-footer {
        text-align: center;
        color: #7A837C;
        font-size: 0.86rem;
        margin-top: 2.5rem;
        padding-top: 1rem;
        border-top: 1px solid #E8DFD1;
    }

    /* Uniform, gentle framing for breed reference photos */
    [data-testid="stImage"] img {
        height: 215px !important;
        width: 100% !important;
        object-fit: cover !important;
        border-radius: 14px !important;
        border: 1.5px solid #EBE2D5 !important;
        box-shadow: 0 4px 12px rgba(43, 48, 44, 0.05) !important;
    }
    .breed-cite-note {
        font-size: 0.84rem !important;
        font-weight: 700 !important;
        color: #6E5860 !important;
        margin-top: -0.25rem !important;
        margin-bottom: 0.65rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 3. COUNTRY -> STATE / CITY & POPULAR BREEDS DATA
# ---------------------------------------------------------
COUNTRY_REGIONS = {
    "India": [
        "Odisha (Bhubaneswar / Cuttack)",
        "Karnataka (Bengaluru / Mysuru)",
        "Maharashtra (Mumbai / Pune)",
        "Delhi NCR (New Delhi / Noida / Gurugram)",
        "West Bengal (Kolkata)",
        "Tamil Nadu (Chennai / Coimbatore)",
        "Telangana (Hyderabad)",
        "Gujarat (Ahmedabad / Surat)",
        "Rajasthan (Jaipur / Udaipur)",
        "Kerala (Kochi / Thiruvananthapuram)",
        "Uttar Pradesh (Lucknow / Varanasi)",
        "Punjab / Chandigarh",
        "Other City / State in India",
    ],
    "United States": [
        "California (Los Angeles / San Francisco)",
        "New York (New York City)",
        "Texas (Austin / Dallas / Houston)",
        "Florida (Miami / Orlando)",
        "Illinois (Chicago)",
        "Washington (Seattle)",
        "Other State in US",
    ],
    "United Kingdom": [
        "England (London)",
        "England (Manchester / Birmingham)",
        "Scotland (Edinburgh / Glasgow)",
        "Wales (Cardiff)",
        "Other City in UK",
    ],
    "Canada": [
        "Ontario (Toronto / Ottawa)",
        "British Columbia (Vancouver)",
        "Quebec (Montreal)",
        "Alberta (Calgary)",
        "Other Province in Canada",
    ],
    "Australia": [
        "New South Wales (Sydney)",
        "Victoria (Melbourne)",
        "Queensland (Brisbane)",
        "Western Australia (Perth)",
        "Other State in Australia",
    ],
    "United Arab Emirates": [
        "Dubai",
        "Abu Dhabi",
        "Sharjah",
        "Other Emirate",
    ],
    "Singapore": [
        "Singapore",
    ],
    "Other Country": [
        "Other City / Region",
    ],
}

POPULAR_BREEDS = [
    "Indie (Indian Pariah)",
    "Samoyed",
    "Indian Spitz",
    "Shih Tzu",
    "Siberian Husky",
    "Beagle",
    "Labrador Retriever",
    "Golden Retriever",
    "Pug",
    "German Shepherd",
    "Cocker Spaniel",
    "Pomeranian",
    "Other / Custom Breed",
]

BREED_API_MAP = {
    "samoyed": "samoyed",
    "siberian husky": "husky",
    "husky": "husky",
    "shih tzu": "shihtzu",
    "indian spitz": "spitz/japanese",
    "spitz": "spitz/japanese",
    "beagle": "beagle",
    "labrador retriever": "labrador",
    "labrador": "labrador",
    "golden retriever": "retriever/golden",
    "golden": "retriever/golden",
    "pug": "pug",
    "german shepherd": "germanshepherd",
    "cocker spaniel": "spaniel/cocker",
    "pomeranian": "pomeranian",
    "indie (indian pariah)": "mix",
    "indian pariah": "mix",
    "indie": "mix",
}


@st.cache_data(ttl=3600, show_spinner=False)
def _fetch_breed_photos(breed_name: str, count: int = 3) -> list:
    ssl_ctx = ssl._create_unverified_context()
    key = (breed_name or "").strip().lower()
    if not key or key in ("dog", "mixed / indie dog", "other / custom breed"):
        api_slug = "mix"
    else:
        api_slug = BREED_API_MAP.get(key)
        if not api_slug:
            for alias, slug in BREED_API_MAP.items():
                if alias in key:
                    api_slug = slug
                    break
        if not api_slug:
            cleaned = re.sub(r"[^a-z]", "", key)
            api_slug = cleaned if cleaned else "mix"

    url = f"https://dog.ceo/api/breed/{api_slug}/images/random/{count}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "PawGuide/1.0"})
        with urllib.request.urlopen(req, timeout=4, context=ssl_ctx) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            if payload.get("status") == "success" and isinstance(payload.get("message"), list):
                return payload["message"][:count]
    except Exception:
        pass
    return []


def _render_breed_photo_row(breed_name: str, count: int = 3, caption_prefix: str = "") -> None:
    photos = _fetch_breed_photos(breed_name, count=count)
    if photos:
        if caption_prefix:
            st.caption(f"{caption_prefix}: **{breed_name}**")
        st.markdown(
            '<div class="breed-cite-note">🐾 Snapped via Dog CEO open breed gallery</div>',
            unsafe_allow_html=True,
        )
        cols = st.columns(len(photos), gap="small")
        for col, img_url in zip(cols, photos):
            with col:
                st.markdown('<div class="breed-photo-card">', unsafe_allow_html=True)
                st.image(img_url, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)

def _find_mentioned_breeds(text: str, max_breeds: int = 3) -> list:
    lowered = (text or "").lower()
    found = []
    display_candidates = [
        ("Samoyed", "samoyed"),
        ("Siberian Husky", "husky"),
        ("Indian Spitz", "spitz"),
        ("Shih Tzu", "shih tzu"),
        ("Beagle", "beagle"),
        ("Labrador Retriever", "labrador"),
        ("Golden Retriever", "golden retriever"),
        ("Pug", "pug"),
        ("German Shepherd", "german shepherd"),
        ("Cocker Spaniel", "cocker spaniel"),
        ("Pomeranian", "pomeranian"),
        ("Indie", "indie"),
    ]
    for label, token in display_candidates:
        if token in lowered and label not in found:
            found.append(label)
        if len(found) >= max_breeds:
            break
    return found


# ---------------------------------------------------------
# 4. AUTH & PROFILE PERSISTENCE (users.json)
# ---------------------------------------------------------
def _load_users_db() -> dict:
    if not os.path.exists(USERS_FILE):
        return {}
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_users_db(db: dict) -> None:
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2)


def _hash_password(password: str, salt: str) -> str:
    return hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()


def _verify_password(password: str, salt: str, stored_hash: str) -> bool:
    return _hash_password(password, salt) == stored_hash


def _is_valid_short_password(password: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9]{4,}", password or ""))


def _reset_session_histories() -> None:
    st.session_state["chat_history"] = {"new": [], "current": []}
    st.session_state["care_chat_history"] = {"new": [], "current": []}
    st.session_state["tool_results"] = {"new": {}, "current": {}}


def _sync_logged_in_user(email: str, user_record: dict, role: str) -> None:
    prev_email = st.session_state.get("current_user_email")
    was_guest = st.session_state.get("is_guest", False)

    st.session_state["current_user_email"] = email
    st.session_state["is_guest"] = False
    st.session_state["parent_role"] = role
    st.session_state["active_tool"] = None
    st.session_state["show_login_screen"] = False

    if prev_email != email or was_guest:
        _reset_session_histories()

    saved_profiles = user_record.get("user_profile", {"new": {}, "current": {}})
    saved_done = user_record.get("profile_done", {"new": False, "current": False})

    st.session_state["user_profile"] = {
        "new": dict(saved_profiles.get("new", {})),
        "current": dict(saved_profiles.get("current", {})),
    }
    st.session_state["profile_done"] = {
        "new": bool(saved_done.get("new", False)),
        "current": bool(saved_done.get("current", False)),
    }


def _persist_current_user_profile() -> None:
    email = st.session_state.get("current_user_email")
    if not email or st.session_state.get("is_guest", False):
        return
    db = _load_users_db()
    if email in db:
        db[email]["parent_role"] = st.session_state.get("parent_role")
        db[email]["user_profile"] = st.session_state.get("user_profile", {"new": {}, "current": {}})
        db[email]["profile_done"] = st.session_state.get("profile_done", {"new": False, "current": False})
        _save_users_db(db)


def _go_home() -> None:
    _persist_current_user_profile()
    st.session_state["parent_role"] = None
    st.session_state["active_tool"] = None
    st.session_state["show_login_screen"] = False


# ---------------------------------------------------------
# 5. SESSION STATE INITIALIZATION
# ---------------------------------------------------------
if "parent_role" not in st.session_state:
    st.session_state["parent_role"] = None
if "show_login_screen" not in st.session_state:
    st.session_state["show_login_screen"] = False
if "current_user_email" not in st.session_state:
    st.session_state["current_user_email"] = None
if "is_guest" not in st.session_state:
    st.session_state["is_guest"] = False
if "profile_done" not in st.session_state:
    st.session_state["profile_done"] = {"new": False, "current": False}
if "user_profile" not in st.session_state:
    st.session_state["user_profile"] = {"new": {}, "current": {}}
if "active_tool" not in st.session_state:
    st.session_state["active_tool"] = None
if "chat_history" not in st.session_state or not isinstance(st.session_state["chat_history"], dict):
    st.session_state["chat_history"] = {"new": [], "current": []}
if "care_chat_history" not in st.session_state or not isinstance(st.session_state["care_chat_history"], dict):
    st.session_state["care_chat_history"] = {"new": [], "current": []}
if "tool_results" not in st.session_state or not isinstance(st.session_state["tool_results"], dict):
    st.session_state["tool_results"] = {"new": {}, "current": {}}

for _r in ("new", "current"):
    st.session_state["chat_history"].setdefault(_r, [])
    st.session_state["care_chat_history"].setdefault(_r, [])
    st.session_state["tool_results"].setdefault(_r, {})

# ---------------------------------------------------------
# 6. HELPERS
# ---------------------------------------------------------
ROLE_LABELS = {
    "new": "New / Prospective Dog Parent",
    "current": "Current Dog Parent",
}

RESPONSE_LENGTH_GUIDANCE = {
    "short": "Short (75–115 words; direct verdict, key reason, and immediate next step)",
    "medium": "Medium (140–195 words; clear, well-structured points without fluff)",
    "detailed": "Detailed (220–270 words; thorough practical breakdown, strictly under 300 words)",
}


def _get_role_chat(role: str) -> list:
    return st.session_state["chat_history"].setdefault(role, [])


def _get_role_care_chat(role: str) -> list:
    return st.session_state["care_chat_history"].setdefault(role, [])


def _get_role_results(role: str) -> dict:
    return st.session_state["tool_results"].setdefault(role, {})


def _has_saved_profile(role: str) -> bool:
    prof = st.session_state["user_profile"].get(role, {})
    return bool(prof and any(v for k, v in prof.items() if k != "Gmail"))


def _infer_climate_from_location(location: str) -> str:
    loc = (location or "").lower()
    if any(k in loc for k in ["india", "emirates", "dubai", "abu dhabi", "sharjah", "singapore", "florida", "texas"]):
        return "Hot & Humid"
    if any(k in loc for k in ["canada", "scotland", "edinburgh", "glasgow"]):
        return "Cold"
    return "Moderate"


def _profile_context_str() -> str:
    role = st.session_state["parent_role"]
    prof = st.session_state["user_profile"].get(role, {})
    if not prof:
        return "Guest user (no saved profile details)."
    parts = [f"{k}: {v}" for k, v in prof.items() if v and k != "Gmail"]
    return " | ".join(parts) if parts else "Guest user (no saved profile details)."


def _call_agent(
    prompt: str,
    tool_label: str,
    length_mode: str = "medium",
    use_history: bool = False,
    history_override: list = None,
) -> str:
    role = st.session_state["parent_role"]
    journey = ROLE_LABELS.get(role, "Dog Parent")
    profile_ctx = _profile_context_str()
    length_spec = RESPONSE_LENGTH_GUIDANCE.get(length_mode, RESPONSE_LENGTH_GUIDANCE["medium"])

    tagged_prompt = (
        f"[User Journey: {journey} | Feature: {tool_label}]\n"
        f"[Response Length: {length_spec}]\n"
        f"[User Profile: {profile_ctx}]\n\n"
        f"{prompt}"
    )
    if use_history:
        history = history_override if history_override is not None else _get_role_chat(role)
    else:
        history = None
    try:
        return get_granite_response(user_message=tagged_prompt, chat_history=history)
    except Exception as exc:
        return (
            f"Oops! PawGuide couldn't reach IBM Granite right now.\n\n"
            f"**Details:** `{exc}`\n\n"
            f"Please check your `.env` credentials and try again."
        )


def _render_result_card(res: str) -> None:
    with st.container(border=True):
        st.markdown(res)


def _render_chat_message(role: str, content: str, user_name: str) -> None:
    with st.container(border=True):
        if role == "user":
            st.markdown(f'<div class="chat-sender-badge">🙂 {user_name}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="chat-sender-badge">🐾 PawGuide</div>', unsafe_allow_html=True)
        st.markdown(content)
        if role == "assistant":
            mentioned = _find_mentioned_breeds(content, max_breeds=2)
            if mentioned:
                _render_breed_photo_row(mentioned[0], count=2, caption_prefix="Breed snapshot")


def _build_notes_txt(title: str, content: str) -> str:
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    return (
        f"PawGuide — {title}\n"
        f"Generated: {timestamp}\n"
        f"{'=' * 50}\n\n"
        f"{content}\n\n"
        f"{'=' * 50}\n"
        f"Disclaimer: PawGuide is an AI assistant powered by IBM Granite. "
        f"Always consult a licensed veterinarian for medical concerns or emergencies.\n"
    )


def _build_chat_txt(messages: list, title: str = "Chat Transcript") -> str:
    lines = []
    for msg in messages:
        who = "You" if msg["role"] == "user" else "PawGuide"
        lines.append(f"{who}:\n{msg['content']}\n")
    return _build_notes_txt(title, "\n".join(lines))


def _render_top_nav(show_back: bool = False, show_edit_profile: bool = True, show_login_shortcut: bool = False):
    role = st.session_state["parent_role"]
    other_role = "current" if role == "new" else "new"
    switch_label = "🐶 I Have a Dog" if role == "new" else "🏡 Getting a Dog"

    if show_login_shortcut:
        c_home, c_switch, c_note, c_login = st.columns([0.95, 1.45, 1.2, 0.85], vertical_alignment="center")
        with c_home:
            if st.button("🏠 Home", use_container_width=True, key="nav_home_setup"):
                _go_home()
                st.rerun()
        with c_switch:
            if st.button(f"Switch: {switch_label}", use_container_width=True, key="nav_switch_setup"):
                _persist_current_user_profile()
                st.session_state["parent_role"] = other_role
                st.session_state["active_tool"] = None
                st.session_state["show_login_screen"] = False
                st.rerun()
        with c_note:
            st.markdown('<div class="top-login-note">Already have an account?</div>', unsafe_allow_html=True)
        with c_login:
            if st.button("🔑 Login", use_container_width=True, key="nav_login_setup"):
                st.session_state["show_login_screen"] = True
                st.rerun()
        return

    if show_back:
        c1, c2, c3, c4 = st.columns([1.2, 0.9, 1.0, 1.4])
        with c1:
            if st.button("← My Space", use_container_width=True):
                st.session_state["active_tool"] = None
                st.rerun()
        with c2:
            if st.button("🏠 Home", use_container_width=True):
                _go_home()
                st.rerun()
        with c3:
            if show_edit_profile and st.button("✏️ Profile", use_container_width=True):
                st.session_state["profile_done"][role] = False
                st.session_state["active_tool"] = None
                st.rerun()
        with c4:
            if st.button(f"Switch: {switch_label}", use_container_width=True):
                _persist_current_user_profile()
                st.session_state["parent_role"] = other_role
                st.session_state["active_tool"] = None
                st.rerun()
    else:
        c1, c2, c3 = st.columns([1, 1.1, 1.6])
        with c1:
            if st.button("🏠 Home", use_container_width=True):
                _go_home()
                st.rerun()
        with c2:
            if show_edit_profile and st.button("✏️ Edit Profile", use_container_width=True):
                st.session_state["profile_done"][role] = False
                st.rerun()
        with c3:
            if st.button(f"Switch: {switch_label}", use_container_width=True):
                _persist_current_user_profile()
                st.session_state["parent_role"] = other_role
                st.session_state["active_tool"] = None
                st.rerun()


# ---------------------------------------------------------
# 7. SCREEN 1 — HOME SCREEN
# ---------------------------------------------------------
def render_home():
    st.markdown(
        """
        <div class="paw-hero">
            <div class="paw-hero-emojis">🐶 🐾 🦴</div>
            <h1>Welcome to PawGuide</h1>
            <p>Your friendly AI companion for happy, healthy dogs — powered by IBM Granite.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        "<h3 style='text-align:center; color:#264B38; margin-bottom:1rem;'>How can we help you today?</h3>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        st.markdown(
            """
            <div class="paw-card">
                <div class="paw-card-emoji">🏡🐕</div>
                <div class="paw-card-title">Getting a Dog</div>
                <div class="paw-card-desc">Find the right breed, explore breed personalities, prepare your home, and estimate care.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Start Here →", key="enter_new", type="primary", use_container_width=True):
            st.session_state["parent_role"] = "new"
            st.session_state["active_tool"] = None
            st.session_state["show_login_screen"] = False
            st.rerun()

    with col2:
        st.markdown(
            """
            <div class="paw-card">
                <div class="paw-card-emoji">🐶💚</div>
                <div class="paw-card-title">I Have a Dog</div>
                <div class="paw-card-desc">Check food safety, triage symptoms, explore breed habits, and build daily care routines.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Start Here →", key="enter_current", type="primary", use_container_width=True):
            st.session_state["parent_role"] = "current"
            st.session_state["active_tool"] = None
            st.session_state["show_login_screen"] = False
            st.rerun()


# ---------------------------------------------------------
# 8. SCREEN 2A — LOGIN SCREEN (FOR RETURNING ACCOUNTS)
# ---------------------------------------------------------
def render_login_view():
    role = st.session_state["parent_role"]
    c_back, c_home = st.columns([1.2, 1])
    with c_back:
        if st.button("← Back to Quick Intro", use_container_width=True, key="back_to_intro_from_login"):
            st.session_state["show_login_screen"] = False
            st.rerun()
    with c_home:
        if st.button("🏠 Home", use_container_width=True, key="home_from_login"):
            _go_home()
            st.rerun()

    badge = "🏡 Getting a Dog — Account Login" if role == "new" else "🐶 I Have a Dog — Account Login"
    st.markdown(f'<div class="mode-badge">{badge}</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="welcome-strip">
            <div class="welcome-strip-title">🔑 Welcome back to PawGuide!</div>
            <p class="welcome-strip-sub">Sign in with your Gmail and password to load your saved profile.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("returning_login_form"):
        gmail_in = st.text_input("Gmail", placeholder="e.g., riya@gmail.com")
        pass_in = st.text_input("Password", type="password", placeholder="Enter your password")
        login_submit = st.form_submit_button("Login 🐾", use_container_width=True)

    if login_submit:
        clean_gmail = gmail_in.strip().lower()
        db = _load_users_db()
        user = db.get(clean_gmail)
        if not user or not _verify_password(pass_in, user.get("salt", ""), user.get("password_hash", "")):
            st.error("Couldn't match that Gmail and password. Please check or create a profile on Quick Intro.")
        else:
            _sync_logged_in_user(clean_gmail, user, role)
            st.rerun()

    _, c_guest, _ = st.columns([1, 1.6, 1])
    with c_guest:
        if st.button("Continue as Guest", type="tertiary", use_container_width=True, key="guest_from_login"):
            _reset_session_histories()
            st.session_state["current_user_email"] = None
            st.session_state["is_guest"] = True
            st.session_state["profile_done"][role] = True
            st.session_state["show_login_screen"] = False
            st.rerun()


# ---------------------------------------------------------
# 9. SCREEN 2B — QUICK PROFILE BUILDER ("LET'S GET TO KNOW YOU FIRST!")
# ---------------------------------------------------------
def render_profile_setup():
    role = st.session_state["parent_role"]

    if st.session_state.get("show_login_screen", False):
        render_login_view()
        return

    _render_top_nav(show_back=False, show_edit_profile=False, show_login_shortcut=True)

    existing = st.session_state["user_profile"].get(role, {})
    countries = list(COUNTRY_REGIONS.keys())
    saved_country = existing.get("Country", "India")
    country_idx = countries.index(saved_country) if saved_country in countries else 0

    if role == "new":
        st.markdown('<div class="mode-badge">🏡 Getting a Dog — Quick Intro</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="welcome-strip">
                <div class="welcome-strip-title">🐾 Let's get to know you first!</div>
                <p class="welcome-strip-sub">Share a few quick details so PawGuide can personalize every recommendation for you.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.container(border=True):
            c1, c2 = st.columns(2)
            with c1:
                owner_name = st.text_input(
                    "What should I call you?",
                    value=existing.get("Name", ""),
                    placeholder="e.g., Riya, Rahul",
                    key="new_owner_name",
                )
            with c2:
                country = st.selectbox(
                    "Country",
                    countries,
                    index=country_idx,
                    key="new_country",
                )

            c3, c4 = st.columns(2)
            with c3:
                region_options = COUNTRY_REGIONS[country]
                region = st.selectbox(
                    "State / City",
                    region_options,
                    key=f"new_region_{country}",
                )
            with c4:
                home_type = st.selectbox(
                    "Your home",
                    ["Small Apartment", "Large Apartment", "House with Yard"],
                    key="new_home_type",
                )

            nature = st.selectbox(
                "What nature of dog are you hoping for?",
                [
                    "Calm & gentle companion",
                    "Playful & active buddy",
                    "Family-friendly & social",
                    "Low-maintenance & independent",
                ],
                key="new_nature",
            )

            g1, g2 = st.columns(2)
            with g1:
                gmail_val = st.text_input(
                    "Gmail",
                    value=existing.get("Gmail", st.session_state.get("current_user_email") or ""),
                    placeholder="e.g., riya@gmail.com",
                    key="new_gmail",
                )
            with g2:
                password_val = st.text_input(
                    "Password (min 4 letters or numbers)",
                    type="password",
                    placeholder="e.g., paw1 or 1234",
                    key="new_password",
                )

            save_btn = st.button("Save & Continue 🐾", type="primary", use_container_width=True, key="save_new_prof")

            _, g_col, _ = st.columns([1, 1.6, 1])
            with g_col:
                guest_btn = st.button("Continue as Guest", type="tertiary", use_container_width=True, key="guest_new_prof")

        if save_btn:
            clean_name = owner_name.strip() or "Friend"
            clean_gmail = gmail_val.strip().lower()
            if password_val and not _is_valid_short_password(password_val):
                st.warning("Password must be at least 4 characters using only letters or numbers (e.g., paw1 or 1234).")
            else:
                location_str = region if region == country else f"{region}, {country}"
                prof_data = {
                    "Name": clean_name,
                    "Country": country,
                    "State/City": region,
                    "Location": location_str,
                    "Home": home_type,
                    "Desired Dog Nature": nature,
                    "Gmail": clean_gmail,
                }
                st.session_state["user_profile"]["new"] = prof_data
                st.session_state["profile_done"]["new"] = True

                if clean_gmail and password_val:
                    db = _load_users_db()
                    salt = uuid.uuid4().hex
                    existing_rec = db.get(clean_gmail, {})
                    profiles = existing_rec.get("user_profile", {"new": {}, "current": {}})
                    done_map = existing_rec.get("profile_done", {"new": False, "current": False})
                    profiles["new"] = prof_data
                    done_map["new"] = True
                    db[clean_gmail] = {
                        "name": clean_name,
                        "salt": salt,
                        "password_hash": _hash_password(password_val, salt),
                        "parent_role": "new",
                        "user_profile": profiles,
                        "profile_done": done_map,
                    }
                    _save_users_db(db)
                    st.session_state["current_user_email"] = clean_gmail
                    st.session_state["is_guest"] = False
                st.rerun()

        elif guest_btn:
            _reset_session_histories()
            st.session_state["is_guest"] = True
            st.session_state["profile_done"]["new"] = True
            st.rerun()

    else:
        st.markdown('<div class="mode-badge">🐶 I Have a Dog — Quick Intro</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="welcome-strip">
                <div class="welcome-strip-title">🐶 Tell me about you & your dog!</div>
                <p class="welcome-strip-sub">I'll remember these details across food safety, symptom checks, breed guide, and daily care.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.container(border=True):
            c1, c2 = st.columns(2)
            with c1:
                owner_name = st.text_input(
                    "What should I call you?",
                    value=existing.get("Name", ""),
                    placeholder="e.g., Riya, Rahul",
                    key="cur_owner_name",
                )
            with c2:
                dog_name = st.text_input(
                    "Your dog's name",
                    value=existing.get("Dog Name", ""),
                    placeholder="e.g., Bruno, Coco, Snowy",
                    key="cur_dog_name",
                )

            c3, c4 = st.columns(2)
            with c3:
                country = st.selectbox(
                    "Country",
                    countries,
                    index=country_idx,
                    key="cur_country",
                )
            with c4:
                region_options = COUNTRY_REGIONS[country]
                region = st.selectbox(
                    "State / City",
                    region_options,
                    key=f"cur_region_{country}",
                )

            c5, c6, c7 = st.columns(3)
            with c5:
                dog_breed = st.text_input(
                    "Breed / Indie",
                    value=existing.get("Dog Breed", ""),
                    placeholder="e.g., Samoyed, Spitz, Indie",
                    key="cur_dog_breed",
                )
            with c6:
                dog_age = st.selectbox("Life stage", ["Puppy", "Adult", "Senior"], key="cur_dog_age")
            with c7:
                dog_size = st.selectbox("Size", ["Small", "Medium", "Large"], key="cur_dog_size")

            g1, g2 = st.columns(2)
            with g1:
                gmail_val = st.text_input(
                    "Gmail",
                    value=existing.get("Gmail", st.session_state.get("current_user_email") or ""),
                    placeholder="e.g., riya@gmail.com",
                    key="cur_gmail",
                )
            with g2:
                password_val = st.text_input(
                    "Password (min 4 letters or numbers)",
                    type="password",
                    placeholder="e.g., paw1 or 1234",
                    key="cur_password",
                )

            save_btn = st.button("Save & Continue 🐾", type="primary", use_container_width=True, key="save_cur_prof")

            _, g_col, _ = st.columns([1, 1.6, 1])
            with g_col:
                guest_btn = st.button("Continue as Guest", type="tertiary", use_container_width=True, key="guest_cur_prof")

        if save_btn:
            clean_name = owner_name.strip() or "Friend"
            clean_gmail = gmail_val.strip().lower()
            if password_val and not _is_valid_short_password(password_val):
                st.warning("Password must be at least 4 characters using only letters or numbers (e.g., paw1 or 1234).")
            else:
                location_str = region if region == country else f"{region}, {country}"
                prof_data = {
                    "Name": clean_name,
                    "Dog Name": dog_name.strip() or "your dog",
                    "Dog Breed": dog_breed.strip() or "Dog",
                    "Country": country,
                    "State/City": region,
                    "Location": location_str,
                    "Life Stage": dog_age,
                    "Size": dog_size,
                    "Gmail": clean_gmail,
                }
                st.session_state["user_profile"]["current"] = prof_data
                st.session_state["profile_done"]["current"] = True

                if clean_gmail and password_val:
                    db = _load_users_db()
                    salt = uuid.uuid4().hex
                    existing_rec = db.get(clean_gmail, {})
                    profiles = existing_rec.get("user_profile", {"new": {}, "current": {}})
                    done_map = existing_rec.get("profile_done", {"new": False, "current": False})
                    profiles["current"] = prof_data
                    done_map["current"] = True
                    db[clean_gmail] = {
                        "name": clean_name,
                        "salt": salt,
                        "password_hash": _hash_password(password_val, salt),
                        "parent_role": "current",
                        "user_profile": profiles,
                        "profile_done": done_map,
                    }
                    _save_users_db(db)
                    st.session_state["current_user_email"] = clean_gmail
                    st.session_state["is_guest"] = False
                st.rerun()

        elif guest_btn:
            _reset_session_histories()
            st.session_state["is_guest"] = True
            st.session_state["profile_done"]["current"] = True
            st.rerun()


# ---------------------------------------------------------
# 10. SCREEN 3 — PERSONALIZED HUB (2x2 GRID + BREED GUIDE CARD)
# ---------------------------------------------------------
def render_hub():
    _render_top_nav(show_back=False, show_edit_profile=True)
    role = st.session_state["parent_role"]
    prof = st.session_state["user_profile"].get(role, {})
    name = prof.get("Name", "Friend")

    if role == "new":
        location = prof.get("Location", "")
        nature = prof.get("Desired Dog Nature", "")
        if location and nature:
            subtitle = f"Tailored for {location} • Looking for a {nature.lower()}."
        elif nature:
            subtitle = f"Looking for a {nature.lower()}."
        else:
            subtitle = "Everything you need to welcome your future best friend with confidence."

        st.markdown(
            f"""
            <div class="welcome-strip">
                <div class="welcome-strip-title">Hi {name}, let's prepare for your future best friend 🐾</div>
                <p class="welcome-strip-sub">{subtitle}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        tools = [
            ("ask", "💬", "Ask PawGuide", "Chat openly about adoption, puppies & starter tips.", "Start Chatting"),
            ("breed", "🐕", "Breed Match", "Get breed ideas for your home, climate & schedule.", "Find My Match"),
            ("breed_guide", "🐾", "Breed Guide", "Explore How They Act and Coat & Weather Fit by breed.", "Explore Breeds"),
            ("checklist", "📋", "First-Week Prep", "Simple checklist for supplies & home safety.", "Plan First Week"),
            ("cost", "💰", "Cost Guide", "Understand monthly care costs & daily time needed.", "View Cost Guide"),
        ]
    else:
        dog_name = prof.get("Dog Name", "your dog")
        breed = prof.get("Dog Breed", "")
        location = prof.get("Location", "")
        if breed and location:
            subtitle = f"Caring for {dog_name} ({breed}) in {location}."
        elif breed:
            subtitle = f"Caring for {dog_name} ({breed})."
        else:
            subtitle = f"Here whenever you need quick, gentle guidance for {dog_name}."

        st.markdown(
            f"""
            <div class="welcome-strip">
                <div class="welcome-strip-title">Hi {name}, how can we care for {dog_name} today? 🐶💚</div>
                <p class="welcome-strip-sub">{subtitle}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        
        tools = [
            ("ask", "💬", "Ask PawGuide", f"Ask anything about {dog_name}'s health or behavior.", "Start Chatting"),
            ("breed_guide", "🐾", "Breed Guide", "See How They Act and Coat & Weather Fit for any breed.", "Open Breed Guide"),
            ("food", "🍖", "Food Safety", "Check if a food or treat is safe or toxic.", "Check Food"),
            ("symptom", "🩺", "Symptom Check", "Know whether to monitor or visit a vet now.", "Check Symptoms"),
            ("care", "☀️", "Daily Care", "Routines for feeding, heat-safe walks & training.", "Build Routine"),
        ]

    for idx in range(0, 4, 2):
        row = st.columns(2, gap="medium")
        for col, (key, icon, title, desc, btn_label) in zip(row, tools[idx : idx + 2]):
            with col:
                st.markdown(
                    f"""
                    <div class="paw-card">
                        <div class="paw-card-emoji">{icon}</div>
                        <div class="paw-card-title">{title}</div>
                        <div class="paw-card-desc">{desc}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button(btn_label, key=f"open_{role}_{key}", type="primary", use_container_width=True):
                    st.session_state["active_tool"] = key
                    st.rerun()

    _, center_col, _ = st.columns([0.5, 1.3, 0.5])
    key, icon, title, desc, btn_label = tools[4]
    with center_col:
        st.markdown(
            f"""
            <div class="paw-card">
                <div class="paw-card-emoji">{icon}</div>
                <div class="paw-card-title">{title}</div>
                <div class="paw-card-desc">{desc}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button(btn_label, key=f"open_{role}_{key}", type="primary", use_container_width=True):
            st.session_state["active_tool"] = key
            st.rerun()


# ---------------------------------------------------------
# 11. SCREEN 4 — FOCUSED FEATURE VIEWS
# ---------------------------------------------------------
def render_ask_tool():
    role = st.session_state["parent_role"]
    prof = st.session_state["user_profile"].get(role, {})
    name = prof.get("Name", "Friend")
    dog_name = prof.get("Dog Name", "your dog")
    role_chat = _get_role_chat(role)

    if not role_chat:
        sub_line = (
            f"Hi {name}! Ask me anything about bringing your future dog home."
            if role == "new"
            else f"Hi {name}! What's on your mind about {dog_name} today?"
        )
        st.markdown(
            f"""
            <div class="chat-welcome">
                <div class="chat-welcome-brand">🐾 PawGuide</div>
                <p class="chat-welcome-sub">{sub_line}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown("### 💬 Ask PawGuide")
        for msg in role_chat:
            _render_chat_message(msg["role"], msg["content"], name)

    common_questions = (
        [
            "Or pick a common question (optional)...",
            "Should a first-time owner adopt a puppy or an adult dog?",
            "What are the best low-maintenance breeds for an apartment?",
            "How do breeds like Samoyed, Spitz, and Shih Tzu differ in temperament?",
            "Can heavy-coated breeds like Huskies or Samoyeds stay comfortable in warm climates?",
            "What supplies do I need before bringing my dog home?",
            "How do I help a newly adopted dog settle in during the first week?",
            "How much daily exercise and mental play does a young dog need?",
            "What home-proofing steps prevent puppy chewing and accidents?",
        ]
        if role == "new"
        else [
            "Or pick a common question (optional)...",
            f"How much water and exercise does {dog_name} need in hot weather?",
            "How can I stop my puppy from nipping or chewing furniture?",
            "Why does my dog bark at doorbells or guests, and how do I calm it?",
            "How often should I brush and bathe a fluffy or double-coated dog?",
            "How can I ease separation anxiety when leaving my dog alone for work?",
            "What safe indoor brain games tire out an energetic dog on rainy days?",
            "What human foods should I strictly keep away from my dog?",
            "What warning signs mean I should take my dog to a vet immediately?",
        ]
    )

    with st.form(f"ask_chat_form_{role}", clear_on_submit=True):
        typed_question = st.text_area(
            "Ask PawGuide",
            placeholder="Type your dog question here...",
            height=110,
            label_visibility="collapsed",
        )
        c_drop, c_send = st.columns([2.8, 1])
        with c_drop:
            picked_question = st.selectbox(
                "Common questions",
                common_questions,
                label_visibility="collapsed",
            )
        with c_send:
            send_clicked = st.form_submit_button("Send 🐾", use_container_width=True)

    if role_chat:
        u1, u2 = st.columns([1.4, 1])
        with u1:
            st.download_button(
                "📥 Download Chat (.txt)",
                data=_build_chat_txt(role_chat, "Chat Transcript"),
                file_name=f"pawguide_chat_{role}.txt",
                mime="text/plain",
                use_container_width=True,
                key=f"dl_ask_{role}",
            )
        with u2:
            if st.button("🗑️ Clear Chat", use_container_width=True, key=f"clr_ask_{role}"):
                st.session_state["chat_history"][role] = []
                st.rerun()

    if send_clicked:
        final_prompt = None
        if typed_question and typed_question.strip():
            final_prompt = typed_question.strip()
        elif picked_question != common_questions[0]:
            final_prompt = picked_question

        if final_prompt:
            word_len = len(final_prompt.split())
            length_mode = "short" if word_len <= 11 else "medium"
            role_chat.append({"role": "user", "content": final_prompt})
            with st.spinner("PawGuide is thinking... 🐾"):
                reply = _call_agent(
                    final_prompt,
                    tool_label="Ask PawGuide",
                    length_mode=length_mode,
                    use_history=True,
                    history_override=role_chat,
                )
            role_chat.append({"role": "assistant", "content": reply})
            st.rerun()


def render_breed_guide_tool():
    role = st.session_state["parent_role"]
    prof = st.session_state["user_profile"].get(role, {})
    role_results = _get_role_results(role)
    saved_breed = (prof.get("Dog Breed") or "").strip() if role == "current" else ""
    saved_location = (prof.get("Location") or "").strip()

    st.markdown("### 🐾 Breed Guide")
    st.caption("Explore how a breed behaves at home and how its coat fits your local weather.")

    default_idx = 0
    custom_default = ""
    if saved_breed:
        matched = next(
            (i for i, b in enumerate(POPULAR_BREEDS) if saved_breed.lower() in b.lower()),
            None,
        )
        if matched is not None:
            default_idx = matched
        else:
            default_idx = POPULAR_BREEDS.index("Other / Custom Breed")
            custom_default = saved_breed

    c_b1, c_b2 = st.columns([1.3, 1])
    with c_b1:
        selected_breed = st.selectbox(
            "Choose a breed",
            POPULAR_BREEDS,
            index=default_idx,
            key=f"breed_guide_select_{role}",
        )
    with c_b2:
        custom_breed = st.text_input(
            "Or type any breed name",
            value=custom_default,
            placeholder="e.g., Samoyed, Spitz, Shih Tzu, Husky",
            key=f"breed_guide_custom_{role}",
        )

    active_breed = custom_breed.strip() if custom_breed.strip() else selected_breed
    if active_breed == "Other / Custom Breed":
        active_breed = "Mixed / Indie Dog"

    _render_breed_photo_row(active_breed, count=3, caption_prefix="Breed photo reference")

    act_store = role_results.setdefault("breed_act", {})
    coat_store = role_results.setdefault("breed_coat", {})

    tab_act, tab_coat = st.tabs(["🐶 How They Act", "☀️ Coat & Weather Fit"])

    with tab_act:
        st.caption(f"Understand **{active_breed}** personality, energy, social habits, and training style.")
        with st.form(f"breed_act_form_{role}"):
            act_focus = st.selectbox(
                "What do you want to focus on?",
                [
                    "Full Personality & Home Behavior",
                    "Energy Level, Play & Exercise Needs",
                    "Barking, Separation & Social Temperament",
                    "Best Positive Training Approach",
                ],
            )
            act_question = st.selectbox(
                "Or pick a specific behavior question (optional)",
                [
                    "General overview for this breed",
                    "Are they good for first-time dog parents and apartments?",
                    "How do they behave around children, guests, and other pets?",
                    "Why can this breed be stubborn or vocal, and how do I handle it gently?",
                ],
            )
            act_submit = st.form_submit_button(f"See How {active_breed} Acts 🐶", use_container_width=True)

        if act_submit:
            q_extra = "" if act_question == "General overview for this breed" else f"\n- Specific question: {act_question}"
            prompt = (
                f"Create a clear, practical 'How They Act' guide for the breed: {active_breed}.\n"
                f"- Focus area: {act_focus}{q_extra}\n"
                f"Cover core temperament, energy/mental stimulation needs, social/vocal habits, and gentle handling tips."
            )
            with st.spinner(f"Loading {active_breed}'s personality guide... 🐶"):
                act_store[active_breed] = _call_agent(
                    prompt,
                    tool_label="Breed Guide — How They Act",
                    length_mode="medium",
                )

        if active_breed in act_store:
            res = act_store[active_breed]
            _render_result_card(res)
            st.download_button(
                "📥 Download Behavior Guide (.txt)",
                data=_build_notes_txt(f"{active_breed} — How They Act", res),
                file_name=f"pawguide_{role}_{active_breed.lower().replace(' ', '_')}_behavior.txt",
                mime="text/plain",
                key=f"dl_act_{role}",
            )

    with tab_coat:
        st.caption(f"Check **{active_breed}** coat care, shedding, bathing schedule, and climate comfort.")
        inferred_climate = _infer_climate_from_location(saved_location)
        climate_choices = ["Hot & Humid", "Warm & Dry", "Moderate", "Cold"]
        climate_idx = climate_choices.index(inferred_climate)

        with st.form(f"breed_coat_form_{role}"):
            c1, c2 = st.columns(2)
            with c1:
                weather = st.selectbox("Your local climate", climate_choices, index=climate_idx)
            with c2:
                coat_focus = st.selectbox(
                    "What do you want to check?",
                    [
                        "Complete Coat, Grooming & Weather Fit",
                        "Heat / Cold Tolerance & Walk Safety",
                        "Shedding Level, Brushing & Bathing Schedule",
                        "Indoor Cooling / Seasonal Care Tips",
                    ],
                )
            coat_submit = st.form_submit_button(f"Check {active_breed} Coat & Weather Fit ☀️", use_container_width=True)

        if coat_submit:
            prompt = (
                f"Create a clear, practical 'Coat & Weather Fit' guide for the breed: {active_breed}.\n"
                f"- Local climate: {weather}\n"
                f"- Focus area: {coat_focus}\n"
                f"Cover coat type, shedding and brushing/bathing frequency, heat or cold sensitivity, and practical weather safety."
            )
            with st.spinner(f"Checking coat & climate fit for {active_breed}... ☀️"):
                coat_store[active_breed] = _call_agent(
                    prompt,
                    tool_label="Breed Guide — Coat & Weather Fit",
                    length_mode="medium",
                )

        if active_breed in coat_store:
            res = coat_store[active_breed]
            _render_result_card(res)
            st.download_button(
                "📥 Download Coat & Weather Guide (.txt)",
                data=_build_notes_txt(f"{active_breed} — Coat & Weather Fit", res),
                file_name=f"pawguide_{role}_{active_breed.lower().replace(' ', '_')}_coat_weather.txt",
                mime="text/plain",
                key=f"dl_coat_{role}",
            )


def render_breed_tool():
    role = st.session_state["parent_role"]
    prof = st.session_state["user_profile"].get("new", {})
    role_results = _get_role_results(role)
    has_prof = _has_saved_profile("new")

    st.markdown("### 🐕 Breed Match")
    st.caption("Get 2–3 realistic breed or Indie rescue matches tailored to your lifestyle.")

    if has_prof:
        st.markdown(
            f'<div class="saved-profile-pill">✨ Using your saved profile: '
            f'{prof.get("Location", "Your location")} • {prof.get("Home", "Home")} • '
            f'Looking for a {prof.get("Desired Dog Nature", "companion").lower()}</div>',
            unsafe_allow_html=True,
        )

    inferred_climate = _infer_climate_from_location(prof.get("Location", ""))
    climate_opts = ["Hot & Humid", "Warm & Dry", "Moderate", "Cold"]
    home_opts = ["Small Apartment", "Large Apartment", "House with Yard"]
    saved_home = prof.get("Home", "Small Apartment")
    home_idx = home_opts.index(saved_home) if saved_home in home_opts else 0

    with st.form("breed_form"):
        c1, c2 = st.columns(2)
        with c1:
            home = st.selectbox("Your home", home_opts, index=home_idx)
            experience = st.selectbox("Your experience", ["First-Time Owner", "Some Experience", "Experienced"])
        with c2:
            climate = st.selectbox("Your climate", climate_opts, index=climate_opts.index(inferred_climate))
            walk_time = st.selectbox("Daily walk & play time", ["30 mins", "45–60 mins", "1.5+ hours"])
        notes = st.text_input("Anything else? (optional)", placeholder="e.g., kids at home, low shedding preferred")
        submitted = st.form_submit_button("Find My Best Matches 🐾", use_container_width=True)

    if submitted:
        prompt = (
            f"Recommend 2–3 suitable dog breeds or Indie/shelter rescue matches for:\n"
            f"- Home: {home}\n- Climate: {climate}\n- Experience: {experience}\n"
            f"- Daily walk/play time: {walk_time}\n- Extra notes: {notes or 'None'}"
        )
        with st.spinner("Matching breeds for your lifestyle... 🐕"):
            role_results["breed"] = _call_agent(
                prompt,
                tool_label="Breed Matcher",
                length_mode="medium",
            )

    if "breed" in role_results:
        res = role_results["breed"]
        _render_result_card(res)
        matched_breeds = _find_mentioned_breeds(res, max_breeds=3)
        if matched_breeds:
            st.caption("Matched breed picture references")
            m_cols = st.columns(len(matched_breeds), gap="small")
            for col, b_label in zip(m_cols, matched_breeds):
                b_photos = _fetch_breed_photos(b_label, count=1)
                with col:
                    if b_photos:
                        st.image(b_photos[0], caption=b_label, use_container_width=True)
        st.download_button(
            "📥 Download Breed Match (.txt)",
            data=_build_notes_txt("Breed Match", res),
            file_name="pawguide_breed_match.txt",
            mime="text/plain",
        )


def render_checklist_tool():
    role = st.session_state["parent_role"]
    prof = st.session_state["user_profile"].get("new", {})
    role_results = _get_role_results(role)
    saved_home = prof.get("Home", "")
    default_home_idx = 1 if "House" in saved_home else 0

    st.markdown("### 📋 First-Week Prep")
    st.caption("Get a simple, step-by-step home & supply checklist.")

    with st.form("checklist_form"):
        c1, c2 = st.columns(2)
        with c1:
            age = st.selectbox("Who are you bringing home?", ["Puppy (2–6 months)", "Young / Adult Dog", "Senior Dog"])
            home = st.selectbox("Your home", ["Apartment", "Independent House"], index=default_home_idx)
        with c2:
            source = st.selectbox("Where are you getting them?", ["Indie / Shelter Rescue", "Breeder / Rehoming"])
        submitted = st.form_submit_button("Create My Checklist 📋", use_container_width=True)

    if submitted:
        prompt = (
            f"Create a clear, beginner-friendly Adoption & First-Week Checklist for:\n"
            f"- Dog age: {age}\n- Home: {home}\n- Source: {source}\n"
            f"Include essential supplies, home safety checks, and first 72-hour tips."
        )
        with st.spinner("Building your first-week checklist... 🏡"):
            role_results["checklist"] = _call_agent(
                prompt,
                tool_label="Adoption & First-Week Checklist",
                length_mode="detailed",
            )

    if "checklist" in role_results:
        res = role_results["checklist"]
        _render_result_card(res)
        st.download_button(
            "📥 Download Checklist (.txt)",
            data=_build_notes_txt("First-Week Checklist", res),
            file_name="pawguide_checklist.txt",
            mime="text/plain",
        )


def render_cost_tool():
    role = st.session_state["parent_role"]
    role_results = _get_role_results(role)
    st.markdown("### 💰 Cost & Lifestyle Guide")
    st.caption("See what to expect for monthly care and daily time.")
    prof_location = st.session_state["user_profile"].get("new", {}).get("Location", "")

    with st.form("cost_form"):
        c1, c2 = st.columns(2)
        with c1:
            size = st.selectbox("Dog size", ["Small (under 10 kg)", "Medium (10–25 kg)", "Large (25+ kg)"])
            schedule = st.selectbox("Your daily schedule", ["Work from Home", "Part-Time Out", "Full-Time Office"])
        with c2:
            care_style = st.selectbox("Care style", ["Essential & Practical", "Balanced", "Premium"])
            region = st.text_input(
                "City & Country (optional)",
                value=prof_location,
                placeholder="e.g., Bhubaneswar, India or London, UK",
            )
        submitted = st.form_submit_button("Estimate Costs & Routine 💰", use_container_width=True)

    if submitted:
        prompt = (
            f"Provide a clear Cost & Lifestyle breakdown for:\n"
            f"- Dog size: {size}\n- Daily schedule: {schedule}\n"
            f"- Care style: {care_style}\n- Location: {region or 'General'}"
        )
        with st.spinner("Calculating care & lifestyle guide... 💰"):
            role_results["cost"] = _call_agent(
                prompt,
                tool_label="Cost & Lifestyle Estimator",
                length_mode="medium",
            )

    if "cost" in role_results:
        res = role_results["cost"]
        _render_result_card(res)
        st.download_button(
            "📥 Download Cost Guide (.txt)",
            data=_build_notes_txt("Cost & Lifestyle Guide", res),
            file_name="pawguide_cost_guide.txt",
            mime="text/plain",
        )


def render_food_tool():
    role = st.session_state["parent_role"]
    prof = st.session_state["user_profile"].get("current", {})
    role_results = _get_role_results(role)
    has_prof = _has_saved_profile("current")
    size_opts = ["Small", "Medium", "Large"]
    saved_size = prof.get("Size", "Medium")
    size_idx = size_opts.index(saved_size) if saved_size in size_opts else 1

    st.markdown("### 🍖 Food Safety Check")
    st.caption("Check whether a food, fruit, or treat is safe or dangerous for dogs.")

    if has_prof:
        st.markdown(
            f'<div class="saved-profile-pill">🐶 Checking for {prof.get("Dog Name", "your dog")} '
            f'({prof.get("Dog Breed", "Dog")} • {prof.get("Life Stage", "Adult")} • {saved_size})</div>',
            unsafe_allow_html=True,
        )

    with st.form("food_form"):
        food_item = st.text_input("What food or ingredient?", placeholder="e.g., grapes, dark chocolate, curd, apple")
        c1, c2 = st.columns(2)
        with c1:
            eaten = st.radio("Has your dog already eaten it?", ["No, just checking", "Yes, already ate it"], horizontal=True)
        with c2:
            if has_prof:
                size = saved_size
                st.selectbox("Dog size (from profile)", size_opts, index=size_idx, disabled=True)
            else:
                size = st.selectbox("Dog size", size_opts, index=size_idx)
        submitted = st.form_submit_button("Check Food Safety 🍖", use_container_width=True)

    if submitted:
        if not food_item.strip():
            st.warning("Please type a food or ingredient first.")
        else:
            prompt = (
                f"Check canine food safety for: {food_item.strip()}\n"
                f"- Already eaten: {eaten}\n- Dog size: {size}\n"
                f"Classify clearly as Safe in Moderation, Use Caution, or Toxic/Dangerous, and give safe next steps."
            )
            with st.spinner("Checking food safety... 🍖"):
                role_results["food"] = _call_agent(
                    prompt,
                    tool_label="Food Safety",
                    length_mode="short",
                )

    if "food" in role_results:
        res = role_results["food"]
        _render_result_card(res)
        st.download_button(
            "📥 Download Food Safety Note (.txt)",
            data=_build_notes_txt("Food Safety Check", res),
            file_name="pawguide_food_safety.txt",
            mime="text/plain",
        )


def render_symptom_tool():
    role = st.session_state["parent_role"]
    prof = st.session_state["user_profile"].get("current", {})
    role_results = _get_role_results(role)
    has_prof = _has_saved_profile("current")

    st.markdown("### 🩺 Symptom Check")
    st.markdown(
        """
        <div class="vet-alert">
            <strong>⚠️ Urgent Red Flags:</strong> Repeated vomiting, bloody stool, collapse, trouble breathing,
            pale/blue gums, bloated belly, or seizures need an <strong>immediate vet visit</strong>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    age_opts = ["Puppy", "Adult", "Senior"]
    saved_age = prof.get("Life Stage", "Adult")
    saved_breed = prof.get("Dog Breed", "Dog")
    saved_size = prof.get("Size", "Medium")
    dog_name = prof.get("Dog Name", "your dog")

    if has_prof:
        st.markdown(
            f'<div class="saved-profile-pill">🐶 Using saved profile for <strong>{dog_name}</strong>: '
            f'{saved_breed} • {saved_age} • {saved_size}</div>',
            unsafe_allow_html=True,
        )

    with st.form("symptom_form"):
        symptoms = st.text_area(
            "What are you noticing?",
            placeholder="e.g., Vomited twice since morning, refusing food, seems tired",
            height=105,
        )
        if has_prof:
            age = saved_age
            breed_note = saved_breed
            duration = st.selectbox("How long has this been happening?", ["Just started", "Few hours", "1–2 days", "3+ days"])
        else:
            c1, c2, c3 = st.columns(3)
            with c1:
                age = st.selectbox("Dog's age", age_opts)
            with c2:
                breed_note = st.text_input("Breed (optional)", placeholder="e.g., Indie, Pug")
            with c3:
                duration = st.selectbox("How long?", ["Just started", "Few hours", "1–2 days", "3+ days"])

        submitted = st.form_submit_button("Check Urgency 🩺", use_container_width=True)

    if submitted:
        if not symptoms.strip():
            st.warning("Please describe the symptoms first.")
        else:
            prompt = (
                f"Perform a canine symptom triage (no diagnosis or drug dosages):\n"
                f"- Dog: {dog_name} ({breed_note or 'Dog'}, {age}, {saved_size})\n"
                f"- Symptoms: {symptoms.strip()}\n- Duration: {duration}\n"
                f"Group urgency clearly into Emergency, Prompt Vet Visit Today, or Monitor Closely."
            )
            with st.spinner("Reviewing symptoms... 🩺"):
                role_results["symptom"] = _call_agent(
                    prompt,
                    tool_label="Symptom Triage",
                    length_mode="medium",
                )

    if "symptom" in role_results:
        res = role_results["symptom"]
        _render_result_card(res)
        st.download_button(
            "📥 Download Symptom Note (.txt)",
            data=_build_notes_txt("Symptom Triage", res),
            file_name="pawguide_symptom_check.txt",
            mime="text/plain",
        )


def render_care_tool():
    role = st.session_state["parent_role"]
    prof = st.session_state["user_profile"].get("current", {})
    role_care_chat = _get_role_care_chat(role)
    has_prof = _has_saved_profile("current")
    name = prof.get("Name", "Friend")
    dog_name = prof.get("Dog Name", "your dog")
    saved_breed = (prof.get("Dog Breed") or "").strip()

    age_opts = ["Puppy", "Adult", "Senior"]
    saved_age = prof.get("Life Stage", "Adult")
    age_idx = age_opts.index(saved_age) if saved_age in age_opts else 1

    climate_opts = ["Hot & Humid", "Warm & Dry", "Moderate", "Cold"]
    inferred_climate = _infer_climate_from_location(prof.get("Location", ""))
    climate_idx = climate_opts.index(inferred_climate)

    st.markdown("### ☀️ Daily Care & Training")
    st.caption("Build a routine from quick presets or chat with PawGuide for custom adjustments.")

    if has_prof:
        st.markdown(
            f'<div class="saved-profile-pill">🐶 Tailored for <strong>{dog_name}</strong> '
            f'({saved_breed or "Dog"} • {saved_age} • {prof.get("Location", "Local weather")})</div>',
            unsafe_allow_html=True,
        )
        if saved_breed and saved_breed.lower() != "dog":
            _render_breed_photo_row(saved_breed, count=1, caption_prefix=f"{saved_breed} reference")

    if role_care_chat:
        for msg in role_care_chat:
            _render_chat_message(msg["role"], msg["content"], name)

    with st.form(f"care_form_{role}", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            if has_prof:
                age = saved_age
                climate = st.selectbox("Local weather", climate_opts, index=climate_idx)
            else:
                age = st.selectbox("Dog's age", age_opts, index=age_idx)
                climate = st.selectbox("Local weather", climate_opts, index=climate_idx)
        with c2:
            focus = st.selectbox(
                "Main focus",
                ["Full Daily Routine", "Heat-Safe Walks & Hydration", "Feeding Schedule", "Positive Training Tips"],
            )
        custom_msg = st.text_area(
            "Custom routine question or adjustment (optional)",
            placeholder="e.g., Shift evening walk to 6:30 PM, add 5-min crate settling, or adjust for office days",
            height=85,
        )
        submitted = st.form_submit_button("Build / Update Routine ☀️", use_container_width=True)

    if role_care_chat:
        u1, u2 = st.columns([1.4, 1])
        with u1:
            st.download_button(
                "📥 Download Routine Chat (.txt)",
                data=_build_chat_txt(role_care_chat, "Daily Care & Training Routine"),
                file_name=f"pawguide_daily_care_chat_{role}.txt",
                mime="text/plain",
                use_container_width=True,
                key=f"dl_care_{role}",
            )
        with u2:
            if st.button("🗑️ Clear Routine", use_container_width=True, key=f"clr_care_{role}"):
                st.session_state["care_chat_history"][role] = []
                st.rerun()

    if submitted:
        clean_custom = (custom_msg or "").strip()
        if clean_custom and not role_care_chat:
            prompt = (
                f"Build a practical Daily Care & Training routine for:\n"
                f"- Dog age: {age}\n- Weather: {climate}\n- Main focus: {focus}\n"
                f"- Custom request: {clean_custom}"
            )
            display_user = f"{clean_custom} ({age}, {climate}, {focus})"
            length_mode = "detailed"
        elif clean_custom:
            prompt = (
                f"Update the routine based on this request (context: {age}, {climate}, focus: {focus}):\n"
                f"{clean_custom}"
            )
            display_user = clean_custom
            length_mode = "medium"
        else:
            prompt = (
                f"Create a clear, practical Daily Care & Training guide for:\n"
                f"- Dog age: {age}\n- Weather: {climate}\n- Main focus: {focus}"
            )
            display_user = f"Build a {focus} for a {age} in {climate} weather."
            length_mode = "detailed"

        role_care_chat.append({"role": "user", "content": display_user})
        with st.spinner("Creating your care routine... ☀️"):
            reply = _call_agent(
                prompt,
                tool_label="Daily Care & Training",
                length_mode=length_mode,
                use_history=True,
                history_override=role_care_chat,
            )
        role_care_chat.append({"role": "assistant", "content": reply})
        st.rerun()


def render_tool():
    _render_top_nav(show_back=True, show_edit_profile=True)
    tool = st.session_state["active_tool"]

    tool_map = {
        "ask": render_ask_tool,
        "breed": render_breed_tool,
        "breed_guide": render_breed_guide_tool,
        "checklist": render_checklist_tool,
        "cost": render_cost_tool,
        "food": render_food_tool,
        "symptom": render_symptom_tool,
        "care": render_care_tool,
    }
    handler = tool_map.get(tool)
    if handler:
        handler()
    else:
        render_hub()


# ---------------------------------------------------------
# 12. MAIN ROUTER & FOOTER
# ---------------------------------------------------------
role = st.session_state["parent_role"]
if role is None:
    render_home()
elif not st.session_state["profile_done"].get(role, False):
    render_profile_setup()
elif st.session_state["active_tool"] is None:
    render_hub()
else:
    render_tool()

st.markdown(
    """
    <div class="paw-footer">
        🐾 PawGuide is an AI assistant powered by IBM Granite and can make mistakes.
        Always consult a licensed veterinarian for medical concerns or emergencies.
    </div>
    """,
    unsafe_allow_html=True,
)
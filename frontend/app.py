import os
from urllib.parse import quote

import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components
from streamlit_geolocation import streamlit_geolocation
from PIL import Image

BACKEND_BASE_URL = os.getenv("BACKEND_BASE_URL", "http://127.0.0.1:8001").rstrip("/")
MEDIA_TYPES = ["jpg", "jpeg", "png", "webp", "mp4"]
VIDEO_TYPES = {"mp4"}

# 1. Page Configuration
st.set_page_config(page_title="UrbanPulse AI", page_icon="🏙️", layout="wide", initial_sidebar_state="expanded")

# 2. App styling
st.markdown("""
<style>
    :root {
        --up-ink: #151515;
        --up-muted: #5b6068;
        --up-teal: #151515;
        --up-coral: #c45b3c;
        --up-sky: #fff4ec;
        --up-line: #dedbd7;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(15px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes heroBreath {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }
    @keyframes driftIn {
        from { opacity: 0; transform: translateY(24px) scale(.98); }
        to { opacity: 1; transform: translateY(0) scale(1); }
    }
    .animated-element {
        animation: fadeIn 0.5s ease-out forwards;
    }
    .landing-shell {
        padding: 1.2rem 0 2rem;
        color: var(--up-ink);
        background-image: linear-gradient(rgba(21,21,21,.055) 1px, transparent 1px), linear-gradient(90deg, rgba(21,21,21,.055) 1px, transparent 1px);
        background-size: 32px 32px;
    }
    .landing-hero {
        position: relative;
        overflow: hidden;
        min-height: 430px;
        padding: clamp(2rem, 6vw, 5.5rem);
        border-radius: 22px;
        background: linear-gradient(120deg, #111111 0%, #292929 55%, #a94f36 100%);
        background-size: 180% 180%;
        color: white;
        box-shadow: 0 18px 45px rgba(21, 21, 21, 0.18);
        animation: heroBreath 14s ease-in-out infinite;
    }
    .landing-hero:after {
        content: "";
        position: absolute;
        width: 390px;
        height: 390px;
        right: -90px;
        top: -120px;
        border: 1px solid rgba(255,255,255,.24);
        border-radius: 50%;
        box-shadow: 0 0 0 38px rgba(255,255,255,.07), 0 0 0 76px rgba(255,255,255,.045);
    }
    .landing-kicker {
        position: relative;
        z-index: 1;
        margin-bottom: 1rem;
        color: #ffe0cc;
        font-size: .78rem;
        font-weight: 800;
        letter-spacing: .12em;
        text-transform: uppercase;
    }
    .landing-hero h1 {
        position: relative;
        z-index: 1;
        max-width: 730px;
        margin: 0;
        color: white;
        font-size: clamp(2.6rem, 6vw, 5.4rem);
        line-height: .98;
        letter-spacing: -.04em;
    }
    .landing-hero p {
        position: relative;
        z-index: 1;
        max-width: 650px;
        margin: 1.5rem 0 0;
        color: #f8eee8;
        font-size: 1.08rem;
        line-height: 1.65;
        transition: color .35s ease, transform .35s ease;
    }
    .landing-hero p:hover {
        color: #ffffff;
        transform: translateX(8px);
    }
    .landing-section {
        padding: 4rem 0 1rem;
    }
    .landing-section h2 {
        margin-bottom: .55rem;
        color: var(--up-ink);
        font-size: clamp(1.8rem, 3vw, 2.65rem);
        letter-spacing: -.03em;
        transition: color .35s ease, letter-spacing .35s ease, transform .35s ease;
    }
    .landing-section h2:hover {
        color: var(--up-coral);
        letter-spacing: .01em;
        transform: translateX(6px);
    }
    .landing-section-intro {
        max-width: 690px;
        margin-bottom: 1.7rem;
        color: var(--up-muted);
        font-size: 1.02rem;
        line-height: 1.65;
        transition: color .35s ease, transform .35s ease;
    }
    .landing-section-intro:hover {
        color: var(--up-ink);
        transform: translateX(5px);
    }
    .landing-card {
        height: 100%;
        padding: 1.5rem;
        border: 1px solid var(--up-line);
        border-radius: 12px;
        background: rgba(255,255,255,.74);
        transition: transform .3s cubic-bezier(.2,.8,.2,1), box-shadow .3s ease, border-color .3s ease, background .3s ease;
    }
    .landing-card:hover {
        transform: translateY(-7px) scale(1.015);
        border-color: var(--up-ink);
        box-shadow: 0 14px 30px rgba(21,21,21,.14);
    }
    .landing-card h3 {
        margin: .7rem 0 .4rem;
        color: var(--up-ink);
        font-size: 1.15rem;
    }
    .landing-card p {
        margin: 0;
        color: var(--up-muted);
        line-height: 1.55;
        transition: color .35s ease, transform .35s ease;
    }
    .landing-card:hover p {
        color: var(--up-ink);
        transform: translateX(3px);
    }
    .landing-icon {
        display: inline-grid;
        width: 2.45rem;
        height: 2.45rem;
        place-items: center;
        border-radius: 9px;
        background: var(--up-sky);
        color: var(--up-teal);
        font-size: 1.25rem;
    }
    .landing-step {
        color: var(--up-coral);
        font-size: .78rem;
        font-weight: 800;
        letter-spacing: .1em;
        transition: letter-spacing .35s ease, color .35s ease;
    }
    .landing-card:hover .landing-step {
        color: var(--up-ink);
        letter-spacing: .22em;
    }
    .landing-finale {
        margin-top: 4rem;
        padding: 2.5rem 2rem 3rem;
        border-top: 1px solid var(--up-line);
        text-align: center;
    }
    .landing-finale p {
        color: var(--up-muted);
    }
    .landing-availability {
        display: grid;
        grid-template-columns: 1.25fr .75fr;
        gap: 1.5rem;
        align-items: stretch;
        margin-top: 1.5rem;
    }
    .landing-availability-copy {
        padding: 1.8rem;
        border-left: 4px solid var(--up-coral);
        background: rgba(255,255,255,.72);
    }
    .landing-availability-copy h3 { margin-top: 0; color: var(--up-ink); }
    .landing-availability-copy p { color: var(--up-muted); line-height: 1.6; }
    .landing-availability-copy p { transition: color .35s ease, transform .35s ease; }
    .landing-availability-copy p:hover { color: var(--up-ink); transform: translateX(5px); }
    .landing-metrics {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: .75rem;
    }
    .landing-metric {
        padding: 1.15rem;
        border: 1px solid var(--up-line);
        background: rgba(231,246,247,.75);
        transition: transform .25s ease, background .25s ease, border-color .25s ease;
    }
    .landing-metric:hover {
        transform: translateY(-4px) rotate(-1deg);
        border-color: var(--up-ink);
        background: var(--up-sky);
    }
    .landing-metric strong { display: block; color: var(--up-ink); font-size: 1.55rem; }
    .landing-metric span { color: var(--up-muted); font-size: .85rem; }
    .landing-theme-note {
        margin-top: 2rem;
        color: var(--up-muted);
        font-size: .82rem;
        text-align: center;
    }
    @media (prefers-color-scheme: dark) {
        :root {
            --up-ink: #effcf9;
            --up-muted: #a7c2c0;
            --up-teal: #6fe0d0;
            --up-coral: #ffae73;
            --up-sky: #163536;
            --up-line: #315452;
        }
        .landing-shell {
            background-color: #081c20;
            background-image: radial-gradient(circle at 85% 8%, rgba(76,191,177,.17), transparent 24rem), linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px);
            background-size: auto, 56px 56px;
        }
        .landing-hero {
            min-height: 520px;
            border-radius: 4px;
            background: #102e32;
            border: 1px solid #3b6864;
            box-shadow: 0 24px 80px rgba(0,0,0,.32);
        }
        .landing-hero:after { right: 8%; top: 12%; width: 300px; height: 300px; border-color: rgba(111,224,208,.35); box-shadow: 0 0 0 52px rgba(111,224,208,.06), 0 0 0 104px rgba(111,224,208,.035); }
        .landing-hero h1 { max-width: 590px; font-size: clamp(2.8rem, 6vw, 5.8rem); }
        .landing-hero p { color: #c9efea; }
        .landing-card, .landing-availability-copy { border-radius: 4px; background: rgba(16,46,50,.84); }
        .landing-availability-copy { background: rgba(16,46,50,.84); }
        .landing-metric { border-radius: 4px; background: rgba(22,53,54,.84); }
        .landing-finale { border-top-color: var(--up-line); }
    }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation-duration: .01ms !important;
            animation-iteration-count: 1 !important;
            scroll-behavior: auto !important;
            transition-duration: .01ms !important;
        }
    }
    @media (max-width: 700px) {
        .landing-hero { min-height: 390px; padding: 2rem 1.4rem; }
        .landing-hero:after { right: -190px; }
        .landing-section { padding-top: 2.8rem; }
        .landing-availability { grid-template-columns: 1fr; }
        .landing-metrics { grid-template-columns: repeat(2, 1fr); }
    }
</style>
""", unsafe_allow_html=True)


# --- Core Logic Functions ---
def geocode_manual_address(address: str):
    if not address or not address.strip():
        return None, None
    url = "https://nominatim.openstreetmap.org/search"
    headers = {"User-Agent": "UrbanPulse-AI-Hackathon-Client"}
    params = {"q": address.strip(), "format": "json", "limit": 1}
    try:
        res = requests.get(url, headers=headers, params=params, timeout=5)
        if res.status_code == 200:
            data = res.json()
            if data:
                return float(data[0]["lat"]), float(data[0]["lon"])
    except Exception:
        pass
    return None, None

def fetch_defects():
    try:
        response = requests.get(f"{BACKEND_BASE_URL}/api/geo/defects", timeout=3)
        if response.status_code == 200:
            return response.json().get("defects", [])
    except requests.RequestException:
        pass
    return []

def backend_is_available():
    try:
        return requests.get(f"{BACKEND_BASE_URL}/api/geo/defects", timeout=2).status_code == 200
    except requests.RequestException:
        return False

def render_dynamic_map(lat=None, lon=None, label="Reported Location", height=520):
    if lat is not None and lon is not None:
        leaflet_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
            <style>
                html, body, #map {{ height: 100%; width: 100%; margin: 0; padding: 0; border-radius: 8px; overflow: hidden; }}
            </style>
        </head>
        <body>
            <div id="map"></div>
            <script>
                const map = L.map('map').setView([{lat}, {lon}], 16);
                L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                    attribution: '&copy; OpenStreetMap contributors'
                }}).addTo(map);
                L.marker([{lat}, {lon}]).addTo(map)
                    .bindPopup('<b style="font-family:sans-serif;">{label}</b><br>Lat: {lat:.5f}, Lon: {lon:.5f}')
                    .openPopup();
            </script>
        </body>
        </html>
        """
        components.html(leaflet_html, height=height)
    elif os.path.exists("dispatch_map.html"):
        with open("dispatch_map.html", "r", encoding="utf-8") as map_file:
            components.html(map_file.read(), height=height)
    else:
        st.info("📍 Map Data Unavailable. Dispatch a report to populate the city map.")

def render_preview(media):
    extension = media.name.rsplit(".", 1)[-1].lower()
    if extension in VIDEO_TYPES:
        st.video(media)
        return "video"
    st.image(Image.open(media), caption=media.name, use_container_width=True)
    return "image"

def analyze_uploaded_media(media, latitude, longitude, manual_address, pincode, severity, reporter_phone, reporter_email):
    files = {
        "media": (media.name, media.getvalue(), media.type or "application/octet-stream")
    }
    data = {"severity": severity, "manual_address": manual_address, "pincode": pincode, "reporter_phone": reporter_phone, "reporter_email": reporter_email}
    if latitude is not None and longitude is not None:
        data.update({"latitude": latitude, "longitude": longitude})
    return requests.post(
        f"{BACKEND_BASE_URL}/api/report/analyze",
        files=files,
        data=data,
        timeout=300,
    )

def api_request(method, path, **kwargs):
    try:
        return requests.request(method, f"{BACKEND_BASE_URL}{path}", timeout=10, **kwargs)
    except requests.RequestException as error:
        st.error(f"Backend unavailable: {error}")
        return None


# --- Session Management ---
if "user_role" not in st.session_state:
    st.session_state["user_role"] = None
if "show_landing" not in st.session_state:
    st.session_state["show_landing"] = True


# --- Public Landing Page ---
def render_landing_page():
    st.markdown("""
    <main class="landing-shell animated-element">
        <section class="landing-hero">
            <div class="landing-kicker">UrbanPulse AI / Civic infrastructure intelligence</div>
            <h1>Safer streets start with one clear signal.</h1>
            <p>UrbanPulse AI turns everyday road observations into verified, location-aware action. Citizens report what they see, while municipal teams get the intelligence to respond faster.</p>
        </section>
        <section class="landing-section">
            <h2>From street-level evidence to city-level action.</h2>
            <p class="landing-section-intro">A connected workflow for potholes, structural road defects, and micro-flooding. Every report becomes useful data for the people responsible for keeping the city moving.</p>
        </section>
    </main>
    """, unsafe_allow_html=True)

    feature_columns = st.columns(3, gap="medium")
    feature_cards = [
        ("01", "See the problem", "Upload a photo or video with location details. AI vision identifies road damage and estimates its severity."),
        ("02", "Understand the risk", "Reports are geocoded, compared with nearby complaints, and connected to local infrastructure context."),
        ("03", "Move to resolution", "Authorities review prioritized reports, assign work, and keep a reliable record of progress."),
    ]
    for column, (number, title, description) in zip(feature_columns, feature_cards):
        with column:
            st.markdown(f"<article class='landing-card'><div class='landing-step'>{number}</div><h3>{title}</h3><p>{description}</p></article>", unsafe_allow_html=True)

    st.markdown("""
    <section class="landing-section">
        <h2>One platform, two ways to make an impact.</h2>
        <p class="landing-section-intro">A simple public reporting experience meets a focused operations workspace, so information travels from the road to the response team without getting lost.</p>
    </section>
    """, unsafe_allow_html=True)

    portal_columns = st.columns(2, gap="large")
    portal_cards = [
        ("👤", "For citizens", "Report a road issue in minutes, attach evidence, share your location, and track the complaint as it moves through the response lifecycle."),
        ("🏢", "For authorities", "Review AI-assisted severity scores, see reports on a live map, reduce duplicate work, dispatch contractors, and monitor citywide trends."),
    ]
    for column, (icon, title, description) in zip(portal_columns, portal_cards):
        with column:
            st.markdown(f"<article class='landing-card'><span class='landing-icon'>{icon}</span><h3>{title}</h3><p>{description}</p></article>", unsafe_allow_html=True)

    st.markdown("""
    <section class="landing-section">
        <h2>Built for the places that keep a city moving.</h2>
        <p class="landing-section-intro">UrbanPulse is designed for municipal corporations, ward offices, road agencies, and field contractors. Start with one locality, then expand across every service area your government manages.</p>
        <div class="landing-availability">
            <div class="landing-availability-copy">
                <h3>Designed for local government workflows</h3>
                <p>Local reports are routed with pincode and location intelligence, grouped to prevent duplicate dispatches, and prioritized by severity. Supervisors get a shared operational picture while citizens get a clear way to follow progress.</p>
                <p>Useful anywhere teams manage public roads, drainage-related hazards, and neighborhood infrastructure, from a single ward to a growing city network.</p>
            </div>
            <div class="landing-metrics">
                <div class="landing-metric"><strong>AI</strong><span>Vision-assisted triage</span></div>
                <div class="landing-metric"><strong>GIS</strong><span>Location-aware routing</span></div>
                <div class="landing-metric"><strong>15m</strong><span>Duplicate report radius</span></div>
                <div class="landing-metric"><strong>24/7</strong><span>Citizen reporting channel</span></div>
            </div>
        </div>
    </section>
    """, unsafe_allow_html=True)

    st.markdown("""
    <section class="landing-finale">
        <h2>Ready to make the next report count?</h2>
        <p>Choose your portal and help turn better information into better streets.</p>
    </section>
    """, unsafe_allow_html=True)
    if st.button("Continue to UrbanPulse", type="primary", use_container_width=True, key="enter_platform"):
        st.session_state["show_landing"] = False
        st.rerun()
    st.markdown("<div class='landing-theme-note'>UrbanPulse adapts its visual experience to your device theme.</div>", unsafe_allow_html=True)


if st.session_state["user_role"] is None and st.session_state["show_landing"]:
    render_landing_page()
    st.stop()


# --- Login Screen ---
def render_login_screen():
    st.markdown("<div class='animated-element'>", unsafe_allow_html=True)
    if st.button("← Back to introduction", key="back_to_landing"):
        st.session_state["show_landing"] = True
        st.rerun()
    st.title("Build Safer Streets, Together")
    st.markdown("Select your portal to continue.")
    
    col1, col2 = st.columns(2, gap="large")
    
    with col1:
        with st.container(border=True):
            st.subheader("👤 Citizen Portal")
            st.write("File a road-damage complaint, automatically tag the exact GPS location, and track maintenance progress in real-time.")
            st.write("")
            if st.button("Continue as Citizen", type="primary", use_container_width=True):
                st.session_state["user_role"] = "citizen"
                st.rerun()
            
    with col2:
        with st.container(border=True):
            st.subheader("🏢 Municipal Authority")
            st.write("Sign in with your verified staff account to review AI-analyzed complaints, assign contractors, and manage dispatch routing.")
            with st.form("authority_login_form"):
                identifier = st.text_input("Authority email address")
                submitted = st.form_submit_button("Send OTP", use_container_width=True)
                if submitted:
                    response = api_request("POST", "/api/auth/login", json={"role": "authority", "identifier": identifier})
                    if response is not None and response.status_code == 200:
                        login_result = response.json()
                        if login_result.get("otp_required"):
                            st.session_state["otp_challenge_id"] = login_result["challenge_id"]
                            st.session_state["otp_email"] = login_result["email"]
                            st.session_state["otp_expires_at"] = login_result["expires_at"]
                            if login_result.get("already_sent"):
                                st.info(f"The existing OTP sent to {login_result['email']} is still valid. Use that code.")
                            else:
                                st.info(f"A 6-digit OTP was sent to {login_result['email']}.")
                        else:
                            st.session_state["user_role"] = "authority"
                            st.session_state["staff_session"] = login_result
                            st.rerun()
                    elif response is not None:
                        st.error(response.json().get("detail", "Invalid authority credentials."))
            if st.session_state.get("otp_challenge_id"):
                components.html(
                    f"""
                    <div id="otp-countdown" style="font: 600 18px sans-serif; color: #b45309; margin: 8px 0 12px;">
                        OTP expires in 30:00
                    </div>
                    <script>
                        const target = new Date({st.session_state["otp_expires_at"]!r}).getTime();
                        const display = document.getElementById("otp-countdown");
                        const updateCountdown = () => {{
                            const remaining = Math.max(0, target - Date.now());
                            const minutes = Math.floor(remaining / 60000);
                            const seconds = Math.floor((remaining % 60000) / 1000);
                            display.textContent = remaining > 0
                                ? `OTP expires in ${{minutes}}:${{String(seconds).padStart(2, "0")}}`
                                : "OTP expired. Request a new code.";
                        }};
                        updateCountdown();
                        setInterval(updateCountdown, 1000);
                    </script>
                    """,
                    height=48,
                )
                with st.form("authority_otp_form"):
                    st.caption(f"Enter the OTP sent to {st.session_state['otp_email']}")
                    otp = st.text_input("One-time password", max_chars=6, placeholder="123456")
                    if st.form_submit_button("Verify OTP", type="primary", use_container_width=True):
                        response = api_request(
                            "POST", "/api/auth/verify-otp",
                            json={"challenge_id": st.session_state["otp_challenge_id"], "otp": otp},
                        )
                        if response is not None and response.status_code == 200:
                            st.session_state["user_role"] = "authority"
                            st.session_state["staff_session"] = response.json()
                            st.session_state.pop("otp_challenge_id", None)
                            st.session_state.pop("otp_email", None)
                            st.session_state.pop("otp_expires_at", None)
                            st.rerun()
                        elif response is not None:
                            st.error(response.json().get("detail", "Invalid or expired OTP."))
    st.markdown("</div>", unsafe_allow_html=True)


if st.session_state["user_role"] is None:
    render_login_screen()
    st.stop()


# --- Main Application Sidebar ---
defects_list = fetch_defects()

with st.sidebar:
    st.markdown("## 🏙️ UrbanPulse AI")
    role_label = "Citizen Workspace" if st.session_state["user_role"] == "citizen" else "Authority Workspace"
    st.caption(role_label)
    st.divider()
    
    if st.session_state["user_role"] == "citizen":
        pages = ["New Report", "Track Complaint"]
    else:
        pages = ["Dashboard", "Reports", "Map View", "Work Orders", "Analytics"]
        
    page = st.radio("Navigation", pages, index=0, label_visibility="collapsed")
    st.divider()
    
    if st.session_state["user_role"] == "authority":
        st.success("✓ Verified Authority")
        
    if backend_is_available():
        st.info("🟢 API Connected")
    else:
        st.error("🔴 API Offline")
    
    if st.button("Sign Out", use_container_width=True):
        st.session_state.pop("staff_session", None)
        st.session_state["user_role"] = None
        st.rerun()


# --- Workspace Router ---
if page == "New Report":
    st.markdown("<div class='animated-element'>", unsafe_allow_html=True)
    st.title("Report Infrastructure Damage")
    st.write("Upload evidence and location details. The AI will analyze the severity instantly.")
    
    report_column, map_column = st.columns([1.1, 0.9], gap="large")

    with report_column:
        with st.container(border=True):
            st.subheader("📸 1. Upload Evidence")
            uploaded_media = st.file_uploader("Select a clear photo or short MP4 video of the defect.", type=MEDIA_TYPES)
            if uploaded_media is not None:
                render_preview(uploaded_media)

        with st.container(border=True):
            st.subheader("📍 2. Location & Contact Details")
            st.write("Grant GPS access for precise tagging, or type the address below.")
            
            location = streamlit_geolocation()
            latitude = location.get("latitude") if location else None
            longitude = location.get("longitude") if location else None

            active_lat, active_lon = latitude, longitude

            if latitude is not None and longitude is not None:
                st.success(f"GPS Locked: {latitude:.6f}, {longitude:.6f}")
                manual_address = st.text_area("Detailed Address / Landmark (Optional)", height=70)
            else:
                manual_address = st.text_area("Full Street Address", value="4th Cross Road, Koramangala 3rd Block, Bangalore, Karnataka 560034, India", height=100)
                if manual_address.strip():
                    geo_lat, geo_lon = geocode_manual_address(manual_address)
                    if geo_lat and geo_lon:
                        active_lat, active_lon = geo_lat, geo_lon
            
            pincode = st.text_input("Enter Area Pincode / Postcode", max_chars=8, placeholder="e.g. 560034 or SW1A 1AA", help="Used to route to the correct municipal ward.")
            reporter_phone = st.text_input("Enter your phone number", placeholder="e.g. +91 9876543210")
            reporter_email = st.text_input("Enter your email address", placeholder="you@example.com")
            severity = st.selectbox("Select Severity", ["High", "Medium", "Low"])
            
            if pincode.strip() and len(pincode.strip()) <= 8:
                jurisdiction = api_request("GET", f"/api/pincodes/{pincode.strip()}")
                if jurisdiction is not None and jurisdiction.status_code == 200:
                    authority = jurisdiction.json()
                    st.success(f"🏛️ Routing to: {authority['authority_name']} | {authority['department']} | Ward {authority['ward_number']}")
                elif jurisdiction is not None and jurisdiction.status_code == 404:
                    st.warning("No active authority mapped to this pincode yet.")

        if st.button("🚀 Analyze & Submit Report", type="primary", use_container_width=True):
            if uploaded_media is None:
                st.error("Please upload a photo or video first.")
            elif active_lat is None and not manual_address.strip():
                st.error("Please provide an address or grant GPS permissions.")
            else:
                with st.spinner("🤖 AI is analyzing the media and evaluating flood risks..."):
                    try:
                        if not pincode.strip() or len(pincode.strip()) > 8:
                            st.error("A valid pincode or postcode is required.")
                            response = None
                        elif not reporter_phone.strip():
                            st.error("A phone number is required to track the status.")
                            response = None
                        elif "@" not in reporter_email or "." not in reporter_email.rsplit("@", 1)[-1]:
                            st.error("A valid email address is required.")
                            response = None
                        else:
                            response = analyze_uploaded_media(uploaded_media, active_lat, active_lon, manual_address, pincode, severity, reporter_phone, reporter_email)
                        
                        if response is not None and response.status_code == 200:
                            analysis_result = response.json()
                            st.session_state["analysis"] = analysis_result
                            complaint = analysis_result.get("complaint", {})
                            if complaint.get("id") is not None:
                                st.session_state["last_complaint_id"] = complaint["id"]
                                st.session_state["last_reporter_phone"] = reporter_phone.strip()
                            requests.get(f"{BACKEND_BASE_URL}/api/geo/map", timeout=5)
                            st.rerun()
                        elif response is not None:
                            st.error(response.json().get("detail", "The backend could not analyze this media."))
                    except requests.RequestException as error:
                        st.error(f"Backend unavailable: {error}")

        # Post-analysis Display
        analysis = st.session_state.get("analysis")
        if analysis:
            st.divider()
            if analysis.get("status") == "NO_DEFECT_DETECTED":
                st.info("ℹ️ " + analysis.get("message", "No defect was confirmed."))
            elif analysis.get("status") == "ALREADY_REGISTERED":
                complaint = analysis.get("complaint", {})
                st.warning(f"This complaint is already registered. Track ID: {complaint.get('id', 'Unavailable')}")
            else:
                vision = analysis.get("vision", {})
                st.success(f"✅ AI Analysis Complete: {vision.get('defect_type', 'Road Defect')}")
                annotated_image = requests.get(f"{BACKEND_BASE_URL}/api/analysis/annotated-image", timeout=10)
                if annotated_image.status_code == 200:
                    st.image(annotated_image.content, caption="AI pothole detection bounding box", use_container_width=True)
                st.write(f"**Address:** {analysis.get('address')}")
                st.write(f"**Flood Risk Profile:** {'⚠️ HIGH RISK' if analysis.get('is_flood_prone') else '🟢 Normal'}")
                
                ecol1, ecol2 = st.columns(2)
                ecol1.metric("Calculated Severity", vision.get("severity_level") or "Unavailable")
                depth = vision.get("estimated_depth_cm")
                ecol2.metric("Estimated Depth", f"~{depth} cm" if depth is not None else "Unavailable")
                
                complaint = analysis.get("complaint", {})
                if complaint.get("id") is not None:
                    st.success(f"🎫 **Complaint successfully registered!** Your Tracking ID is: **#{complaint['id']}**")
                    components.html(
                        f"""<div style='display:flex;align-items:center;gap:8px;font-family:sans-serif;color:#f8fafc'>
                        <strong style='font-size:13px;color:#f8fafc'>Tracking ID</strong>
                        <code id='tracking-id' style='font-size:13px;color:#f8fafc;background:transparent'>{complaint['id']}</code>
                        <button onclick=\"navigator.clipboard.writeText(document.getElementById('tracking-id').innerText)\" title='Copy tracking ID' style='border:1px solid #94a3b8;background:#f8fafc;color:#0f172a;border-radius:4px;cursor:pointer;font-size:16px;line-height:1;padding:4px 7px'>📋</button>
                        </div>""",
                        height=35,
                    )
                email = analysis.get("email", {})
                if email.get("gmail_url"):
                    st.link_button("📧 Send mail to UrbanPulse Authority", email["gmail_url"], use_container_width=True)

    with map_column:
        st.subheader("🗺️ Live Dispatch Map")
        render_dynamic_map(lat=active_lat, lon=active_lon, label=manual_address or "Selected Location")
        st.markdown("</div>", unsafe_allow_html=True)


elif page == "Track Complaint":
    st.markdown("<div class='animated-element'>", unsafe_allow_html=True)
    st.title("Track Your Complaint")
    st.write("Enter your Tracking ID to view live status updates.")
    
    with st.container(border=True):
        id_column, phone_column = st.columns([1, 1])
        complaint_id = id_column.text_input("Tracking ID", value=st.session_state.get("last_complaint_id", ""), placeholder="CMP-2026-00002")
        reporter_phone = phone_column.text_input("Phone Number", value=st.session_state.get("last_reporter_phone", ""), placeholder="+91 9876543210")
        
        if st.button("🔍 Check Status", type="primary"):
            response = api_request("GET", f"/api/complaints/{quote(complaint_id.strip())}", params={"reporter_phone": reporter_phone})
            if response is not None and response.status_code == 200:
                complaint = response.json()
                status_labels = {
                    "PENDING_VERIFICATION": ("REPORTED", "#dc2626"),
                    "IN_PROGRESS": ("WORKING", "#ca8a04"),
                    "ASSIGNED_TO_CONTRACTOR": ("WORKING", "#ca8a04"),
                    "RESOLVED": ("DONE", "#16a34a"),
                }
                label, color = status_labels.get(complaint.get("status"), (complaint.get("status", "UNKNOWN"), "#6b7280"))
                st.markdown(f"<div style='background:{color};color:white;padding:0.75rem 1rem;border-radius:0.5rem;font-weight:700;text-align:center'>STATUS: {label}</div>", unsafe_allow_html=True)
                
                c1, c2, c3 = st.columns(3)
                c1.metric("Severity", complaint["severity_level"])
                c2.metric("Est. Depth", f"~{complaint['estimated_depth_cm']} cm" if complaint["estimated_depth_cm"] is not None else "N/A")
                c3.metric("Location", complaint["address"] or "Unavailable")
            elif response is not None:
                st.error(response.json().get("detail", "Ticket not found or phone number mismatch."))
    st.markdown("</div>", unsafe_allow_html=True)


elif page == "Dashboard":
    st.title("Authority Dashboard")
    st.write("High-level view of urban infrastructure health.")
    
    total = len(defects_list)
    critical = sum(row.get("severity") in ["High", "Critical"] for row in defects_list)
    medium = sum(row.get("severity") == "Medium" for row in defects_list)
    flood = sum(row.get("is_flood_prone") in [1, True, "True"] for row in defects_list)
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Reports", total)
    c2.metric("🔴 Critical Priority", critical)
    c3.metric("🟡 Medium Priority", medium)
    c4.metric("🌊 Flood Hazards", flood)
    
    st.markdown("<br/>", unsafe_allow_html=True)
    render_dynamic_map(height=500)
    
    staff_session = st.session_state.get("staff_session")
    if staff_session:
        st.divider()
        st.subheader("Action Required: Review Queue")
        headers = {"Authorization": f"Bearer {staff_session['access_token']}"}
        response = api_request("GET", "/api/authority/complaints", headers=headers)
        if response is not None and response.status_code == 200:
            complaints = response.json().get("complaints", [])
            if complaints:
                st.dataframe(pd.DataFrame(complaints), use_container_width=True)
                with st.container(border=True):
                    st.write("**Update Status:**")
                    col_a, col_b = st.columns(2)
                    selected_id = col_a.text_input("Enter Complaint ID", placeholder="CMP-2026-00002")
                    selected_status = col_b.selectbox("Set New Status", ["PENDING_VERIFICATION", "IN_PROGRESS", "RESOLVED"])
                    if st.button("Update System", type="primary"):
                        update = api_request("PATCH", f"/api/authority/complaints/{quote(selected_id.strip())}", headers=headers, json={"status": selected_status})
                        if update is not None and update.status_code == 200:
                            st.success(f"Ticket #{selected_id} updated successfully.")
                            st.rerun()
                        elif update is not None:
                            st.error(update.json().get("detail", "Update failed."))
            else:
                st.info("✅ All caught up! No complaints waiting for review.")


elif page == "Reports":
    st.title("Complaint Ledger")
    st.dataframe(pd.DataFrame(defects_list), use_container_width=True, height=320) if defects_list else st.info("No recorded reports yet.")

elif page == "Map View":
    col1, col2 = st.columns([0.8, 0.2])
    col1.title("Global City Map")
    if col2.button("🔄 Refresh Map Data", use_container_width=True):
        try:
            requests.get(f"{BACKEND_BASE_URL}/api/geo/map", timeout=5)
            st.rerun()
        except requests.RequestException:
            st.warning("The backend is unavailable.")
    render_dynamic_map(height=650)

elif page == "Work Orders":
    st.title("Active Work Orders")
    if defects_list:
        report_frame = pd.DataFrame(defects_list)
        visible_columns = [col for col in ["id", "defect_type", "severity", "status", "reported_at", "address"] if col in report_frame.columns]
        st.dataframe(report_frame[visible_columns], use_container_width=True)
    else:
        st.info("No work orders have been dispatched yet.")

elif page == "Analytics":
    st.title("Intelligence Analytics")
    if defects_list:
        report_frame = pd.DataFrame(defects_list)
        category_column, severity_column = st.columns(2)
        with category_column:
            st.subheader("Defect Distribution")
            if "defect_type" in report_frame:
                st.bar_chart(report_frame["defect_type"].value_counts())
        with severity_column:
            st.subheader("Severity Breakdown")
            if "severity" in report_frame:
                st.bar_chart(report_frame["severity"].value_counts())
    else:
        st.info("Analytics require recorded reports to generate graphs.")

elif page == "Settings":
    st.title("System Preferences")
    with st.container(border=True):
        st.text_input("FastAPI Base URL Endpoint", value=BACKEND_BASE_URL)
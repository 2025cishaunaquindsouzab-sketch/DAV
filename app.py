import html
import uuid
from datetime import datetime, timezone

import pandas as pd
import plotly.express as px
import pydeck as pdk
import streamlit as st
from supabase import Client, create_client

st.set_page_config(
    page_title="CivicPulse Mysuru",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CATEGORIES = [
    "Roads & potholes",
    "Garbage & waste collection",
    "Water supply",
    "Drainage & sewage",
    "Streetlights",
    "Public sanitation",
    "Noise disturbance",
    "Parks & public spaces",
    "Other",
]

CATEGORY_LABELS = {
    "Roads & potholes": "🛣️ Roads & potholes",
    "Garbage & waste collection": "🗑️ Garbage & waste collection",
    "Water supply": "💧 Water supply",
    "Drainage & sewage": "🚰 Drainage & sewage",
    "Streetlights": "💡 Streetlights",
    "Public sanitation": "🧼 Public sanitation",
    "Noise disturbance": "🔊 Noise disturbance",
    "Parks & public spaces": "🌳 Parks & public spaces",
    "Other": "📌 Other",
}

LOCALITIES = [
    "Vijayanagar",
    "Kuvempunagar",
    "Saraswathipuram",
    "Hebbal",
    "Jayalakshmipuram",
    "Bannimantap",
    "Chamundipuram",
    "Nazarbad",
    "Mandi Mohalla",
    "Lakshmipuram",
    "Gokulam",
    "Udayagiri",
    "Hootagalli",
    "Other / Not listed",
]

LOCALITY_COORDS = {
    "Vijayanagar": (12.3335, 76.6152),
    "Kuvempunagar": (12.2886, 76.6288),
    "Saraswathipuram": (12.3016, 76.6331),
    "Hebbal": (12.3565, 76.6122),
    "Jayalakshmipuram": (12.3237, 76.6267),
    "Bannimantap": (12.3326, 76.6540),
    "Chamundipuram": (12.2952, 76.6476),
    "Nazarbad": (12.3082, 76.6634),
    "Mandi Mohalla": (12.3175, 76.6512),
    "Lakshmipuram": (12.3027, 76.6442),
    "Gokulam": (12.3292, 76.6285),
    "Udayagiri": (12.3318, 76.6788),
    "Hootagalli": (12.3560, 76.5880),
}

STATUSES = ["Submitted", "Under Review", "In Progress", "Resolved", "Rejected"]

STATUS_RGBA = {
    "Submitted": [37, 99, 235, 220],
    "Under Review": [217, 119, 6, 220],
    "In Progress": [79, 70, 229, 220],
    "Resolved": [16, 185, 129, 220],
    "Rejected": [220, 38, 38, 220],
}

NAV_PAGES = ["Citizen Portal", "Track Complaint", "Admin Dashboard"]
NAV_LABELS = {
    "Citizen Portal": "🏙️ Citizen Portal",
    "Track Complaint": "🔎 Track Complaint",
    "Admin Dashboard": "🛡️ Admin Dashboard",
}


def inject_3d_light_theme():
    """Injects a realistic 3D light theme with tactile depth, soft shadows, and high-contrast controls."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        :root {
            --bg-main: #eef3fa;
            --bg-surface: #ffffff;
            --text-primary: #0f172a;
            --text-secondary: #475569;
            --accent-blue: #2563eb;
            --accent-indigo: #4f46e5;
            --accent-gold: #d97706;
            --shadow-3d:
                0 20px 40px -15px rgba(15, 23, 42, 0.11),
                0 8px 18px -8px rgba(37, 99, 235, 0.08),
                inset 0 1px 0 rgba(255, 255, 255, 0.95);
            --shadow-3d-hover:
                0 28px 50px -14px rgba(15, 23, 42, 0.16),
                0 12px 24px -8px rgba(37, 99, 235, 0.14),
                inset 0 1px 0 rgba(255, 255, 255, 1);
        }

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            color: var(--text-primary);
        }

        /* Bright sunlit 3D studio background */
        .stApp {
            background:
                radial-gradient(circle at 12% 8%, rgba(59, 130, 246, 0.10) 0%, transparent 40%),
                radial-gradient(circle at 88% 12%, rgba(245, 158, 11, 0.10) 0%, transparent 38%),
                radial-gradient(circle at 50% 95%, rgba(16, 185, 129, 0.07) 0%, transparent 45%),
                linear-gradient(180deg, #f6f9ff 0%, #eaf0f8 100%);
            color: var(--text-primary);
        }

        header[data-testid="stHeader"] {
            background: rgba(246, 249, 255, 0.85) !important;
            backdrop-filter: blur(8px);
            color: #0f172a !important;
        }

        /* High-contrast labels, headings, and alerts */
        h1, h2, h3, h4, h5, h6,
        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p,
        .stCheckbox label p,
        .stRadio label p,
        div[data-testid="stAlert"] p,
        details summary p {
            color: #0f172a !important;
        }
        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p {
            color: #475569 !important;
        }
        input::placeholder,
        textarea::placeholder {
            color: #64748b !important;
            opacity: 1 !important;
        }
        div[data-baseweb="select"] span,
        div[data-baseweb="select"] div,
        ul[role="listbox"] li {
            color: #0f172a !important;
        }
        div[data-baseweb="popover"] > div,
        ul[role="listbox"] {
            background-color: #ffffff !important;
            color: #0f172a !important;
        }

        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 3rem;
            max-width: 1260px;
        }

        /* Top Brand Strip */
        .cp-topbar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.75rem;
            padding: 0.85rem 1.35rem;
            margin-bottom: 0.75rem;
            border-radius: 20px;
            background: linear-gradient(145deg, #ffffff 0%, #f8fbff 100%);
            border: 1px solid rgba(255, 255, 255, 0.95);
            box-shadow: var(--shadow-3d);
        }
        .cp-brand {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }
        .cp-brand-logo {
            width: 40px;
            height: 40px;
            border-radius: 12px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 1.35rem;
            background: linear-gradient(145deg, #eff6ff, #dbeafe);
            box-shadow: 0 4px 10px rgba(37, 99, 235, 0.16), inset 0 1px 0 #fff;
        }
        .cp-brand-title {
            font-size: 1.15rem;
            font-weight: 800;
            color: #0f172a;
            letter-spacing: -0.02em;
        }
        .cp-brand-sub {
            font-size: 0.78rem;
            color: #64748b;
            font-weight: 600;
        }

        /* Sidebar 3D glass panel */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #ffffff 0%, #f3f7fd 100%);
            border-right: 1px solid rgba(148, 163, 184, 0.25);
            box-shadow: 8px 0 30px rgba(15, 23, 42, 0.06);
        }
        section[data-testid="stSidebar"] * {
            color: var(--text-primary);
        }

        /* Segmented Control & Category Pills 3D Styling */
        [data-testid="stSegmentedControl"] div[role="radiogroup"],
        [data-testid="stPills"] div[role="listbox"] {
            gap: 0.45rem;
        }
        [data-testid="stSegmentedControl"] button,
        [data-testid="stPills"] button {
            border-radius: 14px !important;
            border: 1px solid #dbe4f0 !important;
            background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%) !important;
            color: #1e293b !important;
            font-weight: 600 !important;
            box-shadow: 0 3px 8px rgba(15, 23, 42, 0.05), inset 0 1px 0 #fff !important;
            transition: all 0.16s ease !important;
        }
        [data-testid="stSegmentedControl"] button:hover,
        [data-testid="stPills"] button:hover {
            transform: translateY(-1px);
            border-color: #93c5fd !important;
        }
        [data-testid="stSegmentedControl"] button[aria-checked="true"],
        [data-testid="stPills"] button[aria-selected="true"],
        [data-testid="stPills"] button[kind="pillsActive"],
        [data-testid="stSegmentedControl"] button[kind="segmented_controlActive"] {
            background: linear-gradient(180deg, #3b82f6 0%, #2563eb 100%) !important;
            color: #ffffff !important;
            border-color: #1d4ed8 !important;
            box-shadow: 0 6px 14px rgba(37, 99, 235, 0.28), inset 0 1px 0 rgba(255,255,255,0.35) !important;
        }
        [data-testid="stSegmentedControl"] button[aria-checked="true"] p,
        [data-testid="stPills"] button[aria-selected="true"] p,
        [data-testid="stPills"] button[kind="pillsActive"] p,
        [data-testid="stSegmentedControl"] button[kind="segmented_controlActive"] p {
            color: #ffffff !important;
        }

        /* 3D Elevated Form & Expander Containers */
        div[data-testid="stForm"],
        div[data-testid="stExpander"] {
            background: linear-gradient(165deg, #ffffff 0%, #f8fbff 100%);
            border: 1px solid rgba(255, 255, 255, 0.95);
            border-radius: 22px;
            box-shadow: var(--shadow-3d);
            transition: transform 0.28s cubic-bezier(.22,1,.36,1), box-shadow 0.28s ease;
        }
        div[data-testid="stForm"] {
            padding: 1.75rem 2rem;
        }
        div[data-testid="stForm"]:hover {
            box-shadow: var(--shadow-3d-hover);
        }

        /* Tactile 3D Inputs */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea,
        .stNumberInput > div > div > input,
        div[data-baseweb="select"] > div {
            background: #f8fafc !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 12px !important;
            box-shadow:
                inset 0 2px 5px rgba(15, 23, 42, 0.05),
                0 1px 0 rgba(255, 255, 255, 0.9) !important;
            transition: all 0.2s ease !important;
        }
        .stTextInput > div > div > input:focus,
        .stTextArea > div > div > textarea:focus,
        .stNumberInput > div > div > input:focus {
            background: #ffffff !important;
            border-color: #3b82f6 !important;
            box-shadow:
                0 0 0 3px rgba(59, 130, 246, 0.18),
                inset 0 1px 2px rgba(15, 23, 42, 0.03) !important;
        }

        /* Tactile 3D Push Buttons */
        .stButton > button,
        div[data-testid="stFormSubmitButton"] > button,
        .stDownloadButton > button {
            border-radius: 14px !important;
            font-weight: 700 !important;
            letter-spacing: 0.01em;
            padding: 0.65rem 1.4rem !important;
            border: 1px solid rgba(255, 255, 255, 0.35) !important;
            transition: transform 0.14s ease, box-shadow 0.14s ease, filter 0.14s ease !important;
        }

        button[kind="primary"],
        div[data-testid="stFormSubmitButton"] > button[kind="primary"] {
            background: linear-gradient(180deg, #3b82f6 0%, #2563eb 100%) !important;
            color: #ffffff !important;
            box-shadow:
                0 6px 0 #1d4ed8,
                0 14px 24px -6px rgba(37, 99, 235, 0.42),
                inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
        }
        button[kind="primary"]:hover,
        div[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
            transform: translateY(-2px);
            filter: brightness(1.04);
            box-shadow:
                0 8px 0 #1d4ed8,
                0 18px 28px -6px rgba(37, 99, 235, 0.48),
                inset 0 1px 0 rgba(255, 255, 255, 0.45) !important;
        }
        button[kind="primary"]:active,
        div[data-testid="stFormSubmitButton"] > button[kind="primary"]:active {
            transform: translateY(4px) !important;
            box-shadow:
                0 2px 0 #1d4ed8,
                0 6px 12px -4px rgba(37, 99, 235, 0.35) !important;
        }

        button[kind="secondary"],
        .stDownloadButton > button {
            background: linear-gradient(180deg, #ffffff 0%, #f1f5f9 100%) !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            box-shadow:
                0 4px 0 #cbd5e1,
                0 8px 16px -6px rgba(15, 23, 42, 0.12),
                inset 0 1px 0 #ffffff !important;
        }
        button[kind="secondary"]:hover,
        .stDownloadButton > button:hover {
            transform: translateY(-1px);
            background: linear-gradient(180deg, #ffffff 0%, #e2e8f0 100%) !important;
        }
        button[kind="secondary"]:active,
        .stDownloadButton > button:active {
            transform: translateY(3px) !important;
            box-shadow: 0 1px 0 #cbd5e1 !important;
        }

        /* 3D KPI & Feature Cards */
        .cp-card-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap: 1.1rem;
            margin: 0.75rem 0 1.4rem 0;
            perspective: 1200px;
        }
        .cp-3d-card {
            background: linear-gradient(155deg, #ffffff 0%, #f5f9ff 100%);
            border: 1px solid rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            padding: 1.25rem 1.35rem;
            box-shadow: var(--shadow-3d);
            transform-style: preserve-3d;
            transition: transform 0.28s cubic-bezier(.22,1,.36,1), box-shadow 0.28s ease;
            position: relative;
            overflow: hidden;
        }
        .cp-3d-card::after {
            content: "";
            position: absolute;
            top: 0; left: 0; right: 0;
            height: 4px;
            background: var(--card-accent, linear-gradient(90deg, #3b82f6, #6366f1));
        }
        .cp-3d-card:hover {
            transform: translateY(-6px) rotateX(3deg) rotateY(-2deg);
            box-shadow: var(--shadow-3d-hover);
        }
        .cp-card-icon {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 42px;
            height: 42px;
            border-radius: 13px;
            background: linear-gradient(145deg, #eff6ff, #dbeafe);
            box-shadow: 0 4px 10px rgba(37, 99, 235, 0.14), inset 0 1px 0 #fff;
            font-size: 1.25rem;
            margin-bottom: 0.65rem;
        }
        .cp-card-label {
            font-size: 0.8rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #64748b;
            margin-bottom: 0.25rem;
        }
        .cp-card-value {
            font-size: 1.65rem;
            font-weight: 800;
            color: #0f172a;
            line-height: 1.15;
            word-break: break-word;
        }
        .cp-card-sub {
            font-size: 0.82rem;
            color: #475569;
            margin-top: 0.35rem;
        }

        /* 3D Receipt Ticket on Submission */
        .cp-ticket {
            background: linear-gradient(145deg, #ffffff 0%, #f0fdf4 100%);
            border: 1px solid #bbf7d0;
            border-radius: 22px;
            padding: 1.5rem 1.8rem;
            margin: 1rem 0;
            box-shadow:
                0 20px 40px -12px rgba(22, 163, 74, 0.18),
                inset 0 1px 0 #ffffff;
        }
        .cp-ticket-ref {
            display: inline-block;
            margin-top: 0.5rem;
            padding: 0.45rem 1rem;
            border-radius: 12px;
            background: #ffffff;
            border: 1px solid #86efac;
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: 1.25rem;
            font-weight: 800;
            color: #15803d;
            box-shadow: 0 4px 10px rgba(22, 163, 74, 0.10);
        }

        /* 3D Tabs */
        div[data-baseweb="tab-list"] {
            gap: 0.6rem;
            background: rgba(255, 255, 255, 0.72);
            padding: 0.45rem;
            border-radius: 16px;
            border: 1px solid rgba(255, 255, 255, 0.95);
            box-shadow: inset 0 2px 5px rgba(15, 23, 42, 0.05);
        }
        button[data-baseweb="tab"] {
            border-radius: 12px !important;
            font-weight: 600 !important;
            color: #475569 !important;
            padding: 0.5rem 1.1rem !important;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            background: #ffffff !important;
            color: #1d4ed8 !important;
            box-shadow: 0 6px 14px rgba(15, 23, 42, 0.08), inset 0 1px 0 #fff !important;
        }

        /* Chart & Dataframe 3D Containers */
        div[data-testid="stPlotlyChart"],
        div[data-testid="stDataFrame"],
        div[data-testid="stDeckGlJsonChart"] {
            background: #ffffff;
            border-radius: 20px;
            padding: 0.75rem;
            border: 1px solid rgba(255, 255, 255, 0.95);
            box-shadow: var(--shadow-3d);
        }

        .cp-badge-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            padding: 0.35rem 0.9rem;
            border-radius: 999px;
            background: linear-gradient(145deg, #ffffff, #eff6ff);
            border: 1px solid #bfdbfe;
            color: #1d4ed8;
            font-size: 0.78rem;
            font-weight: 700;
            box-shadow: 0 4px 10px rgba(37, 99, 235, 0.10);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_3d_hero(mode: str = "citizen"):
    """Renders an interactive 3D isometric Mysuru Civic Hub canvas in a bright light theme."""
    if mode == "citizen":
        badge = "CITIZEN 3D PORTAL · MYSURU"
        headline = "Interactive CivicPulse Mysuru"
        sub = "Drag or move your cursor to orbit the 3D Mysuru civic model. Click any glowing beacon to inspect issue types."
    elif mode == "tracker":
        badge = "LIVE TRACKER · MYSURU"
        headline = "Real-Time Complaint Status"
        sub = "Track your CPM reference ticket through review, field dispatch, and final resolution."
    else:
        badge = "ADMIN 3D COMMAND CENTER · MYSURU"
        headline = "CivicPulse Analytics & Dispatch"
        sub = "Monitor live civic hotspots in 3D, inspect citizen reports, and update resolution status."

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8" />
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        background: transparent;
        overflow: hidden;
      }}
      .hero-shell {{
        position: relative;
        width: 100%;
        height: 270px;
        border-radius: 24px;
        background: linear-gradient(135deg, #ffffff 0%, #eff6ff 55%, #fefce8 100%);
        border: 1px solid rgba(255, 255, 255, 0.95);
        box-shadow:
          0 22px 45px -16px rgba(15, 23, 42, 0.14),
          0 8px 20px -8px rgba(37, 99, 235, 0.10),
          inset 0 1px 0 rgba(255, 255, 255, 1);
        overflow: hidden;
        display: flex;
        align-items: center;
      }}
      canvas {{
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        cursor: grab;
      }}
      canvas:active {{ cursor: grabbing; }}
      .overlay {{
        position: relative;
        z-index: 2;
        max-width: 50%;
        margin-left: 1.5rem;
        padding: 1.3rem 1.5rem;
        border-radius: 18px;
        background: rgba(255, 255, 255, 0.78);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.92);
        box-shadow: 0 10px 25px rgba(15, 23, 42, 0.06);
        pointer-events: none;
      }}
      .pill {{
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 5px 12px;
        border-radius: 999px;
        background: #ffffff;
        border: 1px solid #bfdbfe;
        color: #1d4ed8;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.08em;
        box-shadow: 0 4px 10px rgba(37, 99, 235, 0.10);
        margin-bottom: 10px;
      }}
      .dot {{
        width: 8px; height: 8px; border-radius: 50%;
        background: #22c55e;
        box-shadow: 0 0 0 4px rgba(34, 197, 94, 0.2);
      }}
      h1 {{
        font-size: 25px;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.15;
        margin-bottom: 6px;
        letter-spacing: -0.02em;
      }}
      p {{
        font-size: 13px;
        line-height: 1.45;
        color: #475569;
      }}
      .tooltip {{
        position: absolute;
        z-index: 3;
        right: 18px;
        bottom: 16px;
        padding: 9px 14px;
        border-radius: 14px;
        background: rgba(255, 255, 255, 0.94);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 1);
        box-shadow: 0 12px 26px rgba(15, 23, 42, 0.12);
        font-size: 12px;
        color: #0f172a;
        pointer-events: none;
      }}
      .tooltip strong {{ color: #2563eb; }}
      @media (max-width: 720px) {{
        .overlay {{ max-width: calc(100% - 2rem); margin: 0 1rem; padding: 1rem; }}
        h1 {{ font-size: 19px; }}
      }}
    </style>
    </head>
    <body>
      <div class="hero-shell">
        <canvas id="scene"></canvas>
        <div class="overlay">
          <div class="pill"><span class="dot"></span>{badge}</div>
          <h1>{headline}</h1>
          <p>{sub}</p>
        </div>
        <div class="tooltip" id="tip">
          <strong>3D Mysuru Hub</strong> · Drag to rotate · Click a beacon
        </div>
      </div>

      <script>
        const canvas = document.getElementById('scene');
        const ctx = canvas.getContext('2d');
        const tip = document.getElementById('tip');

        let w = 0, h = 0, dpr = window.devicePixelRatio || 1;
        function resize() {{
          const rect = canvas.parentElement.getBoundingClientRect();
          w = rect.width;
          h = rect.height;
          canvas.width = w * dpr;
          canvas.height = h * dpr;
          ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        }}
        resize();
        window.addEventListener('resize', resize);

        let yaw = -0.62;
        let pitch = 0.56;
        let targetYaw = yaw;
        let targetPitch = pitch;
        let dragging = false;
        let lastX = 0, lastY = 0;
        let mouseX = -999, mouseY = -999;

        canvas.addEventListener('mousedown', (e) => {{
          dragging = true;
          lastX = e.clientX;
          lastY = e.clientY;
        }});
        window.addEventListener('mouseup', () => {{ dragging = false; }});
        window.addEventListener('mousemove', (e) => {{
          const rect = canvas.getBoundingClientRect();
          mouseX = e.clientX - rect.left;
          mouseY = e.clientY - rect.top;
          if (dragging) {{
            targetYaw += (e.clientX - lastX) * 0.008;
            targetPitch = Math.max(0.28, Math.min(0.95, targetPitch + (e.clientY - lastY) * 0.006));
            lastX = e.clientX;
            lastY = e.clientY;
          }}
        }});

        function project(x, y, z) {{
          const cy = Math.cos(yaw), sy = Math.sin(yaw);
          const cp = Math.cos(pitch), sp = Math.sin(pitch);

          const x1 = x * cy - z * sy;
          const z1 = x * sy + z * cy;
          const y2 = y * cp - z1 * sp;
          const z2 = y * sp + z1 * cp;

          const fov = 560;
          const dist = 540 + z2;
          const scale = fov / Math.max(120, dist);
          const cx = w * 0.74;
          const cyScreen = h * 0.56;
          return {{
            x: cx + x1 * scale,
            y: cyScreen - y2 * scale,
            z: z2,
            scale
          }};
        }}

        const buildings = [
          {{ x: 0, z: 0, w: 68, d: 68, h: 78, top: '#fef3c7', left: '#fde68a', right: '#f59e0b', dome: true }},
          {{ x: -105, z: -45, w: 46, d: 46, h: 52, top: '#ffffff', left: '#e2e8f0', right: '#cbd5e1' }},
          {{ x: 105, z: -55, w: 48, d: 42, h: 64, top: '#ffffff', left: '#dbeafe', right: '#93c5fd' }},
          {{ x: -95, z: 78, w: 50, d: 44, h: 42, top: '#ffffff', left: '#e0e7ff', right: '#a5b4fc' }},
          {{ x: 96, z: 75, w: 46, d: 48, h: 56, top: '#ffffff', left: '#d1fae5', right: '#6ee7b7' }},
          {{ x: 0, z: -115, w: 54, d: 38, h: 46, top: '#ffffff', left: '#f1f5f9', right: '#cbd5e1' }},
          {{ x: 0, z: 112, w: 52, d: 38, h: 38, top: '#ffffff', left: '#fef9c3', right: '#fde047' }},
        ];

        const beacons = [
          {{ x: -105, y: 66, z: -45, color: '#2563eb', label: 'Vijayanagar · Roads & Potholes' }},
          {{ x: 105, y: 78, z: -55, color: '#16a34a', label: 'Nazarbad · Parks & Spaces' }},
          {{ x: -95, y: 56, z: 78, color: '#d97706', label: 'Kuvempunagar · Streetlights' }},
          {{ x: 96, y: 70, z: 75, color: '#0891b2', label: 'Gokulam · Water Supply' }},
          {{ x: 0, y: 98, z: 0, color: '#dc2626', label: 'Central Mysuru · Civic Hub' }},
        ];

        let projectedBeacons = [];
        canvas.addEventListener('click', () => {{
          for (const b of projectedBeacons) {{
            const dx = mouseX - b.sx;
            const dy = mouseY - b.sy;
            if (dx * dx + dy * dy < 320) {{
              tip.innerHTML = '<strong>Selected Beacon:</strong> ' + b.label;
              return;
            }}
          }}
        }});

        function drawPoly(pts, fill, stroke) {{
          ctx.beginPath();
          ctx.moveTo(pts[0].x, pts[0].y);
          for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i].x, pts[i].y);
          ctx.closePath();
          ctx.fillStyle = fill;
          ctx.fill();
          if (stroke) {{
            ctx.strokeStyle = stroke;
            ctx.lineWidth = 1;
            ctx.stroke();
          }}
        }}

        function drawBox(b) {{
          const hw = b.w / 2, hd = b.d / 2;
          const base = [
            project(b.x - hw, 0, b.z - hd),
            project(b.x + hw, 0, b.z - hd),
            project(b.x + hw, 0, b.z + hd),
            project(b.x - hw, 0, b.z + hd),
          ];
          const top = [
            project(b.x - hw, b.h, b.z - hd),
            project(b.x + hw, b.h, b.z - hd),
            project(b.x + hw, b.h, b.z + hd),
            project(b.x - hw, b.h, b.z + hd),
          ];

          const faces = [
            {{ pts: [base[0], base[1], top[1], top[0]], color: b.left, z: (base[0].z + base[1].z) / 2 }},
            {{ pts: [base[1], base[2], top[2], top[1]], color: b.right, z: (base[1].z + base[2].z) / 2 }},
            {{ pts: [base[2], base[3], top[3], top[2]], color: b.left, z: (base[2].z + base[3].z) / 2 }},
            {{ pts: [base[3], base[0], top[0], top[3]], color: b.right, z: (base[3].z + base[0].z) / 2 }},
          ].sort((a, c) => c.z - a.z);

          for (const f of faces) {{
            drawPoly(f.pts, f.color, 'rgba(15,23,42,0.06)');
          }}
          drawPoly(top, b.top, 'rgba(15,23,42,0.08)');

          if (b.dome) {{
            const apex = project(b.x, b.h + 26, b.z);
            const r = 18 * apex.scale;
            const grad = ctx.createRadialGradient(apex.x - r * 0.3, apex.y - r * 0.3, 2, apex.x, apex.y, r);
            grad.addColorStop(0, '#fef9c3');
            grad.addColorStop(0.6, '#f59e0b');
            grad.addColorStop(1, '#b45309');
            ctx.beginPath();
            ctx.arc(apex.x, apex.y, r, 0, Math.PI * 2);
            ctx.fillStyle = grad;
            ctx.fill();
          }}
        }}

        let t = 0;
        function frame() {{
          t += 0.025;
          if (!dragging) {{
            targetYaw += 0.0022;
          }}
          yaw += (targetYaw - yaw) * 0.08;
          pitch += (targetPitch - pitch) * 0.08;

          ctx.clearRect(0, 0, w, h);

          const plat = [
            project(-165, -2, -165),
            project(165, -2, -165),
            project(165, -2, 165),
            project(-165, -2, 165),
          ];
          drawPoly(plat, 'rgba(255, 255, 255, 0.78)', 'rgba(148, 163, 184, 0.25)');

          ctx.strokeStyle = 'rgba(59, 130, 246, 0.12)';
          ctx.lineWidth = 1;
          for (let g = -120; g <= 120; g += 40) {{
            const a = project(g, 0, -155), b = project(g, 0, 155);
            ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
            const c = project(-155, 0, g), d = project(155, 0, g);
            ctx.beginPath(); ctx.moveTo(c.x, c.y); ctx.lineTo(d.x, d.y); ctx.stroke();
          }}

          const sorted = [...buildings].sort((a, b) => {{
            const pa = project(a.x, 0, a.z).z;
            const pb = project(b.x, 0, b.z).z;
            return pb - pa;
          }});
          for (const b of sorted) drawBox(b);

          projectedBeacons = [];
          for (let i = 0; i < beacons.length; i++) {{
            const b = beacons[i];
            const bob = Math.sin(t + i * 1.3) * 5;
            const p = project(b.x, b.y + bob, b.z);
            const pulse = 8 + Math.sin(t * 2 + i) * 4;
            ctx.beginPath();
            ctx.arc(p.x, p.y, pulse * p.scale, 0, Math.PI * 2);
            ctx.fillStyle = b.color + '28';
            ctx.fill();

            ctx.beginPath();
            ctx.arc(p.x, p.y, 6.5 * p.scale, 0, Math.PI * 2);
            ctx.fillStyle = b.color;
            ctx.fill();
            ctx.lineWidth = 2;
            ctx.strokeStyle = '#ffffff';
            ctx.stroke();

            projectedBeacons.push({{ sx: p.x, sy: p.y, label: b.label }});
          }}

          requestAnimationFrame(frame);
        }}
        frame();
      </script>
    </body>
    </html>
    """
    st.iframe(html, height=285)


def public_supabase_client() -> Client:
    supabase_section = st.secrets.get("supabase", {})
    url = (
        st.secrets.get("SUPABASE_URL")
        or st.secrets.get("NEXT_PUBLIC_SUPABASE_URL")
        or (supabase_section.get("url") if hasattr(supabase_section, "get") else "")
        or ""
    )
    key = (
        st.secrets.get("SUPABASE_ANON_KEY")
        or st.secrets.get("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY")
        or (supabase_section.get("key") if hasattr(supabase_section, "get") else "")
        or ""
    )
    if not url or not key:
        raise RuntimeError(
            "Supabase settings are missing. Add SUPABASE_URL and "
            "SUPABASE_ANON_KEY to .streamlit/secrets.toml."
        )
    return create_client(url, key)


def get_client() -> Client:
    client = public_supabase_client()
    tokens = st.session_state.get("admin_tokens")
    if tokens:
        try:
            client.auth.set_session(tokens["access_token"], tokens["refresh_token"])
        except Exception:
            st.session_state.pop("admin_tokens", None)
    return client


def safe_error(err: Exception) -> str:
    return str(err).split(" (")[0][:300]


def render_kpi_cards(cards: list[dict]):
    items_html = []
    for c in cards:
        items_html.append(
            f'<div class="cp-3d-card" style="--card-accent: {c["accent"]};">'
            f'<div class="cp-card-icon">{html.escape(str(c["icon"]))}</div>'
            f'<div class="cp-card-label">{html.escape(str(c["label"]))}</div>'
            f'<div class="cp-card-value">{html.escape(str(c["value"]))}</div>'
            f'<div class="cp-card-sub">{html.escape(str(c["sub"]))}</div>'
            f"</div>"
        )
    st.markdown(
        f'<div class="cp-card-grid">{"".join(items_html)}</div>',
        unsafe_allow_html=True,
    )


def citizen_portal():
    render_3d_hero(mode="citizen")

    render_kpi_cards(
        [
            {
                "icon": "📝",
                "label": "Step 1 · Select Issue",
                "value": "9 Categories",
                "sub": "Tap an issue card and describe the problem",
                "accent": "linear-gradient(90deg, #3b82f6, #6366f1)",
            },
            {
                "icon": "📍",
                "label": "Step 2 · Pin Locality",
                "value": "14 Wards",
                "sub": "Auto-pin Mysuru coordinates for the 3D map",
                "accent": "linear-gradient(90deg, #06b6d4, #3b82f6)",
            },
            {
                "icon": "🎫",
                "label": "Step 3 · Live Ticket",
                "value": "Instant ID",
                "sub": "Get a CPM ticket to track resolution progress",
                "accent": "linear-gradient(90deg, #10b981, #059669)",
            },
        ]
    )

    st.info(
        "Student mini-project demonstration: this portal is not an official "
        "Mysuru City Corporation service. For urgent or official grievances, "
        "use the relevant government channels."
    )

    with st.form("citizen_complaint_form", clear_on_submit=True):
        st.markdown("### 🧾 File a Civic Complaint")
        category = st.pills(
            "Issue category *",
            CATEGORIES,
            default=CATEGORIES[0],
            selection_mode="single",
            required=True,
            format_func=lambda c: CATEGORY_LABELS.get(c, c),
        )

        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Your name *", max_chars=100, placeholder="e.g., Ananya Rao")
            phone = st.text_input("Mobile number (optional)", max_chars=20, placeholder="+91 98XXXXXXXX")
            email = st.text_input("Email (optional)", max_chars=120, placeholder="name@example.com")
        with col2:
            locality = st.selectbox("Mysuru locality *", LOCALITIES)
            landmark = st.text_input(
                "Landmark / street (optional)",
                max_chars=150,
                placeholder="Near Water Tank Circle",
            )
            use_locality_pin = st.checkbox(
                "Auto-fill Mysuru locality coordinates for the 3D map",
                value=True,
                help="Uses the selected Mysuru locality center if exact GPS coordinates are left at 0.",
            )

        with st.expander("📍 Fine-tune exact GPS coordinates (optional)"):
            c_lat, c_lon = st.columns(2)
            with c_lat:
                latitude = st.number_input(
                    "Latitude",
                    min_value=-90.0,
                    max_value=90.0,
                    value=0.0,
                    step=0.0001,
                    format="%.6f",
                )
            with c_lon:
                longitude = st.number_input(
                    "Longitude",
                    min_value=-180.0,
                    max_value=180.0,
                    value=0.0,
                    step=0.0001,
                    format="%.6f",
                )

        description = st.text_area(
            "Describe the issue *",
            max_chars=1500,
            placeholder="Explain what happened, severity, and exact location...",
        )
        consent = st.checkbox(
            "I confirm that the information provided is accurate and may be used "
            "for this academic project."
        )
        submitted = st.form_submit_button("Submit Complaint", type="primary", width="stretch")

    if submitted:
        if not name.strip() or not description.strip():
            st.error("Please enter your name and describe the issue.")
            return
        if not consent:
            st.error("Please confirm the information before submitting.")
            return

        selected_cat = category if category in CATEGORIES else CATEGORIES[0]
        complaint_ref = f"CPM-{uuid.uuid4().hex[:10].upper()}"
        payload = {
            "complaint_ref": complaint_ref,
            "citizen_name": name.strip(),
            "phone": phone.strip() or None,
            "email": email.strip() or None,
            "category": selected_cat,
            "locality": locality,
            "landmark": landmark.strip() or None,
            "description": description.strip(),
        }
        if latitude != 0.0 and longitude != 0.0:
            payload["latitude"] = float(latitude)
            payload["longitude"] = float(longitude)
        elif use_locality_pin and locality in LOCALITY_COORDS:
            lat_p, lon_p = LOCALITY_COORDS[locality]
            payload["latitude"] = lat_p
            payload["longitude"] = lon_p

        try:
            client = public_supabase_client()
            client.table("complaints").insert(payload, returning="minimal").execute()
            st.session_state["last_complaint_ref"] = complaint_ref
            st.balloons()
            st.markdown(
                f'<div class="cp-ticket">'
                f'<div style="font-weight:800; color:#15803d; font-size:1.1rem;">✅ Complaint Recorded Successfully</div>'
                f'<div style="color:#334155; margin-top:0.25rem;">Category: <strong>{CATEGORY_LABELS.get(selected_cat, selected_cat)}</strong> · Locality: <strong>{locality}</strong></div>'
                f'<div class="cp-ticket-ref">{complaint_ref}</div>'
                f'<div style="color:#475569; font-size:0.85rem; margin-top:0.6rem;">Copy this ID or open <strong>🔎 Track Complaint</strong> in the top bar (it is pre-filled for you).</div>'
                f"</div>",
                unsafe_allow_html=True,
            )
            st.code(complaint_ref, language=None)
        except Exception as e:
            st.error("Could not submit the complaint. Check the Supabase setup and try again.")
            st.caption(safe_error(e))


def track_complaint_portal():
    render_3d_hero(mode="tracker")
    st.markdown("### 🔎 Track Your Complaint")
    st.caption("Enter your `CPM-...` reference ID to view real-time status and assigned department.")

    prefill = st.session_state.get("last_complaint_ref", "")
    with st.form("track_complaint_form"):
        ref_input = st.text_input(
            "Complaint Reference ID *",
            value=prefill,
            placeholder="e.g., CPM-1A2B3C4D5E",
            max_chars=32,
        )
        track_btn = st.form_submit_button("Track Status", type="primary", width="stretch")

    if track_btn:
        cleaned = ref_input.strip().upper()
        if not cleaned:
            st.error("Please enter a valid complaint reference ID.")
            return
        try:
            client = public_supabase_client()
            res = client.rpc("track_complaint", {"p_ref": cleaned}).execute()
            rows = res.data or []
        except Exception as e:
            err_msg = safe_error(e)
            st.error("Could not look up the complaint.")
            if "track_complaint" in err_msg:
                st.info("Run the `track_complaint` SQL function in Supabase SQL Editor first.")
            st.caption(err_msg)
            return

        if not rows:
            st.warning(f"No complaint found with reference ID `{cleaned}`. Please check the ID and try again.")
            return

        rec = rows[0]
        status = rec.get("status", "Submitted")
        stages = ["Submitted", "Under Review", "In Progress", "Resolved"]

        if status == "Rejected":
            st.error(f"Status: **Rejected** · Reference: `{rec.get('complaint_ref')}`")
        else:
            active_idx = stages.index(status) if status in stages else 0
            step_html = []
            for idx, label in enumerate(stages):
                done = idx <= active_idx
                bg = "linear-gradient(145deg, #3b82f6, #2563eb)" if done else "#e2e8f0"
                fg = "#ffffff" if done else "#64748b"
                border = "#1d4ed8" if done else "#cbd5e1"
                step_html.append(
                    f'<div style="flex:1; min-width:120px; text-align:center; padding:0.75rem 0.5rem; border-radius:14px; '
                    f'background:{bg}; color:{fg}; border:1px solid {border}; font-weight:700; font-size:0.85rem; '
                    f'box-shadow:0 6px 14px rgba(15,23,42,0.08);">'
                    f'{"✓ " if done else ""}{label}</div>'
                )
            st.markdown(
                f'<div style="display:flex; gap:0.6rem; margin:1rem 0 1.2rem 0; flex-wrap:wrap;">{"".join(step_html)}</div>',
                unsafe_allow_html=True,
            )

        render_kpi_cards(
            [
                {
                    "icon": "🎫",
                    "label": "Reference ID",
                    "value": rec.get("complaint_ref", cleaned),
                    "sub": f"Category: {rec.get('category', 'N/A')}",
                    "accent": "linear-gradient(90deg, #3b82f6, #6366f1)",
                },
                {
                    "icon": "📍",
                    "label": "Locality",
                    "value": rec.get("locality", "N/A"),
                    "sub": rec.get("landmark") or "No landmark specified",
                    "accent": "linear-gradient(90deg, #06b6d4, #3b82f6)",
                },
                {
                    "icon": "🏛️",
                    "label": "Department",
                    "value": rec.get("department") or "Pending",
                    "sub": f"Current status: {status}",
                    "accent": "linear-gradient(90deg, #10b981, #059669)",
                },
            ]
        )

        created = pd.to_datetime(rec.get("created_at"), errors="coerce", utc=True)
        updated = pd.to_datetime(rec.get("updated_at"), errors="coerce", utc=True)
        c_str = created.strftime("%Y-%m-%d %H:%M UTC") if pd.notna(created) else "N/A"
        u_str = updated.strftime("%Y-%m-%d %H:%M UTC") if pd.notna(updated) else "N/A"
        st.caption(f"Submitted: {c_str} · Last updated: {u_str}")


def login_panel():
    render_3d_hero(mode="admin")
    _, col_c, _ = st.columns([0.5, 3, 0.5])
    with col_c:
        tab_signin, tab_register = st.tabs(["🔐 Sign In", "📝 Register Admin"])

        with tab_signin:
            st.markdown("### 🔐 Administrator Sign In")
            st.caption("Sign in with an administrator account to access complaint records and analytics.")
            with st.form("admin_login"):
                email = st.text_input("Administrator email", placeholder="admin@example.com")
                password = st.text_input("Password", type="password")
                login = st.form_submit_button("Log in", type="primary", width="stretch")
            if login:
                try:
                    client = public_supabase_client()
                    auth = client.auth.sign_in_with_password({"email": email.strip(), "password": password})
                    st.session_state["admin_tokens"] = {
                        "access_token": auth.session.access_token,
                        "refresh_token": auth.session.refresh_token,
                    }
                    st.success("Login successful.")
                    st.rerun()
                except Exception as e:
                    st.error("Login failed. Check the administrator credentials.")
                    st.caption(safe_error(e))

        with tab_register:
            st.markdown("### 📝 Admin Registration Portal")
            st.caption("Create a new administrator account using Supabase Authentication.")
            required_code = st.secrets.get("ADMIN_INVITE_CODE", "")
            with st.form("admin_register"):
                full_name = st.text_input("Full name", placeholder="e.g., Shauna D'Souza")
                reg_email = st.text_input("Administrator email *", placeholder="admin@example.com")
                reg_password = st.text_input("Password * (min 6 characters)", type="password")
                reg_confirm = st.text_input("Confirm password *", type="password")
                invite_code = ""
                if required_code:
                    invite_code = st.text_input("Admin invite code *", type="password")
                register = st.form_submit_button("Create Admin Account", type="primary", width="stretch")

            if register:
                if not reg_email.strip() or not reg_password:
                    st.error("Please enter an email and password.")
                elif len(reg_password) < 6:
                    st.error("Password must be at least 6 characters long.")
                elif reg_password != reg_confirm:
                    st.error("Passwords do not match.")
                elif required_code and invite_code != required_code:
                    st.error("Invalid admin invite code.")
                else:
                    try:
                        client = public_supabase_client()
                        signup_payload = {
                            "email": reg_email.strip(),
                            "password": reg_password,
                        }
                        if full_name.strip():
                            signup_payload["options"] = {"data": {"full_name": full_name.strip()}}
                        auth = client.auth.sign_up(signup_payload)
                        if auth.session:
                            st.session_state["admin_tokens"] = {
                                "access_token": auth.session.access_token,
                                "refresh_token": auth.session.refresh_token,
                            }
                            st.success("Admin account created and signed in.")
                            st.rerun()
                        else:
                            st.success(
                                "Admin account created! Please confirm your email (or auto-confirm "
                                "the user in Supabase → Authentication → Users) and then sign in."
                            )
                    except Exception as e:
                        err_msg = safe_error(e)
                        st.error("Could not register admin account.")
                        if "rate limit" in err_msg.lower():
                            st.info(
                                "Supabase's free email rate limit was reached because 'Confirm email' "
                                "is enabled. Turn OFF 'Confirm email' in Supabase → Authentication → "
                                "Providers → Email, or add the user in Authentication → Users with "
                                "'Auto Confirm User' checked."
                            )
                        st.caption(err_msg)


def admin_dashboard():
    if not st.session_state.get("admin_tokens"):
        login_panel()
        return

    render_3d_hero(mode="admin")

    top1, top2 = st.columns([5, 1])
    with top1:
        st.markdown('<span class="cp-badge-pill">🟢 Authenticated Admin Session</span>', unsafe_allow_html=True)
    with top2:
        if st.button("Log out", width="stretch"):
            st.session_state.pop("admin_tokens", None)
            st.rerun()

    try:
        client = get_client()
        response = (
            client.table("complaints")
            .select("*")
            .order("created_at", desc=True)
            .limit(5000)
            .execute()
        )
        df = pd.DataFrame(response.data or [])
    except Exception as e:
        st.error("Unable to load complaints. Check your Supabase admin setup.")
        st.caption(safe_error(e))
        return

    if df.empty:
        st.info("No complaints have been submitted yet. Submit a test complaint from the Citizen Portal.")
        return

    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce", utc=True)
    if "updated_at" in df.columns:
        df["updated_at"] = pd.to_datetime(df["updated_at"], errors="coerce", utc=True)
    if "latitude" in df.columns:
        df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    if "longitude" in df.columns:
        df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")

    with st.expander("🎛️ Filter Complaints (Locality, Category, Status)", expanded=False):
        f1, f2, f3 = st.columns(3)
        localities = sorted(df["locality"].dropna().unique().tolist())
        categories = sorted(df["category"].dropna().unique().tolist())
        statuses = sorted(df["status"].dropna().unique().tolist())
        with f1:
            selected_localities = st.multiselect("Locality", localities, default=localities)
        with f2:
            selected_categories = st.multiselect("Category", categories, default=categories)
        with f3:
            selected_statuses = st.multiselect("Status", statuses, default=statuses)

    filtered = df[
        df["locality"].isin(selected_localities)
        & df["category"].isin(selected_categories)
        & df["status"].isin(selected_statuses)
    ].copy()

    total = len(filtered)
    resolved = int((filtered["status"] == "Resolved").sum())
    pending = int(filtered["status"].isin(["Submitted", "Under Review", "In Progress"]).sum())
    resolution_rate = (resolved / total * 100) if total else 0

    render_kpi_cards(
        [
            {
                "icon": "📊",
                "label": "Total Complaints",
                "value": f"{total:,}",
                "sub": "Matching current filters",
                "accent": "linear-gradient(90deg, #3b82f6, #6366f1)",
            },
            {
                "icon": "✅",
                "label": "Resolved",
                "value": f"{resolved:,}",
                "sub": "Closed civic issues",
                "accent": "linear-gradient(90deg, #10b981, #059669)",
            },
            {
                "icon": "⏳",
                "label": "Open / In Progress",
                "value": f"{pending:,}",
                "sub": "Awaiting action or review",
                "accent": "linear-gradient(90deg, #f59e0b, #d97706)",
            },
            {
                "icon": "🎯",
                "label": "Resolution Rate",
                "value": f"{resolution_rate:.1f}%",
                "sub": "Share of resolved records",
                "accent": "linear-gradient(90deg, #06b6d4, #2563eb)",
            },
        ]
    )

    tab_analytics, tab_map, tab_manage = st.tabs(
        ["📈 Interactive Analytics", "🗺️ 3D Mysuru Map", "🛠️ Manage & Export"]
    )

    with tab_analytics:
        left, right = st.columns(2)
        with left:
            st.subheader("Complaints by category")
            cat = filtered["category"].value_counts().rename_axis("Category").reset_index(name="Complaints")
            if not cat.empty:
                fig_cat = px.bar(
                    cat,
                    x="Category",
                    y="Complaints",
                    color="Complaints",
                    color_continuous_scale="Blues",
                    template="plotly_white",
                )
                fig_cat.update_layout(margin=dict(t=20, b=20, l=10, r=10), paper_bgcolor="white")
                st.plotly_chart(fig_cat, width="stretch")
        with right:
            st.subheader("Complaint status")
            status_counts = filtered["status"].value_counts().rename_axis("Status").reset_index(name="Complaints")
            if not status_counts.empty:
                fig_pie = px.pie(
                    status_counts,
                    names="Status",
                    values="Complaints",
                    hole=0.5,
                    template="plotly_white",
                    color_discrete_sequence=px.colors.qualitative.Set2,
                )
                fig_pie.update_layout(margin=dict(t=20, b=20, l=10, r=10), paper_bgcolor="white")
                st.plotly_chart(fig_pie, width="stretch")

        left, right = st.columns(2)
        with left:
            st.subheader("Monthly complaint trend")
            monthly = filtered.dropna(subset=["created_at"]).copy()
            if not monthly.empty:
                monthly["Month"] = monthly["created_at"].dt.strftime("%Y-%m")
                trend = monthly.groupby("Month").size().reset_index(name="Complaints")
                fig_line = px.area(
                    trend,
                    x="Month",
                    y="Complaints",
                    markers=True,
                    template="plotly_white",
                )
                fig_line.update_layout(margin=dict(t=20, b=20, l=10, r=10), paper_bgcolor="white")
                st.plotly_chart(fig_line, width="stretch")
            else:
                st.caption("No valid dates available.")
        with right:
            st.subheader("Locality-wise complaints")
            area = filtered["locality"].value_counts().rename_axis("Locality").reset_index(name="Complaints")
            if not area.empty:
                fig_area = px.bar(
                    area,
                    x="Complaints",
                    y="Locality",
                    orientation="h",
                    color="Complaints",
                    color_continuous_scale="Teal",
                    template="plotly_white",
                )
                fig_area.update_layout(margin=dict(t=20, b=20, l=10, r=10), paper_bgcolor="white")
                st.plotly_chart(fig_area, width="stretch")

    with tab_map:
        st.subheader("Mysuru 3D Complaint Hotspot Map")
        if {"latitude", "longitude"}.issubset(filtered.columns):
            map_df = filtered.dropna(subset=["latitude", "longitude"]).copy()
            map_df = map_df[(map_df["latitude"] != 0) & (map_df["longitude"] != 0)]
            if not map_df.empty:
                map_view = st.segmented_control(
                    "Map view",
                    ["3D Pillars (WebGL)", "2D Street Map"],
                    default="3D Pillars (WebGL)",
                    selection_mode="single",
                    required=True,
                    label_visibility="collapsed",
                )
                if map_view == "3D Pillars (WebGL)":
                    grouped = (
                        map_df.groupby(["latitude", "longitude", "locality", "status"], as_index=False)
                        .size()
                        .rename(columns={"size": "count"})
                    )
                    grouped["color"] = grouped["status"].map(lambda s: STATUS_RGBA.get(s, [37, 99, 235, 220]))
                    grouped["elevation"] = grouped["count"] * 180 + 180
                    layer = pdk.Layer(
                        "ColumnLayer",
                        data=grouped,
                        get_position="[longitude, latitude]",
                        get_elevation="elevation",
                        elevation_scale=1,
                        radius=140,
                        get_fill_color="color",
                        pickable=True,
                        auto_highlight=True,
                    )
                    deck = pdk.Deck(
                        layers=[layer],
                        initial_view_state=pdk.ViewState(
                            latitude=float(map_df["latitude"].mean()),
                            longitude=float(map_df["longitude"].mean()),
                            zoom=11.8,
                            pitch=48,
                            bearing=-15,
                        ),
                        map_style="light",
                        tooltip={
                            "html": "<b>{locality}</b><br/>Status: {status}<br/>Complaints: {count}",
                            "style": {
                                "backgroundColor": "#ffffff",
                                "color": "#0f172a",
                                "borderRadius": "10px",
                                "boxShadow": "0 8px 20px rgba(15,23,42,0.15)",
                            },
                        },
                    )
                    st.pydeck_chart(deck, width="stretch")
                else:
                    fig_map = px.scatter_map(
                        map_df,
                        lat="latitude",
                        lon="longitude",
                        color="status",
                        hover_name="complaint_ref",
                        hover_data=["category", "locality", "landmark"],
                        zoom=11.5,
                        height=500,
                        map_style="carto-positron",
                    )
                    fig_map.update_layout(margin=dict(t=10, b=10, l=10, r=10))
                    st.plotly_chart(fig_map, width="stretch")
            else:
                st.info("No complaint coordinates have been provided yet. The locality analytics above will still work.")
        else:
            st.info("Location coordinates are not available in the current records.")

    with tab_manage:
        col_table, col_detail = st.columns([1.45, 1])
        with col_table:
            st.subheader("Complaint queue")
            display_cols = [
                c
                for c in ["complaint_ref", "citizen_name", "category", "locality", "status", "department", "created_at"]
                if c in filtered.columns
            ]
            records = filtered[display_cols].copy()
            records["created_at"] = records["created_at"].dt.strftime("%Y-%m-%d %H:%M").fillna("")
            st.dataframe(records, width="stretch", hide_index=True)

            st.subheader("Export")
            export_df = filtered.copy()
            export_df["created_at"] = export_df["created_at"].astype(str)
            csv = export_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download filtered complaints as CSV",
                data=csv,
                file_name="civicpulse_mysuru_complaints.csv",
                mime="text/csv",
            )

        with col_detail:
            st.subheader("Inspect & update")
            refs = filtered["complaint_ref"].dropna().astype(str).tolist()
            if refs:
                selected_ref = st.selectbox("Select complaint reference", refs)
                selected_row = filtered[filtered["complaint_ref"].astype(str) == selected_ref].iloc[0]
                safe_ref = html.escape(str(selected_ref))
                safe_status = html.escape(str(selected_row.get("status") or ""))
                safe_cat = html.escape(str(selected_row.get("category") or ""))
                safe_loc = html.escape(str(selected_row.get("locality") or ""))
                safe_desc = html.escape(str(selected_row.get("description") or "")).replace("\n", "<br/>")
                st.markdown(
                    f'<div class="cp-3d-card" style="--card-accent: linear-gradient(90deg, #3b82f6, #10b981); margin-bottom:1rem;">'
                    f'<div class="cp-card-label">{safe_ref} · {safe_status}</div>'
                    f'<div style="font-weight:700; color:#0f172a; margin-bottom:0.35rem;">'
                    f'{safe_cat} · {safe_loc}</div>'
                    f'<div style="font-size:0.88rem; color:#334155;">'
                    f'{safe_desc}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                with st.form("update_complaint_status"):
                    new_status = st.selectbox(
                        "Update status",
                        STATUSES,
                        index=STATUSES.index(selected_row["status"]) if selected_row["status"] in STATUSES else 0,
                    )
                    department = st.text_input(
                        "Assigned department (optional)",
                        value=selected_row.get("department") or "",
                        placeholder="e.g., MCC Engineering Wing",
                    )
                    update = st.form_submit_button("Save update", type="primary", width="stretch")
                if update:
                    try:
                        client = get_client()
                        client.table("complaints").update(
                            {
                                "status": new_status,
                                "department": department.strip() or None,
                                "updated_at": datetime.now(timezone.utc).isoformat(),
                            }
                        ).eq("complaint_ref", selected_ref).execute()
                        st.success("Complaint updated.")
                        st.rerun()
                    except Exception as e:
                        st.error("Could not update the complaint.")
                        st.caption(safe_error(e))


def main():
    inject_3d_light_theme()

    st.markdown(
        '<div class="cp-topbar">'
        '<div class="cp-brand">'
        '<span class="cp-brand-logo">🏙️</span>'
        '<div>'
        '<div class="cp-brand-title">CivicPulse Mysuru</div>'
        '<div class="cp-brand-sub">3D Civic Reporting, Live Tracking &amp; Analytics</div>'
        '</div>'
        '</div>'
        '<span class="cp-badge-pill">☀️ 3D Light Edition</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    page = st.segmented_control(
        "Navigate",
        NAV_PAGES,
        default=NAV_PAGES[0],
        selection_mode="single",
        required=True,
        format_func=lambda p: NAV_LABELS.get(p, p),
        label_visibility="collapsed",
        width="stretch",
        key="top_nav",
    )

    with st.sidebar:
        st.markdown("### 🏙️ CivicPulse Mysuru")
        st.caption("Use the top navigation bar to switch between Citizen Portal, Track Complaint, and Admin Dashboard.")

    try:
        if page == "Citizen Portal":
            citizen_portal()
        elif page == "Track Complaint":
            track_complaint_portal()
        else:
            admin_dashboard()
    except RuntimeError as e:
        st.error(str(e))
        st.info("Follow the setup instructions in README.md before running the app.")


if __name__ == "__main__":
    main()

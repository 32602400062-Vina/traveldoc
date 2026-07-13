"""CSS tema 'Boarding Pass' (sesuai mockup final) & logo SVG untuk TravelDoc."""

import streamlit as st

# Logo SVG - lencana paspor dengan aksen gradasi emas (sama seperti sebelumnya)
LOGO_SVG = """
<svg width="42" height="42" viewBox="0 0 42 42" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="td-logo-gold" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#E0B563"/>
      <stop offset="55%" stop-color="#C8963C"/>
      <stop offset="100%" stop-color="#96701F"/>
    </linearGradient>
    <linearGradient id="td-logo-navy" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#233560"/>
      <stop offset="100%" stop-color="#0F1930"/>
    </linearGradient>
  </defs>
  <rect x="3" y="3" width="36" height="36" rx="9" fill="url(#td-logo-navy)" stroke="url(#td-logo-gold)" stroke-width="2"/>
  <circle cx="21" cy="17" r="6" fill="none" stroke="url(#td-logo-gold)" stroke-width="1.8"/>
  <path d="M21 23 C15 23 12 27 12 31 L30 31 C30 27 27 23 21 23 Z" fill="none" stroke="url(#td-logo-gold)" stroke-width="1.8"/>
</svg>
"""


def apply_styles():
    """Suntikkan CSS tema aplikasi (font, warna, gradasi, ikon) ke halaman Streamlit."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,400,0..1,-50..200&display=swap');

    :root {
        --navy: #182644;
        --navy-deep: #0F1930;
        --brass: #C8963C;
        --brass-light: #E0B563;
        --brass-deep: #8C6417;
        --paper: #FBF7EE;
        --teal: #2F6F62;
        --stamp-red: #B23A2E;
        --stamp-amber: #B8792C;
        --ink: #2A2117;
        --gold-grad: linear-gradient(135deg, #E0B563 0%, #C8963C 55%, #96701F 100%);
        --gold-grad-hover: linear-gradient(135deg, #EAC97A 0%, #D6A54C 55%, #A67C24 100%);
        --navy-grad: linear-gradient(160deg, #233560 0%, #182644 55%, #0F1930 100%);
        --font-head: 'Fraunces', serif;
        --font-body: 'IBM Plex Sans', sans-serif;
        --font-mono: 'IBM Plex Mono', monospace;
    }

    html, body, [class*="css"] { font-family: var(--font-body); color: var(--ink); }
    h1, h2, h3 {
        font-family: var(--font-head) !important;
        font-weight: 700 !important;
        letter-spacing: -0.01em;
    }

    /* Ikon Material Symbols - dipakai di HTML kustom (sidebar, header, tiket) */
    .material-symbols-outlined {
        font-variation-settings: 'FILL' 0, 'wght' 500, 'GRAD' 0, 'opsz' 24;
        vertical-align: middle;
        line-height: 1;
        font-size: 1.1em;
    }

    /* Area utama */
    .stApp { background-color: var(--paper); }

    /* ===== SIDEBAR — navigasi utama (BARU: menggantikan st.tabs atas) ===== */
    section[data-testid="stSidebar"] { background: var(--navy-grad); }
    section[data-testid="stSidebar"] * { color: #EFE7D4 !important; }
    section[data-testid="stSidebar"] input, section[data-testid="stSidebar"] select {
        color: var(--ink) !important;
        background-color: #F2EFE6 !important;
    }
    section[data-testid="stSidebar"] .stAlert { color: var(--ink) !important; }
    section[data-testid="stSidebar"] [data-testid="stExpander"] {
        border: 1px solid rgba(242,239,230,0.18);
        border-radius: 8px;
    }

    .td-brand { display: flex; align-items: center; gap: 10px; margin-bottom: 4px; }
    .td-brand-name { font-family: var(--font-head); font-size: 1.3rem; font-weight: 700; color: #fff !important; }
    .td-brand-sub { font-size: 0.7rem; opacity: .7; }
    .td-sb-caption { font-size: 0.72rem; opacity: .8; margin-top: 14px; }
    .td-sb-conn {
        font-family: var(--font-mono); font-size: 0.68rem; background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.12); border-radius: 6px; padding: 6px 9px; margin-top: 4px;
    }
    .td-sb-subhead {
        font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.08em; opacity: .6; margin: 16px 0 6px;
    }
    .td-sb-hr { border: none; border-top: 1px solid rgba(255,255,255,0.12); margin: 14px 0; }
    .td-sb-user { display: flex; align-items: center; gap: 9px; }
    .td-avatar {
        width: 32px; height: 32px; border-radius: 50%; background: var(--gold-grad);
        display: flex; align-items: center; justify-content: center; color: var(--navy) !important;
        font-weight: 700; font-size: 0.75rem; font-family: var(--font-head); flex-shrink: 0;
    }
    .td-uname { font-weight: 600; font-size: 0.85rem; color: #fff !important; }
    .td-urole { font-size: 0.7rem; opacity: .7; }

    /* Tombol navigasi di sidebar (BARU) */
    section[data-testid="stSidebar"] .stButton > button {
        text-align: left; justify-content: flex-start; background: transparent;
        border: 1px solid transparent; color: #D8CFB8 !important; font-weight: 500;
        border-radius: 9px; font-family: var(--font-body); font-size: 0.85rem;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(255,255,255,0.06); border-color: rgba(255,255,255,0.12);
    }
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: rgba(200,150,60,0.18) !important; border-color: rgba(200,150,60,0.4) !important;
        color: #fff !important;
    }

    /* Tombol utama bergaya stempel emas dengan gradasi (area utama) */
    .stButton > button[kind="primary"] {
        background: var(--gold-grad);
        border: 1px solid #8C6417;
        color: var(--navy);
        font-weight: 700;
        font-family: var(--font-head);
        border-radius: 8px;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        font-size: 0.82rem;
        transition: transform 0.15s ease, box-shadow 0.15s ease, background 0.15s ease;
    }
    .stButton > button[kind="primary"]:hover {
        background: var(--gold-grad-hover);
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(200,150,60,0.35);
    }

    /* Tab bergaya perforasi tiket (dipakai di sub-tab Panel Admin & Login) */
    .stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 2px dashed #C8963C40; }
    .stTabs [data-baseweb="tab"] { font-weight: 600; font-family: var(--font-head); color: var(--navy); }
    .stTabs [aria-selected="true"] {
        color: var(--brass-deep) !important;
        border-bottom: 3px solid #C8963C !important;
    }

    div[data-testid="stDataFrame"] { border: 1px solid #C8963C33; border-radius: 10px; overflow: hidden; }

    /* Card container (st.container border=True) — dipakai untuk kartu dokumen bergaya tiket */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFDF8;
        border: 1px solid #E4D9C2 !important;
        border-radius: 12px !important;
        box-shadow: 0 2px 8px rgba(24,38,68,0.06);
    }

    div[data-testid="stAlert"] { border-radius: 8px; border-left: 4px solid var(--brass); }

    .stTextInput input, .stSelectbox div[data-baseweb="select"] { border-radius: 8px !important; }
    .stTextInput input:focus { border-color: var(--brass) !important; box-shadow: 0 0 0 1px var(--brass) !important; }

    .stButton > button:not([kind="primary"]), .stDownloadButton > button {
        border-radius: 8px; border: 1.5px solid var(--navy); color: var(--navy);
        font-weight: 600; font-family: var(--font-head); transition: all 0.15s ease;
    }
    .stButton > button:not([kind="primary"]):hover, .stDownloadButton > button:hover {
        border-color: var(--brass); color: var(--brass-deep);
        background: linear-gradient(135deg, #C8963C10, #18264408);
    }

    /* Metric (kartu statistik) dengan angka bergradasi emas */
    div[data-testid="stMetric"] {
        background: #FFFDF8; border: 1px solid #E4D9C2; border-radius: 12px;
        padding: 14px 16px; box-shadow: 0 2px 8px rgba(24,38,68,0.05);
    }
    div[data-testid="stMetricLabel"] { font-weight: 600; font-family: var(--font-head); color: var(--navy) !important; }
    div[data-testid="stMetricValue"] {
        font-family: var(--font-head); font-weight: 700 !important;
        background: var(--gold-grad); -webkit-background-clip: text;
        -webkit-text-fill-color: transparent; background-clip: text;
    }

    .td-eyebrow {
        font-size: 0.7rem; font-weight: 700; font-family: var(--font-head);
        letter-spacing: 0.09em; color: var(--brass-deep); text-transform: uppercase; margin-bottom: -4px;
    }

    /* BARU — ikon kategori & badge status kadaluarsa, dipakai di kartu dokumen */
    .td-doc-icon {
        width: 38px; height: 38px; border-radius: 9px; background: var(--gold-grad);
        display: flex; align-items: center; justify-content: center; font-size: 1.1rem;
    }
    .td-doc-meta { font-size: 0.78rem; color: #8a8272; }
    .td-badge { font-size: 0.68rem; font-weight: 700; padding: 3px 10px; border-radius: 20px; white-space: nowrap; }
    .td-badge-red { background: #FCEDE9; color: var(--stamp-red); }
    .td-badge-orange { background: #FBF0DF; color: var(--stamp-amber); }
    .td-badge-green { background: #E7F0EE; color: var(--teal); }

    /* Kotak hasil link - gaya boarding pass dengan gradasi navy */
    .td-ticket {
        background: var(--navy-grad); border-radius: 12px; padding: 18px 20px;
        border: 1px dashed var(--brass); color: #F2EFE6;
    }
    .td-ticket-lbl {
        display: flex; align-items: center; gap: 6px; font-size: 0.7rem;
        letter-spacing: 0.08em; color: var(--brass-light); font-weight: 700;
    }
    .td-ticket-fname { font-family: var(--font-head); font-size: 1.05rem; font-weight: 700; margin: 6px 0 8px; }
    .td-ticket-durasi { font-size: 0.78rem; opacity: .85; margin-bottom: 8px; }
    .td-ticket-url {
        background: #F2EFE614; border: 1px dashed #C8963C88; border-radius: 8px;
        padding: 9px 11px; font-family: var(--font-mono); font-size: 0.74rem; word-break: break-all;
    }

    /* Halaman login */
    .td-login-header { text-align: center; padding: 8px 0 4px 0; }
    </style>
    """, unsafe_allow_html=True)

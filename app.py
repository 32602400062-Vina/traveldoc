"""
TravelDoc - Manajemen Dokumen Perjalanan Wisatawan
Aplikasi berbasis Streamlit + Boto3 untuk mengelola dokumen perjalanan
(tiket, paspor, itinerary, dll) yang disimpan di S3, dijalankan via
MiniStack (emulator AWS lokal, gratis, tidak perlu akun AWS asli).

Cara menjalankan:
    1. Jalankan MiniStack (butuh Docker):
       docker run -p 4566:4566 ministackorg/ministack
    2. Install dependency:
       pip install -r requirements.txt
    3. Jalankan aplikasi:
       streamlit run app.py

BARU dibanding versi sebelumnya:
    - Navigasi dipindah dari st.tabs (atas) ke sidebar (kiri), sesuai mockup.
    - Ada halaman baru "Beranda" (dashboard ringkasan & pengingat kadaluarsa).
    - Semua tab sekarang baca/tulis lewat metadata_store.py & activity_log.py,
      bukan langsung list_objects_v2 setiap saat.
"""

from datetime import datetime

import streamlit as st
from botocore.exceptions import ClientError, NoCredentialsError

from config import PAGE_TITLE, PAGE_ICON, MINISTACK_ENDPOINT
from styles import apply_styles, LOGO_SVG
from s3_utils import get_s3_client
from auth import ensure_users_bucket, render_login_page
from tabs.dashboard_tab import render_dashboard_tab
from tabs.upload_tab import render_upload_tab
from tabs.dokumen_tab import render_dokumen_tab
from tabs.share_tab import render_share_tab
from tabs.admin_tab import render_admin_tab

# =========================================================
# KONFIGURASI HALAMAN
# =========================================================
st.set_page_config(page_title=PAGE_TITLE, page_icon=PAGE_ICON, layout="wide")
apply_styles()

# =========================================================
# SIDEBAR - HEADER & STATUS KONEKSI
# =========================================================
st.sidebar.markdown(
    f'<div class="td-brand">{LOGO_SVG}<div>'
    f'<div class="td-brand-name">TravelDoc</div>'
    f'<div class="td-brand-sub">Manajemen Dokumen Perjalanan</div></div></div>',
    unsafe_allow_html=True
)
st.sidebar.markdown(
    f'<div class="td-sb-caption">:material/cable: Terhubung ke MiniStack:</div>'
    f'<div class="td-sb-conn">{MINISTACK_ENDPOINT}</div>',
    unsafe_allow_html=True
)

s3 = get_s3_client()

try:
    s3.list_buckets()
except Exception:
    st.sidebar.error(
        ":material/error: Tidak bisa terhubung ke MiniStack.\n\n"
        "Pastikan MiniStack sudah dijalankan lewat Docker:\n"
        "`docker run -p 4566:4566 ministackorg/ministack`"
    )
    st.stop()

ensure_users_bucket(s3)

# =========================================================
# GERBANG AUTENTIKASI (LOGIN / DAFTAR)
# =========================================================
render_login_page(s3)  # menghentikan eksekusi (st.stop()) jika belum login

username = st.session_state["username"]
role = st.session_state["role"]

# =========================================================
# SIDEBAR - PILIH / BUAT BUCKET
# =========================================================
st.sidebar.markdown('<div class="td-sb-subhead">:material/inventory_2: Bucket S3</div>', unsafe_allow_html=True)

try:
    bucket_list = [b["Name"] for b in s3.list_buckets()["Buckets"]]
except (ClientError, NoCredentialsError) as e:
    st.sidebar.error(f":material/error: Gagal terhubung ke AWS: {e}")
    st.stop()

pilihan_bucket = st.sidebar.selectbox(
    "Pilih bucket", options=["-- Pilih Bucket --"] + bucket_list, label_visibility="collapsed"
)

with st.sidebar.expander(":material/add_box: Buat Bucket Baru"):
    nama_bucket_baru = st.text_input("Nama bucket baru (huruf kecil, tanpa spasi)")
    if st.button("Buat Bucket"):
        if nama_bucket_baru:
            try:
                s3.create_bucket(Bucket=nama_bucket_baru)
                st.success(f":material/check_circle: Bucket '{nama_bucket_baru}' berhasil dibuat!")
                st.rerun()
            except ClientError as e:
                st.error(f":material/error: Gagal membuat bucket: {e}")
        else:
            st.warning(":material/warning: Masukkan nama bucket terlebih dahulu.")

if pilihan_bucket == "-- Pilih Bucket --":
    st.info(":material/arrow_back: Silakan pilih atau buat bucket S3 terlebih dahulu di sidebar.")
    st.stop()

BUCKET = pilihan_bucket

# =========================================================
# SIDEBAR - NAVIGASI (BARU: menggantikan st.tabs di atas)
# =========================================================
if "page" not in st.session_state:
    st.session_state["page"] = "dashboard"

NAV_ITEMS = [
    ("dashboard", ":material/home: Beranda"),
    ("upload", ":material/upload_file: Upload Dokumen"),
    ("dokumen", ":material/folder_open: Daftar Dokumen"),
    ("share", ":material/share: Bagikan Dokumen"),
]
if role == "admin":
    NAV_ITEMS.append(("admin", ":material/admin_panel_settings: Panel Admin"))

st.sidebar.markdown('<div class="td-sb-subhead" style="margin-top:10px;">Menu</div>', unsafe_allow_html=True)
for key, label in NAV_ITEMS:
    is_active = st.session_state["page"] == key
    if st.sidebar.button(label, key=f"nav_{key}", use_container_width=True,
                          type="primary" if is_active else "secondary"):
        st.session_state["page"] = key
        st.rerun()

# fallback: kalau user non-admin masih menyimpan page="admin" dari sesi lama
if st.session_state["page"] == "admin" and role != "admin":
    st.session_state["page"] = "dashboard"

# =========================================================
# SIDEBAR - AKUN
# =========================================================
role_icon = "shield_person" if role == "admin" else "person"
role_label = "Admin" if role == "admin" else "User"
st.sidebar.markdown('<hr class="td-sb-hr">', unsafe_allow_html=True)
st.sidebar.markdown(
    f'<div class="td-sb-user"><div class="td-avatar">{username[:2].upper()}</div>'
    f'<div><div class="td-uname">{username}</div><div class="td-urole">{role_label}</div></div></div>',
    unsafe_allow_html=True
)
if st.sidebar.button(":material/logout: Keluar", use_container_width=True):
    st.session_state["logged_in"] = False
    st.session_state.pop("username", None)
    st.session_state.pop("role", None)
    st.session_state.pop("page", None)
    st.rerun()

st.sidebar.caption(f"TravelDoc © {datetime.now().year}")

# =========================================================
# HEADER UTAMA
# =========================================================
st.markdown(
    f'<div style="display:flex;align-items:center;gap:16px;padding:20px 24px;'
    f'background:linear-gradient(160deg, #233560 0%, #182644 55%, #0F1930 100%);border-radius:12px;'
    f'border:1px solid #C8963C40;margin-bottom:8px;">'
    f'{LOGO_SVG}'
    f'<div><div style="font-family:\'Fraunces\',serif;font-size:2rem;font-weight:700;color:#F2EFE6;">TravelDoc</div>'
    f'<div style="display:flex;align-items:center;gap:6px;font-size:0.85rem;color:#E0B563;letter-spacing:0.02em;">'
    f'<span class="material-symbols-outlined" style="font-size:1rem;">{role_icon}</span>{role_label} {username}'
    f'&nbsp;&bull;&nbsp;<span class="material-symbols-outlined" style="font-size:1rem;">inventory_2</span>{BUCKET}</div></div>'
    f'</div>',
    unsafe_allow_html=True
)
st.write("")

# =========================================================
# ROUTING KE MASING-MASING HALAMAN
# =========================================================
page = st.session_state["page"]

if page == "dashboard":
    render_dashboard_tab(s3, BUCKET, username, role)
elif page == "upload":
    render_upload_tab(s3, BUCKET, username)
elif page == "dokumen":
    render_dokumen_tab(s3, BUCKET, username)
elif page == "share":
    render_share_tab(s3, BUCKET, username)
elif page == "admin" and role == "admin":
    render_admin_tab(s3, BUCKET, username)

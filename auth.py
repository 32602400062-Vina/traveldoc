"""Autentikasi: hash password, load/save data user, dan halaman login/daftar."""

import hashlib
import json

import streamlit as st
from botocore.exceptions import ClientError

from config import USERS_BUCKET, USERS_KEY
from styles import LOGO_SVG


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def ensure_users_bucket(client):
    try:
        client.head_bucket(Bucket=USERS_BUCKET)
    except ClientError:
        client.create_bucket(Bucket=USERS_BUCKET)


def load_users(client) -> dict:
    """Struktur: {username: {"password": <hash>, "role": "admin"|"user"}}
    Kalau belum ada data sama sekali, otomatis buat 1 akun admin default."""
    try:
        obj = client.get_object(Bucket=USERS_BUCKET, Key=USERS_KEY)
        return json.loads(obj["Body"].read())
    except ClientError:
        default_users = {
            "admin": {"password": hash_password("admin123"), "role": "admin"}
        }
        save_users(client, default_users)
        # BARU — kredensial default TIDAK ditampilkan di UI (lihat render_login_page).
        # Dicetak ke konsol server saja, supaya hanya operator yang menjalankan
        # aplikasi ini yang tahu, bukan siapa pun yang membuka halaman login.
        print(
            "[TravelDoc] Akun admin default dibuat: username='admin', "
            "password='admin123'. SEGERA ganti password ini setelah login pertama."
        )
        return default_users


def save_users(client, users: dict):
    client.put_object(
        Bucket=USERS_BUCKET,
        Key=USERS_KEY,
        Body=json.dumps(users).encode()
    )


def render_login_page(s3):
    """Tampilkan gerbang autentikasi (login/daftar).

    Jika user sudah login, fungsi ini langsung return tanpa melakukan apa-apa.
    Jika belum, halaman login dirender lalu eksekusi dihentikan (st.stop())
    sehingga sisa app.py tidak ikut jalan sebelum user berhasil login.
    """
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False

    if st.session_state["logged_in"]:
        return

    st.markdown(
        f'<div class="td-login-header">{LOGO_SVG}'
        f'<div style="font-family:\'Fraunces\',serif;font-size:2rem;font-weight:700;color:#182644;margin-top:8px;">TravelDoc</div>'
        f'<div style="color:#6b6459;font-size:0.9rem;">Masuk atau daftar untuk mengelola dokumen perjalananmu</div></div>',
        unsafe_allow_html=True
    )

    col_l, col_c, col_r = st.columns([1, 1.4, 1])
    with col_c:
        with st.container(border=True):
            tab_login, tab_daftar = st.tabs([
                ":material/login: Login",
                ":material/person_add: Daftar Akun"
            ])

            # --- LOGIN ---
            with tab_login:
                username_in = st.text_input(":material/person: Username", key="login_user")
                password_in = st.text_input(":material/lock: Password", type="password", key="login_pass")
                if st.button(":material/login: Login", type="primary", use_container_width=True):
                    users = load_users(s3)
                    user_data = users.get(username_in)
                    if user_data and user_data["password"] == hash_password(password_in):
                        st.session_state["logged_in"] = True
                        st.session_state["username"] = username_in
                        st.session_state["role"] = user_data["role"]
                        st.rerun()
                    else:
                        st.error(":material/error: Username atau password salah.")

                # BARU — kredensial default admin/admin123 TIDAK ditampilkan lagi
                # di sini (dulu jadi risiko keamanan). Ganti dengan info kontak.
                with st.expander(":material/help: Lupa password?"):
                    st.caption(
                        "Hubungi administrator sistem untuk mereset password akunmu. "
                        "Kredensial default tidak ditampilkan di halaman ini demi keamanan."
                    )

            # --- DAFTAR ---
            with tab_daftar:
                new_username = st.text_input(":material/person: Buat Username", key="reg_user")
                new_password = st.text_input(":material/lock: Buat Password", type="password", key="reg_pass")
                confirm_password = st.text_input(":material/lock_reset: Konfirmasi Password", type="password", key="reg_pass2")
                if st.button(":material/how_to_reg: Daftar", type="primary", use_container_width=True):
                    users = load_users(s3)
                    if not new_username or not new_password:
                        st.warning(":material/warning: Username dan password wajib diisi.")
                    elif new_username in users:
                        st.error(":material/error: Username sudah dipakai, coba yang lain.")
                    elif new_password != confirm_password:
                        st.warning(":material/warning: Konfirmasi password tidak cocok.")
                    else:
                        users[new_username] = {"password": hash_password(new_password), "role": "user"}
                        save_users(s3, users)
                        st.success(":material/check_circle: Akun berhasil dibuat! Silakan login di tab sebelah.")
    st.stop()

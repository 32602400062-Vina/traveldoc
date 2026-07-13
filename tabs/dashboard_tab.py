"""BARU — Tab: Beranda.

Ringkasan dokumen, pengingat dokumen yang akan kadaluarsa, dan feed
aktivitas terbaru. Ini tidak ada di versi sebelumnya — ditambahkan supaya
dokumen seperti paspor/asuransi yang mendekati masa berlakunya tidak
terlewat begitu saja di tengah tabel.
"""

from datetime import datetime, date

import streamlit as st

import metadata_store
import activity_log
from config import ICON_JENIS, EXPIRY_SOON_DAYS, EXPIRY_WARN_DAYS
from s3_utils import format_ukuran


def _hari_lagi(tgl_str):
    """Hitung selisih hari dari hari ini ke tanggal_kadaluarsa. None kalau kosong/invalid."""
    if not tgl_str:
        return None
    try:
        tgl = datetime.fromisoformat(str(tgl_str)).date()
    except ValueError:
        return None
    return (tgl - date.today()).days


def render_dashboard_tab(s3, bucket, username, role):
    st.markdown('<div class="td-eyebrow">RINGKASAN</div>', unsafe_allow_html=True)
    st.subheader(f":material/waving_hand: Selamat datang kembali, {username}")
    st.caption("Pantau status dokumen perjalananmu, termasuk yang akan segera kadaluarsa, dalam satu tempat.")
    st.write("")

    df = metadata_store.load(s3, bucket)
    if role != "admin":
        df = df[df["username"] == username]

    total_dok = len(df)
    total_ukuran = df["ukuran_bytes"].fillna(0).sum() if not df.empty else 0
    kategori_aktif = df["jenis_dokumen"].nunique() if not df.empty else 0

    df_valid = df.copy()
    if not df_valid.empty:
        df_valid["hari_lagi"] = df_valid["tanggal_kadaluarsa"].apply(_hari_lagi)
        akan_expired = df_valid[df_valid["hari_lagi"].notna() & (df_valid["hari_lagi"] <= EXPIRY_WARN_DAYS)]
    else:
        akan_expired = df_valid

    col1, col2, col3, col4 = st.columns(4)
    col1.metric(":material/description: Total Dokumen", total_dok)
    col2.metric(f":material/warning: Akan Kadaluarsa <{EXPIRY_WARN_DAYS} hari", len(akan_expired))
    col3.metric(":material/category: Kategori Aktif", kategori_aktif)
    col4.metric(":material/sd_storage: Ruang Terpakai", format_ukuran(total_ukuran))

    st.write("")
    col_left, col_right = st.columns([1.4, 1])

    with col_left:
        with st.container(border=True):
            st.markdown("**:material/schedule: Perlu Perhatian**")
            if df_valid.empty or akan_expired.empty:
                st.caption(":material/check_circle: Tidak ada dokumen yang akan kadaluarsa dalam "
                           f"{EXPIRY_WARN_DAYS} hari ke depan.")
            else:
                akan_expired = akan_expired.sort_values("hari_lagi")
                for _, row in akan_expired.iterrows():
                    ikon = ICON_JENIS.get(row["jenis_dokumen"], "📎")
                    hari = int(row["hari_lagi"])
                    if hari < 0:
                        chip = f":red[Kadaluarsa {abs(hari)} hari lalu]"
                    elif hari <= EXPIRY_SOON_DAYS:
                        chip = f":red[{hari} hari lagi]"
                    else:
                        chip = f":orange[{hari} hari lagi]"
                    pemilik = f" ({row['username']})" if role == "admin" else ""
                    st.markdown(f"{ikon} **{row['wisatawan']}**{pemilik} — {row['jenis_dokumen']} &nbsp;&nbsp; {chip}")

    with col_right:
        with st.container(border=True):
            st.markdown("**:material/history: Aktivitas Terbaru**")
            entries = activity_log.recent(s3, bucket, limit=8)
            if not entries:
                st.caption("Belum ada aktivitas tercatat.")
            else:
                for e in entries:
                    try:
                        waktu = datetime.fromisoformat(e["waktu"]).strftime("%d %b, %H:%M")
                    except ValueError:
                        waktu = "-"
                    st.caption(f"**{e['actor']}** {e['action']} — {e['detail']}  \n{waktu}")

"""Tab: Daftar & Kelola Dokumen Tersimpan."""

from datetime import datetime, date

import streamlit as st

import metadata_store
import activity_log
from config import ICON_JENIS, EXPIRY_SOON_DAYS, EXPIRY_WARN_DAYS
from s3_utils import format_ukuran


def _status_badge(tgl_str):
    """Return (label, kelas_warna) untuk badge status kadaluarsa. ("", "") kalau tidak relevan."""
    if not tgl_str:
        return "", ""
    try:
        tgl = datetime.fromisoformat(str(tgl_str)).date()
    except ValueError:
        return "", ""
    hari = (tgl - date.today()).days
    if hari < 0:
        return f"Kadaluarsa {abs(hari)} hari lalu", "red"
    elif hari <= EXPIRY_SOON_DAYS:
        return f"{hari} hari lagi", "red"
    elif hari <= EXPIRY_WARN_DAYS:
        return f"{hari} hari lagi", "orange"
    return f"{hari} hari lagi", "green"


def render_dokumen_tab(s3, bucket, username):
    st.markdown('<div class="td-eyebrow">ARSIP TERSIMPAN</div>', unsafe_allow_html=True)
    st.subheader(":material/folder_open: Daftar Dokumen Tersimpan")
    st.write("")

    df = metadata_store.load(s3, bucket)
    df = df[df["username"] == username]

    total_ukuran = df["ukuran_bytes"].fillna(0).sum() if not df.empty else 0
    wisatawan_unik = df["wisatawan"].nunique() if not df.empty else 0

    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric(":material/description: Total Dokumen", len(df))
    col_m2.metric(":material/sd_storage: Total Ukuran", format_ukuran(total_ukuran))
    col_m3.metric(":material/groups: Wisatawan Terdaftar", wisatawan_unik)

    st.write("")
    kata_kunci = st.text_input(":material/search: Cari dokumen (nama wisatawan / nama file)", "")

    col_f1, col_f2 = st.columns([2, 1])
    with col_f1:
        filter_jenis = st.multiselect(":material/category: Filter jenis dokumen", list(ICON_JENIS.keys()))
    with col_f2:
        st.write("")
        st.write("")
        hanya_expiring = st.checkbox(f":material/warning: Hanya akan kadaluarsa (≤{EXPIRY_WARN_DAYS} hari)")

    hasil = df.copy()
    if kata_kunci and not hasil.empty:
        mask = (
            hasil["wisatawan"].str.lower().str.contains(kata_kunci.lower(), na=False) |
            hasil["nama_file"].str.lower().str.contains(kata_kunci.lower(), na=False)
        )
        hasil = hasil[mask]
    if filter_jenis:
        hasil = hasil[hasil["jenis_dokumen"].isin(filter_jenis)]
    if hanya_expiring and not hasil.empty:
        hasil = hasil[hasil["tanggal_kadaluarsa"].apply(lambda v: _status_badge(v)[1] in ("red", "orange"))]

    if hasil.empty:
        st.info(":material/inbox: Belum ada dokumen yang cocok. Upload dokumen di menu **Upload Dokumen**.")
        return

    st.write("")
    for _, row in hasil.sort_values("uploaded_at", ascending=False).iterrows():
        ikon = ICON_JENIS.get(row["jenis_dokumen"], "📎")
        label, warna = _status_badge(row["tanggal_kadaluarsa"])
        key_suffix = row["id"]

        with st.container(border=True):
            c1, c2, c3 = st.columns([0.5, 3, 1.3])
            with c1:
                st.markdown(f'<div class="td-doc-icon">{ikon}</div>', unsafe_allow_html=True)
            with c2:
                waktu_upload = datetime.fromisoformat(row["uploaded_at"]).strftime("%d-%m-%Y %H:%M")
                st.markdown(
                    f"**{row['nama_file']}**  \n"
                    f"<span class='td-doc-meta'>{row['wisatawan']} • {row['jenis_dokumen']} • "
                    f"{format_ukuran(row['ukuran_bytes'])} • {waktu_upload}</span>",
                    unsafe_allow_html=True
                )
            with c3:
                if label:
                    st.markdown(f'<span class="td-badge td-badge-{warna}">{label}</span>', unsafe_allow_html=True)

            # BARU — aksi langsung per baris (dulu: pilih dari 1 dropdown gabungan
            # lalu scroll ke 3 tombol terpisah di bawah tabel).
            b1, b2, b3 = st.columns(3)
            with b1:
                if st.button(":material/visibility: Preview", key=f"prev_{key_suffix}", use_container_width=True):
                    if row["nama_file"].lower().endswith((".jpg", ".jpeg", ".png")):
                        obj_data = s3.get_object(Bucket=bucket, Key=row["s3_key"])
                        st.image(obj_data["Body"].read(), caption=row["nama_file"])
                    else:
                        st.info(":material/info: Preview hanya tersedia untuk gambar. Gunakan Download untuk file lain.")
            with b2:
                obj_data = s3.get_object(Bucket=bucket, Key=row["s3_key"])
                st.download_button(
                    ":material/download: Download",
                    data=obj_data["Body"].read(),
                    file_name=row["nama_file"],
                    key=f"dl_{key_suffix}",
                    use_container_width=True
                )
            with b3:
                confirm_key = f"confirm_del_{key_suffix}"
                if st.button(":material/delete: Hapus", key=f"del_{key_suffix}", use_container_width=True):
                    st.session_state[confirm_key] = True

                # BARU — konfirmasi wajib sebelum eksekusi hapus (dulu langsung terhapus).
                if st.session_state.get(confirm_key):
                    st.warning(f":material/warning: Yakin hapus **{row['nama_file']}**? Tindakan ini tidak bisa dibatalkan.")
                    cc1, cc2 = st.columns(2)
                    with cc1:
                        if st.button(":material/check: Ya, Hapus", key=f"yes_{key_suffix}",
                                     type="primary", use_container_width=True):
                            s3.delete_object(Bucket=bucket, Key=row["s3_key"])
                            metadata_store.remove_document(s3, bucket, row["s3_key"])
                            activity_log.log(s3, bucket, username, "menghapus", row["nama_file"])
                            st.session_state.pop(confirm_key, None)
                            st.success(f":material/check_circle: Dokumen '{row['nama_file']}' berhasil dihapus.")
                            st.rerun()
                    with cc2:
                        if st.button(":material/close: Batal", key=f"no_{key_suffix}", use_container_width=True):
                            st.session_state.pop(confirm_key, None)
                            st.rerun()

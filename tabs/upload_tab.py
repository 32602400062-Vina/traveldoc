"""Tab: Upload Dokumen Perjalanan."""

from datetime import date

import streamlit as st
from botocore.exceptions import ClientError

from config import ICON_JENIS, EXPIRY_RELEVANT
import metadata_store
import activity_log

WISATAWAN_BARU_LABEL = "+ Wisatawan / Trip Baru..."


def render_upload_tab(s3, bucket, username):
    st.markdown('<div class="td-eyebrow">ARSIP BARU</div>', unsafe_allow_html=True)
    st.subheader(":material/upload_file: Upload Dokumen Perjalanan")
    st.caption("Dokumen akan dikelompokkan otomatis berdasarkan nama wisatawan dan jenis dokumen.")
    st.write("")

    # BARU — daftar wisatawan yang sudah pernah diinput, dipakai sebagai
    # "autocomplete" sederhana supaya tidak ada duplikat karena typo
    # (mis. "Andi_Bali_2026" vs "andi bali 2026" dianggap dua orang berbeda).
    daftar_wisatawan = metadata_store.unique_wisatawan(s3, bucket, username=username)

    with st.container(border=True):
        col1, col2 = st.columns(2)
        with col1:
            if daftar_wisatawan:
                pilihan = st.selectbox(
                    ":material/person: Nama Wisatawan / Trip",
                    daftar_wisatawan + [WISATAWAN_BARU_LABEL]
                )
                if pilihan == WISATAWAN_BARU_LABEL:
                    nama_wisatawan = st.text_input(
                        "Nama wisatawan / trip baru", placeholder="Contoh: Andi_Bali_2026"
                    )
                else:
                    nama_wisatawan = pilihan
            else:
                nama_wisatawan = st.text_input(
                    ":material/person: Nama Wisatawan / Trip", placeholder="Contoh: Andi_Bali_2026"
                )
        with col2:
            jenis_dokumen = st.selectbox(":material/category: Jenis Dokumen", list(ICON_JENIS.keys()))

        # BARU — field tanggal kadaluarsa & nomor dokumen, muncul otomatis
        # hanya untuk kategori yang relevan (Paspor/KTP, Asuransi Perjalanan).
        tanggal_kadaluarsa = None
        nomor_dokumen = ""
        if jenis_dokumen in EXPIRY_RELEVANT:
            col3, col4 = st.columns(2)
            with col3:
                tanggal_kadaluarsa = st.date_input(
                    ":material/event_busy: Tanggal Kadaluarsa", value=None, min_value=date.today()
                )
            with col4:
                nomor_dokumen = st.text_input(
                    ":material/tag: Nomor Dokumen (opsional)", placeholder="Contoh: C1234567"
                )
            st.caption("Dipakai untuk pengingat otomatis di halaman Beranda saat dokumen ini mendekati kadaluarsa.")

        file_upload = st.file_uploader(
            ":material/attach_file: Pilih file untuk diupload (PDF/JPG/PNG)",
            type=["pdf", "jpg", "jpeg", "png"],
            accept_multiple_files=True
        )

        st.write("")
        if st.button(":material/cloud_upload: Upload Dokumen", type="primary"):
            if not nama_wisatawan:
                st.warning(":material/warning: Masukkan nama wisatawan / trip terlebih dahulu.")
            elif not file_upload:
                st.warning(":material/warning: Pilih minimal satu file untuk diupload.")
            else:
                progress = st.progress(0, text="Mengupload...")
                gagal = 0
                for i, file in enumerate(file_upload):
                    key = f"{username}/{nama_wisatawan}/{jenis_dokumen}/{file.name}"
                    try:
                        s3.upload_fileobj(file, bucket, key)
                        # BARU — catat metadata tambahan (jenis, kadaluarsa, nomor)
                        # yang tidak bisa disimpan sebagai atribut objek S3 biasa.
                        metadata_store.add_document(
                            s3, bucket,
                            username=username,
                            wisatawan=nama_wisatawan,
                            jenis_dokumen=jenis_dokumen,
                            nama_file=file.name,
                            s3_key=key,
                            ukuran_bytes=file.size,
                            uploaded_by=username,
                            nomor_dokumen=nomor_dokumen,
                            tanggal_kadaluarsa=tanggal_kadaluarsa,
                        )
                        activity_log.log(s3, bucket, username, "mengunggah", file.name)
                    except ClientError as e:
                        gagal += 1
                        st.error(f":material/error: Gagal upload {file.name}: {e}")
                    progress.progress((i + 1) / len(file_upload), text=f"Mengupload {file.name}...")
                progress.empty()
                berhasil = len(file_upload) - gagal
                if berhasil:
                    st.success(f":material/check_circle: {berhasil} dokumen berhasil diupload untuk **{nama_wisatawan}**!")
                    st.rerun()

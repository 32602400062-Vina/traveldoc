"""Tab: Bagikan Dokumen via Presigned URL."""

from datetime import datetime

import streamlit as st
from botocore.exceptions import ClientError

import metadata_store
import share_store
import activity_log


def render_share_tab(s3, bucket, username):
    st.markdown('<div class="td-eyebrow">BERBAGI AMAN</div>', unsafe_allow_html=True)
    st.subheader(":material/share: Bagikan Dokumen via Link Sementara")
    st.caption("Buat link yang bisa dibagikan ke orang lain, dengan waktu kedaluwarsa tertentu.")
    st.write("")

    df = metadata_store.load(s3, bucket)
    df = df[df["username"] == username]

    if df.empty:
        st.info(":material/inbox: Belum ada dokumen untuk dibagikan. Upload dokumen terlebih dahulu.")
        return

    with st.container(border=True):
        pilihan = st.selectbox(
            ":material/description: Pilih dokumen untuk dibagikan",
            options=df["id"].tolist(),
            format_func=lambda i: df.loc[df["id"] == i, "nama_file"].values[0],
            key="share_select"
        )
        durasi = st.slider(":material/timer: Durasi link berlaku (menit)", 5, 1440, 60)

        if st.button(":material/link: Generate Link", type="primary"):
            row = df[df["id"] == pilihan].iloc[0]
            try:
                url = s3.generate_presigned_url(
                    "get_object",
                    Params={"Bucket": bucket, "Key": row["s3_key"]},
                    ExpiresIn=durasi * 60
                )
                # BARU — catat link yang dibuat supaya bisa dipantau di daftar bawah.
                share_store.record_share(
                    s3, bucket,
                    s3_key=row["s3_key"], nama_file=row["nama_file"],
                    generated_by=username, durasi_menit=durasi
                )
                activity_log.log(s3, bucket, username, "membagikan", row["nama_file"])
                st.session_state["last_share_url"] = url
                st.session_state["last_share_durasi"] = durasi
                st.session_state["last_share_file"] = row["nama_file"]
            except ClientError as e:
                st.error(f":material/error: Gagal membuat link: {e}")

    if "last_share_url" in st.session_state:
        st.write("")
        st.markdown(
            f'<div class="td-ticket">'
            f'<div class="td-ticket-lbl"><span class="material-symbols-outlined" style="font-size:1rem;">link</span>'
            f'LINK BERHASIL DIBUAT</div>'
            f'<div class="td-ticket-fname">{st.session_state["last_share_file"]}</div>'
            f'<div class="td-ticket-durasi">Berlaku {st.session_state["last_share_durasi"]} menit sejak dibuat</div>'
            f'<div class="td-ticket-url">{st.session_state["last_share_url"]}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    # BARU — daftar tautan yang sedang aktif, supaya pemilik dokumen bisa
    # memantau link mana saja yang masih berlaku.
    st.write("")
    st.markdown('<div class="td-eyebrow" style="margin-top:14px;">SEDANG DIBAGIKAN</div>', unsafe_allow_html=True)
    st.subheader(":material/link: Tautan yang Sedang Aktif")
    st.caption(
        "Catatan: presigned URL S3 tidak bisa benar-benar dicabut sebelum waktunya habis — "
        "daftar ini membantumu memantau, bukan mekanisme revoke sungguhan."
    )

    aktif = share_store.active_shares(s3, bucket, username=username)
    if not aktif:
        st.info(":material/inbox: Tidak ada tautan yang sedang aktif.")
        return

    for e in aktif:
        with st.container(border=True):
            c1, c2, c3 = st.columns([3, 1.5, 1])
            with c1:
                st.markdown(f"**{e['nama_file']}**")
            with c2:
                exp = datetime.fromisoformat(e["expires_at"])
                st.caption(f":material/schedule: berlaku s.d. {exp.strftime('%d-%m %H:%M')}")
            with c3:
                if st.button(":material/task_alt: Tandai Selesai", key=f"done_{e['id']}", use_container_width=True):
                    share_store.mark_done(s3, bucket, e["id"])
                    st.rerun()

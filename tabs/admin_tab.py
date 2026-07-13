"""Tab: Panel Admin (khusus role admin)."""

import streamlit as st
import pandas as pd

import metadata_store
import activity_log
from s3_utils import format_ukuran
from auth import load_users, save_users


def render_admin_tab(s3, bucket, username):
    st.markdown('<div class="td-eyebrow">KHUSUS ADMINISTRATOR</div>', unsafe_allow_html=True)
    st.subheader(":material/admin_panel_settings: Panel Admin")
    st.write("")

    sub_users, sub_docs = st.tabs([
        ":material/group: Kelola Pengguna",
        ":material/folder_shared: Semua Dokumen"
    ])

    df_all = metadata_store.load(s3, bucket)

    # --- KELOLA PENGGUNA ---
    with sub_users:
        all_users = load_users(s3)

        # BARU — kolom jumlah dokumen per user, diambil dari metadata_store.
        jumlah_dok = df_all.groupby("username").size().to_dict() if not df_all.empty else {}
        data_user = [
            {"Username": u, "Role": d["role"], "Dokumen": jumlah_dok.get(u, 0)}
            for u, d in all_users.items()
        ]
        st.dataframe(pd.DataFrame(data_user), use_container_width=True, hide_index=True)

        st.write("")
        with st.container(border=True):
            st.markdown("**Ubah Role / Hapus Akun**")
            opsi_user = [u for u in all_users.keys() if u != username]
            if not opsi_user:
                st.caption("Belum ada akun lain selain akunmu sendiri.")
            else:
                target_user = st.selectbox(":material/person: Pilih username", options=opsi_user)

                col_r1, col_r2 = st.columns(2)
                with col_r1:
                    label_ganti_role = (
                        ":material/swap_horiz: Jadikan Admin"
                        if all_users[target_user]["role"] == "user"
                        else ":material/swap_horiz: Jadikan User"
                    )
                    if st.button(label_ganti_role, use_container_width=True):
                        new_role = "admin" if all_users[target_user]["role"] == "user" else "user"
                        all_users[target_user]["role"] = new_role
                        save_users(s3, all_users)
                        activity_log.log(s3, bucket, username, "mengubah role", f"{target_user} -> {new_role}")
                        st.success(f":material/check_circle: Role '{target_user}' diubah menjadi {new_role}.")
                        st.rerun()
                with col_r2:
                    if st.button(":material/person_remove: Hapus Akun", use_container_width=True):
                        st.session_state["confirm_del_user"] = target_user

                # BARU — konfirmasi wajib sebelum akun benar-benar dihapus.
                if st.session_state.get("confirm_del_user") == target_user:
                    st.warning(
                        f":material/warning: Yakin hapus akun **{target_user}**? "
                        "Dokumen miliknya tidak ikut terhapus otomatis."
                    )
                    cc1, cc2 = st.columns(2)
                    with cc1:
                        if st.button(":material/check: Ya, Hapus Akun", type="primary", use_container_width=True):
                            del all_users[target_user]
                            save_users(s3, all_users)
                            activity_log.log(s3, bucket, username, "menghapus akun", target_user)
                            st.session_state.pop("confirm_del_user", None)
                            st.success(f":material/check_circle: Akun '{target_user}' berhasil dihapus.")
                            st.rerun()
                    with cc2:
                        if st.button(":material/close: Batal", use_container_width=True):
                            st.session_state.pop("confirm_del_user", None)
                            st.rerun()

    # --- SEMUA DOKUMEN LINTAS AKUN ---
    with sub_docs:
        # BARU — search dokumen lintas akun (dulu tidak ada filter sama sekali).
        kata_kunci = st.text_input(
            ":material/search: Cari dokumen lintas akun (nama wisatawan / file / pemilik)", ""
        )

        hasil = df_all.copy()
        if kata_kunci and not hasil.empty:
            mask = (
                hasil["username"].str.lower().str.contains(kata_kunci.lower(), na=False) |
                hasil["nama_file"].str.lower().str.contains(kata_kunci.lower(), na=False) |
                hasil["wisatawan"].str.lower().str.contains(kata_kunci.lower(), na=False)
            )
            hasil = hasil[mask]

        if hasil.empty:
            st.info(":material/inbox: Belum ada dokumen dari akun manapun di bucket ini.")
        else:
            tampil = hasil.copy()
            # BARU — kolom Tipe file, diambil dari ekstensi nama file.
            tampil["Tipe"] = tampil["nama_file"].apply(lambda f: f.split(".")[-1].upper() if "." in f else "-")
            tampil["Ukuran"] = tampil["ukuran_bytes"].apply(format_ukuran)
            tampil["Tanggal Upload"] = tampil["uploaded_at"].apply(lambda t: str(t)[:16].replace("T", " "))
            tabel = tampil.rename(columns={"username": "Pemilik Akun", "nama_file": "Nama File"})[
                ["Pemilik Akun", "Nama File", "Tipe", "Ukuran", "Tanggal Upload"]
            ]
            st.dataframe(tabel, use_container_width=True, hide_index=True)

            st.write("")
            with st.container(border=True):
                pilihan_admin = st.selectbox(
                    ":material/description: Pilih dokumen untuk dihapus (lintas akun)",
                    options=hasil["id"].tolist(),
                    format_func=lambda i: (
                        f"{hasil.loc[hasil['id'] == i, 'username'].values[0]} — "
                        f"{hasil.loc[hasil['id'] == i, 'nama_file'].values[0]}"
                    )
                )
                if st.button(":material/delete_forever: Hapus Dokumen Ini", type="secondary"):
                    st.session_state["confirm_del_doc_admin"] = pilihan_admin

                # BARU — konfirmasi wajib sebelum dokumen milik user lain dihapus.
                if st.session_state.get("confirm_del_doc_admin") == pilihan_admin:
                    row = hasil[hasil["id"] == pilihan_admin].iloc[0]
                    st.warning(
                        f":material/warning: Hapus **{row['nama_file']}** milik "
                        f"**{row['username']}** secara permanen?"
                    )
                    cc1, cc2 = st.columns(2)
                    with cc1:
                        if st.button(":material/check: Ya, Hapus", type="primary", use_container_width=True):
                            s3.delete_object(Bucket=bucket, Key=row["s3_key"])
                            metadata_store.remove_document(s3, bucket, row["s3_key"])
                            activity_log.log(
                                s3, bucket, username, "menghapus (admin)",
                                f"{row['nama_file']} milik {row['username']}"
                            )
                            st.session_state.pop("confirm_del_doc_admin", None)
                            st.success(":material/check_circle: Dokumen berhasil dihapus oleh admin.")
                            st.rerun()
                    with cc2:
                        if st.button(":material/close: Batal", use_container_width=True):
                            st.session_state.pop("confirm_del_doc_admin", None)
                            st.rerun()

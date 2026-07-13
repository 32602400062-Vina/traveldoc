"""Konfigurasi & konstanta aplikasi TravelDoc."""

# =========================================================
# KONEKSI KE S3 VIA MINISTACK (Emulator AWS Lokal)
# =========================================================
# MiniStack adalah emulator AWS yang jalan lokal via Docker.
# Sebelum menjalankan aplikasi ini, pastikan MiniStack sudah aktif:
#   docker run -p 4566:4566 ministackorg/ministack
#
# Karena ini emulator lokal, tidak perlu akun AWS asli / kartu kredit.
# Access key & secret key cukup diisi teks bebas ("test").
MINISTACK_ENDPOINT = "http://localhost:4566"
REGION = "us-east-1"

# =========================================================
# SISTEM USER (Register & Login)
# =========================================================
# Data akun disimpan sebagai file users.json di dalam bucket
# khusus "traveldoc-users". Password disimpan dalam bentuk
# hash (SHA-256), bukan teks polos.
USERS_BUCKET = "traveldoc-users"
USERS_KEY = "users.json"

# =========================================================
# KATEGORI DOKUMEN
# =========================================================
# ICON_JENIS dipakai khusus untuk sel tabel (st.dataframe), yang hanya
# bisa menampilkan teks/emoji polos (bukan ikon Material Symbols).
ICON_JENIS = {
    "Tiket Pesawat": "✈️",
    "Paspor / KTP": "🛂",
    "Itinerary": "🗺️",
    "Voucher Hotel": "🏨",
    "Asuransi Perjalanan": "🛡️",
    "Lainnya": "📎",
}

# Versi ikon Material Symbols dari kategori dokumen di atas, dipakai di
# tempat yang mendukung markdown/HTML (bukan sel tabel).
MATERIAL_ICON_JENIS = {
    "Tiket Pesawat": "flight",
    "Paspor / KTP": "badge",
    "Itinerary": "map",
    "Voucher Hotel": "hotel",
    "Asuransi Perjalanan": "health_and_safety",
    "Lainnya": "attach_file",
}

# BARU — kategori dokumen yang biasanya punya masa berlaku, dipakai untuk
# menampilkan field "Tanggal Kadaluarsa" secara kondisional di form upload,
# dan untuk fitur pengingat di halaman Beranda.
EXPIRY_RELEVANT = ["Paspor / KTP", "Asuransi Perjalanan"]

# BARU — ambang batas (hari) untuk badge status kadaluarsa.
EXPIRY_SOON_DAYS = 7    # <= 7 hari lagi -> badge merah
EXPIRY_WARN_DAYS = 30   # <= 30 hari lagi -> badge kuning/oranye

# =========================================================
# INFO HALAMAN
# =========================================================
PAGE_TITLE = "TravelDoc"
PAGE_ICON = "🧳"

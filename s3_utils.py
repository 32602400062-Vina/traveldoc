"""Fungsi bantu terkait S3: koneksi client, format ukuran, & listing dokumen."""

import boto3
from config import MINISTACK_ENDPOINT, REGION


def get_s3_client():
    """Buat client boto3 S3 yang menunjuk ke MiniStack (emulator AWS lokal)."""
    return boto3.client(
        "s3",
        aws_access_key_id="test",
        aws_secret_access_key="test",
        endpoint_url=MINISTACK_ENDPOINT,
        region_name=REGION
    )


def format_ukuran(size_bytes):
    """Konversi ukuran file (bytes) ke format yang mudah dibaca."""
    size_bytes = float(size_bytes or 0)
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def list_dokumen(s3, bucket, username, prefix=""):
    """Ambil daftar dokumen milik user yang sedang login (prefix otomatis = username/).

    CATATAN: sejak metadata_store.py ditambahkan, fungsi ini tidak lagi dipakai
    oleh tab-tab utama (upload/dokumen/share/admin) — semuanya sekarang baca
    dari metadata_store yang jauh lebih cepat dan mendukung filter/expiry.
    Fungsi ini dipertahankan untuk kompatibilitas & keperluan debug manual.
    """
    full_prefix = f"{username}/{prefix}"
    response = s3.list_objects_v2(Bucket=bucket, Prefix=full_prefix)
    if "Contents" not in response:
        return []
    return [obj for obj in response["Contents"] if not obj["Key"].endswith("/")]

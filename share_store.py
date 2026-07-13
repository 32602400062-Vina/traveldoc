"""BARU — Pencatatan link berbagi (presigned URL) yang sudah pernah dibuat.

PENTING — batasan teknis yang perlu kamu sadari:
Presigned URL S3 TIDAK bisa benar-benar "dicabut" sebelum waktu
kedaluwarsanya habis. boto3 tidak punya API untuk itu — satu-satunya cara
sungguhan adalah merotasi credential (yang akan mematikan SEMUA presigned
URL lain juga) atau memakai bucket policy + IAM condition yang jauh lebih
kompleks daripada kebutuhan aplikasi ini.

Jadi modul ini bukan mekanisme revoke sungguhan, melainkan alat PEMANTAUAN:
mencatat link mana yang pernah dibuat, oleh siapa, dan kapan kadaluarsanya,
supaya admin/pemilik dokumen tahu link apa saja yang masih berlaku.
Tombol "Tandai Selesai" di UI hanya menyembunyikan entri dari daftar aktif —
link itu sendiri tetap bisa diakses siapa pun yang memilikinya sampai waktu
habis.
"""

import json
from datetime import datetime, timedelta, timezone

from botocore.exceptions import ClientError

SHARES_KEY = "_shares.json"


def _load_raw(s3, bucket) -> list:
    try:
        obj = s3.get_object(Bucket=bucket, Key=SHARES_KEY)
        return json.loads(obj["Body"].read())
    except ClientError:
        return []


def _save_raw(s3, bucket, entries: list) -> None:
    s3.put_object(Bucket=bucket, Key=SHARES_KEY, Body=json.dumps(entries).encode())


def record_share(s3, bucket, *, s3_key, nama_file, generated_by, durasi_menit) -> None:
    """Catat satu link presigned URL yang baru dibuat."""
    entries = _load_raw(s3, bucket)
    now = datetime.now(timezone.utc)
    entries.append({
        "id": f"share_{int(now.timestamp() * 1000)}",
        "s3_key": s3_key,
        "nama_file": nama_file,
        "generated_by": generated_by,
        "generated_at": now.isoformat(),
        "expires_at": (now + timedelta(minutes=durasi_menit)).isoformat(),
        "selesai": False,
    })
    _save_raw(s3, bucket, entries)


def active_shares(s3, bucket, username=None) -> list:
    """Daftar link yang belum ditandai selesai DAN belum lewat waktu kadaluarsa."""
    entries = _load_raw(s3, bucket)
    now = datetime.now(timezone.utc)
    hasil = []
    for e in entries:
        if e.get("selesai"):
            continue
        if datetime.fromisoformat(e["expires_at"]) < now:
            continue
        if username and e.get("generated_by") != username:
            continue
        hasil.append(e)
    return hasil


def mark_done(s3, bucket, share_id: str) -> None:
    """Sembunyikan satu entri dari daftar aktif (bukan revoke sungguhan — lihat catatan di atas)."""
    entries = _load_raw(s3, bucket)
    for e in entries:
        if e["id"] == share_id:
            e["selesai"] = True
    _save_raw(s3, bucket, entries)

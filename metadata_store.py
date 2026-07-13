"""BARU — Lapisan metadata dokumen.

S3 object mentah cuma punya key, size, dan last_modified — tidak ada tempat
menyimpan field tambahan seperti "tanggal kadaluarsa" atau "nomor dokumen".
Modul ini menyimpan metadata tersebut sebagai SATU file JSON per bucket
(key: "_metadata.json"), dan membacanya sebagai pandas DataFrame supaya
semua tab (dashboard, daftar dokumen, admin) bisa filter/sort dengan cepat
tanpa perlu list_objects_v2 berulang kali.

Konsekuensi penting yang perlu kamu tahu sebelum pakai di production:
- Ini BUKAN database transaksional. Kalau dua user upload/hapus dokumen
  di waktu yang nyaris bersamaan, ada risiko "lost update" (yang nulis
  belakangan menimpa perubahan yang duluan). Untuk skala kecil per-trip
  ini biasanya cukup aman, tapi kalau user per bucket makin banyak,
  pertimbangkan pindah ke DynamoDB atau tabel SQL.
"""

import json
from datetime import datetime, timezone

import pandas as pd
from botocore.exceptions import ClientError

METADATA_KEY = "_metadata.json"

COLUMNS = [
    "id", "username", "wisatawan", "jenis_dokumen", "nama_file", "s3_key",
    "ukuran_bytes", "uploaded_by", "uploaded_at", "nomor_dokumen",
    "tanggal_kadaluarsa", "status",
]


def _empty_df() -> pd.DataFrame:
    return pd.DataFrame(columns=COLUMNS)


def load(s3, bucket) -> pd.DataFrame:
    """Baca seluruh metadata dokumen di sebuah bucket sebagai DataFrame."""
    try:
        obj = s3.get_object(Bucket=bucket, Key=METADATA_KEY)
        data = json.loads(obj["Body"].read())
        if not data:
            return _empty_df()
        df = pd.DataFrame(data)
        for col in COLUMNS:
            if col not in df.columns:
                df[col] = None
        return df[COLUMNS]
    except ClientError:
        return _empty_df()


def save(s3, bucket, df: pd.DataFrame) -> None:
    """Tulis ulang seluruh metadata dokumen ke bucket (replace penuh)."""
    records = df.to_dict(orient="records")
    s3.put_object(
        Bucket=bucket,
        Key=METADATA_KEY,
        Body=json.dumps(records, default=str).encode(),
    )


def add_document(
    s3, bucket, *, username, wisatawan, jenis_dokumen, nama_file, s3_key,
    ukuran_bytes, uploaded_by, nomor_dokumen="", tanggal_kadaluarsa=None,
) -> str:
    """Tambahkan satu baris metadata dokumen baru & simpan. Return id baris."""
    df = load(s3, bucket)
    new_id = f"doc_{int(datetime.now(timezone.utc).timestamp() * 1000)}"
    new_row = {
        "id": new_id,
        "username": username,
        "wisatawan": wisatawan,
        "jenis_dokumen": jenis_dokumen,
        "nama_file": nama_file,
        "s3_key": s3_key,
        "ukuran_bytes": ukuran_bytes,
        "uploaded_by": uploaded_by,
        "uploaded_at": datetime.now(timezone.utc).isoformat(),
        "nomor_dokumen": nomor_dokumen or "",
        "tanggal_kadaluarsa": str(tanggal_kadaluarsa) if tanggal_kadaluarsa else None,
        "status": "aktif",
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    save(s3, bucket, df)
    return new_id


def remove_document(s3, bucket, s3_key) -> None:
    """Hapus satu baris metadata berdasarkan s3_key.

    Panggil ini SETELAH s3.delete_object() berhasil, supaya metadata dan
    file fisik di S3 tidak pernah keluar sinkron.
    """
    df = load(s3, bucket)
    df = df[df["s3_key"] != s3_key]
    save(s3, bucket, df)


def unique_wisatawan(s3, bucket, username=None) -> list:
    """Daftar nama wisatawan yang sudah pernah diinput — dipakai untuk
    autocomplete di form upload, supaya tidak ada duplikat karena typo."""
    df = load(s3, bucket)
    if username:
        df = df[df["username"] == username]
    return sorted(df["wisatawan"].dropna().unique().tolist())

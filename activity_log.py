"""BARU — Log aktivitas sederhana (append-only) per bucket.

Dipakai di tab Beranda untuk menampilkan feed "siapa melakukan apa, kapan".
Disimpan sebagai satu file JSON per bucket (key: "_activity_log.json"),
dibatasi MAX_ENTRIES entri terbaru supaya file tidak terus membesar.
"""

import json
from datetime import datetime, timezone

from botocore.exceptions import ClientError

LOG_KEY = "_activity_log.json"
MAX_ENTRIES = 200


def _load_raw(s3, bucket) -> list:
    try:
        obj = s3.get_object(Bucket=bucket, Key=LOG_KEY)
        return json.loads(obj["Body"].read())
    except ClientError:
        return []


def log(s3, bucket, actor: str, action: str, detail: str = "") -> None:
    """Catat satu aktivitas baru.

    Contoh: activity_log.log(s3, bucket, "admin", "mengunggah", "paspor.pdf")
    """
    entries = _load_raw(s3, bucket)
    entries.append({
        "waktu": datetime.now(timezone.utc).isoformat(),
        "actor": actor,
        "action": action,
        "detail": detail,
    })
    entries = entries[-MAX_ENTRIES:]
    s3.put_object(Bucket=bucket, Key=LOG_KEY, Body=json.dumps(entries).encode())


def recent(s3, bucket, limit: int = 8) -> list:
    """Ambil N aktivitas terbaru, urutan terbaru dulu."""
    entries = _load_raw(s3, bucket)
    return list(reversed(entries))[:limit]

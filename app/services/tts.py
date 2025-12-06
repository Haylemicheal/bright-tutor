import hashlib
import os
import uuid
from typing import Iterable, Tuple
from contextlib import contextmanager

from elevenlabs.client import ElevenLabs

from app.core.config import get_settings  # adjust path if needed


# -------- helpers --------

def _hash_key(*parts: str) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update((p or "").encode("utf-8"))
        h.update(b"\x00")  # separator to avoid collisions
    return h.hexdigest()


def _sharded_path(base_dir: str, hash_hex: str, ext: str = ".mp3") -> Tuple[str, str]:
    """
    Returns (absolute_path, relative_path).
    relative_path is everything under base_dir, e.g. "ab/cd/ab...cd.mp3"
    """
    sub1, sub2 = hash_hex[:2], hash_hex[2:4]
    path = os.path.join(base_dir, sub1, sub2)
    os.makedirs(path, exist_ok=True)

    filename = f"{hash_hex}{ext}"
    absolute_path = os.path.join(path, filename)
    relative_path = os.path.join(sub1, sub2, filename)
    return absolute_path, relative_path


@contextmanager
def _atomic_writer(final_path: str):
    tmp_path = f"{final_path}.tmp-{uuid.uuid4()}"
    try:
        with open(tmp_path, "wb") as f:
            yield f
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, final_path)  # atomic on same filesystem
    finally:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass


# -------- core API --------

def get_or_generate_tts(
    *,
    text: str,
    voice_id: str = "JBFqnCBsd6RMkjVDRZzb",
    model_id: str = "eleven_multilingual_v2",
    output_format: str = "mp3_44100_128",
) -> Tuple[str, str, bool]:
    """
    Returns (file_path, relative_path, reused)

    - file_path: absolute path on disk
    - relative_path: path relative to TTS base dir (you can map to a URL)
    - reused: True if we hit the cache, False if we just generated

    This version does NOT use a DB; it just caches on disk.
    """
    if not text.strip():
        raise ValueError("Text must be non-empty.")

    settings = get_settings()
    key = getattr(settings, "ELEVEN_LABS_KEY", None)
    if not key:
        raise ValueError("Missing API key. Set ELEVEN_LABS_KEY in settings/env.")

    # Base dir for audio files, e.g. /var/data/tts_audio or app/static/audio
    base_dir = getattr(settings, "TTS_AUDIO_DIR", None) or "app/static/audio"
    os.makedirs(base_dir, exist_ok=True)

    # Deterministic cache key and extension
    text_hash = _hash_key(text, voice_id, model_id, output_format)
    _format_to_ext = {
      "mp3": ".mp3",
      "wav": ".wav",
      "opus": ".opus",
      "pcm": ".pcm",
    }
    base_format = output_format.split("_", 1)[0]
    ext = _format_to_ext.get(base_format, ".mp3")

    final_path, relative_path = _sharded_path(base_dir, text_hash, ext=ext)

    # 1) Fast path: file exists → reuse
    if os.path.exists(final_path) and os.path.getsize(final_path) > 0:
        return final_path, relative_path, True

    # 2) Generate with ElevenLabs (atomic write)
    client = ElevenLabs(api_key=key)
    audio_iter: Iterable[bytes] = client.text_to_speech.convert(
        text=text,
        voice_id=voice_id,
        model_id=model_id,
        output_format=output_format,
    )

    with _atomic_writer(final_path) as f:
        for chunk in audio_iter:
            if chunk:
                f.write(chunk)

    if not os.path.exists(final_path) or os.path.getsize(final_path) == 0:
        raise RuntimeError("Audio file was not generated correctly.")

    return final_path, relative_path, False

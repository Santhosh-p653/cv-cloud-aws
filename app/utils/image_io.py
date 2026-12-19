"""
image_io.py
-----------
Handles image uploads from Streamlit file uploader and webcam snapshots.
Every saved file is registered with a TTL scheduler that deletes it after
UPLOAD_TTL_SECONDS (default 1200 = 20 minutes).
"""

import os
import threading
import time
import uuid
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
TTL = int(os.environ.get("UPLOAD_TTL_SECONDS", "1200"))
TMP_DIR = Path(os.environ.get("TMP_DIR", "/tmp/cvstudio"))
TMP_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# TTL scheduler
# ---------------------------------------------------------------------------
def _schedule_delete(path: Path, delay: int = TTL) -> None:
    """Delete *path* after *delay* seconds in a daemon thread."""

    def _delete():
        time.sleep(delay)
        try:
            path.unlink(missing_ok=True)
        except Exception:
            pass

    t = threading.Thread(target=_delete, daemon=True)
    t.start()


# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------
def load_uploaded_file(uploaded_file) -> np.ndarray | None:
    """
    Convert a Streamlit UploadedFile object to a BGR NumPy array.
    Saves a temp copy to TMP_DIR and schedules its deletion.

    Returns None if decoding fails.
    """
    if uploaded_file is None:
        return None

    file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    if img is None:
        # Fallback via Pillow for unusual formats
        try:
            pil_img = Image.open(uploaded_file).convert("RGB")
            img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        except Exception:
            return None

    # Persist to tmp and schedule cleanup
    ext = Path(uploaded_file.name).suffix or ".png"
    tmp_path = TMP_DIR / f"{uuid.uuid4().hex}{ext}"
    cv2.imwrite(str(tmp_path), img)
    _schedule_delete(tmp_path)

    return img


def load_webcam_snapshot(snapshot) -> np.ndarray | None:
    """
    Convert a Streamlit st.camera_input snapshot to a BGR NumPy array.
    Saves a temp copy to TMP_DIR and schedules its deletion.
    """
    if snapshot is None:
        return None

    file_bytes = np.asarray(bytearray(snapshot.read()), dtype=np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    if img is None:
        return None

    tmp_path = TMP_DIR / f"{uuid.uuid4().hex}.jpg"
    cv2.imwrite(str(tmp_path), img)
    _schedule_delete(tmp_path)

    return img


def bgr_to_rgb(img: np.ndarray) -> np.ndarray:
    """Convert BGR (OpenCV default) to RGB (Streamlit st.image expects RGB)."""
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def to_display(img: np.ndarray) -> np.ndarray:
    """
    Prepare any array for st.image():
    - If single-channel (H, W) → keep as-is (Streamlit renders grayscale correctly)
    - If 3-channel BGR → convert to RGB
    - If float → normalise to uint8
    """
    if img.dtype != np.uint8:
        img = cv2.normalize(img, None, 0, 255, cv2.NORM_MINMAX)
        img = img.astype(np.uint8)

    if len(img.shape) == 3 and img.shape[2] == 3:
        return bgr_to_rgb(img)

    return img


def resize_for_display(img: np.ndarray, max_width: int = 800) -> np.ndarray:
    """Downscale large images for faster browser rendering. Preserves aspect ratio."""
    h, w = img.shape[:2]
    if w <= max_width:
        return img
    scale = max_width / w
    new_w = max_width
    new_h = int(h * scale)
    return cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)

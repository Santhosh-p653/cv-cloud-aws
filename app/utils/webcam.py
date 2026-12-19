"""
webcam.py
---------
Shared input selector widget used across all pages.
Returns a BGR NumPy array or None.
"""

import numpy as np
import streamlit as st

from app.utils.image_io import load_uploaded_file, load_webcam_snapshot


def input_source_selector(key_prefix: str = "src") -> "np.ndarray | None":
    """
    Renders a radio toggle (Upload / Webcam) and returns the selected image
    as a BGR NumPy array, or None if nothing has been provided yet.

    Parameters
    ----------
    key_prefix : str
        Unique prefix for Streamlit widget keys — avoids key collisions
        across pages.
    """
    source = st.radio(
        "Input source",
        ["Upload image", "Webcam"],
        horizontal=True,
        key=f"{key_prefix}_source",
    )

    if source == "Upload image":
        uploaded = st.file_uploader(
            "Choose an image",
            type=["jpg", "jpeg", "png", "bmp", "webp"],
            key=f"{key_prefix}_upload",
        )
        if uploaded:
            img = load_uploaded_file(uploaded)
            if img is None:
                st.error("Could not decode the file. Try a different image.")
            return img
        return None

    else:  # Webcam
        snapshot = st.camera_input("Take a photo", key=f"{key_prefix}_cam")
        return load_webcam_snapshot(snapshot)

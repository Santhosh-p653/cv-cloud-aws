"""
1_Color_Spaces.py
-----------------
Demonstrates RGB, Grayscale, HSV and LAB color space conversions with
individual channel splits and side-by-side comparisons.
"""

import app.utils.path_setup  # noqa: F401

import cv2
import numpy as np
import streamlit as st

from app.utils.image_io import to_display, resize_for_display
from app.utils.webcam import input_source_selector

st.set_page_config(page_title="Color Spaces · CV Studio", layout="wide")
st.title("🎨 Color Spaces")
st.caption(
    "A color space is a mathematical model that describes colors as tuples of numbers. "
    "Different spaces suit different tasks — HSV isolates hue from brightness, "
    "LAB separates lightness from color entirely."
)

# ── Input ─────────────────────────────────────────────────────────────────────
img_bgr = input_source_selector(key_prefix="cs")

if img_bgr is None:
    st.info("Upload an image or take a webcam snapshot to get started.")
    st.stop()

img_bgr = resize_for_display(img_bgr)

# ── Controls ──────────────────────────────────────────────────────────────────
st.sidebar.header("Controls")
space = st.sidebar.selectbox(
    "Color space",
    ["RGB", "Grayscale", "HSV", "LAB"],
)
show_channels = st.sidebar.toggle("Show individual channels", value=True)

# ── Conversion ────────────────────────────────────────────────────────────────
img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)

if space == "RGB":
    converted = img_rgb
    channel_names = ["Red", "Green", "Blue"]
    channels = [img_rgb[:, :, 0], img_rgb[:, :, 1], img_rgb[:, :, 2]]

elif space == "Grayscale":
    converted = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    channel_names = ["Grayscale"]
    channels = [converted]

elif space == "HSV":
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    converted = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)  # for display
    channel_names = ["Hue", "Saturation", "Value"]
    channels = [hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]]

else:  # LAB
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    converted = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)  # for display
    channel_names = ["L (Lightness)", "A (Green→Red)", "B (Blue→Yellow)"]
    channels = [lab[:, :, 0], lab[:, :, 1], lab[:, :, 2]]

# ── Display ───────────────────────────────────────────────────────────────────
col1, col2 = st.columns(2)
with col1:
    st.subheader("Original")
    st.image(img_rgb, use_container_width=True)

with col2:
    st.subheader(f"Converted → {space}")
    st.image(converted, use_container_width=True)

if show_channels:
    st.subheader("Individual channels")
    ch_cols = st.columns(len(channels))
    for col, name, ch in zip(ch_cols, channel_names, channels):
        with col:
            st.caption(name)
            st.image(ch, use_container_width=True, clamp=True)

# ── Theory ────────────────────────────────────────────────────────────────────
with st.expander("How this works"):
    st.markdown(
        """
        **RGB** stores three channels (Red, Green, Blue) each 0–255.
        OpenCV reads images as **BGR** internally — `cvtColor` with `COLOR_BGR2RGB`
        corrects this for display.

        **Grayscale** collapses three channels into one using a weighted average:
        `Gray = 0.114·B + 0.587·G + 0.299·R`. Green contributes the most because
        human eyes are most sensitive to green wavelengths.

        **HSV** separates *Hue* (which colour), *Saturation* (how vivid) and
        *Value* (how bright). OpenCV uses a 0–179 hue range (half the 360° wheel).
        Filtering by hue range is far easier than filtering by RGB triplets.

        **LAB** separates *Lightness* from two opponent colour axes.
        It is perceptually uniform — equal numerical distances mean equal perceived differences.
        """
    )

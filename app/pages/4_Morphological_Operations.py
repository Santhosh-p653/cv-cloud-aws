"""
4_Morphological_Operations.py
------------------------------
Erosion, dilation, opening, closing, morphological gradient on a binary image.
"""

import app.utils.path_setup  # noqa: F401

import cv2
import numpy as np
import streamlit as st

from app.utils.image_io import to_display, resize_for_display
from app.utils.webcam import input_source_selector

st.set_page_config(page_title="Morphological Operations · CV Studio", layout="wide")
st.title("🔷 Morphological Operations")
st.caption(
    "Morphological operations transform shapes in binary (black-and-white) images "
    "using a structuring element (kernel) to probe each pixel neighborhood."
)

# ── Input ─────────────────────────────────────────────────────────────────────
img_bgr = input_source_selector(key_prefix="morph")
if img_bgr is None:
    st.info("Upload an image or take a webcam snapshot to get started.")
    st.stop()

img_bgr = resize_for_display(img_bgr)

# ── Sidebar controls ──────────────────────────────────────────────────────────
st.sidebar.header("Controls")

operation = st.sidebar.selectbox(
    "Operation",
    ["Erosion", "Dilation", "Opening", "Closing", "Gradient", "Top Hat", "Black Hat"],
)

kernel_shape = st.sidebar.selectbox(
    "Kernel shape",
    ["Rectangle", "Ellipse", "Cross"],
)

ksize = st.sidebar.slider("Kernel size", 1, 25, 5, step=2)
iterations = st.sidebar.slider("Iterations", 1, 10, 1)
thresh_val = st.sidebar.slider("Binary threshold", 0, 255, 127)
invert = st.sidebar.toggle("Invert binary image", value=False)

# ── Prepare binary image ──────────────────────────────────────────────────────
gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
flag = cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY
_, binary = cv2.threshold(gray, thresh_val, 255, flag)

# ── Build kernel ──────────────────────────────────────────────────────────────
shape_map = {
    "Rectangle": cv2.MORPH_RECT,
    "Ellipse": cv2.MORPH_ELLIPSE,
    "Cross": cv2.MORPH_CROSS,
}
kernel = cv2.getStructuringElement(shape_map[kernel_shape], (ksize, ksize))

# ── Apply operation ───────────────────────────────────────────────────────────
op_map = {
    "Erosion": cv2.MORPH_ERODE,
    "Dilation": cv2.MORPH_DILATE,
    "Opening": cv2.MORPH_OPEN,
    "Closing": cv2.MORPH_CLOSE,
    "Gradient": cv2.MORPH_GRADIENT,
    "Top Hat": cv2.MORPH_TOPHAT,
    "Black Hat": cv2.MORPH_BLACKHAT,
}
result = cv2.morphologyEx(binary, op_map[operation], kernel, iterations=iterations)

# ── Display ───────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns(3)
with col1:
    st.subheader("Original")
    st.image(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB), use_container_width=True)

with col2:
    st.subheader("Binary")
    st.image(binary, use_container_width=True, clamp=True)

with col3:
    st.subheader(operation)
    st.image(result, use_container_width=True, clamp=True)

# ── Metrics ───────────────────────────────────────────────────────────────────
white_before = int(np.sum(binary == 255))
white_after = int(np.sum(result == 255))
delta = white_after - white_before

m1, m2, m3 = st.columns(3)
m1.metric("White pixels (before)", f"{white_before:,}")
m2.metric("White pixels (after)", f"{white_after:,}")
m3.metric("Change", f"{delta:+,}")

with st.expander("How this works"):
    st.markdown(
        """
        All morphological operations work on **binary images** (pixels are either 0 or 255)
        using a **structuring element** — a small shape that probes each pixel's neighborhood.

        | Operation | Rule | Effect |
        |-----------|------|--------|
        | **Erosion** | White pixel only if ALL kernel pixels are white | Shrinks white regions, removes small dots |
        | **Dilation** | White pixel if ANY kernel pixel is white | Expands white regions, fills gaps |
        | **Opening** | Erosion → Dilation | Removes small white noise, preserves large objects |
        | **Closing** | Dilation → Erosion | Fills small holes inside white regions |
        | **Gradient** | Dilation − Erosion | Outline of white regions |
        | **Top Hat** | Original − Opening | Bright spots smaller than the kernel |
        | **Black Hat** | Closing − Original | Dark holes smaller than the kernel |

        The **kernel shape** changes which neighbors are considered:
        - Rectangle: all pixels in the box
        - Ellipse: circular neighborhood
        - Cross: only horizontal and vertical neighbors
        """
    )

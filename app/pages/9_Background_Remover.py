"""
9_Background_Remover.py
-----------------------
GrabCut-based foreground extraction.
No ML models. No GPU. Pure OpenCV graph-cut algorithm.
Supports uploaded images and webcam snapshots.
"""

import app.utils.path_setup  # noqa: F401

import cv2
import numpy as np
import streamlit as st

from app.utils.image_io import to_display, resize_for_display
from app.utils.webcam import input_source_selector

st.set_page_config(page_title="Background Remover · CV Studio", layout="wide")
st.title("✂️ Background Remover")
st.caption(
    "GrabCut separates foreground from background using iterative graph optimization. "
    "No trained model — just pixel color statistics and a clever boundary algorithm."
)

# ── Input ─────────────────────────────────────────────────────────────────────
img_bgr = input_source_selector(key_prefix="bg")
if img_bgr is None:
    st.info("Upload an image or take a webcam snapshot to get started.")
    st.stop()

img_bgr = resize_for_display(img_bgr, max_width=700)
h, w = img_bgr.shape[:2]

# ── Sidebar controls ──────────────────────────────────────────────────────────
st.sidebar.header("GrabCut settings")
iterations = st.sidebar.slider("Iterations", 1, 10, 5)
margin_pct = st.sidebar.slider(
    "Foreground rectangle margin (%)",
    1, 40, 10,
    help="How much border to treat as definite background. "
         "Lower = tighter box around subject.",
)
show_mask = st.sidebar.toggle("Show segmentation mask", value=False)
bg_color_hex = st.sidebar.color_picker("Background fill color", "#000000")
transparent_bg = st.sidebar.toggle("White background instead of fill", value=False)

st.sidebar.markdown("---")
st.sidebar.markdown(
    """
    **Tips for better results:**
    - Works best when the subject has reasonable contrast against the background
    - Increase iterations for finer boundaries
    - Decrease the margin if the subject fills most of the frame
    """
)

# ── Build foreground rectangle ────────────────────────────────────────────────
margin_x = int(w * margin_pct / 100)
margin_y = int(h * margin_pct / 100)
rect = (margin_x, margin_y, w - 2 * margin_x, h - 2 * margin_y)

# ── Run GrabCut ───────────────────────────────────────────────────────────────
mask = np.zeros((h, w), dtype=np.uint8)
bgd_model = np.zeros((1, 65), np.float64)
fgd_model = np.zeros((1, 65), np.float64)

try:
    cv2.grabCut(img_bgr, mask, rect, bgd_model, fgd_model, iterations, cv2.GC_INIT_WITH_RECT)
    fg_mask = np.where(
        (mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0
    ).astype(np.uint8)
    grabcut_ok = True
except cv2.error as e:
    st.error(f"GrabCut failed: {e}. Try a larger margin or more iterations.")
    grabcut_ok = False
    fg_mask = np.zeros((h, w), dtype=np.uint8)

# ── Post-process mask (slight morphological cleanup) ──────────────────────────
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, kernel)

# ── Apply mask to image ───────────────────────────────────────────────────────
result_bgr = cv2.bitwise_and(img_bgr, img_bgr, mask=fg_mask)

if transparent_bg:
    # White background
    white_bg = np.ones_like(img_bgr) * 255
    bg_inv = cv2.bitwise_and(white_bg, white_bg, mask=cv2.bitwise_not(fg_mask))
    result_bgr = cv2.add(result_bgr, bg_inv)
else:
    # Solid color background
    hex_c = bg_color_hex.lstrip("#")
    br = int(hex_c[4:6], 16)
    bg_b = int(hex_c[0:2], 16)
    bg_g = int(hex_c[2:4], 16)
    solid_bg = np.full_like(img_bgr, (bg_b, bg_g, br), dtype=np.uint8)
    bg_part = cv2.bitwise_and(solid_bg, solid_bg, mask=cv2.bitwise_not(fg_mask))
    result_bgr = cv2.add(result_bgr, bg_part)

# ── Visualise the GrabCut rectangle on a preview ─────────────────────────────
rect_preview = img_bgr.copy()
rx, ry, rw, rh = rect
cv2.rectangle(rect_preview, (rx, ry), (rx + rw, ry + rh), (0, 255, 0), 2)

# ── Display ───────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("Original + rect hint")
    st.image(cv2.cvtColor(rect_preview, cv2.COLOR_BGR2RGB), use_container_width=True)

with col2:
    if show_mask:
        st.subheader("Foreground mask")
        st.image(fg_mask, use_container_width=True, clamp=True)
    else:
        st.subheader("Original")
        st.image(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB), use_container_width=True)

with col3:
    st.subheader("Result")
    st.image(cv2.cvtColor(result_bgr, cv2.COLOR_BGR2RGB), use_container_width=True)

# ── Stats ─────────────────────────────────────────────────────────────────────
if grabcut_ok:
    fg_pixels = int(np.sum(fg_mask == 255))
    total_pixels = h * w
    pct = fg_pixels / total_pixels * 100
    m1, m2, m3 = st.columns(3)
    m1.metric("Foreground pixels", f"{fg_pixels:,}")
    m2.metric("Total pixels", f"{total_pixels:,}")
    m3.metric("Foreground %", f"{pct:.1f}%")

with st.expander("How GrabCut works"):
    st.markdown(
        """
        **GrabCut** is an iterative segmentation algorithm introduced by Rother et al. (2004).

        **Steps:**
        1. The user provides a rectangle that roughly encloses the foreground subject.
        2. Everything outside the rectangle is marked as definite background.
        3. OpenCV fits two **Gaussian Mixture Models (GMMs)** — one describing foreground
           pixel colors, one describing background pixel colors.
        4. A **graph** is built where each pixel is a node. Edges between adjacent pixels
           are weighted by color similarity. Edges to virtual "source" (foreground) and
           "sink" (background) nodes are weighted by the GMM probabilities.
        5. A **min-cut** algorithm finds the minimum-cost boundary separating foreground
           from background nodes.
        6. The GMMs are updated with the new labels and steps 4–5 repeat for `iterCount` iterations.

        **Result mask values:**
        - `GC_BGD` (0) — definite background
        - `GC_FGD` (1) — definite foreground
        - `GC_PR_BGD` (2) — probable background
        - `GC_PR_FGD` (3) — probable foreground

        We treat `1` and `3` as foreground to build the final mask.

        **No neural network. No weights file. No GPU.**
        Just color statistics and graph theory.

        📄 [Original paper — Rother et al. 2004](https://cvg.ethz.ch/teaching/cvl/2012/grabcut-siggraph04.pdf)
        """
    )

"""
3_Blurring.py
-------------
Deep-dive blur comparison: Gaussian vs Median vs Bilateral side-by-side
with an interactive kernel-size slider.
"""

import app.utils.path_setup  # noqa: F401

import cv2
import numpy as np
import streamlit as st

from app.utils.image_io import to_display, resize_for_display
from app.utils.webcam import input_source_selector

st.set_page_config(page_title="Blurring · CV Studio", layout="wide")
st.title("💧 Blurring")
st.caption(
    "Compare all three blur types at the same kernel size to see exactly how they differ."
)

# ── Input ─────────────────────────────────────────────────────────────────────
img_bgr = input_source_selector(key_prefix="blur")
if img_bgr is None:
    st.info("Upload an image or take a webcam snapshot to get started.")
    st.stop()

img_bgr = resize_for_display(img_bgr)

# ── Controls ──────────────────────────────────────────────────────────────────
st.sidebar.header("Controls")
ksize = st.sidebar.slider("Kernel size (Gaussian & Median)", 1, 31, 7, step=2)
sigma = st.sidebar.slider("Gaussian sigma (0 = auto)", 0, 20, 0)
bil_d = st.sidebar.slider("Bilateral diameter", 1, 25, 9)
bil_sc = st.sidebar.slider("Bilateral sigma color", 10, 200, 75)
bil_ss = st.sidebar.slider("Bilateral sigma space", 10, 200, 75)

# ── Processing ────────────────────────────────────────────────────────────────
gauss = cv2.GaussianBlur(img_bgr, (ksize, ksize), sigma)
median = cv2.medianBlur(img_bgr, ksize)
bilateral = cv2.bilateralFilter(img_bgr, bil_d, bil_sc, bil_ss)

# ── Display — 2×2 grid ────────────────────────────────────────────────────────
c1, c2 = st.columns(2)
c3, c4 = st.columns(2)

with c1:
    st.subheader("Original")
    st.image(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB), use_container_width=True)

with c2:
    st.subheader(f"Gaussian  (k={ksize}, σ={sigma})")
    st.image(to_display(gauss), use_container_width=True)

with c3:
    st.subheader(f"Median  (k={ksize})")
    st.image(to_display(median), use_container_width=True)

with c4:
    st.subheader(f"Bilateral  (d={bil_d}, σc={bil_sc}, σs={bil_ss})")
    st.image(to_display(bilateral), use_container_width=True)

# ── Difference maps ───────────────────────────────────────────────────────────
if st.sidebar.toggle("Show difference maps", value=False):
    st.subheader("Difference from original (amplified ×5)")
    d1, d2, d3 = st.columns(3)

    def diff_map(a, b):
        d = cv2.absdiff(a, b)
        return cv2.convertScaleAbs(d, alpha=5)

    with d1:
        st.caption("Gaussian diff")
        st.image(to_display(diff_map(img_bgr, gauss)), use_container_width=True)
    with d2:
        st.caption("Median diff")
        st.image(to_display(diff_map(img_bgr, median)), use_container_width=True)
    with d3:
        st.caption("Bilateral diff")
        st.image(to_display(diff_map(img_bgr, bilateral)), use_container_width=True)

with st.expander("How this works"):
    st.markdown(
        """
        All three blurs replace each pixel with a weighted combination of its neighbors,
        but the *weighting rule* differs:

        | Type | Rule | Best for |
        |------|------|---------|
        | Gaussian | Bell-curve spatial weight | General smoothing, noise reduction |
        | Median | Rank-order (median value wins) | Salt-and-pepper noise |
        | Bilateral | Spatial + color similarity weight | Smoothing while keeping edges sharp |

        Notice that Bilateral keeps hard edges (text, object boundaries) crisp while
        Gaussian softens them. Median replaces single noisy pixels but blurs less than Gaussian
        at the same kernel size.
        """
    )

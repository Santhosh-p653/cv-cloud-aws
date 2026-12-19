"""
6_Histograms.py
---------------
Grayscale and RGB channel histograms, histogram equalisation, CLAHE.
Uses matplotlib for the histogram plot rendered inside Streamlit.
"""

import app.utils.path_setup  # noqa: F401

import cv2
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt

from app.utils.image_io import to_display, resize_for_display
from app.utils.webcam import input_source_selector

st.set_page_config(page_title="Histograms · CV Studio", layout="wide")
st.title("📊 Histograms")
st.caption(
    "A histogram counts how many pixels in the image have each possible intensity value "
    "(0–255). It is a compact summary of the tonal distribution."
)

# ── Input ─────────────────────────────────────────────────────────────────────
img_bgr = input_source_selector(key_prefix="hist")
if img_bgr is None:
    st.info("Upload an image or take a webcam snapshot to get started.")
    st.stop()

img_bgr = resize_for_display(img_bgr)
gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

# ── Sidebar controls ──────────────────────────────────────────────────────────
st.sidebar.header("Controls")
mode = st.sidebar.radio("Histogram type", ["Grayscale", "RGB channels"])
enhancement = st.sidebar.selectbox(
    "Enhancement",
    ["None", "Histogram Equalisation", "CLAHE"],
)
clip_limit = st.sidebar.slider("CLAHE clip limit", 0.5, 10.0, 2.0, step=0.5)
tile_size = st.sidebar.select_slider("CLAHE tile grid size", [4, 8, 16, 32], value=8)

# ── Enhancement ───────────────────────────────────────────────────────────────
if enhancement == "Histogram Equalisation":
    enhanced_gray = cv2.equalizeHist(gray)
    # apply per-channel for colour
    b, g, r = cv2.split(img_bgr)
    enhanced_bgr = cv2.merge([cv2.equalizeHist(b), cv2.equalizeHist(g), cv2.equalizeHist(r)])

elif enhancement == "CLAHE":
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tile_size, tile_size))
    enhanced_gray = clahe.apply(gray)
    b, g, r = cv2.split(img_bgr)
    enhanced_bgr = cv2.merge([clahe.apply(b), clahe.apply(g), clahe.apply(r)])

else:
    enhanced_gray = gray
    enhanced_bgr = img_bgr

# ── Histogram helper ──────────────────────────────────────────────────────────
def plot_histogram(images_and_labels, colors):
    fig, ax = plt.subplots(figsize=(7, 2.5))
    fig.patch.set_facecolor("#0E1117")
    ax.set_facecolor("#1E2130")
    ax.tick_params(colors="white")
    ax.spines[:].set_color("#444")
    ax.set_xlabel("Pixel intensity", color="white", fontsize=8)
    ax.set_ylabel("Count", color="white", fontsize=8)
    for img, label, color in zip(images_and_labels, [""] * len(images_and_labels), colors):
        h = cv2.calcHist([img], [0], None, [256], [0, 256])
        ax.plot(h, color=color, linewidth=1, alpha=0.85)
    ax.legend(images_and_labels, fontsize=7, labelcolor="white",
              facecolor="#1E2130", edgecolor="#444")
    return fig


# ── Display ───────────────────────────────────────────────────────────────────
col_img, col_hist = st.columns([1, 1])

if mode == "Grayscale":
    with col_img:
        st.subheader("Original → Enhanced")
        ci, ce = st.columns(2)
        ci.image(gray, caption="Original", use_container_width=True, clamp=True)
        ce.image(enhanced_gray, caption=enhancement or "Original", use_container_width=True, clamp=True)

    with col_hist:
        st.subheader("Histogram")
        fig = plot_histogram(
            [gray, enhanced_gray],
            ["#aaaaaa", "#5C3EE8"],
        )
        st.pyplot(fig)
        plt.close(fig)

else:  # RGB channels
    with col_img:
        st.subheader("Original → Enhanced")
        ci, ce = st.columns(2)
        ci.image(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB),
                 caption="Original", use_container_width=True)
        ce.image(cv2.cvtColor(enhanced_bgr, cv2.COLOR_BGR2RGB),
                 caption=enhancement or "Original", use_container_width=True)

    with col_hist:
        st.subheader("Per-channel histograms")
        b_orig, g_orig, r_orig = cv2.split(img_bgr)
        b_enh, g_enh, r_enh = cv2.split(enhanced_bgr)

        fig, axes = plt.subplots(3, 1, figsize=(7, 5), sharex=True)
        fig.patch.set_facecolor("#0E1117")
        channel_data = [
            (b_orig, b_enh, "Blue",  "#4488ff"),
            (g_orig, g_enh, "Green", "#44ff88"),
            (r_orig, r_enh, "Red",   "#ff4444"),
        ]
        for ax, (orig_ch, enh_ch, name, color) in zip(axes, channel_data):
            ax.set_facecolor("#1E2130")
            ax.tick_params(colors="white", labelsize=7)
            ax.spines[:].set_color("#444")
            h_orig = cv2.calcHist([orig_ch], [0], None, [256], [0, 256])
            h_enh  = cv2.calcHist([enh_ch],  [0], None, [256], [0, 256])
            ax.plot(h_orig, color="#555", linewidth=1, label="original")
            ax.plot(h_enh,  color=color,  linewidth=1, label="enhanced")
            ax.set_ylabel(name, color="white", fontsize=7)
        axes[-1].set_xlabel("Intensity", color="white", fontsize=8)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

# ── Stats ─────────────────────────────────────────────────────────────────────
st.subheader("Image statistics")
s1, s2, s3, s4 = st.columns(4)
s1.metric("Mean brightness", f"{gray.mean():.1f}")
s2.metric("Std deviation", f"{gray.std():.1f}")
s3.metric("Min pixel", int(gray.min()))
s4.metric("Max pixel", int(gray.max()))

with st.expander("How this works"):
    st.markdown(
        """
        **Histogram** — a bar chart where the x-axis is pixel intensity (0–255) and the
        y-axis is the count of pixels at that value. A histogram crowded on the left = dark image.
        On the right = bright image. Spread across the full range = good contrast.

        **Histogram Equalisation** — redistributes intensities to span the full 0–255 range
        by applying the cumulative distribution function (CDF) of the original histogram
        as a mapping function. Can over-amplify noise in uniform regions.

        **CLAHE (Contrast Limited AHE)** — applies equalisation locally to small tiles
        (`tileGridSize`). The `clipLimit` caps how aggressively any single bin can be boosted,
        preventing noise amplification. Best for images with uneven lighting.
        """
    )

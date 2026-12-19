"""
2_Image_Filters.py
------------------
Gaussian, median, bilateral blur + sharpening + edge detection
(Canny, Sobel, Laplacian) with side-by-side comparison.
"""

import app.utils.path_setup  # noqa: F401

import cv2
import numpy as np
import streamlit as st

from app.utils.image_io import to_display, resize_for_display
from app.utils.webcam import input_source_selector

st.set_page_config(page_title="Image Filters · CV Studio", layout="wide")
st.title("🌀 Image Filters")
st.caption(
    "A filter slides a small matrix (kernel) across the image. At each position it "
    "multiplies itself against the pixels underneath and sums the result — that sum "
    "becomes the output pixel. This is convolution."
)

# ── Input ─────────────────────────────────────────────────────────────────────
img_bgr = input_source_selector(key_prefix="filt")
if img_bgr is None:
    st.info("Upload an image or take a webcam snapshot to get started.")
    st.stop()

img_bgr = resize_for_display(img_bgr)
gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

# ── Sidebar controls ──────────────────────────────────────────────────────────
st.sidebar.header("Controls")
operation = st.sidebar.selectbox(
    "Operation",
    [
        "Gaussian Blur",
        "Median Blur",
        "Bilateral Filter",
        "Sharpen",
        "Edge — Canny",
        "Edge — Sobel",
        "Edge — Laplacian",
    ],
)

result = None
params_md = ""

if operation == "Gaussian Blur":
    ksize = st.sidebar.slider("Kernel size", 1, 31, 5, step=2)
    sigma = st.sidebar.slider("Sigma (0 = auto)", 0, 10, 0)
    result = cv2.GaussianBlur(img_bgr, (ksize, ksize), sigma)
    params_md = f"`ksize=({ksize},{ksize})` `sigmaX={sigma}`"

elif operation == "Median Blur":
    ksize = st.sidebar.slider("Kernel size", 1, 21, 5, step=2)
    result = cv2.medianBlur(img_bgr, ksize)
    params_md = f"`ksize={ksize}`"

elif operation == "Bilateral Filter":
    d = st.sidebar.slider("Diameter", 1, 20, 9)
    sigma_color = st.sidebar.slider("Sigma color", 10, 200, 75)
    sigma_space = st.sidebar.slider("Sigma space", 10, 200, 75)
    result = cv2.bilateralFilter(img_bgr, d, sigma_color, sigma_space)
    params_md = f"`d={d}` `sigmaColor={sigma_color}` `sigmaSpace={sigma_space}`"

elif operation == "Sharpen":
    strength = st.sidebar.slider("Strength", 1, 5, 1)
    center = 1 + 4 * strength
    kernel = np.array([[0, -strength, 0],
                       [-strength, center, -strength],
                       [0, -strength, 0]], dtype=np.float32)
    result = cv2.filter2D(img_bgr, -1, kernel)
    params_md = f"`strength={strength}` (center={center})"

elif operation == "Edge — Canny":
    t1 = st.sidebar.slider("Threshold 1 (lower)", 0, 255, 100)
    t2 = st.sidebar.slider("Threshold 2 (upper)", 0, 255, 200)
    blur_before = st.sidebar.toggle("Gaussian blur first", value=True)
    src = cv2.GaussianBlur(gray, (5, 5), 0) if blur_before else gray
    result = cv2.Canny(src, t1, t2)
    params_md = f"`threshold1={t1}` `threshold2={t2}`"

elif operation == "Edge — Sobel":
    ksize = st.sidebar.select_slider("Kernel size", [1, 3, 5, 7], value=3)
    direction = st.sidebar.radio("Direction", ["Both", "X only", "Y only"])
    sx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=ksize)
    sy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=ksize)
    if direction == "X only":
        result = cv2.convertScaleAbs(sx)
    elif direction == "Y only":
        result = cv2.convertScaleAbs(sy)
    else:
        result = cv2.convertScaleAbs(cv2.magnitude(sx, sy))
    params_md = f"`ksize={ksize}` `direction={direction}`"

else:  # Laplacian
    ksize = st.sidebar.select_slider("Kernel size", [1, 3, 5, 7], value=3)
    lap = cv2.Laplacian(gray, cv2.CV_64F, ksize=ksize)
    result = cv2.convertScaleAbs(lap)
    params_md = f"`ksize={ksize}`"

# ── Display ───────────────────────────────────────────────────────────────────
col1, col2 = st.columns(2)
with col1:
    st.subheader("Original")
    st.image(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB), use_container_width=True)

with col2:
    st.subheader(operation)
    st.caption(params_md)
    st.image(to_display(result), use_container_width=True)

# ── Theory ────────────────────────────────────────────────────────────────────
with st.expander("How this works"):
    st.markdown(
        """
        **Gaussian Blur** — weights nearby pixels with a bell-curve. Larger kernel = more blur.
        Natural-looking softening identical to photographic defocus.

        **Median Blur** — replaces each pixel with the *median* of its neighborhood.
        Uniquely resistant to salt-and-pepper noise because extreme outliers don't influence the median.

        **Bilateral Filter** — blurs while preserving edges. Considers both spatial distance *and*
        color similarity. Pixels across a sharp color boundary are not blended together.

        **Sharpen** — a kernel that boosts the center pixel and subtracts its neighbors.
        Makes intensity transitions more abrupt, which the eye reads as "sharper."

        **Canny** — multi-stage pipeline: Gaussian blur → Sobel gradient → non-maximum suppression
        → double threshold → edge tracking by hysteresis. The gold standard for edge detection.

        **Sobel** — first derivative (gradient) in X and/or Y direction.
        `CV_64F` output captures negative gradients too.

        **Laplacian** — second derivative. Crosses zero at edges regardless of direction.
        More sensitive to noise than Sobel or Canny.
        """
    )

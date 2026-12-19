"""
7_Geometric_Transforms.py
--------------------------
Rotate, flip, resize, translate, affine warp and perspective warp.
"""

import app.utils.path_setup  # noqa: F401

import cv2
import numpy as np
import streamlit as st

from app.utils.image_io import to_display, resize_for_display
from app.utils.webcam import input_source_selector

st.set_page_config(page_title="Geometric Transforms · CV Studio", layout="wide")
st.title("🔄 Geometric Transforms")
st.caption(
    "Geometric transforms move pixels to new locations without changing their values. "
    "They include rotation, scaling, flipping, and warping."
)

# ── Input ─────────────────────────────────────────────────────────────────────
img_bgr = input_source_selector(key_prefix="geo")
if img_bgr is None:
    st.info("Upload an image or take a webcam snapshot to get started.")
    st.stop()

img_bgr = resize_for_display(img_bgr)
h, w = img_bgr.shape[:2]

# ── Sidebar controls ──────────────────────────────────────────────────────────
st.sidebar.header("Controls")
transform = st.sidebar.selectbox(
    "Transform",
    ["Rotate", "Flip", "Resize", "Translate", "Affine Warp", "Perspective Warp"],
)

result = img_bgr.copy()
info_md = ""

if transform == "Rotate":
    angle = st.sidebar.slider("Angle (°)", -180, 180, 45)
    scale = st.sidebar.slider("Scale", 0.1, 3.0, 1.0, step=0.05)
    expand = st.sidebar.toggle("Expand canvas to fit", value=False)

    cx, cy = w // 2, h // 2
    M = cv2.getRotationMatrix2D((cx, cy), angle, scale)

    if expand:
        cos_a = abs(M[0, 0])
        sin_a = abs(M[0, 1])
        new_w = int(h * sin_a + w * cos_a)
        new_h = int(h * cos_a + w * sin_a)
        M[0, 2] += (new_w / 2) - cx
        M[1, 2] += (new_h / 2) - cy
        result = cv2.warpAffine(img_bgr, M, (new_w, new_h))
    else:
        result = cv2.warpAffine(img_bgr, M, (w, h))
    info_md = f"angle={angle}°  scale={scale}  center=({cx},{cy})"

elif transform == "Flip":
    direction = st.sidebar.radio("Direction", ["Horizontal", "Vertical", "Both"])
    flip_code = {"Horizontal": 1, "Vertical": 0, "Both": -1}[direction]
    result = cv2.flip(img_bgr, flip_code)
    info_md = f"flipCode={flip_code}"

elif transform == "Resize":
    method = st.sidebar.radio("Specify by", ["Scale factor", "Fixed size"])
    interp_name = st.sidebar.selectbox(
        "Interpolation", ["INTER_LINEAR", "INTER_AREA", "INTER_CUBIC", "INTER_NEAREST"]
    )
    interp_map = {
        "INTER_LINEAR": cv2.INTER_LINEAR,
        "INTER_AREA": cv2.INTER_AREA,
        "INTER_CUBIC": cv2.INTER_CUBIC,
        "INTER_NEAREST": cv2.INTER_NEAREST,
    }
    interp = interp_map[interp_name]

    if method == "Scale factor":
        fx = st.sidebar.slider("Scale X", 0.1, 4.0, 1.0, step=0.05)
        fy = st.sidebar.slider("Scale Y", 0.1, 4.0, 1.0, step=0.05)
        result = cv2.resize(img_bgr, None, fx=fx, fy=fy, interpolation=interp)
        info_md = f"fx={fx} fy={fy} interp={interp_name}"
    else:
        new_w = st.sidebar.slider("Width (px)", 32, 1920, min(w, 640))
        new_h = st.sidebar.slider("Height (px)", 32, 1080, min(h, 480))
        result = cv2.resize(img_bgr, (new_w, new_h), interpolation=interp)
        info_md = f"size=({new_w},{new_h}) interp={interp_name}"

elif transform == "Translate":
    tx = st.sidebar.slider("Translate X (px)", -w, w, 50)
    ty = st.sidebar.slider("Translate Y (px)", -h, h, 50)
    M = np.float32([[1, 0, tx], [0, 1, ty]])
    result = cv2.warpAffine(img_bgr, M, (w, h))
    info_md = f"tx={tx} ty={ty}"

elif transform == "Affine Warp":
    st.sidebar.markdown("**Source points** (as % of image dimensions)")
    sp1x = st.sidebar.slider("P1 x%", 0, 100, 0)
    sp1y = st.sidebar.slider("P1 y%", 0, 100, 0)
    sp2x = st.sidebar.slider("P2 x%", 0, 100, 100)
    sp2y = st.sidebar.slider("P2 y%", 0, 100, 0)
    sp3x = st.sidebar.slider("P3 x%", 0, 100, 0)
    sp3y = st.sidebar.slider("P3 y%", 0, 100, 100)

    src_pts = np.float32([
        [w * sp1x / 100, h * sp1y / 100],
        [w * sp2x / 100, h * sp2y / 100],
        [w * sp3x / 100, h * sp3y / 100],
    ])
    dst_pts = np.float32([[0, 0], [w, 0], [0, h]])
    M = cv2.getAffineTransform(src_pts, dst_pts)
    result = cv2.warpAffine(img_bgr, M, (w, h))
    info_md = "3-point affine warp"

else:  # Perspective Warp
    st.sidebar.markdown("**Corner offsets** (px inward from each corner)")
    tl = st.sidebar.slider("Top-left inset", 0, min(w, h) // 2, 50)
    tr = st.sidebar.slider("Top-right inset", 0, min(w, h) // 2, 50)
    br = st.sidebar.slider("Bottom-right inset", 0, min(w, h) // 2, 50)
    bl = st.sidebar.slider("Bottom-left inset", 0, min(w, h) // 2, 50)

    src_pts = np.float32([
        [tl, tl], [w - tr, tr], [w - br, h - br], [bl, h - bl]
    ])
    dst_pts = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    M = cv2.getPerspectiveTransform(src_pts, dst_pts)
    result = cv2.warpPerspective(img_bgr, M, (w, h))
    info_md = f"4-point perspective warp (insets tl={tl} tr={tr} br={br} bl={bl})"

# ── Display ───────────────────────────────────────────────────────────────────
col1, col2 = st.columns(2)
with col1:
    st.subheader("Original")
    st.caption(f"{w}×{h} px")
    st.image(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB), use_container_width=True)

with col2:
    rh, rw = result.shape[:2]
    st.subheader(transform)
    st.caption(f"{rw}×{rh} px  ·  {info_md}")
    st.image(to_display(result), use_container_width=True)

with st.expander("How this works"):
    st.markdown(
        """
        **Rotation** uses a 2×3 affine matrix `M` built by `cv2.getRotationMatrix2D`.
        Every pixel `(x, y)` maps to `(x·cosθ − y·sinθ + cx, x·sinθ + y·cosθ + cy)`.

        **Flip** simply reverses the array along the chosen axis — no matrix needed.

        **Resize** resamples the grid to a new size. `INTER_AREA` averages pixel blocks
        (best for shrinking). `INTER_LINEAR` / `INTER_CUBIC` interpolate between pixels
        (best for enlarging).

        **Translate** is an affine transform with identity rotation and an offset.

        **Affine Warp** maps three source points to three destination points.
        Parallel lines remain parallel. Defined by a 2×3 matrix.

        **Perspective Warp** maps four source points to four destination points.
        Parallel lines may converge — the "document scanner" effect. Defined by a 3×3 homography matrix.
        """
    )

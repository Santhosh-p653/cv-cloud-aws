"""
5_Contour_Detection.py
----------------------
Find and draw contours, bounding boxes, bounding circles.
Displays area, perimeter, and hierarchy per contour.
"""

import app.utils.path_setup  # noqa: F401

import cv2
import numpy as np
import streamlit as st

from app.utils.image_io import to_display, resize_for_display
from app.utils.webcam import input_source_selector

st.set_page_config(page_title="Contour Detection · CV Studio", layout="wide")
st.title("📐 Contour Detection")
st.caption(
    "A contour is a curve joining all continuous boundary points that share the same "
    "color or intensity. Finding contours = tracing the outlines of objects in a binary image."
)

# ── Input ─────────────────────────────────────────────────────────────────────
img_bgr = input_source_selector(key_prefix="cnt")
if img_bgr is None:
    st.info("Upload an image or take a webcam snapshot to get started.")
    st.stop()

img_bgr = resize_for_display(img_bgr)

# ── Sidebar controls ──────────────────────────────────────────────────────────
st.sidebar.header("Controls")

thresh_method = st.sidebar.selectbox("Threshold method", ["Binary", "Otsu", "Canny edges"])
thresh_val = st.sidebar.slider("Threshold value", 0, 255, 127)
min_area = st.sidebar.slider("Min contour area (px²)", 0, 5000, 100)
draw_mode = st.sidebar.multiselect(
    "Draw",
    ["Contours", "Bounding rectangles", "Enclosing circles"],
    default=["Contours"],
)
contour_color = st.sidebar.color_picker("Contour color", "#00FF00")
thickness = st.sidebar.slider("Line thickness", 1, 5, 2)

retrieval = st.sidebar.selectbox(
    "Retrieval mode",
    ["RETR_EXTERNAL", "RETR_LIST", "RETR_TREE"],
)
retr_map = {
    "RETR_EXTERNAL": cv2.RETR_EXTERNAL,
    "RETR_LIST": cv2.RETR_LIST,
    "RETR_TREE": cv2.RETR_TREE,
}

# ── Helpers ───────────────────────────────────────────────────────────────────
def hex_to_bgr(hex_color: str):
    hex_color = hex_color.lstrip("#")
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    return (b, g, r)


# ── Build binary image ────────────────────────────────────────────────────────
gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

if thresh_method == "Binary":
    _, binary = cv2.threshold(gray, thresh_val, 255, cv2.THRESH_BINARY)
elif thresh_method == "Otsu":
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
else:  # Canny
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    binary = cv2.Canny(blurred, thresh_val, thresh_val * 2)

# ── Find contours ─────────────────────────────────────────────────────────────
contours, hierarchy = cv2.findContours(binary, retr_map[retrieval], cv2.CHAIN_APPROX_SIMPLE)
contours = [c for c in contours if cv2.contourArea(c) >= min_area]

# ── Draw on a copy ────────────────────────────────────────────────────────────
canvas = img_bgr.copy()
color_bgr = hex_to_bgr(contour_color)

if "Contours" in draw_mode:
    cv2.drawContours(canvas, contours, -1, color_bgr, thickness)

if "Bounding rectangles" in draw_mode:
    for c in contours:
        x, y, w, h = cv2.boundingRect(c)
        cv2.rectangle(canvas, (x, y), (x + w, y + h), (255, 165, 0), thickness)

if "Enclosing circles" in draw_mode:
    for c in contours:
        (cx, cy), radius = cv2.minEnclosingCircle(c)
        cv2.circle(canvas, (int(cx), int(cy)), int(radius), (0, 165, 255), thickness)

# ── Display ───────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns(3)
with col1:
    st.subheader("Original")
    st.image(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB), use_container_width=True)
with col2:
    st.subheader("Binary mask")
    st.image(binary, use_container_width=True, clamp=True)
with col3:
    st.subheader(f"Contours ({len(contours)} found)")
    st.image(to_display(canvas), use_container_width=True)

# ── Metrics table ─────────────────────────────────────────────────────────────
if contours:
    st.subheader("Contour measurements")
    rows = []
    for i, c in enumerate(contours[:50]):  # cap at 50 rows
        area = cv2.contourArea(c)
        perim = cv2.arcLength(c, True)
        x, y, w, h = cv2.boundingRect(c)
        rows.append({
            "#": i + 1,
            "Area (px²)": f"{area:.0f}",
            "Perimeter (px)": f"{perim:.1f}",
            "Bounding box": f"x={x} y={y} w={w} h={h}",
        })
    st.dataframe(rows, use_container_width=True)
    if len(contours) > 50:
        st.caption(f"Showing first 50 of {len(contours)} contours.")

with st.expander("How this works"):
    st.markdown(
        """
        **Pipeline:**
        1. Convert to grayscale
        2. Apply threshold to get a binary image
        3. `cv2.findContours` traces boundaries of white regions

        **Retrieval modes:**
        - `RETR_EXTERNAL` — outermost contours only (ignores holes)
        - `RETR_LIST` — all contours, no parent-child relationship
        - `RETR_TREE` — full hierarchy (contours inside contours)

        **Measurements:**
        - `cv2.contourArea()` — area enclosed by the contour in pixels²
        - `cv2.arcLength(c, True)` — perimeter (True = closed curve)
        - `cv2.boundingRect()` — smallest upright rectangle around the contour
        - `cv2.minEnclosingCircle()` — smallest circle that fits the contour
        """
    )

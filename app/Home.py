"""
Home.py — CV Studio landing page
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

st.set_page_config(
    page_title="CV Studio",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.title("🎥 CV Studio")
st.caption("Interactive Computer Vision — OpenCV only, no ML models, runs in your browser.")

st.markdown(
    """
    CV Studio is a hands-on playground for exploring the building blocks of Computer Vision.
    Upload an image, use your webcam, or draw on a virtual canvas — every operation runs live.
    """
)

st.divider()

# ── Page cards ────────────────────────────────────────────────────────────────
st.subheader("Choose a topic")

pages = [
    ("🎨", "Color Spaces",             "Convert between RGB, Grayscale, HSV and LAB. Split individual channels."),
    ("🌀", "Image Filters",            "Gaussian, median, bilateral blur. Sharpen. Canny, Sobel, Laplacian edges."),
    ("💧", "Blurring",                 "Compare blur types with a live kernel-size slider."),
    ("🔷", "Morphological Operations", "Erosion, dilation, opening, closing and morphological gradient."),
    ("📐", "Contour Detection",        "Find object boundaries, draw bounding boxes, measure area and perimeter."),
    ("📊", "Histograms",               "Tonal distribution, histogram equalisation and CLAHE."),
    ("🔄", "Geometric Transforms",     "Rotate, flip, resize, translate, affine and perspective warp."),
    ("✏️", "Drawing Objects",          "Draw shapes and text on a whiteboard canvas or live webcam feed."),
    ("✂️", "Background Remover",       "GrabCut foreground extraction — no model required."),
]

cols = st.columns(3)
for i, (icon, title, desc) in enumerate(pages):
    with cols[i % 3]:
        st.markdown(
            f"""
            <div style="
                background:#1E2130;
                border-radius:10px;
                padding:18px 16px;
                margin-bottom:16px;
                border:1px solid #2e3250;
            ">
                <div style="font-size:1.6rem">{icon}</div>
                <div style="font-weight:600;font-size:1rem;margin:6px 0 4px">{title}</div>
                <div style="font-size:0.82rem;color:#aaa">{desc}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.divider()

# ── Quick-start ───────────────────────────────────────────────────────────────
with st.expander("Quick-start guide"):
    st.markdown(
        """
        1. Pick a page from the **sidebar** on the left.
        2. Choose **Upload image** or **Webcam** as your input source.
        3. Adjust the sliders and controls — the result updates instantly.
        4. Uploaded files and webcam snapshots are automatically deleted after **20 minutes**.

        **Run locally:**
        ```bash
        git clone https://github.com/Santhosh-p653/cv-cloud-aws.git
        cd cv-cloud-aws
        uv sync
        uv run streamlit run app/Home.py
        ```
        """
    )

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <hr style="margin-top:2rem"/>
    <div style="text-align:center;font-size:0.8rem;color:#666">
        Built by <a href="https://github.com/Santhosh-p653" target="_blank">@Santhosh-p653</a> ·
        <a href="https://github.com/Santhosh-p653/cv-cloud-aws" target="_blank">GitHub</a> ·
        MIT License
    </div>
    """,
    unsafe_allow_html=True,
)

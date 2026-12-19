"""
8_Drawing_Objects.py
--------------------
Virtual whiteboard canvas + webcam annotation.
Draw lines, rectangles, circles, polygons and text using sidebar controls.
Shapes are accumulated in st.session_state so they persist across rerenders.
"""

import app.utils.path_setup  # noqa: F401

import cv2
import numpy as np
import streamlit as st

st.set_page_config(page_title="Drawing Objects · CV Studio", layout="wide")
st.title("✏️ Drawing Objects")
st.caption(
    "Build up a drawing by adding shapes one at a time on a whiteboard canvas "
    "or on top of a webcam snapshot."
)

# ── Session state initialisation ──────────────────────────────────────────────
if "draw_shapes" not in st.session_state:
    st.session_state.draw_shapes = []          # list of shape dicts
if "draw_base" not in st.session_state:
    st.session_state.draw_base = None          # base image (canvas or webcam frame)

# ── Helper ────────────────────────────────────────────────────────────────────
def hex_to_bgr(hex_color: str):
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (b, g, r)


def render_canvas(base: np.ndarray, shapes: list) -> np.ndarray:
    img = base.copy()
    for s in shapes:
        t = s["type"]
        c = s["color"]
        th = s["thickness"]
        if t == "Line":
            cv2.line(img, s["pt1"], s["pt2"], c, th)
        elif t == "Rectangle":
            cv2.rectangle(img, s["pt1"], s["pt2"], c, th)
        elif t == "Circle":
            cv2.circle(img, s["center"], s["radius"], c, th)
        elif t == "Ellipse":
            cv2.ellipse(img, s["center"], s["axes"], s["angle"], 0, 360, c, th)
        elif t == "Polygon":
            pts = np.array(s["points"], dtype=np.int32)
            cv2.polylines(img, [pts], isClosed=True, color=c, thickness=th)
        elif t == "Text":
            cv2.putText(img, s["text"], s["org"], cv2.FONT_HERSHEY_SIMPLEX,
                        s["scale"], c, th, cv2.LINE_AA)
    return img


# ── Sidebar — base canvas ─────────────────────────────────────────────────────
st.sidebar.header("Canvas")
canvas_source = st.sidebar.radio("Base", ["White canvas", "Webcam snapshot"])
canvas_w = st.sidebar.slider("Width", 320, 1280, 800, step=16)
canvas_h = st.sidebar.slider("Height", 240, 720, 500, step=16)

if canvas_source == "White canvas":
    base = np.ones((canvas_h, canvas_w, 3), dtype=np.uint8) * 255
    st.session_state.draw_base = base
else:
    snapshot = st.sidebar.camera_input("Take a photo")
    if snapshot is not None:
        file_bytes = np.asarray(bytearray(snapshot.read()), dtype=np.uint8)
        frame = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        if frame is not None:
            frame = cv2.resize(frame, (canvas_w, canvas_h))
            st.session_state.draw_base = frame
    if st.session_state.draw_base is None:
        base = np.ones((canvas_h, canvas_w, 3), dtype=np.uint8) * 255
        st.session_state.draw_base = base

base = st.session_state.draw_base

# ── Sidebar — shape controls ──────────────────────────────────────────────────
st.sidebar.header("Add a shape")
shape_type = st.sidebar.selectbox(
    "Shape", ["Line", "Rectangle", "Circle", "Ellipse", "Polygon", "Text"]
)
color_hex = st.sidebar.color_picker("Color", "#FF0000")
color_bgr = hex_to_bgr(color_hex)
thickness = st.sidebar.slider("Thickness (-1 = fill)", -1, 20, 2)

shape_data = {"type": shape_type, "color": color_bgr, "thickness": thickness}

h_max, w_max = base.shape[:2]

if shape_type == "Line":
    x1 = st.sidebar.slider("X1", 0, w_max, 50)
    y1 = st.sidebar.slider("Y1", 0, h_max, 50)
    x2 = st.sidebar.slider("X2", 0, w_max, 300)
    y2 = st.sidebar.slider("Y2", 0, h_max, 200)
    shape_data.update({"pt1": (x1, y1), "pt2": (x2, y2)})

elif shape_type == "Rectangle":
    x1 = st.sidebar.slider("X1 (top-left)", 0, w_max, 50)
    y1 = st.sidebar.slider("Y1 (top-left)", 0, h_max, 50)
    x2 = st.sidebar.slider("X2 (bottom-right)", 0, w_max, 300)
    y2 = st.sidebar.slider("Y2 (bottom-right)", 0, h_max, 200)
    shape_data.update({"pt1": (x1, y1), "pt2": (x2, y2)})

elif shape_type == "Circle":
    cx = st.sidebar.slider("Center X", 0, w_max, w_max // 2)
    cy = st.sidebar.slider("Center Y", 0, h_max, h_max // 2)
    r = st.sidebar.slider("Radius", 1, min(w_max, h_max) // 2, 80)
    shape_data.update({"center": (cx, cy), "radius": r})

elif shape_type == "Ellipse":
    cx = st.sidebar.slider("Center X", 0, w_max, w_max // 2)
    cy = st.sidebar.slider("Center Y", 0, h_max, h_max // 2)
    ax = st.sidebar.slider("Axis X (semi-major)", 1, w_max // 2, 120)
    ay = st.sidebar.slider("Axis Y (semi-minor)", 1, h_max // 2, 60)
    angle = st.sidebar.slider("Rotation angle", 0, 180, 0)
    shape_data.update({"center": (cx, cy), "axes": (ax, ay), "angle": angle})

elif shape_type == "Polygon":
    st.sidebar.markdown("Enter comma-separated `x,y` pairs (one per line):")
    default_pts = "100,100\n300,80\n400,250\n200,350\n50,250"
    pts_text = st.sidebar.text_area("Points", default_pts, height=120)
    try:
        points = []
        for line in pts_text.strip().splitlines():
            x_str, y_str = line.strip().split(",")
            points.append([int(x_str.strip()), int(y_str.strip())])
        shape_data["points"] = points
    except Exception:
        st.sidebar.error("Invalid format. Use x,y per line.")
        shape_data["points"] = [[100, 100], [300, 80], [400, 250]]

else:  # Text
    text_str = st.sidebar.text_input("Text", "CV Studio")
    org_x = st.sidebar.slider("Origin X", 0, w_max, 50)
    org_y = st.sidebar.slider("Origin Y", 0, h_max, 80)
    font_scale = st.sidebar.slider("Font scale", 0.3, 5.0, 1.0, step=0.1)
    shape_data.update({"text": text_str, "org": (org_x, org_y), "scale": font_scale})

# ── Add / clear buttons ───────────────────────────────────────────────────────
col_add, col_undo, col_clear = st.sidebar.columns(3)
if col_add.button("➕ Add"):
    st.session_state.draw_shapes.append(shape_data)

if col_undo.button("↩ Undo") and st.session_state.draw_shapes:
    st.session_state.draw_shapes.pop()

if col_clear.button("🗑 Clear"):
    st.session_state.draw_shapes.clear()

# ── Render and display ────────────────────────────────────────────────────────
canvas_rendered = render_canvas(base, st.session_state.draw_shapes)
canvas_rgb = cv2.cvtColor(canvas_rendered, cv2.COLOR_BGR2RGB)

st.image(canvas_rgb, use_container_width=True,
         caption=f"{len(st.session_state.draw_shapes)} shapes on canvas")

# ── Shape list ────────────────────────────────────────────────────────────────
if st.session_state.draw_shapes:
    with st.expander(f"Shapes on canvas ({len(st.session_state.draw_shapes)})"):
        for i, s in enumerate(st.session_state.draw_shapes):
            st.text(f"{i+1}. {s['type']}  color={s['color']}  thickness={s['thickness']}")

with st.expander("How this works"):
    st.markdown(
        """
        OpenCV's drawing functions operate directly on the NumPy array — they write pixel
        values into the array in-place.

        | Function | Draws |
        |----------|-------|
        | `cv2.line()` | Straight line between two points |
        | `cv2.rectangle()` | Axis-aligned rectangle |
        | `cv2.circle()` | Circle by center + radius |
        | `cv2.ellipse()` | Ellipse or arc |
        | `cv2.polylines()` | Open or closed polygon |
        | `cv2.putText()` | Text with a built-in font |

        All functions accept `color` as `(B, G, R)` and `thickness` in pixels.
        `thickness=-1` fills the shape.

        In webcam mode the base frame is a real photo — drawing calls annotate it like AR overlays.
        """
    )

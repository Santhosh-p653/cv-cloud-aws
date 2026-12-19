# API Reference

This document lists every OpenCV function used in CV Studio, grouped by feature page. Each entry includes the function signature, what each parameter does, the return value, and a link to the official OpenCV documentation.

All functions are from the `cv2` module (`opencv-python-headless 4.x`).

---

## Table of Contents

- [Image I/O](#image-io)
- [Color Space Conversion](#color-space-conversion)
- [Blurring & Filtering](#blurring--filtering)
- [Edge Detection](#edge-detection)
- [Morphological Operations](#morphological-operations)
- [Contour Detection](#contour-detection)
- [Histograms](#histograms)
- [Geometric Transforms](#geometric-transforms)
- [Drawing Functions](#drawing-functions)
- [Background Segmentation](#background-segmentation)
- [Thresholding](#thresholding)
- [Utility Functions](#utility-functions)

---

## Image I/O

### `cv2.imread(filename, flags)`

Reads an image from disk into a NumPy array.

| Parameter | Type | Description |
|-----------|------|-------------|
| `filename` | `str` | Path to the image file |
| `flags` | `int` | `cv2.IMREAD_COLOR` (default, BGR), `cv2.IMREAD_GRAYSCALE`, `cv2.IMREAD_UNCHANGED` (preserves alpha) |

**Returns:** `np.ndarray` with shape `(H, W, 3)` for color or `(H, W)` for grayscale. Returns `None` if file not found.

📎 [Official docs](https://docs.opencv.org/4.x/d4/da8/group__imgcodecs.html#ga288b8b3da0892bd651fce07b3bbd3a56)

---

### `cv2.imdecode(buf, flags)`

Decodes an image from a byte buffer in memory. Used when receiving image bytes from Streamlit file uploader or webcam.

| Parameter | Type | Description |
|-----------|------|-------------|
| `buf` | `np.ndarray` (uint8 1D) | Raw byte buffer |
| `flags` | `int` | Same as `imread` flags |

**Returns:** `np.ndarray`

```python
import numpy as np
file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
```

📎 [Official docs](https://docs.opencv.org/4.x/d4/da8/group__imgcodecs.html#ga26a67788faa58ade337f8d28ba0eb19e)

---

### `cv2.imencode(ext, img)`

Encodes a NumPy array to a byte buffer for display or download in Streamlit.

| Parameter | Type | Description |
|-----------|------|-------------|
| `ext` | `str` | File extension with dot: `".png"`, `".jpg"` |
| `img` | `np.ndarray` | Image array |

**Returns:** `(retval: bool, buf: np.ndarray)`

```python
_, buffer = cv2.imencode(".png", result_img)
st.image(buffer.tobytes())
```

📎 [Official docs](https://docs.opencv.org/4.x/d4/da8/group__imgcodecs.html#ga461f9ac09887d47ac9c6f5b4e8e3d9f8)

---

## Color Space Conversion

### `cv2.cvtColor(src, code)`

Converts an image between color spaces.

| Parameter | Type | Description |
|-----------|------|-------------|
| `src` | `np.ndarray` | Source image |
| `code` | `int` | Conversion code constant |

**Common codes:**

| Code | Conversion |
|------|-----------|
| `cv2.COLOR_BGR2GRAY` | BGR → Grayscale |
| `cv2.COLOR_BGR2HSV` | BGR → HSV |
| `cv2.COLOR_BGR2LAB` | BGR → LAB |
| `cv2.COLOR_BGR2RGB` | BGR → RGB (for Streamlit display) |
| `cv2.COLOR_GRAY2BGR` | Grayscale → BGR |
| `cv2.COLOR_HSV2BGR` | HSV → BGR |

**Returns:** `np.ndarray` in the target color space.

```python
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
hsv  = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
```

📎 [Official docs](https://docs.opencv.org/4.x/d8/d01/group__imgproc__color__conversions.html)

---

### `cv2.split(src)`

Splits a multi-channel image into individual single-channel arrays.

```python
b, g, r = cv2.split(img)   # OpenCV is BGR
h, s, v = cv2.split(hsv_img)
```

📎 [Official docs](https://docs.opencv.org/4.x/d2/de8/group__core__array.html#ga8027f9deee1e42716be8039e5863fbd9)

---

### `cv2.merge(mv)`

Merges a list of single-channel arrays into one multi-channel array.

```python
img = cv2.merge([b, g, r])
```

📎 [Official docs](https://docs.opencv.org/4.x/d2/de8/group__core__array.html#ga7d7b4d6c6ee504b30a20b1680029c7b4)

---

## Blurring & Filtering

### `cv2.GaussianBlur(src, ksize, sigmaX)`

Applies Gaussian blur.

| Parameter | Type | Description |
|-----------|------|-------------|
| `src` | `np.ndarray` | Source image |
| `ksize` | `tuple` | Kernel size `(w, h)` — must be odd positive integers, e.g. `(5, 5)` |
| `sigmaX` | `float` | Standard deviation in X. Set to `0` to auto-compute from `ksize` |

```python
blurred = cv2.GaussianBlur(img, (11, 11), 0)
```

📎 [Official docs](https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html#gaabe8c836e97159a9193fb0b11ac52cf1)

---

### `cv2.medianBlur(src, ksize)`

Applies median blur. Effective for salt-and-pepper noise.

| Parameter | Type | Description |
|-----------|------|-------------|
| `src` | `np.ndarray` | Source image |
| `ksize` | `int` | Kernel aperture size — odd integer ≥ 1 |

```python
blurred = cv2.medianBlur(img, 7)
```

📎 [Official docs](https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html#ga564869aa33e58769b4469101aac458f9)

---

### `cv2.bilateralFilter(src, d, sigmaColor, sigmaSpace)`

Applies bilateral filter — blurs while preserving edges.

| Parameter | Type | Description |
|-----------|------|-------------|
| `src` | `np.ndarray` | Source image |
| `d` | `int` | Diameter of pixel neighborhood. `-1` to auto-compute from `sigmaSpace` |
| `sigmaColor` | `float` | Filter sigma in color space. Larger = more colors blended |
| `sigmaSpace` | `float` | Filter sigma in coordinate space. Larger = farther pixels influence each other |

```python
result = cv2.bilateralFilter(img, 9, 75, 75)
```

📎 [Official docs](https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html#ga9d7064d478c95d60003cf839430737ed)

---

### `cv2.filter2D(src, ddepth, kernel)`

Applies a custom convolution kernel.

| Parameter | Type | Description |
|-----------|------|-------------|
| `src` | `np.ndarray` | Source image |
| `ddepth` | `int` | Output depth. `-1` = same as source |
| `kernel` | `np.ndarray` | 2D kernel array |

```python
sharpen_kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
sharpened = cv2.filter2D(img, -1, sharpen_kernel)
```

📎 [Official docs](https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html#ga27c049795ce870254e9d04e02451b30f)

---

## Edge Detection

### `cv2.Canny(image, threshold1, threshold2)`

Applies the Canny multi-stage edge detector.

| Parameter | Type | Description |
|-----------|------|-------------|
| `image` | `np.ndarray` | Grayscale source image |
| `threshold1` | `float` | Lower hysteresis threshold |
| `threshold2` | `float` | Upper hysteresis threshold |

Pixels above `threshold2` are strong edges. Pixels between the thresholds are weak edges (kept only if connected to strong edges). Pixels below `threshold1` are discarded.

```python
edges = cv2.Canny(gray, 100, 200)
```

📎 [Official docs](https://docs.opencv.org/4.x/da/d22/tutorial_py_canny.html)

---

### `cv2.Sobel(src, ddepth, dx, dy, ksize)`

Computes the Sobel derivative.

| Parameter | Type | Description |
|-----------|------|-------------|
| `ddepth` | `int` | Output depth. Use `cv2.CV_64F` to capture negative gradients |
| `dx` | `int` | Order of X derivative (0 or 1) |
| `dy` | `int` | Order of Y derivative (0 or 1) |
| `ksize` | `int` | Kernel size (1, 3, 5, or 7) |

```python
sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
magnitude = cv2.magnitude(sobelx, sobely)
```

📎 [Official docs](https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html#gacea54f142e81b6758cb6f375ce782c8d)

---

### `cv2.Laplacian(src, ddepth)`

Computes the Laplacian (second derivative) of the image.

```python
laplacian = cv2.Laplacian(gray, cv2.CV_64F)
laplacian_abs = np.uint8(np.absolute(laplacian))
```

📎 [Official docs](https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html#gad78703e4c8fe703d479c1860d76429e6)

---

## Morphological Operations

### `cv2.getStructuringElement(shape, ksize)`

Creates a structuring element (kernel) for morphological operations.

| Parameter | Type | Description |
|-----------|------|-------------|
| `shape` | `int` | `cv2.MORPH_RECT`, `cv2.MORPH_ELLIPSE`, `cv2.MORPH_CROSS` |
| `ksize` | `tuple` | Kernel size, e.g. `(5, 5)` |

```python
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
```

📎 [Official docs](https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html#gac342a1bb6eabf6f55c803b09268e36dc)

---

### `cv2.morphologyEx(src, op, kernel)`

Applies a morphological transformation.

| `op` value | Operation |
|-----------|-----------|
| `cv2.MORPH_ERODE` | Erosion |
| `cv2.MORPH_DILATE` | Dilation |
| `cv2.MORPH_OPEN` | Opening (erosion → dilation) |
| `cv2.MORPH_CLOSE` | Closing (dilation → erosion) |
| `cv2.MORPH_GRADIENT` | Dilation minus erosion |
| `cv2.MORPH_TOPHAT` | Source minus opening |
| `cv2.MORPH_BLACKHAT` | Closing minus source |

```python
opened = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
```

📎 [Official docs](https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html#ga67493776e3ad1a3df63883829375201f)

---

## Contour Detection

### `cv2.findContours(image, mode, method)`

Finds contours in a binary image.

| Parameter | Type | Description |
|-----------|------|-------------|
| `image` | `np.ndarray` | Binary image (8-bit single channel) |
| `mode` | `int` | Retrieval mode — see table below |
| `method` | `int` | Approximation method |

**Retrieval modes:**

| Mode | Behaviour |
|------|-----------|
| `cv2.RETR_EXTERNAL` | Outermost contours only |
| `cv2.RETR_LIST` | All contours, no hierarchy |
| `cv2.RETR_CCOMP` | Two-level hierarchy |
| `cv2.RETR_TREE` | Full hierarchy tree |

**Approximation methods:**

| Method | Behaviour |
|--------|-----------|
| `cv2.CHAIN_APPROX_NONE` | Stores every contour point |
| `cv2.CHAIN_APPROX_SIMPLE` | Compresses horizontal/vertical/diagonal segments — stores only endpoints |

**Returns:** `(contours, hierarchy)` — `contours` is a list of `np.ndarray` point arrays.

```python
contours, hierarchy = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
```

📎 [Official docs](https://docs.opencv.org/4.x/d3/dc0/group__imgproc__shape.html#gadf1ad6a0b82947fa1fe3c3d497f260e0)

---

### `cv2.drawContours(image, contours, contourIdx, color, thickness)`

Draws contours on an image.

| Parameter | Type | Description |
|-----------|------|-------------|
| `contourIdx` | `int` | Index of contour to draw. `-1` draws all |
| `color` | `tuple` | BGR color |
| `thickness` | `int` | `-1` fills the contour |

```python
cv2.drawContours(img, contours, -1, (0, 255, 0), 2)
```

📎 [Official docs](https://docs.opencv.org/4.x/d6/d6e/group__imgproc__draw.html#ga746c0625f1781f1ffc9056259103edbc)

---

### Contour measurement functions

```python
area      = cv2.contourArea(contour)
perimeter = cv2.arcLength(contour, closed=True)
x, y, w, h = cv2.boundingRect(contour)
(cx, cy), radius = cv2.minEnclosingCircle(contour)
```

📎 [contourArea](https://docs.opencv.org/4.x/d3/dc0/group__imgproc__shape.html#ga2c759ed9f497d4a618048a2f56dc97f1) · [arcLength](https://docs.opencv.org/4.x/d3/dc0/group__imgproc__shape.html#ga8d26483c636be6b35c3ec6335798a47c) · [boundingRect](https://docs.opencv.org/4.x/d3/dc0/group__imgproc__shape.html#ga103fcbda2f540f3ef1c042d6a9b35ac7)

---

## Histograms

### `cv2.calcHist(images, channels, mask, histSize, ranges)`

Calculates the histogram of one or more images.

| Parameter | Type | Description |
|-----------|------|-------------|
| `images` | `list` | List containing the source image, e.g. `[img]` |
| `channels` | `list` | Channel index list, e.g. `[0]` for blue, `[1]` green, `[2]` red |
| `mask` | `np.ndarray` or `None` | Optional mask |
| `histSize` | `list` | Number of bins, e.g. `[256]` |
| `ranges` | `list` | Pixel value range, e.g. `[0, 256]` |

**Returns:** `np.ndarray` of shape `(histSize, 1)`.

```python
hist_b = cv2.calcHist([img], [0], None, [256], [0, 256])
hist_g = cv2.calcHist([img], [1], None, [256], [0, 256])
hist_r = cv2.calcHist([img], [2], None, [256], [0, 256])
```

📎 [Official docs](https://docs.opencv.org/4.x/d6/dc7/group__imgproc__hist.html#ga4b2b8fd75503ff9d6498f2a4d8d0f492)

---

### `cv2.equalizeHist(src)`

Equalizes the histogram of a grayscale image for contrast enhancement.

```python
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
equalized = cv2.equalizeHist(gray)
```

📎 [Official docs](https://docs.opencv.org/4.x/d6/dc7/group__imgproc__hist.html#ga7e54091f0c937d49bf84152a16f76d6e)

---

### `cv2.createCLAHE(clipLimit, tileGridSize)`

Creates a CLAHE object for contrast-limited adaptive histogram equalization.

```python
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
result = clahe.apply(gray)
```

📎 [Official docs](https://docs.opencv.org/4.x/d6/dc7/group__imgproc__hist.html#gad689d2607b7b3889453804f414ab1018)

---

## Geometric Transforms

### `cv2.resize(src, dsize, fx, fy, interpolation)`

Resizes an image.

| Parameter | Type | Description |
|-----------|------|-------------|
| `dsize` | `tuple` | Target size `(width, height)`. Set to `None` to use `fx`/`fy` |
| `fx`, `fy` | `float` | Scale factors. Used when `dsize` is `None` |
| `interpolation` | `int` | `cv2.INTER_LINEAR` (enlarge), `cv2.INTER_AREA` (shrink), `cv2.INTER_CUBIC` (high quality enlarge) |

```python
small = cv2.resize(img, (320, 240), interpolation=cv2.INTER_AREA)
half  = cv2.resize(img, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
```

📎 [Official docs](https://docs.opencv.org/4.x/da/d54/group__imgproc__transform.html#ga47a974309e9102f5f08231edc7e7529d)

---

### `cv2.flip(src, flipCode)`

Flips an image.

| `flipCode` | Direction |
|-----------|-----------|
| `0` | Flip around X-axis (vertical flip) |
| `1` | Flip around Y-axis (horizontal flip) |
| `-1` | Flip around both axes |

📎 [Official docs](https://docs.opencv.org/4.x/d2/de8/group__core__array.html#gaca7be533e3dac7feb70fc60635adf441)

---

### `cv2.warpAffine(src, M, dsize)`

Applies an affine transformation matrix `M` to the image.

```python
M = cv2.getRotationMatrix2D(center=(w//2, h//2), angle=45, scale=1.0)
rotated = cv2.warpAffine(img, M, (w, h))
```

📎 [Official docs](https://docs.opencv.org/4.x/da/d54/group__imgproc__transform.html#ga0203d9ee5fcd28d40dbc4a1ea4451983)

---

### `cv2.warpPerspective(src, M, dsize)`

Applies a perspective (homography) transformation.

```python
M = cv2.getPerspectiveTransform(src_pts, dst_pts)
warped = cv2.warpPerspective(img, M, (w, h))
```

📎 [Official docs](https://docs.opencv.org/4.x/da/d54/group__imgproc__transform.html#gaf73673a7e8e18ec6963e3774e6a94b87)

---

## Drawing Functions

All drawing functions modify the image **in-place** and also return it.

### `cv2.line(img, pt1, pt2, color, thickness)`

```python
cv2.line(canvas, (50, 50), (300, 300), (0, 0, 255), 2)
```

### `cv2.rectangle(img, pt1, pt2, color, thickness)`

`pt1` = top-left corner, `pt2` = bottom-right corner.

```python
cv2.rectangle(canvas, (10, 10), (200, 150), (255, 0, 0), 3)
```

### `cv2.circle(img, center, radius, color, thickness)`

```python
cv2.circle(canvas, (160, 120), 60, (0, 255, 0), -1)  # filled
```

### `cv2.ellipse(img, center, axes, angle, startAngle, endAngle, color, thickness)`

```python
cv2.ellipse(canvas, (160, 120), (100, 60), 0, 0, 360, (255, 255, 0), 2)
```

### `cv2.polylines(img, pts, isClosed, color, thickness)`

```python
pts = np.array([[50,50],[150,20],[250,80],[200,180],[80,160]], np.int32)
cv2.polylines(canvas, [pts], isClosed=True, color=(0,165,255), thickness=2)
```

### `cv2.putText(img, text, org, fontFace, fontScale, color, thickness)`

```python
cv2.putText(canvas, "CV Studio", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,0,0), 2)
```

📎 [Drawing functions docs](https://docs.opencv.org/4.x/d6/d6e/group__imgproc__draw.html)

---

## Background Segmentation

### `cv2.grabCut(img, mask, rect, bgdModel, fgdModel, iterCount, mode)`

Runs the GrabCut segmentation algorithm.

| Parameter | Type | Description |
|-----------|------|-------------|
| `img` | `np.ndarray` | 8-bit 3-channel source image |
| `mask` | `np.ndarray` | 8-bit single-channel mask (modified in-place) |
| `rect` | `tuple` | `(x, y, w, h)` rectangle containing foreground when `mode=cv2.GC_INIT_WITH_RECT` |
| `bgdModel` | `np.ndarray` | Temporary background model array `np.zeros((1,65), np.float64)` |
| `fgdModel` | `np.ndarray` | Temporary foreground model array `np.zeros((1,65), np.float64)` |
| `iterCount` | `int` | Number of iterations (5 is typical) |
| `mode` | `int` | `cv2.GC_INIT_WITH_RECT` or `cv2.GC_INIT_WITH_MASK` |

**Mask values after grabCut:**

| Value | Meaning |
|-------|---------|
| `cv2.GC_BGD` (0) | Definite background |
| `cv2.GC_FGD` (1) | Definite foreground |
| `cv2.GC_PR_BGD` (2) | Probable background |
| `cv2.GC_PR_FGD` (3) | Probable foreground |

```python
mask     = np.zeros(img.shape[:2], np.uint8)
bgd_model = np.zeros((1, 65), np.float64)
fgd_model = np.zeros((1, 65), np.float64)
rect     = (10, 10, img.shape[1]-20, img.shape[0]-20)

cv2.grabCut(img, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)

fg_mask = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype("uint8")
result  = cv2.bitwise_and(img, img, mask=fg_mask)
```

📎 [Official docs](https://docs.opencv.org/4.x/d8/d83/tutorial_py_grabcut.html)

---

## Thresholding

### `cv2.threshold(src, thresh, maxval, type)`

Applies a fixed-level threshold to produce a binary image.

| `type` | Behaviour |
|--------|-----------|
| `cv2.THRESH_BINARY` | Pixel > thresh → maxval, else 0 |
| `cv2.THRESH_BINARY_INV` | Inverted |
| `cv2.THRESH_OTSU` | Auto-computes optimal threshold (add with `+`) |

```python
_, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
_, otsu   = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
```

📎 [Official docs](https://docs.opencv.org/4.x/d7/d4d/tutorial_py_thresholding.html)

---

### `cv2.adaptiveThreshold(src, maxValue, adaptiveMethod, thresholdType, blockSize, C)`

Computes threshold locally for each pixel neighborhood — better than global threshold for uneven lighting.

```python
adaptive = cv2.adaptiveThreshold(
    gray, 255,
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    cv2.THRESH_BINARY,
    blockSize=11,
    C=2
)
```

📎 [Official docs](https://docs.opencv.org/4.x/d7/d4d/tutorial_py_thresholding.html)

---

## Utility Functions

```python
# Normalize to 0-255 range
normalized = cv2.normalize(src, None, 0, 255, cv2.NORM_MINMAX, cv2.CV_8U)

# Convert absolute float values to uint8
abs_img = cv2.convertScaleAbs(float_img)

# Bitwise mask application
masked = cv2.bitwise_and(img, img, mask=mask)

# Stack images side by side (same height)
side_by_side = np.hstack([img1, img2])

# Stack images vertically
stacked = np.vstack([img1, img2])
```

---

## External Tool APIs

### Streamlit image display

```python
import streamlit as st

# Display a BGR OpenCV image
rgb = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2RGB)
st.image(rgb, caption="Result", use_column_width=True)

# File uploader
uploaded = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])

# Webcam snapshot
snapshot = st.camera_input("Take a photo")
```

📎 [Streamlit docs](https://docs.streamlit.io/library/api-reference/media/st.image)

---

## Version Reference

| Library | Tested version |
|---------|---------------|
| `opencv-python-headless` | 4.9.x |
| `numpy` | 1.26.x |
| `Pillow` | 10.x |
| `streamlit` | 1.35.x |
| Python | 3.11 |

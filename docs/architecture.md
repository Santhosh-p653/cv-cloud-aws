# Architecture & Computer Vision Theory

This document explains the theory behind every CV operation in CV Studio — what happens to your image when you click a button, why it produces the result it does, and what the underlying math looks like in plain terms.

---

## Table of Contents

- [How a Computer Sees an Image](#how-a-computer-sees-an-image)
- [Color Spaces](#color-spaces)
- [Image Filters & Blurring](#image-filters--blurring)
- [Edge Detection](#edge-detection)
- [Morphological Operations](#morphological-operations)
- [Contour Detection](#contour-detection)
- [Histograms](#histograms)
- [Geometric Transforms](#geometric-transforms)
- [Drawing on Images](#drawing-on-images)
- [Background Removal — GrabCut](#background-removal--grabcut)
- [Webcam Input Pipeline](#webcam-input-pipeline)
- [References](#references)

---

## How a Computer Sees an Image

A digital image is a grid of tiny squares called **pixels**. Each pixel holds a number (or a set of numbers) that describes its color or brightness. A grayscale image uses one number per pixel — 0 is black, 255 is white. A color image uses three numbers per pixel, one for each channel (Red, Green, Blue).

```
Grayscale image (3×3):
┌─────┬─────┬─────┐
│  12 │  80 │ 200 │
├─────┼─────┼─────┤
│  45 │ 128 │  90 │
├─────┼─────┼─────┤
│ 220 │  60 │  15 │
└─────┴─────┴─────┘

Color image pixel: (R=255, G=128, B=0) → orange
```

OpenCV stores images as NumPy arrays. A 1080×1920 color image is a NumPy array with shape `(1080, 1920, 3)`. Every CV operation is a mathematical transformation applied to these numbers.

**Reference image — pixel grid concept:**
![Pixel Grid](https://upload.wikimedia.org/wikipedia/commons/thumb/2/2b/Pixel_geometry_01_Pengo.jpg/320px-Pixel_geometry_01_Pengo.jpg)
*Source: Wikimedia Commons — pixel geometry illustration*

---

## Color Spaces

A **color space** is a mathematical model that describes colors as tuples of numbers. Different spaces suit different tasks.

### RGB

The default for display. Three channels: Red, Green, Blue. Each ranges 0–255.

```
White  = (255, 255, 255)
Black  = (0,   0,   0)
Red    = (255, 0,   0)
```

**Important:** OpenCV reads images in **BGR** order by default (Blue first, then Green, Red). This matters when you pass pixel values manually.

### Grayscale

Collapses three channels into one using a weighted average that approximates human brightness perception:

```
Gray = 0.114×B + 0.587×G + 0.299×R
```

Green contributes the most because human eyes are most sensitive to green wavelengths.

### HSV — Hue, Saturation, Value

HSV separates color (Hue) from brightness (Value), which makes it far easier to isolate specific colors in real images regardless of lighting.

```
Hue        : 0–179  (OpenCV uses half-range; full circle = 180°)
Saturation : 0–255  (0 = grey, 255 = vivid)
Value      : 0–255  (0 = black, 255 = bright)
```

**Why it matters:** To detect "anything red in this image", you filter by Hue range (0–10 and 170–179) in HSV. Doing the same in RGB requires three simultaneous conditions that break under different lighting.

**Reference image — HSV cone:**
![HSV Cone](https://upload.wikimedia.org/wikipedia/commons/thumb/3/33/HSV_color_solid_cone_chroma_gray.png/320px-HSV_color_solid_cone_chroma_gray.png)
*Source: Wikimedia Commons — HSV color solid cone*

### LAB

LAB separates lightness (L) from two color-opponent axes (A = green-red, B = blue-yellow). It is device-independent and perceptually uniform — equal numerical distances represent equal perceived color differences. Used in professional color correction workflows.

---

## Image Filters & Blurring

A **filter** (or kernel) is a small matrix slid across the image. At each position it multiplies itself against the pixels underneath and sums the result into a single output pixel. This is called **convolution**.

```
Image patch:    Kernel (blur):    Output pixel:
┌───┬───┬───┐  ┌───┬───┬───┐
│ 10│ 20│ 30│  │1/9│1/9│1/9│
├───┼───┼───┤  ├───┼───┼───┤
│ 40│ 50│ 60│  │1/9│1/9│1/9│  → (10+20+30+40+50+60+70+80+90)/9 = 50
├───┼───┼───┤  ├───┼───┼───┤
│ 70│ 80│ 90│  │1/9│1/9│1/9│
└───┴───┴───┘  └───┴───┴───┘
```

### Gaussian Blur

Uses a bell-curve (Gaussian) weighted kernel — pixels closer to the center contribute more than those at the edges. This produces smooth, natural-looking blur identical to the out-of-focus effect in photography.

Kernel size controls the blur radius. It must be odd (3, 5, 7, 11...). Larger kernel = more blur.

**Reference image — Gaussian kernel shape:**
![Gaussian Curve](https://upload.wikimedia.org/wikipedia/commons/thumb/7/74/Normal_Distribution_PDF.svg/320px-Normal_Distribution_PDF.svg.png)
*Source: Wikimedia Commons — Normal distribution, the shape of the Gaussian kernel weight*

### Median Blur

Replaces each pixel with the **median** value of its neighborhood — not a weighted average. This is uniquely effective against salt-and-pepper noise (random black and white dots) because outlier pixels have no influence on the median.

### Bilateral Filter

Blurs the image while **preserving edges**. It considers both spatial distance (like Gaussian) and pixel value similarity. Two nearby pixels that are very different in color (i.e. they are on opposite sides of an edge) are not blended together.

Result: smooth regions get blurred, edges stay sharp. Commonly used as a skin-smoothing filter.

### Sharpening

Sharpening uses a kernel that amplifies differences between a pixel and its neighbors:

```
Sharpen kernel:
┌────┬────┬────┐
│  0 │ -1 │  0 │
├────┼────┼────┤
│ -1 │  5 │ -1 │
├────┼────┼────┤
│  0 │ -1 │  0 │
└────┴────┴────┘
```

The center pixel is boosted while its neighbors are subtracted, making transitions between bright and dark areas more abrupt — which the eye reads as "sharper".

---

## Edge Detection

Edges are locations in an image where pixel intensity changes rapidly. Edge detectors find these transitions.

### Sobel

Computes the gradient (rate of change) in the horizontal and vertical directions using two separate kernels. The magnitude of the gradient at each point tells you how strong an edge is there.

```
Sobel X (horizontal edges):    Sobel Y (vertical edges):
┌────┬────┬────┐               ┌────┬────┬────┐
│ -1 │  0 │  1 │               │ -1 │ -2 │ -1 │
├────┼────┼────┤               ├────┼────┼────┤
│ -2 │  0 │  2 │               │  0 │  0 │  0 │
├────┼────┼────┤               ├────┼────┼────┤
│ -1 │  0 │  1 │               │  1 │  2 │  1 │
└────┴────┴────┘               └────┴────┴────┘
```

### Laplacian

Computes the second derivative of intensity — where the first derivative is at a peak (edge), the second derivative crosses zero. It detects edges in all directions simultaneously but is sensitive to noise.

### Canny

Canny is a multi-step pipeline considered the gold standard for edge detection:

1. **Gaussian blur** — reduce noise before detection
2. **Sobel gradient** — find intensity change magnitude and direction
3. **Non-maximum suppression** — thin edges to single-pixel width
4. **Double threshold** — classify edge pixels as strong, weak, or non-edge
5. **Edge tracking by hysteresis** — keep weak edges only if they connect to strong edges

The result is clean, thin, accurate edges. The two threshold values (`threshold1`, `threshold2`) control sensitivity.

**Reference image — Canny pipeline:**
![Canny Edge Detection](https://upload.wikimedia.org/wikipedia/commons/thumb/9/9c/Canny_edge_detection_-_filtered_edges.jpg/320px-Canny_edge_detection_-_filtered_edges.jpg)
*Source: Wikimedia Commons — Canny edge detection result*

---

## Morphological Operations

Morphological operations process images based on **shape**. They work on binary (black-and-white) images and use a **structuring element** (kernel) to probe and transform the image.

### Erosion

Slides the kernel across the image. Output pixel is white only if **all** pixels under the kernel are white. This shrinks white regions and removes small white noise.

### Dilation

Output pixel is white if **any** pixel under the kernel is white. This expands white regions and fills small holes.

### Opening

Erosion followed by dilation. Removes small white noise while preserving the size of larger white objects.

### Closing

Dilation followed by erosion. Fills small black holes inside white regions.

### Morphological Gradient

Dilation minus erosion. The result is the outline of white regions — an edge-like effect without convolution.

```
Original → Dilation − Erosion = Gradient (outline)
```

**Reference image — morphological operations illustrated:**
![Morphology](https://docs.opencv.org/4.x/morph_imark_original.png)
*Source: OpenCV official documentation — morphological transforms*

---

## Contour Detection

A **contour** is a curve that joins all continuous points along a boundary that share the same color or intensity. In practice: the outline of objects in a binary image.

### Process

1. Convert to grayscale
2. Apply a threshold to get a binary image (pixels are either 0 or 255)
3. `cv2.findContours()` traces the boundaries of white regions

### Hierarchy

Contours can be nested (a circle inside a rectangle). The `mode` parameter controls what relationships are returned:

- `RETR_EXTERNAL` — outermost contours only
- `RETR_LIST` — all contours, no hierarchy
- `RETR_TREE` — full parent-child tree

### What you can measure

- `cv2.contourArea()` — area in pixels
- `cv2.arcLength()` — perimeter in pixels
- `cv2.boundingRect()` — smallest upright rectangle around the contour
- `cv2.minEnclosingCircle()` — smallest enclosing circle

**Reference image — contour example:**
![Contours](https://docs.opencv.org/4.x/contour_starting.jpg)
*Source: OpenCV official documentation — contour detection tutorial*

---

## Histograms

A histogram counts how many pixels in the image have each possible intensity value (0–255). It is a compact summary of the tonal distribution of an image.

```
Histogram of a dark image:        Histogram of a bright image:
Pixel count                        Pixel count
│                                  │
│ ████                             │             ████
│ ██████                           │          ████████
│ ████████                         │        ████████████
└──────────────── Intensity 255   └──────────────────── 255
  0                                  0
```

### Histogram Equalization

Redistributes pixel intensities so they span the full 0–255 range, boosting contrast in images that are washed-out or underexposed. It maps the cumulative distribution of the original histogram to a linear distribution.

### CLAHE — Contrast Limited Adaptive Histogram Equalization

Applies equalization locally to small tiles rather than the whole image. This avoids the problem of global equalization over-amplifying noise in already-uniform regions. `clipLimit` controls how aggressively the local contrast is boosted.

---

## Geometric Transforms

Geometric transforms change where pixels are located without changing their values.

### Rotation

A rotation matrix maps every pixel `(x, y)` to a new location `(x', y')` by applying:

```
x' = x·cos(θ) − y·sin(θ) + cx
y' = x·sin(θ) + y·cos(θ) + cy
```

where `(cx, cy)` is the center of rotation and `θ` is the angle. OpenCV's `cv2.getRotationMatrix2D` builds this for you.

### Affine Transform

Any combination of rotation, scale, translation, and shear. Defined by mapping three source points to three destination points. Parallel lines remain parallel after affine transforms.

### Perspective Transform (Homography)

Maps a quadrilateral in the source to a rectangle in the destination — the "document scanner" effect. Requires four point correspondences. Parallel lines do **not** need to remain parallel.

### Flip

Mirror along the horizontal axis (top-bottom flip), vertical axis (left-right flip), or both.

### Resize

`cv2.resize()` with `cv2.INTER_LINEAR` for enlarging (smooth bilinear interpolation) or `cv2.INTER_AREA` for shrinking (averages pixel neighborhoods — avoids aliasing).

---

## Drawing on Images

OpenCV's drawing functions operate directly on the NumPy array — they write pixel values into the array rather than compositing layers.

| Function | What it draws |
|----------|--------------|
| `cv2.line()` | Straight line between two points |
| `cv2.rectangle()` | Axis-aligned rectangle |
| `cv2.circle()` | Circle by center and radius |
| `cv2.ellipse()` | Ellipse or arc |
| `cv2.polylines()` | Open or closed polygon from a list of points |
| `cv2.fillPoly()` | Filled polygon |
| `cv2.putText()` | Text rendered with a built-in font |

All functions accept `color` as `(B, G, R)` and `thickness` in pixels. Thickness `-1` fills a shape.

In CV Studio the drawing canvas starts as a white NumPy array `np.ones((h, w, 3), dtype=np.uint8) * 255`. When webcam mode is on, the starting frame is the webcam snapshot instead.

---

## Background Removal — GrabCut

GrabCut is an iterative segmentation algorithm that separates foreground from background without any trained model.

### How it works

1. The user defines a rectangle around the subject (foreground hint)
2. OpenCV initialises two Gaussian mixture models (GMMs) — one for foreground, one for background — using the pixels inside and outside the rectangle
3. It builds a graph where each pixel is a node, with edges weighted by color similarity
4. A graph cut algorithm finds the minimum-cost boundary that separates foreground from background
5. The GMMs are updated with the new labels and the process repeats for `iterCount` iterations

The result is a mask where `2` and `0` = background, `3` and `1` = foreground. You apply the mask to black out background pixels.

```
Input: image + rectangle hint
 └─► GrabCut (5 iterations)
       └─► Foreground mask
             └─► Apply mask to image
                   └─► Transparent/black background result
```

No neural network. No GPU. Just iterative graph optimization on pixel color statistics.

---

## Webcam Input Pipeline

```
Browser (Streamlit) requests camera access
        │
        ▼
  streamlit-webrtc / st.camera_input captures frame
        │
        ▼
  JPEG bytes decoded → NumPy array via cv2.imdecode
        │
        ▼
  Array passed to the same processing functions as uploaded images
        │
        ▼
  Result array → encoded back to PNG/JPEG → displayed in Streamlit
        │
        ▼
  Temp file written to /tmp with 20-min TTL
```

The webcam frame and the uploaded image arrive at OpenCV as identical NumPy arrays — the processing code is completely agnostic to the input source.

---

## References

- [OpenCV Official Documentation](https://docs.opencv.org/4.x/)
- [OpenCV Python Tutorials](https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html)
- [Canny Edge Detector — Wikipedia](https://en.wikipedia.org/wiki/Canny_edge_detector)
- [GrabCut Paper — Rother et al. 2004](https://cvg.ethz.ch/teaching/cvl/2012/grabcut-siggraph04.pdf)
- [CLAHE — Contrast Limited AHE](https://en.wikipedia.org/wiki/Adaptive_histogram_equalization#Contrast_Limited_AHE)
- [Color spaces in OpenCV](https://docs.opencv.org/4.x/df/d9d/tutorial_py_colorspaces.html)
- [Morphological transforms](https://docs.opencv.org/4.x/d9/d61/tutorial_py_morphological_ops.html)

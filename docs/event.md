# CV Studio — Workshop Event Page

## Computer Vision on the Cloud: Hands-On with OpenCV and AWS

**A live, interactive session for developers, students, and builders who want to understand how images become data — and how to deploy that understanding to the cloud.**

---

## About This Session

Most Computer Vision tutorials either stop at "run this notebook locally" or jump straight to neural networks. This session does neither.

We start from first principles — what a pixel is, how a filter works, why edges matter — and build up to a fully deployed, browser-accessible CV application running on AWS Lightsail. No machine learning models. No black boxes. Every operation is explainable, tweakable, and visible in real time.

By the end of the session, you will have a running cloud application that demonstrates nine core CV operations, built with OpenCV and Streamlit, containerized with Docker, and deployed through a GitHub Actions pipeline.

You leave with working code, a live URL, and a clear mental model of how Computer Vision actually works under the hood.

---

## Who This Is For

- Developers who have heard of Computer Vision but have never written a CV operation from scratch
- Students taking a CV or image processing course who want to see the theory run live
- Engineers exploring AWS who want a concrete, end-to-end deployment example
- Anyone who has used an ML-based CV tool and wants to understand what it is doing without the model in the way

**You do not need any prior Computer Vision experience.** Python basics are sufficient.

---

## What You Will Build

A multi-page Streamlit application called **CV Studio** with the following pages:

| Page | What You Build |
|------|---------------|
| Color Spaces | Live RGB, HSV, LAB, Grayscale converter with channel splits |
| Image Filters | Gaussian, median, bilateral blur + edge detection (Canny, Sobel, Laplacian) |
| Blurring | Kernel size explorer with blur type comparison |
| Morphological Operations | Erosion, dilation, opening, closing, gradient |
| Contour Detection | Object boundary finder with area and perimeter readout |
| Histograms | Tonal distribution maps, histogram equalization, CLAHE |
| Geometric Transforms | Rotate, flip, warp, resize with live sliders |
| Drawing Objects | Virtual whiteboard + webcam annotation canvas |
| Background Remover | GrabCut foreground extraction without any ML model |

The app accepts image uploads (auto-deleted after 20 minutes) and live webcam input. It runs in Docker and deploys to AWS Lightsail with a single CLI command.

---

## Session Agenda

### Part 1 — Foundations (45 minutes)

**What is an image?**
We start with the grid. A photograph is a NumPy array. We will open an image, inspect its shape, look at individual pixel values, and understand what `(255, 128, 0)` actually means.

**Color spaces**
We convert the same image to grayscale, HSV, and LAB, and look at what changes in each representation. We discuss why HSV makes color filtering dramatically simpler than RGB.

**Filters and convolution**
We introduce the kernel — the small matrix that slides across an image. We show a blur, a sharpen, an edge detector, and explain that all three are the same operation with different numbers in the matrix.

---

### Part 2 — Deeper Operations (45 minutes)

**Morphological operations**
We work with binary images and show how erosion and dilation transform shapes without caring about color. We build intuition for opening, closing, and gradient.

**Contour detection**
We threshold an image, find its contours, draw them, and measure them. We discuss hierarchy modes and when each is appropriate.

**Histograms**
We plot the tonal distribution of three images — overexposed, underexposed, well-exposed — and show what histogram equalization and CLAHE do to bring each one into balance.

**Geometric transforms**
We rotate, flip, warp, and resize. We introduce affine and perspective transforms and show the matrix mathematics behind rotation.

---

### Part 3 — Interactive Features (30 minutes)

**Drawing and webcam**
We build the virtual canvas and show how to draw shapes on a live webcam frame. Participants draw directly on their webcam feed.

**Background removal with GrabCut**
We walk through the GrabCut algorithm step by step — the rectangle hint, the GMMs, the graph cut, the mask. No model. No GPU. Just a clever algorithm running in milliseconds.

---

### Part 4 — Cloud Deployment (30 minutes)

**Containerizing the app**
We walk through the Dockerfile and explain every line.

**Setting up GitHub Actions**
We set up the CI workflow that builds and pushes the Docker image to GHCR on every commit.

**Deploying to AWS Lightsail**
We create the container service, deploy the image, and hit the public URL.

**Live demo**
We access the deployed app from the audience's phones.

---

### Q&A and Open Exploration (30 minutes)

Participants use the deployed app to explore the CV operations we covered. The facilitator takes questions and walks through edge cases.

---

## Prerequisites

**Before the session, please have:**

- Python 3.11 installed ([python.org](https://www.python.org/downloads/))
- `uv` installed ([astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/))
- Docker Desktop installed and running ([docker.com](https://www.docker.com/products/docker-desktop/))
- An AWS account ([aws.amazon.com](https://aws.amazon.com/free/))
- AWS CLI installed and configured ([docs.aws.amazon.com](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html))
- GitHub account with `gh` CLI installed ([cli.github.com](https://cli.github.com/))
- A webcam (built-in laptop camera is fine)

**Clone the repository:**

```bash
git clone https://github.com/Santhosh-p653/cv-cloud-aws.git
cd cv-cloud-aws
uv sync
```

If `uv run streamlit run app/Home.py` opens the app at `http://localhost:8501`, you are ready.

---

## Facilitator

**[@Santhosh-p653](https://github.com/Santhosh-p653)**

Builder, educator, and cloud practitioner. Working at the intersection of Computer Vision, cloud infrastructure, and developer education. This session was built as part of the AWS Builder community.

---

## Resources

| Resource | Link |
|----------|------|
| Repository | [github.com/Santhosh-p653/cv-cloud-aws](https://github.com/Santhosh-p653/cv-cloud-aws) |
| Architecture guide | [docs/architecture.md](./architecture.md) |
| API reference | [docs/api-reference.md](./api-reference.md) |
| Case Studies | [docs/casestudies/](./casestudies/) |
| OpenCV docs | [docs.opencv.org/4.x](https://docs.opencv.org/4.x/) |
| Streamlit docs | [docs.streamlit.io](https://docs.streamlit.io/) |
| AWS Lightsail | [aws.amazon.com/lightsail](https://aws.amazon.com/lightsail/) |

---

## Feedback

After the session, please share your thoughts:

- What was most useful?
- What was unclear or moved too fast?
- What would you add or change?

Open a [GitHub Discussion](https://github.com/Santhosh-p653/cv-cloud-aws/discussions) or file an [issue](https://github.com/Santhosh-p653/cv-cloud-aws/issues).

Your feedback directly shapes the next iteration of this session.

---

## Terms

By attending this session, you agree to the [Terms and Conditions](./terms-and-conditions.md) governing use of CV Studio.

Images you upload during the session are processed in-memory and deleted within 20 minutes. They are not stored, shared, or used for any purpose beyond your immediate session.

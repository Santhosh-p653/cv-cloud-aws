# CV Studio

An interactive, multi-page Streamlit application that demonstrates core Computer Vision operations using **OpenCV only** — no machine learning models, no PyTorch, no TensorFlow. Built for sessions, workshops, and self-paced learning.

Deployable on **AWS Lightsail** as a Docker container, with a GitHub Actions pipeline that builds and pushes the image to **GitHub Container Registry (GHCR)**.

---

## Table of Contents

- [Features](#features)
- [Pages](#pages)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Local Development Setup](#local-development-setup)
- [Docker Setup](#docker-setup)
- [Deployment on AWS Lightsail](#deployment-on-aws-lightsail)
- [CI/CD with GitHub Actions](#cicd-with-github-actions)
- [Image Upload Policy](#image-upload-policy)
- [Contributing](#contributing)

---

## Features

- Nine interactive CV topic pages, each with live controls and visual feedback
- Upload images from your machine — auto-deleted 20 minutes after the result renders
- Capture from your webcam — snapshots processed in-session and cleaned up automatically
- Virtual drawing canvas (whiteboard) with freehand and shape tools
- Draw annotations over a live webcam feed
- Background removal using OpenCV GrabCut — no external models required
- Fully containerized, one-command deploy to AWS Lightsail

---

## Pages

| # | Page | What You Learn |
|---|------|----------------|
| 1 | **Color Spaces** | Convert between RGB, Grayscale, HSV, LAB; side-by-side channel splits |
| 2 | **Image Filters** | Gaussian, median, bilateral blur; sharpen; Canny, Sobel, Laplacian edge detection |
| 3 | **Blurring** | Deep dive into blur types with kernel size sliders and live comparison |
| 4 | **Morphological Operations** | Erosion, dilation, opening, closing, morphological gradient |
| 5 | **Contour Detection** | Find and draw contours, hierarchy modes, bounding boxes, contour area/perimeter |
| 6 | **Histograms** | Grayscale and RGB channel histograms, histogram equalization, CLAHE |
| 7 | **Geometric Transforms** | Rotate, resize, flip, translate, affine and perspective warp |
| 8 | **Drawing Objects** | Draw lines, rectangles, circles, polygons and text on a whiteboard canvas or over a webcam feed |
| 9 | **Background Remover** | GrabCut-based foreground extraction from uploaded images or webcam snapshots |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11 |
| UI Framework | Streamlit |
| CV Library | OpenCV (`opencv-python-headless`) |
| Array operations | NumPy |
| Image I/O | Pillow |
| Package manager | uv |
| Containerization | Docker |
| Registry | GitHub Container Registry (GHCR) |
| Cloud deployment | AWS Lightsail Container Service |
| CI/CD | GitHub Actions |

---

## Project Structure

```
cv-cloud-aws/
├── .github/
│   └── workflows/
│       └── docker-build-push.yml   # Build & push image to GHCR
├── app/
│   ├── pages/
│   │   ├── 1_Color_Spaces.py
│   │   ├── 2_Image_Filters.py
│   │   ├── 3_Blurring.py
│   │   ├── 4_Morphological_Operations.py
│   │   ├── 5_Contour_Detection.py
│   │   ├── 6_Histograms.py
│   │   ├── 7_Geometric_Transforms.py
│   │   ├── 8_Drawing_Objects.py
│   │   └── 9_Background_Remover.py
│   ├── utils/
│   │   ├── image_io.py             # Upload handler + auto-delete scheduler (20 min TTL)
│   │   └── webcam.py               # Webcam capture helpers
│   └── Home.py                     # Landing page with app overview
├── tmp/                            # Temp storage for uploaded/captured images (git-ignored)
├── .gitignore
├── Dockerfile
├── pyproject.toml                  # uv-managed dependencies
├── uv.lock
└── README.md
```

---

## Local Development Setup

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager
- A webcam (optional, for webcam pages)
- Git

### 1. Install uv

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS / Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Restart your terminal after installation, then verify:
```bash
uv --version
```

### 2. Clone the repository

```bash
git clone https://github.com/Santhosh-p653/cv-cloud-aws.git
cd cv-cloud-aws
```

### 3. Initialize and install dependencies

```bash
uv sync
```

This reads `pyproject.toml`, creates a `.venv`, and installs all dependencies in one step.

### 4. Run the app locally

```bash
uv run streamlit run app/Home.py
```

The app opens at `http://localhost:8501`.

### Reinstalling from scratch

If you need to recreate the environment on a new machine:

```bash
# 1. Install uv (see step 1 above)
# 2. Clone the repo
git clone https://github.com/Santhosh-p653/cv-cloud-aws.git
cd cv-cloud-aws
# 3. Sync — uv reads uv.lock and reproduces the exact environment
uv sync
# 4. Run
uv run streamlit run app/Home.py
```

No `pip install`, no manual `venv` creation — `uv sync` handles everything.

---

## Docker Setup

### Build the image locally

```bash
docker build -t cv-studio:latest .
```

### Run the container locally

```bash
docker run -p 8501:8501 cv-studio:latest
```

App available at `http://localhost:8501`.

### Environment variables (optional overrides)

| Variable | Default | Purpose |
|----------|---------|---------|
| `UPLOAD_TTL_SECONDS` | `1200` | Seconds before uploaded/captured files are deleted (default 20 min) |
| `STREAMLIT_SERVER_PORT` | `8501` | Port the Streamlit server listens on |

Pass them at runtime:
```bash
docker run -p 8501:8501 -e UPLOAD_TTL_SECONDS=1200 cv-studio:latest
```

---

## Deployment on AWS Lightsail

### Prerequisites

- AWS account with Lightsail access
- AWS CLI installed and configured (`aws configure`)
- Docker image pushed to GHCR (done automatically by GitHub Actions on push to `main`)

### Steps

**1. Create a Lightsail container service**

```bash
aws lightsail create-container-service \
  --service-name cv-studio \
  --power nano \
  --scale 1
```

> `nano` (512 MB RAM, 0.25 vCPU) is sufficient for a workshop session. Upgrade to `small` (1 GB) if you expect concurrent users.

**2. Create a GHCR credentials file**

Lightsail needs credentials to pull from GHCR. Create `ecr-creds.json`:

```json
{
  "ghcr.io": {
    "username": "<your-github-username>",
    "password": "<your-github-pat-with-read-packages-scope>"
  }
}
```

**3. Deploy the container**

```bash
aws lightsail create-container-service-deployment \
  --service-name cv-studio \
  --containers '{
    "cv-studio": {
      "image": "ghcr.io/Santhosh-p653/cv-cloud-aws:latest",
      "ports": {"8501": "HTTP"},
      "environment": {
        "UPLOAD_TTL_SECONDS": "1200"
      }
    }
  }' \
  --public-endpoint '{
    "containerName": "cv-studio",
    "containerPort": 8501,
    "healthCheck": {
      "path": "/_stcore/health",
      "intervalSeconds": 10
    }
  }'
```

**4. Get your public URL**

```bash
aws lightsail get-container-services --service-name cv-studio \
  --query "containerServices[0].url" --output text
```

---

## CI/CD with GitHub Actions

The workflow at `.github/workflows/docker-build-push.yml` triggers on every push to `main`:

1. Checks out the code
2. Logs in to GHCR using `GITHUB_TOKEN` (no extra secrets needed)
3. Builds the Docker image
4. Tags it as `ghcr.io/<owner>/cv-cloud-aws:latest` and with the short commit SHA
5. Pushes both tags to GHCR

### Required GitHub repository settings

No additional secrets are needed — the workflow uses the built-in `GITHUB_TOKEN`. Just make sure your repository's **Package visibility** is set to match your Lightsail access (public or private with a PAT).

To trigger a deployment after the image is pushed, you can extend the workflow with an `aws lightsail create-container-service-deployment` step using these secrets in your repo:

| Secret name | Value |
|-------------|-------|
| `AWS_ACCESS_KEY_ID` | IAM user access key with Lightsail permissions |
| `AWS_SECRET_ACCESS_KEY` | Corresponding secret key |
| `AWS_REGION` | e.g. `us-east-1` |

---

## Image Upload Policy

CV Studio processes images in a temporary directory (`/tmp` inside the container). Every uploaded or webcam-captured file is scheduled for deletion **20 minutes** after the result is first rendered on screen.

- Files are never persisted to external storage
- The `tmp/` directory is excluded from version control via `.gitignore`
- If the container restarts, all temp files are cleared automatically
- The TTL is configurable via the `UPLOAD_TTL_SECONDS` environment variable

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-page`
3. Run locally with `uv run streamlit run app/Home.py`
4. Push and open a pull request against `main`
5. The GitHub Actions workflow validates the Docker build on every PR

---

> Built for the CV Studio workshop session. OpenCV-only, no ML models, fully containerized.

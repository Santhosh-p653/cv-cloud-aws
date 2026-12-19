<!-- SEO meta description: CV Studio is an open-source interactive Computer Vision demo app built with Python, Streamlit, and OpenCV. Deployable on AWS Lightsail with Docker and GitHub Actions CI/CD. -->

<div align="center">

# 🎥 CV Studio

**An interactive, multi-page Computer Vision playground — powered by OpenCV, deployed on AWS.**

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.x-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.x-5C3EE8?style=flat-square&logo=opencv&logoColor=white)](https://opencv.org/)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ED?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com/)
[![AWS Lightsail](https://img.shields.io/badge/AWS-Lightsail-FF9900?style=flat-square&logo=amazon-aws&logoColor=white)](https://aws.amazon.com/lightsail/)
[![GHCR](https://img.shields.io/badge/Registry-GHCR-181717?style=flat-square&logo=github&logoColor=white)](https://ghcr.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](./LICENSE.md)
[![Maintained by](https://img.shields.io/badge/maintainer-@Santhosh--p653-24292e?style=flat-square&logo=github)](https://github.com/Santhosh-p653)

> No PyTorch. No TensorFlow. No ML models. Just OpenCV doing what it does best.

[**Live Demo**](#deployment-on-aws-lightsail) · [**Documentation**](./docs/) · [**Case Studies**](./docs/casestudies/) · [**Report a Bug**](https://github.com/Santhosh-p653/cv-cloud-aws/issues)

</div>

---

## What is CV Studio?

CV Studio is a browser-based workshop application that lets you explore the building blocks of Computer Vision hands-on. Upload an image, point your webcam, or draw on a virtual canvas — every operation runs live in your browser with zero setup on your end.

It is designed for:
- **Workshop facilitators** running CV intro sessions
- **Students** learning OpenCV for the first time
- **Developers** who want to see CV operations side-by-side before writing code

Everything runs inside a single Docker container on AWS Lightsail. The GitHub Actions pipeline builds and ships the image to GHCR on every push to `main`.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Developer Machine                        │
│                                                                 │
│   ┌─────────────┐    git push     ┌──────────────────────────┐  │
│   │  VS Code /  │ ──────────────► │   GitHub Repository      │  │
│   │  Kiro IDE   │                 │   Santhosh-p653/         │  │
│   └─────────────┘                 │   cv-cloud-aws           │  │
│                                   └──────────┬───────────────┘  │
└──────────────────────────────────────────────│──────────────────┘
                                               │ triggers
                                               ▼
                                   ┌───────────────────────┐
                                   │  GitHub Actions CI/CD  │
                                   │                        │
                                   │  1. checkout           │
                                   │  2. docker build       │
                                   │  3. push to GHCR       │
                                   └──────────┬────────────┘
                                              │ image push
                                              ▼
                                   ┌───────────────────────┐
                                   │  GHCR                 │
                                   │  ghcr.io/             │
                                   │  Santhosh-p653/       │
                                   │  cv-cloud-aws:latest  │
                                   └──────────┬────────────┘
                                              │ pull on deploy
                                              ▼
                              ┌───────────────────────────────┐
                              │      AWS Lightsail             │
                              │   Container Service            │
                              │                                │
                              │  ┌─────────────────────────┐  │
                              │  │   Docker Container       │  │
                              │  │                          │  │
                              │  │  ┌───────────────────┐   │  │
                              │  │  │  Streamlit :8501  │   │  │
                              │  │  │                   │   │  │
                              │  │  │  ┌─────────────┐  │   │  │
                              │  │  │  │  OpenCV     │  │   │  │
                              │  │  │  │  NumPy      │  │   │  │
                              │  │  │  │  Pillow     │  │   │  │
                              │  │  │  └─────────────┘  │   │  │
                              │  │  │                   │   │  │
                              │  │  │  /tmp  (20min TTL)│   │  │
                              │  │  └───────────────────┘   │  │
                              │  └─────────────────────────┘  │
                              │                                │
                              │  Public HTTPS endpoint         │
                              └───────────────────────────────┘
                                              │
                                              ▼
                              ┌───────────────────────────────┐
                              │         End User               │
                              │   Browser  |  Webcam           │
                              │   Upload   |  Draw             │
                              └───────────────────────────────┘
```

**Data flow for image processing:**

```
User uploads image / webcam snapshot
         │
         ▼
   Saved to /tmp with UUID filename
         │
         ▼
   OpenCV reads → processes → returns result array
         │
         ▼
   Streamlit renders result to browser
         │
         ▼
   20-minute TTL timer starts
         │
         ▼
   File deleted from /tmp automatically
```

---

## Pages & Features

| # | Page | Input | What You Can Do |
|---|------|-------|-----------------|
| 1 | **Home** | — | App overview, quick-start guide |
| 2 | **Color Spaces** | Upload / Webcam | Switch between RGB, Grayscale, HSV, LAB; view individual channel splits |
| 3 | **Image Filters** | Upload / Webcam | Gaussian, median, bilateral blur; sharpen; Canny, Sobel, Laplacian edge detection |
| 4 | **Blurring** | Upload / Webcam | Compare blur types with live kernel size slider |
| 5 | **Morphological Operations** | Upload / Webcam | Erosion, dilation, opening, closing, morphological gradient |
| 6 | **Contour Detection** | Upload / Webcam | Find and draw contours, bounding boxes, contour area and perimeter readout |
| 7 | **Histograms** | Upload / Webcam | RGB and grayscale histograms, histogram equalization, CLAHE |
| 8 | **Geometric Transforms** | Upload / Webcam | Rotate, resize, flip, translate, affine and perspective warp |
| 9 | **Drawing Objects** | Canvas / Webcam | Draw lines, rectangles, circles, polygons and text on a whiteboard or live webcam feed |
| 10 | **Background Remover** | Upload / Webcam | GrabCut-based foreground extraction — no ML models |

---

## Tech Stack

| Layer | Tool | Why |
|-------|------|-----|
| Language | Python 3.11 | Stable LTS, wide OpenCV support |
| UI | Streamlit | Zero-frontend CV demos in pure Python |
| CV Engine | `opencv-python-headless` | Full OpenCV without GUI dependencies (Docker safe) |
| Arrays | NumPy | Native array format for OpenCV |
| Image I/O | Pillow | Upload/download bridge between Streamlit and OpenCV |
| Package manager | uv | Fast, lockfile-based, reproducible installs |
| Container | Docker | Identical environment from laptop to cloud |
| Registry | GHCR | Free, tied to GitHub identity, no extra credentials |
| Cloud | AWS Lightsail Container Service | Fixed-price, managed, one-command deploy |
| CI/CD | GitHub Actions | Builds and ships image on every push to `main` |

---

## Project Structure

```
cv-cloud-aws/
├── .github/
│   └── workflows/
│       └── docker-build-push.yml     # CI: build → push to GHCR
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
│   │   ├── image_io.py               # Upload handler + 20-min TTL cleanup
│   │   └── webcam.py                 # Webcam snapshot helpers
│   └── Home.py                       # Landing page
├── docs/
│   ├── architecture.md               # CV theory + how each operation works
│   ├── api-reference.md              # OpenCV API reference with official links
│   ├── why-this-approach.md          # Rationale for every tool choice
│   ├── event.md                      # Workshop/session event page
│   ├── terms-and-conditions.md       # Usage rules
│   ├── aws-blog-template.md          # AWS Builder Center blog template
│   └── casestudies/
│       ├── casestudy-1.md            # Story: The Photographer's Eye
│       └── casestudy-2.md            # Story: The City That Learned to See
├── tmp/                              # Runtime temp files (git-ignored)
├── .gitignore
├── Dockerfile
├── LICENSE.md
├── pyproject.toml
├── uv.lock
└── README.md
```

---

## Local Development Setup

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager
- Git
- A webcam (optional — only needed for webcam pages)

### 1. Install uv

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS / Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Restart your terminal, then confirm:
```bash
uv --version
```

### 2. Clone the repository

```bash
git clone https://github.com/Santhosh-p653/cv-cloud-aws.git
cd cv-cloud-aws
```

### 3. Install dependencies

```bash
uv sync
```

`uv sync` reads `uv.lock`, creates `.venv`, and installs everything. No `pip install`, no manual `venv`.

### 4. Run

```bash
uv run streamlit run app/Home.py
```

Open `http://localhost:8501`.

### Recreating the environment on a new machine

```bash
# Install uv (step 1 above)
git clone https://github.com/Santhosh-p653/cv-cloud-aws.git
cd cv-cloud-aws
uv sync
uv run streamlit run app/Home.py
```

That is the complete reinstall. `uv.lock` guarantees the exact same dependency versions every time.

---

## Docker Setup

### Build

```bash
docker build -t cv-studio:latest .
```

### Run

```bash
docker run -p 8501:8501 cv-studio:latest
```

App at `http://localhost:8501`.

### Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `UPLOAD_TTL_SECONDS` | `1200` | Seconds until uploaded/captured files are deleted (20 min) |
| `STREAMLIT_SERVER_PORT` | `8501` | Streamlit listen port |

```bash
docker run -p 8501:8501 -e UPLOAD_TTL_SECONDS=1200 cv-studio:latest
```

---

## Deployment on AWS Lightsail

### Prerequisites

- AWS CLI installed and configured (`aws configure`)
- Docker image already pushed to GHCR (GitHub Actions handles this on merge to `main`)

### 1. Create the container service

```bash
aws lightsail create-container-service \
  --service-name cv-studio \
  --power nano \
  --scale 1
```

> `nano` = 512 MB RAM, 0.25 vCPU. Enough for a single-session workshop. Use `small` (1 GB) for concurrent users.

### 2. Deploy

```bash
aws lightsail create-container-service-deployment \
  --service-name cv-studio \
  --containers '{
    "cv-studio": {
      "image": "ghcr.io/Santhosh-p653/cv-cloud-aws:latest",
      "ports": {"8501": "HTTP"},
      "environment": {"UPLOAD_TTL_SECONDS": "1200"}
    }
  }' \
  --public-endpoint '{
    "containerName": "cv-studio",
    "containerPort": 8501,
    "healthCheck": {"path": "/_stcore/health", "intervalSeconds": 10}
  }'
```

### 3. Get your URL

```bash
aws lightsail get-container-services \
  --service-name cv-studio \
  --query "containerServices[0].url" \
  --output text
```

---

## CI/CD with GitHub Actions

Every push to `main` triggers `.github/workflows/docker-build-push.yml`:

1. Checks out code
2. Logs in to GHCR with the built-in `GITHUB_TOKEN` (no secrets required)
3. Builds the Docker image
4. Pushes two tags: `:latest` and `:<short-sha>`

To add automatic Lightsail deployment after the image push, add these secrets to your repository:

| Secret | Value |
|--------|-------|
| `AWS_ACCESS_KEY_ID` | IAM access key with Lightsail permissions |
| `AWS_SECRET_ACCESS_KEY` | Corresponding secret |
| `AWS_REGION` | e.g. `us-east-1` |

---

## Image & Webcam Data Policy

- Uploaded files and webcam snapshots are written to `/tmp` inside the container with a UUID filename
- A background scheduler deletes each file **20 minutes** after it was first processed
- Nothing is written to external storage, databases, or S3
- Container restarts clear `/tmp` entirely
- The TTL is adjustable via `UPLOAD_TTL_SECONDS`

See [Terms and Conditions](./docs/terms-and-conditions.md) for the full usage policy.

---

## Documentation

| Document | Description |
|----------|-------------|
| [Architecture & CV Theory](./docs/architecture.md) | How each CV operation works, with diagrams and image references |
| [API Reference](./docs/api-reference.md) | OpenCV functions used, with links to official docs |
| [Why This Approach](./docs/why-this-approach.md) | Rationale for every tool and design choice |
| [Case Study 1](./docs/casestudies/casestudy-1.md) | The Photographer's Eye — a story about seeing with machines |
| [Case Study 2](./docs/casestudies/casestudy-2.md) | The City That Learned to See — CV in real-world infrastructure |
| [Event Page](./docs/event.md) | Workshop session details and agenda |
| [Terms & Conditions](./docs/terms-and-conditions.md) | What you can and cannot do with this app |
| [AWS Blog Template](./docs/aws-blog-template.md) | Builder Center post template for sharing this project |

---

## Contributing

1. Fork the repo
2. Create a branch: `git checkout -b feature/my-change`
3. Run locally: `uv run streamlit run app/Home.py`
4. Push and open a PR against `main`
5. The GitHub Actions workflow validates the Docker build on every PR

---

## GitHub Topics

This repository is tagged with:
`computer-vision` · `opencv` · `streamlit` · `python` · `aws` · `lightsail` · `docker` · `image-processing` · `workshop` · `education` · `uv` · `ghcr` · `github-actions`

---

## License

MIT © 2024 [@Santhosh-p653](https://github.com/Santhosh-p653)

See [LICENSE.md](./LICENSE.md) for the full text.

---

<div align="center">

Built with ❤️ by [@Santhosh-p653](https://github.com/Santhosh-p653) · Powered by OpenCV + Streamlit + AWS

</div>

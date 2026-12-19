# Why This Approach

Every tool and design decision in CV Studio was made deliberately. This document explains the reasoning behind each choice — what alternatives were considered and why we landed where we did.

---

## Python 3.11

**Why not 3.12 or 3.13?**

Python 3.11 is the most stable LTS-adjacent release with the widest binary wheel coverage for OpenCV, NumPy, and Pillow on all three major platforms. Python 3.12 broke several implicit behaviours that older OpenCV-adjacent libraries still rely on. Python 3.13 has no stable `opencv-python` wheels at time of writing.

3.11 gives us speed (the 3.11 interpreter is 10–60% faster than 3.10 on most workloads) with zero compatibility friction.

---

## Streamlit

**Why not Flask, FastAPI, or Gradio?**

| Option | Why rejected |
|--------|-------------|
| Flask | Requires writing HTML/JS templates. CV output images need manual byte encoding and a frontend to display them. Far more code for identical functionality. |
| FastAPI | Built for APIs, not for interactive visual demos. Would still need a frontend. |
| Gradio | Reasonable alternative. Gradio is ML-first — its component model, documentation, and community examples are oriented toward models and inference pipelines. CV Studio does no inference. Streamlit is a better fit. |
| Dash | More code, more complexity, more dependencies. Overkill for a session demo. |

Streamlit lets you write a fully interactive visual application in pure Python. `st.slider()` → process image → `st.image()` is the entire interaction loop. No JavaScript, no templates, no REST endpoints.

---

## `opencv-python-headless` over `opencv-python`

**What's the difference?**

`opencv-python` includes Qt GUI bindings (`cv2.imshow`, `cv2.waitKey`, etc.). These require a display server (X11 or Wayland on Linux) to be present at import time.

Inside a Docker container there is no display server. Importing `opencv-python` in a headless container raises an error at runtime even if you never call a GUI function.

`opencv-python-headless` strips the Qt bindings entirely. The OpenCV image processing API is 100% identical. It is the correct variant for any server-side or containerized deployment.

---

## NumPy

NumPy is not optional — it is OpenCV's native image format. OpenCV images in Python **are** NumPy arrays. NumPy is included as an explicit dependency to pin the version, not because we import it independently of OpenCV.

---

## Pillow

Pillow handles the boundary between Streamlit's file uploader (which returns Python `bytes`) and OpenCV (which wants a NumPy array). It also handles the reverse direction for downloads.

The alternative is `cv2.imdecode(np.frombuffer(bytes, np.uint8), ...)` directly. Pillow adds robustness: it handles EXIF orientation correction, ICC profile stripping, and format normalization in one call. For a workshop app accepting arbitrary user uploads, this matters.

---

## uv as the package manager

**Why not pip + venv or Poetry or conda?**

| Tool | Limitation |
|------|-----------|
| `pip + venv` | Slow. No deterministic lockfile by default. Manual venv management. |
| `Poetry` | Good but slow resolver, bloated for simple projects, complex config. |
| `conda` | Environment sizes of 500MB+ for a simple CV setup. Overkill, slow. |
| `pipenv` | Largely superseded. Slower than uv. |

`uv` resolves and installs dependencies 10–100× faster than pip. Its lockfile (`uv.lock`) is deterministic — `uv sync` on any machine at any time produces the exact same environment. The single `uv sync` command replaces `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`. For a workshop where participants are setting up from scratch, this matters.

---

## Docker

**Why containerize at all?**

The classic workshop failure mode: "it works on my laptop but not in the cloud." Docker eliminates the variable. The same image that runs locally is exactly what runs on Lightsail.

It also means participants can run the app locally with a single `docker run` command without installing Python, uv, or any dependencies.

**Why not use a Streamlit Community Cloud free tier?**

Streamlit Community Cloud has a cold-start delay, limited resources, and no webcam API support (webcam requires HTTPS with a valid SSL certificate, which Community Cloud provides, but the serverless container environment restricts `streamlit-webrtc` usage). Lightsail gives full control.

---

## AWS Lightsail Container Service

**Why not ECS, EKS, or EC2?**

| Option | Why rejected |
|--------|-------------|
| EC2 | Requires managing the OS, security updates, networking, load balancer setup. Too much overhead for a demo app. |
| ECS (Fargate) | Correct production choice for scale. For a single-container workshop app it adds VPC, task definition, service, ALB, and IAM complexity that is distracting. |
| EKS | Kubernetes for one container. No. |
| App Runner | Good alternative. Lightsail is chosen because it offers a fixed monthly price (no surprise billing), a simpler CLI interface, and is part of the AWS Lightsail onboarding flow that many beginners start with. |

Lightsail Container Service gives you a managed container host with a free HTTPS endpoint, health checks, and one-command deploys at $7–$10/month. For a workshop that runs intermittently, this is the right trade-off.

---

## GitHub Container Registry (GHCR)

**Why not ECR or Docker Hub?**

| Option | Limitation |
|--------|-----------|
| Amazon ECR | Requires AWS credentials to push from GitHub Actions. Adds two secrets (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`) and an `aws configure` step. For a public educational repo, this is friction. |
| Docker Hub | Rate-limited pulls on the free tier (100 pulls/6h for unauthenticated). Can cause CI failures. Requires a separate Docker Hub account and secret. |

GHCR uses the repository's built-in `GITHUB_TOKEN` for authentication — no extra secrets, no extra accounts. The image lives next to the code in the same GitHub organization. Pull rate limits apply only outside GitHub's infrastructure, which does not affect Lightsail pulls.

---

## GitHub Actions for CI/CD

**Why not CodePipeline or CircleCI?**

GitHub Actions is free for public repositories, lives in the same platform as the source code, and requires no external service registration. The workflow file is version-controlled alongside the application code. For a workshop project where the goal is to demonstrate the full deploy pipeline, GitHub Actions is the most visible and educational option.

---

## GrabCut for Background Removal

**Why not rembg, Segment Anything, or background subtraction?**

The explicit constraint of this project is **OpenCV only, no ML models**. This rules out:

- `rembg` — uses U2Net (a neural network)
- `Segment Anything` — a large transformer model
- `mediapipe` — ML-based segmentation

GrabCut is an iterative graph-cut algorithm that runs entirely inside OpenCV. It requires no weights file, no GPU, no model download. For still images with a reasonable foreground/background contrast, it produces usable results. For a teaching demo it is the perfect choice — the algorithm is explainable in one diagram.

---

## Image TTL of 20 Minutes

This is a conscious privacy choice. The session window for most workshop exercises is 5–10 minutes. 20 minutes gives enough buffer for participants who leave a result on screen while listening to an explanation.

Shorter (e.g. 5 min) risks deleting a file a participant still has open. Longer (e.g. 1 hour) holds personal photos in `/tmp` unnecessarily. 20 minutes is the right balance for an interactive classroom setting.

The `/tmp` directory inside a container is ephemeral by design — it is cleared on every restart, providing an additional safety layer beyond the TTL scheduler.

---

## Multi-Page Streamlit Structure

Streamlit supports multi-page apps by placing Python files in a `pages/` directory. Each file becomes a navigation item automatically. This was chosen over a single-file app with tabs for three reasons:

1. **Isolation** — each page can import only what it needs. A bug on the Contour Detection page does not affect Histograms.
2. **URL routing** — each page has its own URL (`/Color_Spaces`, `/Histograms`), making it easy to link participants directly to the relevant section during a live session.
3. **Code clarity** — nine separate files of ~150 lines each is easier to read and modify than one file of 1,350 lines.

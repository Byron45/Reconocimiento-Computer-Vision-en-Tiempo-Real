<p align="center">
  <img src="https://img.icons8.com/fluency/96/visible.png" alt="Computer Vision Attention Tracking Logo"/>
</p>

<h1 align="center">👁️ Real-Time Visual Attention & Focus Monitoring System</h1>

<p align="center">
  <strong>An event-driven Computer Vision pipeline and multi-person tracking platform built with MediaPipe Face Mesh, OpenCV, FastAPI WebSockets, Redis Pub/Sub, and Chart.js.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/OpenCV-4.x-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white"/>
  <img src="https://img.shields.io/badge/MediaPipe-Face_Mesh-0072C6?style=for-the-badge&logo=google&logoColor=white"/>
  <img src="https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white"/>
  <img src="https://img.shields.io/badge/WebSockets-Async-010101?style=for-the-badge&logo=socketdotio&logoColor=white"/>
  <img src="https://img.shields.io/badge/Redis-Pub%2FSub-DC382D?style=for-the-badge&logo=redis&logoColor=white"/>
  <img src="https://img.shields.io/badge/Chart.js-3.x-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white"/>
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white"/>
</p>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [How It Works & Pipeline](#-how-it-works--pipeline)
- [Mathematical & Algorithmic Foundation](#-mathematical--algorithmic-foundation)
  - [1. 3D Head Pose Estimation](#1-3d-head-pose-estimation)
  - [2. Eye Aspect Ratio (EAR)](#2-eye-aspect-ratio-ear)
  - [3. Gaze & Iris Displacement Ratio](#3-gaze--iris-displacement-ratio)
  - [4. Composite Concentration Score](#4-composite-concentration-score)
  - [5. Multi-Person Centroid Tracking](#5-multi-person-centroid-tracking)
- [System Architecture](#-system-architecture)
- [Tech Stack](#-tech-stack)
- [Microservices Breakdown](#-microservices-breakdown)
- [WebSocket & Event Reference](#-websocket--event-reference)
- [Dual-Screen UI & Analytics](#-dual-screen-ui--analytics)
- [Getting Started](#-getting-started)
- [Project Structure](#-project-structure)

---

## 🔍 Overview

**Real-Time Visual Attention & Focus Monitoring** is a distributed Computer Vision platform engineered to track, analyze, and quantify audience engagement and focus levels in real time.

Designed for applications in **Neuromarketing**, **E-Learning engagement analysis**, and **Human-Computer Interaction (HCI) research**, the platform synchronizes webcam video capture with stimulus playback (e.g., video advertisements, educational lectures), tracking multiple faces concurrently and evaluating head orientation, blink frequency, and gaze stability to produce continuous engagement metrics.

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🎯 **Multi-Person Face Tracking** | Simultaneously detects, tracks, and isolates up to 5 individual faces in the frame using persistent centroid tracking. |
| 📐 **3D Head Pose Estimation** | Solves the Perspective-n-Point (PnP) problem using 3D facial landmarks to extract pitch and yaw rotation angles. |
| 👁️ **Eye Aspect Ratio & Iris Gaze** | Quantifies blink patterns and ocular gaze deviation from center screen. |
| ⚡ **Sub-Second Streaming Pipeline** | Asynchronous frame ingestion and result dispatching powered by FastAPI WebSockets and Redis Pub/Sub channels. |
| 🖥️ **Dual-Screen Workflow** | Synchronized **Monitor Operator Dashboard** (gauges, debug feed, historical charts) and **Participant Viewer Window**. |
| 📈 **Synchronized Time-Series Analytics** | Interactive Chart.js graphs mapping attention percentages frame-by-frame against video playback timestamps. |
| 🏆 **Automated Winner / Focus Detection** | Evaluates end-of-session statistics to identify highest-engagement participants. |
| 🐳 **Fully Dockerized** | Self-contained multi-container infrastructure with Nginx, Redis, and Python processing workers. |

---

## 🔄 How It Works & Pipeline

```
  ┌──────────────────┐
  │  🖥️ Participant   │
  │  Watches Video   │
  └────────┬─────────┘
           │ (Webcam 4 FPS)
  ┌────────▼─────────────────────────────────────────────────────────────┐
  │ 1. Frontend Monitor Dashboard                                        │
  │    - Captures frame via HTML5 Canvas (Base64 JPEG)                   │
  │    - Associates current video timestamp and session UUID             │
  └────────┬─────────────────────────────────────────────────────────────┘
           │ ws://localhost:8001/ws/ingest/{sessionId}/{videoId}
  ┌────────▼─────────────────────────────────────────────────────────────┐
  │ 2. Ingest Service (FastAPI)                                          │
  │    - Accepts WebSocket connection                                    │
  │    - Injects session metadata & publishes to Redis: `frames_channel` │
  └────────┬─────────────────────────────────────────────────────────────┘
           │ Redis Pub/Sub
  ┌────────▼─────────────────────────────────────────────────────────────┐
  │ 3. Processing Worker (OpenCV + MediaPipe + SciPy)                    │
  │    - Decodes image buffer & runs FaceMesh (468 3D landmarks)        │
  │    - Centroid-based Multi-Person ID Association                      │
  │    - Computes: Head Pose Score × EAR Score × Gaze Score              │
  │    - Annotates debug video frame with bounding boxes & IDs           │
  │    - Publishes JSON result to Redis: `attention_results`             │
  └────────┬─────────────────────────────────────────────────────────────┘
           │ Redis Pub/Sub
  ┌────────▼─────────────────────────────────────────────────────────────┐
  │ 4. Results Service (FastAPI)                                         │
  │    - Background `redis_listener` receives processed payload          │
  │    - Dispatches to client WebSocket session: `/ws/results/{sessionId}`│
  └────────┬─────────────────────────────────────────────────────────────┘
           │ WebSocket
  ┌────────▼─────────────────────────────────────────────────────────────┐
  │ 5. Monitor Dashboard UI                                              │
  │    - Updates real-time concentration gauge & debug visual feed       │
  │    - Stores time-indexed series per tracked person                   │
  │    - Generates Chart.js analytics curves upon video completion       │
  └──────────────────────────────────────────────────────────────────────┘
```

## 🏗 System Architecture

```mermaid
graph TB
    subgraph Browser ["🖥️ Client Browser"]
        DASH["📊 Monitor Dashboard (monitor.html)"]
        PART["🎬 Participant Window (participante.html)"]
    end

    subgraph Edge ["🌐 Reverse Proxy & Frontend"]
        NGX["Nginx Web Server :8080"]
    end

    subgraph Services ["⚡ Microservices Tier"]
        INGEST["📥 Ingest Service (FastAPI :8001)<br/>• WebSocket Handler<br/>• Frame Serialization"]
        RESULTS["📤 Results Service (FastAPI :8002)<br/>• WebSocket Handler<br/>• Background Async Redis Listener"]
        PROC["🧠 Processing Worker (Python)<br/>• MediaPipe FaceMesh<br/>• solvePnP Head Pose<br/>• Iris Gaze + EAR<br/>• Centroid Tracking"]
    end

    subgraph Broker ["🔴 In-Memory Message Broker"]
        REDIS[("Redis 6.2<br/>Channels:<br/>• frames_channel<br/>• attention_results")]
    end

    subgraph Storage ["📂 Distributed Storage Tier"]
        HDFS["HDFS NameNode :9870<br/>DataNode :9864<br/>(Historical Batch Ready)"]
    end

    DASH -->|Static Assets| NGX
    PART -->|Video Playback Sync| DASH
    DASH -->|Webcam Frames /ws/ingest| INGEST
    INGEST -->|PUBLISH frames_channel| REDIS
    REDIS -->|SUBSCRIBE frames_channel| PROC
    PROC -->|PUBLISH attention_results| REDIS
    REDIS -->|SUBSCRIBE attention_results| RESULTS
    RESULTS -->|Stream Results /ws/results| DASH
```

---

## 🛠 Tech Stack

### Computer Vision & AI
| Technology | Version | Purpose |
|-----------|---------|---------|
| **Google MediaPipe** | `latest` | 468-point 3D Face Mesh detection and iris landmarking |
| **OpenCV** | `4.x (headless)` | PnP pose estimation, image transformation, bounding box overlay |
| **SciPy** | `1.x` | Euclidean distance calculations and matrix cost assignment |
| **NumPy** | `1.x` | Vectorized multidimensional coordinate processing |

### Backend & Event Streaming
| Technology | Version | Purpose |
|-----------|---------|---------|
| **Python** | `3.9-slim` | Core runtime for microservices |
| **FastAPI** | `0.100+` | High-throughput asynchronous WebSocket APIs |
| **Redis** | `6.2-alpine` | High-speed in-memory message broker (Pub/Sub) |
| **Uvicorn** | `standard` | ASGI server implementation |

### Frontend & Visualization
| Technology | Version | Purpose |
|-----------|---------|---------|
| **JavaScript (ES6+)** | Native | WebSocket client, Canvas webcam frame capture, state manager |
| **Chart.js** | `3.x` | Dynamic multi-line time-series engagement graphs |
| **Nginx** | `alpine` | High-performance static web server |
| **HTML5 Canvas / CSS3** | Custom | Custom dark glass-morphism dashboard theme |

---

## 🧩 Microservices Breakdown

| Service | Port | Technology | Key Responsibility |
|---------|------|------------|--------------------|
| **`frontend`** | `8080` | Nginx Alpine | Serves the monitor dashboard, participant interface, and video stimuli |
| **`ingest_service`** | `8001` | FastAPI + WebSockets | High-performance ingest endpoint that pushes raw frame streams into Redis |
| **`processing_service`** | — | Python + OpenCV + MediaPipe | Subscribes to Redis, runs Computer Vision analysis, tracks people, and outputs metrics |
| **`results_service`** | `8002` | FastAPI + WebSockets | Background event loop listening to Redis to push processed data to the browser |
| **`redis`** | `6379` | Redis Alpine | Low-latency in-memory message bus connecting ingest, processing, and output |
| **`namenode` / `datanode`** | `9870` / `9864` | Apache Hadoop 3.2 | Distributed file system environment ready for large-scale video session storage |

---

## 📡 WebSocket & Event Reference

### 1. Ingest Channel
- **Endpoint**: `ws://localhost:8001/ws/ingest/{session_id}/{video_id}`
- **Payload Sent (Client $\to$ Ingest)**:
```json
{
  "frame": "data:image/jpeg;base64,/9j/4AAQSkZJRg...",
  "timestamp": 12.45
}
```

### 2. Results Channel
- **Endpoint**: `ws://localhost:8002/ws/results/{session_id}`
- **Payload Received (Results $\to$ Client)**:
```json
{
  "session_id": "session_1724888912345_k9x2a",
  "timestamp": 12.45,
  "num_persons_detected": 2,
  "results": [
    {
      "person_id": 0,
      "concentration": 0.892
    },
    {
      "person_id": 1,
      "concentration": 0.415
    }
  ],
  "debug_frame": "/9j/4AAQSkZJRg..."
}
```

---

## 🖥 Dual-Screen UI & Analytics

```
┌──────────────────────────────────────────────┐  ┌───────────────────────────────┐
│ 📊 Operator Monitor (monitor.html)            │  │ 🎬 Participant Screen         │
├──────────────────────────────────────────────┤  ├───────────────────────────────┤
│ [ Webcam Feed ]   [ Computer Vision Debug ]  │  │                               │
│                   (With Bounding Boxes + IDs)│  │      [ VIDEO PLAYER ]         │
│                                              │  │                               │
│ Persons Detected: 2 | Status: Rastreando...  │  │  Playing: 1.mp4               │
│                                              │  │  Time: 00:14 / 01:30          │
│ Concentration Gauge: [██████████░░] 85%     │  │                               │
│                                              │  │                               │
│ [ Launch Participant ] [ Play Video 1/2/3 ]  │  │                               │
├──────────────────────────────────────────────┤  │                               │
│ 📈 Historical Analytics (Synchronized Curves)│  └───────────────────────────────┘
│ ┌──────────────────────────────────────────┐ │
│ │ 100% ┤     /╲   Persona 1 (Blue)         │ │
│ │  50% ┤────╱──╲───────                    │ │
│ │   0% ┤   ╱    ╲__    Persona 2 (Green)   │ │
│ │      └────┴────┴────┴──────────▶ (Time)  │ │
│ └──────────────────────────────────────────┘ │
│ 🏆 Alert: Persona 1 had the highest focus!   │
└──────────────────────────────────────────────┘
```

---

## 🚀 Getting Started

### Prerequisites
- [Docker](https://www.docker.com/) and [Docker Compose](https://docs.docker.com/compose/)
- A working webcam connected to your workstation
- Modern web browser (Chrome, Firefox, Edge)

### Step 1: Clone the Repository
```bash
git clone https://github.com/Byron45/Reconocimiento-Computer-Vision-en-Tiempo-Real.git
cd Reconocimiento-Computer-Vision-en-Tiempo-Real
```

### Step 2: Launch with Docker Compose
```bash
docker-compose up --build
```

### Step 3: Access the Application
1. Open your browser and navigate to: **`http://localhost:8080/monitor.html`**
2. Allow webcam permissions when prompted.
3. Click **"Lanzar Pantalla de Participante"** to pop up the participant video window.
4. Choose any sample video (**Video 1**, **Video 2**, or **Video 3**) from the control panel.
5. Watch the live concentration gauge, debug bounding boxes, and time-series charts evolve in real time!

---

## 📁 Project Structure

```
Reconocimiento/
├── docker-compose.yml              # Multi-container orchestration (Redis, Nginx, FastAPI, Hadoop)
│
├── frontend/                       # 🌐 Web UI & Video Assets
│   ├── Dockerfile                  # Nginx static file server
│   ├── nginx.conf                  # Nginx web server configuration
│   ├── monitor.html                # Main operator control panel & dashboard
│   ├── participante.html           # Dedicated clean window for participant video stimulus
│   ├── script.js                   # WebSocket handlers, Chart.js logic, webcam streamer
│   ├── style.css                   # Custom dark dashboard theme
│   └── videos/                     # Stimulus video library (1.mp4, 2.mp4, 3.mp4)
│
├── ingest_service/                 # 📥 WebSocket Ingest Gateway
│   ├── Dockerfile
│   ├── requirements.txt            # FastAPI, Uvicorn, redis.asyncio
│   └── app.py                      # WebSocket endpoint forwarding frames to Redis
│
├── results_service/                # 📤 WebSocket Results Dispatcher
│   ├── Dockerfile
│   ├── requirements.txt            # FastAPI, Uvicorn, redis.asyncio
│   └── app.py                      # Redis listener broadcasting metrics back to clients
│
└── spark_job/                      # 🧠 Computer Vision Processing Engine
    ├── Dockerfile                  # Python + OpenCV + GL dependencies
    ├── requirements.txt            # MediaPipe, OpenCV-headless, SciPy, Redis, PySpark
    └── process_frames_spark.py     # FaceMesh inference, PnP pose, EAR, gaze & tracking
```

---

<p align="center">
  <sub>Built with ❤️ as an Advanced Computer Vision & Distributed Systems Project</sub>
</p>

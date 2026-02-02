# Podcast Creator with RAG - Projekt Térképe

## 🎯 Rövid Verzió

```
INPUT (text/URL/PDF/DOC)
        ↓
  INPUT HANDLER
  (feldolgozás)
        ↓
  MINISTRAL AI
  (összefoglalás)
        ↓
  kugelaudio TTS
  (hangosítás)
        ↓
OUTPUT (podcast WAV)
```

---

## 📐 Teljes Architektúra

```
╔════════════════════════════════════════════════════════════════════╗
║                    PODCAST CREATOR WITH RAG                       ║
║                     (FastAPI Application)                         ║
╚════════════════════════════════════════════════════════════════════╝
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
    ┌───▼────┐           ┌───▼────┐           ┌───▼────┐
    │ CLIENT │           │  API   │           │ ADMIN  │
    │ (REST) │           │ DOCS   │           │ PANEL  │
    └───┬────┘           └───┬────┘           └───┬────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
    ╔═════════════════════════▼═════════════════════════╗
    ║           API ROUTER (podcast_router.py)         ║
    ║                                                   ║
    ║  • POST   /api/v1/podcast/generate              ║
    ║  • GET    /api/v1/podcast/status/{job_id}       ║
    ║  • GET    /api/v1/podcast/download/{job_id}     ║
    ║  • GET    /api/v1/podcast/styles                ║
    ║  • GET    /health                                ║
    ╚═════════════════════════╤═════════════════════════╝
                              │
    ╔═════════════════════════▼═════════════════════════╗
    ║      PODCAST SERVICE (podcast_service.py)        ║
    ║                                                   ║
    ║  • Job Creation & Management                     ║
    ║  • Progress Tracking                             ║
    ║  • Pipeline Orchestration                        ║
    ╚═════════════════════════╤═════════════════════════╝
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
    ┌───▼──────────────┐  ┌──▼──────────────┐  ┌──▼──────────────┐
    │ INPUT HANDLER    │  │ MODEL MANAGER   │  │ AUDIO GENERATOR │
    │ (input_handler)  │  │ (model_manager) │  │ (audio_gen)     │
    │                  │  │                 │  │                 │
    │ • Text Parser    │  │ • Ministral Mod │  │ • kugelaudio    │
    │ • URL Extractor  │  │ • Tokenizer     │  │ • TTS Pipeline  │
    │ • PDF Parser     │  │ • GPU Mgmt      │  │ • Voice Select  │
    │ • DOCX Parser    │  │ • Token Limits  │  │ • Audio Output  │
    └─────────────────┘  └─────────────────┘  └─────────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
    ╔═════════════════════════▼═════════════════════════╗
    ║            EXTERNAL SERVICES                      ║
    ║                                                   ║
    ║  • HuggingFace Hub (Model Download)              ║
    ║  • GPU (NVIDIA CUDA 12.2+)                       ║
    ║  • File Storage (Kubernetes PVC)                 ║
    ╚═════════════════════════════════════════════════════╝
```

---

## 🗂️ Fájl Szerkezet

```
PodcastCreatorWithRAG/
│
├── 📱 API Layer
│   ├── app/main.py                    ← FastAPI app
│   ├── app/routers/podcast_router.py  ← Endpoints
│   └── app/models.py                  ← Data models
│
├── 🔧 Business Logic
│   ├── app/services/podcast_service.py
│   ├── app/services/input_handler.py
│   ├── app/services/model_manager.py
│   └── app/services/audio_generator.py
│
├── ⚙️ Configuration
│   ├── app/config.py
│   ├── .env.example
│   └── requirements.txt
│
├── 🐳 Containerization
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── docker-compose.dev.yml
│
├── ☸️ Kubernetes
│   ├── kubernetes/deployment.yaml
│   ├── kubernetes/pvc.yaml
│   └── kubernetes/configmap.yaml
│
├── 🧪 Testing
│   ├── tests/test_api.py
│   └── .github/workflows/ci-cd.yml
│
├── 📚 Documentation
│   ├── README.md                      ← Start here
│   ├── DEVELOPMENT.md                 ← Dev guide
│   ├── SRS.md                         ← Requirements
│   ├── PROJECT_SUMMARY.md             ← Project overview
│   └── ARCHITECTURE.md                ← This file
│
├── 🚀 Deployment
│   ├── deploy-k8s.sh
│   └── cleanup-k8s.sh
│
└── 🔒 Metadata
    ├── LICENSE
    ├── .gitignore
    ├── .dockerignore
    └── README.md
```

---

## 🔄 Adatfolyam (Data Flow)

### 1. Podcast Generálás (Generate)
```
User Request
    │
    ▼
POST /api/v1/podcast/generate
{
  "input_type": "text|url|pdf|doc",
  "input_data": "...",
  "voice": "female|male",
  "summary_style": "academic|casual|journalistic|storytelling|technical"
}
    │
    ▼
PodcastService.create_job()
    │ (Creates job_id, returns immediately)
    │
    ▼
Response: job_id (202 Accepted)
    │
    ▼
Background Task Started:
    │
    ├─→ InputHandler.process_input()
    │   └─→ Parse text/URL/PDF/DOC
    │       └─→ Extracted text
    │
    ├─→ ModelManager.generate_summary()
    │   └─→ Ministral-3B-Reasoning
    │       └─→ Summary text
    │
    ├─→ AudioGenerator.generate_audio()
    │   └─→ kugelaudio TTS
    │       └─→ Audio file (WAV)
    │
    └─→ Store results
        └─→ Output file: /outputs/podcast_{job_id}.wav
```

### 2. Státusz Lekérés
```
User Request
    │
    ▼
GET /api/v1/podcast/status/{job_id}
    │
    ▼
PodcastService.get_job_status()
    │
    ▼
Response:
{
  "job_id": "...",
  "status": "pending|processing|completed|failed",
  "progress": 0-100,
  "output_file": "path/to/file",
  "error": null or "error message"
}
```

### 3. Podcast Letöltés
```
User Request
    │
    ▼
GET /api/v1/podcast/download/{job_id}
    │
    ▼
PodcastService.get_output_file()
    │
    ▼
Response: Binary WAV file
    │
    ▼
User: File downloaded
```

---

## 🎯 Komponens Felelősségei

### 📥 Input Handler
- ✅ Text validálása
- ✅ URL-ből tartalom kinyerése
- ✅ PDF olvasása
- ✅ DOCX feldolgozása
- ✅ Token limit enforcement

### 🧠 Model Manager
- ✅ Ministral modell betöltése
- ✅ Tokenizer menedzsment
- ✅ Summary generálása
- ✅ GPU memory optimization
- ✅ Error handling

### 🔊 Audio Generator
- ✅ kugelaudio TTS pipeline
- ✅ Voice selection (female/male)
- ✅ Audio file generation
- ✅ Fallback mechanisms
- ✅ WAV format output

### 📊 Podcast Service
- ✅ Job creation
- ✅ Job status tracking
- ✅ Pipeline coordination
- ✅ Progress updates
- ✅ Error recovery

### 🌐 API Router
- ✅ Request validation
- ✅ Response formatting
- ✅ Error handling
- ✅ Endpoint management
- ✅ Documentation

---

## 🚀 Deployment Flow

```
┌─────────────────────┐
│  Local Development  │
│  (docker-compose)   │
└──────────┬──────────┘
           │
           ▼
┌──────────────────────┐
│  Docker Build        │
│  docker build -t ... │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Kubernetes Load     │
│  (image to cluster)  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  K8s Deployment      │
│  kubectl apply -f    │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Pod Running         │
│  (GPU node)          │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Service Available   │
│  LoadBalancer:8000   │
└──────────────────────┘
```

---

## 🔐 Security Flow

```
Request
    │
    ├─→ Validation (input size, format)
    ├─→ Authentication (future: JWT)
    ├─→ Rate limiting (future)
    ├─→ Authorization (future)
    │
    ▼
Processing
    │
    ├─→ Sanitization
    ├─→ Token limit enforcement
    ├─→ GPU memory limits
    │
    ▼
Storage
    │
    ├─→ Local PVC (Kubernetes)
    ├─→ File permissions
    ├─→ Cleanup on expiry (future)
    │
    ▼
Response
    │
    └─→ HTTPS (production)
```

---

## 📈 Scaling Strategy

```
Current (Phase 1):
  │
  └─→ Single Pod
      └─→ 1 GPU
      └─→ 1 concurrent job
      └─→ Local storage

Future (Phase 2):
  │
  ├─→ Pod Replica Set (job queue)
  ├─→ Multiple GPUs (distributed)
  ├─→ Horizontal Autoscaling
  └─→ Cloud Storage (S3, GCS)

Future (Phase 3):
  │
  ├─→ Multi-cluster deployment
  ├─→ Global load balancing
  ├─→ Advanced monitoring
  └─→ Cost optimization
```

---

## 🎓 Key Decision Points

| Döntés | Érv | Alternatíva |
|--------|-----|-------------|
| **Single User** | Egyszerűség, local dev | Multi-user (complex) |
| **File Storage** | Kubernetes PVC | Cloud (S3, GCS) |
| **Async Jobs** | Responsiveness | Sync (blocks UI) |
| **GPU Required** | Performance | CPU-only (slow) |
| **FastAPI** | Modern, fast | Flask, Django |
| **Local Volumes** | Control, privacy | Cloud storage |

---

## 📊 Performance Metrics

```
Input Processing:     5-10s
  └─→ Parsing: 1-2s
  └─→ Validation: <1s
  └─→ Preprocessing: 2-5s

Model Inference:      3-8s
  └─→ Model load: 2-3s
  └─→ Tokenization: 1s
  └─→ Generation: 2-4s

Audio Generation:     2-5 min
  └─→ TTS Model: 1-2 min
  └─→ Audio render: 1-3 min
  └─→ Encoding: <30s

Total:                2-6 min
```

---

## 🔗 Integrációs Pontok

```
├─→ HuggingFace Hub
│   ├─→ Ministral model download
│   └─→ kugelaudio model download
│
├─→ GPU (NVIDIA CUDA)
│   ├─→ PyTorch ops
│   └─→ CUDA kernels
│
├─→ File System
│   ├─→ Input upload
│   ├─→ Cache storage
│   └─→ Output download
│
└─→ Kubernetes
    ├─→ Pod scheduling
    ├─→ Resource allocation
    └─→ PVC mounting
```

---

## 📋 Checklist - MVP Elkészültsége

- ✅ FastAPI backend
- ✅ Input handler (text, URL, PDF, DOC)
- ✅ Ministral integration
- ✅ kugelaudio integration
- ✅ RESTful API
- ✅ Async processing
- ✅ Docker setup
- ✅ Kubernetes manifests
- ✅ Health checks
- ✅ Error handling
- ✅ Logging
- ✅ Documentation
- ✅ Tests structure
- ✅ CI/CD pipeline
- ⏳ Full test coverage (Phase 2)
- ⏳ UI/Dashboard (Phase 2)
- ⏳ Performance optimization (Phase 2)

---

**Last Updated**: 2026. február 2.  
**Architecture Version**: 1.0  
**Status**: MVP Complete ✅

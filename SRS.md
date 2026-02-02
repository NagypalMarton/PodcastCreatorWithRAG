# Software Requirements Specification (SRS)
## Podcast Creator with RAG - Magyar Podcast Generátor

**Version**: 1.0  
**Date**: February 2, 2026  
**Status**: Active Development  

---

## 1. Bevezető

### 1.1 Projekt Célja
A **Podcast Creator with RAG** egy konténerizált Python webalkalmazás, amely szövegből, URL-ből, PDF-ből és DOC dokumentumokból automatikusan magyar nyelvű podcastot vagy rövid hanganyagot készít. Az alkalmazás mesterséges intelligencia modellek (Ministral-3B-Reasoning és kugelaudio) felhasználásával működik, amelyek a HuggingFace platformon keresztül érhetőek el.

### 1.2 Felhasználói Profil
- **Elsődleges felhasználó**: Egyetlen felhasználó (single user - lokális futtatás)
- **Telepítési mód**: Docker + Kubernetes
- **Hardver**: GPU-val felszerelt gépek (4GB+ VRAM)
- **Szintű**: Fejlesztői/technikai felhasználó

---

## 2. Funkcionális Követelmények

### 2.1 Input Formátumok
Az alkalmazás a következő input formátumokat kell támogasson:

| Input Típus | Leírás | Max. Méret |
|-------------|--------|-----------|
| **Text** | Egyszerű szöveges bemenet | 20,000 token (~80,000 char) |
| **URL** | Weboldal tartalmának feldolgozása | Max 50MB letöltés |
| **PDF** | Portable Document Format fájlok | Max 50MB |
| **DOC** | Microsoft Word (DOCX) dokumentumok | Max 50MB |

**Funkcionális Elem**: InputHandler modul
- Text bemenet validálása
- URL-ből tartalom kinyerése
- PDF szövegkitöltés (OCR nélkül)
- DOCX szöveg és táblázat feldolgozása

### 2.2 Podcast Generálás
Az alkalmazás podcast hanganyagot kell generáljon a feldolgozott szövegből.

#### 2.2.1 Kimeneti Specifikáció
- **Formátum**: WAV audio (16-bit, 22050 Hz)
- **Maximális hossz**: 10 perc (600 másodperc)
- **Csatornák**: Mono
- **Bitrate**: 16-bit PCM

#### 2.2.2 Hang Beállítások
A felhasználó választhat a hang paraméterei közül:

| Paraméter | Lehetőségek | Alapérték |
|-----------|-------------|-----------|
| **Hang neme** | Női / Férfi | Női |
| **Összefoglalás stílusa** | Academic, Casual, Journalistic, Storytelling, Technical | Casual |

### 2.3 Szöveg Feldolgozás (Ministral-3B-Reasoning)
- **Célja**: Összefoglalás generálása a feldolgozott szövegből
- **Modell**: mistralai/Ministral-3B-Reasoning
- **Bemenet**: Max 20,000 token
- **Kimenet**: Strukturált összefoglalás
- **Stílusok**:
  - **Academic** (Tudományos): Formális, részletges
  - **Casual** (Közvetlen): Barátságos, könnyedebb
  - **Journalistic** (Újságírói): Hírek szerű, tényszerű
  - **Storytelling** (Történetmesélés): Narratív, érdekes
  - **Technical** (Technikai): Részletes, szakmai

### 2.4 Hangosítás (kugelaudio-0-open)
- **Célja**: Text-to-Speech (TTS) szolgáltatás
- **Modell**: kugelaudio/kugelaudio-0-open
- **Nyelvek**: Magyar
- **Hangok**: Női, Férfi
- **Max kimenet**: 10 perc podcast

---

## 3. Nem-funkcionális Követelmények

### 3.1 Teljesítmény
| Metrika | Érték | Megjegyzés |
|---------|-------|-----------|
| **Szöveg feldolgozás** | 5-10 másodperc | Ministral feldolgozás |
| **Hangosítás** | 2-5 perc | 10 perces podcast-hoz |
| **Teljes feldolgozás** | 2-6 perc | Input típustól függően |

### 3.2 Infra & Skálázás
- **Felhasználók**: 1 (single user, lokális)
- **Feldolgozás típusa**: Aszinkron, háttérben (background task)
- **Párhuzamosság**: Max 1 job egyidejűleg
- **Deployment**: Docker + Kubernetes
- **GPU szükséges**: NVIDIA GPU, 4GB+ VRAM
- **CPU**: Min 2 core, javasolt 4+

### 3.3 GPU Követelmények
```
Minimum: 4GB VRAM
Ajánlott: 8GB+ VRAM
CUDA verzió: 12.2+
Runtime: NVIDIA Container Runtime
```

### 3.4 Adattárolás
- **Típus**: Local file storage
- **Volumes**: Kubernetes PVC-k
- **Könyvtárak**:
  - `/uploads/` - Feltöltött fájlok
  - `/outputs/` - Generált podcastok
  - `/logs/` - Alkalmazás naplók
  - `~/.cache/huggingface` - Modellek cache

| Volume | Méret | Típus |
|--------|-------|-------|
| uploads | 10 GB | PVC |
| outputs | 20 GB | PVC |
| logs | 5 GB | PVC |
| models | 30 GB | PVC |

---

## 4. API Specifikáció

### 4.1 Podcast Generálás
**Endpoint**: `POST /api/v1/podcast/generate`

**Request Body**:
```json
{
  "input_type": "text|url|pdf|doc",
  "input_data": "string",
  "voice": "female|male",
  "summary_style": "academic|casual|journalistic|storytelling|technical",
  "title": "string (opcionális)"
}
```

**Response** (202 Accepted):
```json
{
  "job_id": "uuid",
  "status": "pending",
  "message": "Podcast generation started",
  "estimated_duration": 300
}
```

**Error Responses**:
- 400: Invalid input
- 413: File too large
- 422: Invalid parameters

### 4.2 Státusz Lekérés
**Endpoint**: `GET /api/v1/podcast/status/{job_id}`

**Response**:
```json
{
  "job_id": "uuid",
  "status": "pending|processing|completed|failed",
  "progress": 0-100,
  "output_file": "path/to/file.wav",
  "error": "error message if failed",
  "created_at": "ISO-8601 timestamp",
  "completed_at": "ISO-8601 timestamp"
}
```

### 4.3 Podcast Letöltés
**Endpoint**: `GET /api/v1/podcast/download/{job_id}`

**Response**: WAV audio file (binary)  
**Content-Type**: audio/wav

### 4.4 Elérhető Stílusok
**Endpoint**: `GET /api/v1/podcast/styles`

**Response**:
```json
{
  "styles": ["academic", "casual", "journalistic", "storytelling", "technical"],
  "voices": ["female", "male"]
}
```

### 4.5 Health Check
**Endpoint**: `GET /health`

**Response**:
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

---

## 5. Arisztektura

### 5.1 Komponensek
```
┌─────────────────────────────────────────────┐
│         FastAPI Web Application             │
│  ┌──────────────────────────────────────┐   │
│  │    API Router (podcast_router.py)    │   │
│  └──────────────────────────────────────┘   │
│                    │                         │
│  ┌────────────────┴──────────────────────┐  │
│  │                                        │  │
│  ▼                                        ▼  │
│ Input Handler          Podcast Service      │
│ - Text Parser         - Job Manager         │
│ - URL Fetcher         - Pipeline Orchestr.  │
│ - PDF Parser          - Progress Tracking   │
│ - DOCX Parser                              │
│                                             │
│  ┌────────────────┬──────────────────────┐  │
│  │                │                       │  │
│  ▼                ▼                       ▼  │
│ Model Manager   Audio Generator    Storage  │
│ - Ministral     - kugelaudio        - File  │
│ - Tokenizer     - TTS Pipeline      - PVC   │
│                                             │
└─────────────────────────────────────────────┘
```

### 5.2 Deployment Architecture
```
Kubernetes Cluster
├── Namespace: podcast-creator
├── Deployment: podcast-creator-app
│   └── Pod (GPU node)
│       ├── Container: podcast-creator:latest
│       ├── Resources: 4GB GPU, 4GB RAM
│       └── Volumes:
│           ├── uploads PVC
│           ├── outputs PVC
│           ├── logs PVC
│           └── models PVC
├── Service: podcast-creator-service
│   └── Type: LoadBalancer (Port 8000)
└── ConfigMaps & Secrets
```

---

## 6. Adatbiztonság & Hozzáférés

### 6.1 Authentikáció
- **Típus**: API Key (Development)
- **Jövőbeli**: JWT token support

### 6.2 Adatvédelem
- **Tranzit**: HTTPS (TLS 1.3+) az éles környezetben
- **Tárolt adat**: Lokális file storage (physikai biztonság)
- **Titkos adatok**: Kubernetes Secrets (HuggingFace token)

### 6.3 Adatmegőrzés
- **Bemenet fájlok**: 7 nap vagy felhasználó törlés
- **Output fájlok**: 30 nap vagy felhasználó törlés
- **Naplók**: 14 nap
- **Metadatok**: Job ID-vel nyomon követett, 90 nap

---

## 7. Infrastruktura & Deployment

### 7.1 Docker
- **Base Image**: nvidia/cuda:12.2.0-runtime-ubuntu22.04
- **Python**: 3.11
- **Sistem dependencies**: ffmpeg, libsndfile1

### 7.2 Kubernetes
- **Verziók**: 1.25+ támogatott
- **Node Affinity**: GPU node-okra korlátozott
- **Tolerations**: GPU node taint-ekhez
- **Resource Limits**: 4GB GPU, 4GB RAM min, 8GB max

### 7.3 CI/CD
- **Platform**: GitHub Actions
- **Trigger**: Push to main/develop branches
- **Steps**:
  1. Testing (pytest)
  2. Linting (flake8, black, isort)
  3. Docker build
  4. Vulnerability scan (Trivy)

---

## 8. Naplózás & Monitoring

### 8.1 Naplózás
- **Framework**: Python logging
- **Szintek**: DEBUG, INFO, WARNING, ERROR
- **Output**: 
  - Console (development)
  - File (production)
- **Format**: JSON-ized (production-ready)

### 8.2 Monitoring
- **Health Check**: HTTP GET `/health` endpoint
- **Metrics** (future): Prometheus integration
- **Logs**: Kubernetes pod logs, centralized logging

---

## 9. Tesztelés

### 9.1 Unit Tests
- **Framework**: pytest
- **Coverage**: 80%+ target
- **Scope**: Models, services, utils

### 9.2 Integration Tests
- **API Testing**: FastAPI TestClient
- **End-to-End**: Complete workflow testing

### 9.3 Performance Tests
- **GPU Memory**: Monitor VRAM usage
- **Processing Time**: Track latency
- **Throughput**: Single job only (1 user)

---

## 10. Kérdések & Döntések

### Nyitott Kérdések
- [ ] Produkciós monitoring (Prometheus/Grafana)?
- [ ] Distributed training támogatás későbbre?
- [ ] Multi-user support az 1.1 verzióban?
- [ ] Cloud storage (S3) integráció?

### Elfogadott Döntések
- **Single-user**: Lokális futtatás, egyszerűbb infra
- **File storage**: Kubernetes PVC, nem cloud storage
- **Async processing**: Background tasks (FastAPI)
- **GPU mandatory**: Szükséges a Ministral/kugelaudio modellekhez

---

## 11. Fejlesztési Fázisok

### Phase 1 (MVP - Jelenlegi)
- ✅ API alapszerkezet
- ✅ Input handler (all formats)
- ✅ Ministral integráció
- ✅ kugelaudio integráció
- ✅ Docker setup
- ✅ Kubernetes manifests

### Phase 2 (Polish)
- [ ] Error handling finalizálása
- [ ] Comprehensive tests
- [ ] UI/Dashboard
- [ ] Performance optimization

### Phase 3 (Future)
- [ ] Multi-language support
- [ ] Cloud deployment (AWS/Azure)
- [ ] Advanced monitoring
- [ ] Multi-user support

---

## 12. Licenc & Attribúciók

- **Base Framework**: FastAPI
- **AI Models**: 
  - Ministral: Mistral AI
  - kugelaudio: KugeAudio team
- **Containerization**: Docker, Kubernetes
- **Cloud Native**: CNCF-aligned

---

**Dokumentum aláírva**: 2026. február 2.  
**Status**: ✅ Elfogadott és aktív fejlesztés alatt

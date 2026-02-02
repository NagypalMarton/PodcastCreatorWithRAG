# Podcast Creator with RAG - Development Setup

Ezzel a projekttel könnyedén kezdhetsz fejleszteni!

## Gyors Indulás

### 1. Környezet Beállítása

```bash
# Clone a repository
git clone <repo-url>
cd PodcastCreatorWithRAG

# Python virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# vagy
venv\Scripts\activate  # Windows

# Függőségek telepítése
pip install -r requirements.txt
```

### 2. Környezeti Változók

```bash
# .env fájl létrehozása
cp .env.example .env

# Szerkesztés (add HuggingFace tokent)
# Linux/Mac
nano .env
# vagy
code .env  # VS Code
```

### 3. Docker-rel Futtatás (GPU támogatással)

```bash
# GPU docker futtatása
docker-compose up --build

# Alkalmazás elérhető: http://localhost:8000
```

### 4. Local Python Futtatás (fejlesztéshez)

```bash
# Mivel a dev machine-en nincs GPU,
# a Ministral/kugelaudio modellek offline üzemmódban futnak

# FastAPI indítása
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# API docs: http://localhost:8000/docs
```

## Projekt Szerkezet

```
├── app/
│   ├── main.py                    # FastAPI alkalmazás
│   ├── config.py                  # Konfigurációs beállítások
│   ├── models.py                  # Pydantic modelleki
│   ├── routers/
│   │   └── podcast_router.py       # API végpontok
│   └── services/
│       ├── podcast_service.py      # Főbb logika
│       ├── input_handler.py        # Input feldolgozás
│       ├── model_manager.py        # Ministral integráció
│       └── audio_generator.py      # kugelaudio integráció
├── kubernetes/
│   ├── deployment.yaml            # K8s Deployment
│   ├── pvc.yaml                  # Persistent Volumes
│   └── configmap.yaml            # Config & Secrets
├── tests/
│   └── test_api.py               # API tesztek
├── Dockerfile                     # Container image
├── docker-compose.yml             # Local dev setup
└── requirements.txt               # Python dependencies
```

## API Végpontok

### Podcast Generálás
```bash
curl -X POST http://localhost:8000/api/v1/podcast/generate \
  -H "Content-Type: application/json" \
  -d '{
    "input_type": "text",
    "input_data": "Magyar szöveg itt...",
    "voice": "female",
    "summary_style": "casual"
  }'
```

### Státusz Lekérés
```bash
curl http://localhost:8000/api/v1/podcast/status/{job_id}
```

### Podcast Letöltés
```bash
curl http://localhost:8000/api/v1/podcast/download/{job_id} \
  --output podcast.wav
```

### Elérhető Stílusok
```bash
curl http://localhost:8000/api/v1/podcast/styles
```

## Kubernetes Telepítés

```bash
# Lokális image betöltése (Docker Desktop vagy minikube)
docker build -t podcast-creator:latest .

# Telepítés
./deploy-k8s.sh

# Vagy manuálisan:
kubectl apply -f kubernetes/pvc.yaml
kubectl apply -f kubernetes/configmap.yaml
kubectl apply -f kubernetes/deployment.yaml

# Port forward
kubectl port-forward -n podcast-creator svc/podcast-creator-service 8000:8000

# Takarítás
./cleanup-k8s.sh
```

## Fejlesztési Workflow

### Tesztek Futtatása
```bash
pytest tests/ -v
```

### Code Style Ellenőrzés
```bash
flake8 app tests
black app tests
isort app tests
```

## Fontos Modellekről

### Ministral-3B-Reasoning
- **Célj**: Szöveg feldolgozás és összefoglalás
- **Bemenet**: Max 20,000 token (~80,000 karakter)
- **Kimenet**: Összefoglaló szöveg
- **Stílusok**: academic, casual, journalistic, storytelling, technical

### kugelaudio-0-open
- **Cél**: Szövegből audio generálás (TTS)
- **Bemeneti nyelvek**: Hungarian support
- **Hangok**: female, male
- **Max kimenet**: 10 perc audio

## GPU Követelmények

- **Minimum**: 4GB VRAM
- **Ajánlott**: 8GB+ VRAM
- **CUDA**: 12.2+

## Hibaelhárítás

### GPU nem található
```bash
# Docker-ben GPU elérhetőségének vizsgálata
docker run --rm --gpus all nvidia/cuda:12.2.0-runtime-ubuntu22.04 nvidia-smi

# Kubernetes-ben
kubectl describe node | grep -A 5 "nvidia.com/gpu"
```

### Memoria hiba
- Csökkentsd az `MAX_INPUT_LENGTH` értéket
- Nő meg a GPU memóriát
- Használj kisebb modelleket

### HuggingFace Token hiba
- Ellenőrizd a tokent a `.env` fájlban
- Token: https://huggingface.co/settings/tokens
- Szabad letöltési limitek korlátozottak

## Fejlesztési Tippek

1. **Model cache**: Az első futtatás lassú lesz (modell letöltés)
   ```bash
   docker volume ls  # Modellek tárolási helye
   ```

2. **Local develop mode**: Gyors iteráció
   ```bash
   # .env módosítása - LOG_LEVEL=DEBUG
   uvicorn app.main:app --reload
   ```

3. **API tesztelésére**: Swagger UI automatikusan létrehozódik
   - http://localhost:8000/docs (Swagger)
   - http://localhost:8000/redoc (ReDoc)

## Közreműködés

1. Feature branch létrehozása: `git checkout -b feature/my-feature`
2. Tesztek írása
3. Code style ellenőrzés
4. Pull request

## Licenc

[Megadandó]

## Támogatás

Kérdések/Problémák: [contact info]

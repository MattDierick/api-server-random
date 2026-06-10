# Demo API Server

A self-contained demo REST API built with **Python + FastAPI**.  
No auth, no database — pure showcase.

## Features

- **22 endpoints** across 10 resource domains
- `GET` → hardcoded / fake JSON responses with realistic-looking data
- `POST` → echoes the request body back in the response
- Auto-generated **Swagger UI** at `/docs` and **ReDoc** at `/redoc`
- Containerised with Docker (`python:3.11-slim`, non-root user)
- Kubernetes manifests for **minikube** (NodePort `:30080` + optional Ingress)

---

## Endpoints

| Method | Path | Domain |
|--------|------|--------|
| GET | `/health` | System |
| GET | `/metrics` | System |
| POST | `/metrics/record` | System |
| GET | `/users` | Users |
| GET | `/users/{user_id}` | Users |
| POST | `/users` | Users |
| GET | `/products` | Products |
| GET | `/products/{product_id}` | Products |
| POST | `/products` | Products |
| GET | `/orders` | Orders |
| GET | `/orders/{order_id}` | Orders |
| POST | `/orders` | Orders |
| GET | `/inventory` | Inventory |
| POST | `/inventory/adjust` | Inventory |
| GET | `/notifications` | Notifications |
| POST | `/notifications` | Notifications |
| GET | `/payments` | Payments |
| POST | `/payments` | Payments |
| GET | `/reports/summary` | Reports |
| POST | `/reports/generate` | Reports |
| GET | `/events` | Events |
| POST | `/events` | Events |

---

## Run locally (no Docker)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
# or: make run
```

Open **http://localhost:8000/docs**

```bash
# Quick smoke tests
curl http://localhost:8000/health
curl http://localhost:8000/users

curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{"name":"Jane","email":"jane@example.com","role":"admin"}'
```

---

## Build & run with Docker

```bash
make build
docker run --rm -p 8000:8000 localhost:5000/demo-api:latest
curl http://localhost:8000/health
```

---

## Deploy to minikube

```bash
# 1. Start minikube
minikube start --cpus=2 --memory=4g

# 2. Enable registry and forward to localhost:5000 (once)
make registry-forward

# 3. Build + push
make build push

# 4. Deploy
make deploy

# 5. Get URL and open Swagger UI
make url           # e.g. http://192.168.49.2:30080
open $(minikube service demo-api-svc --url)/docs
```

### Verify

```bash
make status        # should show 2/2 Running pods
curl $(minikube service demo-api-svc --url)/health
```

### Optional — NGINX Ingress (access via hostname)

```bash
minikube addons enable ingress
make deploy-ingress
echo "$(minikube ip)  demo-api.local" | sudo tee -a /etc/hosts
curl http://demo-api.local/health
open http://demo-api.local/docs
```

---

## Makefile reference

| Target | Description |
|--------|-------------|
| `make run` | Local uvicorn with hot-reload |
| `make build` | Build Docker image |
| `make push` | Push to minikube registry |
| `make registry-forward` | Enable registry add-on, forward to :5000 |
| `make deploy` | kubectl apply + rollout wait |
| `make deploy-ingress` | Apply optional Ingress |
| `make all` | build + push + deploy |
| `make url` | Print NodePort URL |
| `make logs` | Stream pod logs |
| `make status` | Show pods + service |
| `make undeploy` | Remove all K8s resources |
| `make clean` | Remove local Docker image |

---

## Teardown

```bash
make undeploy
minikube stop
```

# ──────────────────────────────────────────────────────────────────────────────
# Demo API Server — Makefile
# ──────────────────────────────────────────────────────────────────────────────

IMAGE    = demo-api
REGISTRY = localhost:5000
TAG      = latest
IMG      = $(REGISTRY)/$(IMAGE):$(TAG)
K8S_DIR  = k8s

.DEFAULT_GOAL := help

.PHONY: help run build push registry-forward deploy deploy-ingress undeploy url logs status all clean

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?##' $(MAKEFILE_LIST) \
	  | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

## ── Local dev ─────────────────────────────────────────────────────────────────
run: ## Run locally with hot-reload (pip install -r requirements.txt first)
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

## ── Docker ────────────────────────────────────────────────────────────────────
build: ## Build container image
	docker build -t $(IMG) .

push: ## Push image to the minikube local registry
	docker push $(IMG)

## ── Minikube registry bootstrap (run once) ────────────────────────────────────
registry-forward: ## Enable registry add-on and forward it to localhost:5000
	minikube addons enable registry
	kubectl port-forward -n kube-system svc/registry 5000:80 &

## ── Kubernetes ────────────────────────────────────────────────────────────────
deploy: ## Apply Deployment + Service and wait for rollout
	kubectl apply -f $(K8S_DIR)/deployment.yaml
	kubectl apply -f $(K8S_DIR)/service.yaml
	kubectl rollout status deployment/demo-api

deploy-ingress: ## Apply the optional Ingress manifest
	kubectl apply -f $(K8S_DIR)/ingress.yaml

undeploy: ## Remove all K8s resources
	kubectl delete -f $(K8S_DIR)/ --ignore-not-found

url: ## Print the minikube NodePort service URL
	minikube service demo-api-svc --url

logs: ## Stream logs from all demo-api pods
	kubectl logs -l app=demo-api -f --max-log-requests=10

status: ## Show pods and service status
	kubectl get pods,svc -l app=demo-api

## ── Full pipeline ─────────────────────────────────────────────────────────────
all: build push deploy ## Build, push, and deploy in one shot

## ── Cleanup ───────────────────────────────────────────────────────────────────
clean: ## Remove local Docker image
	docker rmi $(IMG) || true

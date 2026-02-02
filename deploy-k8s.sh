#!/bin/bash
# Deploy to Kubernetes

set -e

NAMESPACE="podcast-creator"
IMAGE_NAME="podcast-creator"
IMAGE_TAG="latest"

echo "🚀 Starting Kubernetes deployment..."

# Check kubectl
if ! command -v kubectl &> /dev/null; then
    echo "❌ kubectl not found. Please install kubectl."
    exit 1
fi

# Build image
echo "📦 Building Docker image..."
docker build -t ${IMAGE_NAME}:${IMAGE_TAG} .

# Load to minikube if needed
if command -v minikube &> /dev/null; then
    echo "📥 Loading image to minikube..."
    minikube image load ${IMAGE_NAME}:${IMAGE_TAG}
fi

# Create namespace
echo "🔧 Creating namespace..."
kubectl create namespace ${NAMESPACE} --dry-run=client -o yaml | kubectl apply -f -

# Apply configurations
echo "⚙️  Applying persistent volumes..."
kubectl apply -f kubernetes/pvc.yaml

echo "⚙️  Applying configuration and secrets..."
kubectl apply -f kubernetes/configmap.yaml

echo "🚀 Deploying application..."
kubectl apply -f kubernetes/deployment.yaml

# Wait for deployment
echo "⏳ Waiting for deployment to be ready..."
kubectl rollout status deployment/podcast-creator-app -n ${NAMESPACE} --timeout=5m

echo "✅ Deployment complete!"
echo ""
echo "🔗 Access the application:"
echo "   kubectl port-forward -n ${NAMESPACE} svc/podcast-creator-service 8000:8000"
echo "   http://localhost:8000"
echo ""
echo "📊 View logs:"
echo "   kubectl logs -n ${NAMESPACE} -f deployment/podcast-creator-app"

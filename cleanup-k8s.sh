#!/bin/bash
# Clean up Kubernetes deployment

set -e

NAMESPACE="podcast-creator"

echo "🧹 Cleaning up Kubernetes deployment..."

# Delete deployment
echo "Deleting deployment..."
kubectl delete deployment podcast-creator-app -n ${NAMESPACE} --ignore-not-found

# Delete service
echo "Deleting service..."
kubectl delete service podcast-creator-service -n ${NAMESPACE} --ignore-not-found

# Delete configmap and secrets
echo "Deleting configuration..."
kubectl delete configmap podcast-config -n ${NAMESPACE} --ignore-not-found
kubectl delete secret podcast-secrets -n ${NAMESPACE} --ignore-not-found

# Delete PVCs
echo "Deleting persistent volume claims..."
kubectl delete pvc --all -n ${NAMESPACE} --ignore-not-found

# Optionally delete namespace
read -p "Delete namespace '${NAMESPACE}'? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    kubectl delete namespace ${NAMESPACE}
fi

echo "✅ Cleanup complete!"

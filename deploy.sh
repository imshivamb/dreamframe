#!/usr/bin/env bash
# DreamFrame — Cloud Run Deployment Script
# Usage: ./deploy.sh <GCP_PROJECT_ID> [REGION]
#
# Prerequisites:
#   - gcloud CLI installed and authenticated
#   - Docker installed
#   - APIs enabled: Cloud Run, Artifact Registry, Firestore

set -euo pipefail

PROJECT_ID="${1:?Usage: ./deploy.sh <PROJECT_ID> [REGION]}"
REGION="${2:-us-central1}"
SERVICE_NAME="dreamframe-api"
IMAGE_NAME="dreamframe-backend"
REPO_NAME="dreamframe"

echo "🎬 DreamFrame Deployment"
echo "   Project:  $PROJECT_ID"
echo "   Region:   $REGION"
echo ""

# 1. Set project
gcloud config set project "$PROJECT_ID"

# 2. Create Artifact Registry repo (if it doesn't exist)
echo "📦 Ensuring Artifact Registry repository exists..."
gcloud artifacts repositories create "$REPO_NAME" \
  --repository-format=docker \
  --location="$REGION" \
  --description="DreamFrame container images" \
  2>/dev/null || true

# 3. Configure Docker auth
echo "🔐 Configuring Docker authentication..."
gcloud auth configure-docker "${REGION}-docker.pkg.dev" --quiet

# 4. Build and push
IMAGE_URI="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPO_NAME}/${IMAGE_NAME}:latest"
echo "🔨 Building Docker image..."
docker build -t "$IMAGE_URI" ./backend

echo "📤 Pushing to Artifact Registry..."
docker push "$IMAGE_URI"

# 5. Deploy to Cloud Run
echo "🚀 Deploying to Cloud Run..."
gcloud run deploy "$SERVICE_NAME" \
  --image="$IMAGE_URI" \
  --region="$REGION" \
  --platform=managed \
  --allow-unauthenticated \
  --set-env-vars="GCP_PROJECT_ID=$PROJECT_ID" \
  --memory=1Gi \
  --cpu=1 \
  --min-instances=0 \
  --max-instances=5 \
  --timeout=300

# 6. Get the URL
URL=$(gcloud run services describe "$SERVICE_NAME" \
  --region="$REGION" \
  --format="value(status.url)")

echo ""
echo "✅ Deployment complete!"
echo "   URL: $URL"
echo "   Health: ${URL}/api/health"
echo ""
echo "⚠️  Don't forget to set GOOGLE_API_KEY in Cloud Run environment variables:"
echo "   gcloud run services update $SERVICE_NAME --region=$REGION --set-env-vars=GOOGLE_API_KEY=your-key"

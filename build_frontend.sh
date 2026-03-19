#!/bin/bash
# Build the React frontend and copy the output to backend/static
# so FastAPI can serve it in production.

set -e

echo "==> Installing frontend dependencies..."
cd frontend
npm install

echo "==> Building frontend..."
npm run build

echo "==> Copying build to backend/static..."
rm -rf ../backend/static
cp -r dist ../backend/static

echo "==> Done! Frontend built and copied to backend/static/"

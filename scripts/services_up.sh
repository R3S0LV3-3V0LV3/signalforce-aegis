#!/usr/bin/env bash
set -euo pipefail

if ! command -v colima >/dev/null; then
  echo "missing: colima"
  exit 1
fi

if ! colima status >/dev/null 2>&1; then
  colima start --cpu 6 --memory 12 --disk 45
fi

docker compose -f docker/docker-compose.yml up -d phoenix sandbox-worker

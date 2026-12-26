#!/bin/bash
set -e
echo "[1/4] Running db migrations for Superset metadata"
superset db upgrade

echo "[2/4] Creating admin user"
superset fab create-admin \
  --username "${SUPERSET_ADMIN_USERNAME:-admin}" \
  --firstname Admin \
  --lastname User \
  --email "${SUPERSET_ADMIN_EMAIL:-admin@example.com}" \
  --password "${SUPERSET_ADMIN_PASSWORD:-admin}" || true

echo "[3/4] Initializing superset default roles and permissions"
superset init
echo "[4/4] Starting superset web server on port 8088"
exec /usr/bin/run-server.sh
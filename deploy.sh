#!/bin/bash
# Script de despliegue — ejecutar en el VPS
# Uso: ./deploy.sh

set -e

echo "==> Actualizando código..."
git pull origin main

echo "==> Reconstruyendo y reiniciando contenedores..."
docker compose down
docker compose build --no-cache
docker compose up -d

echo "==> Estado de los contenedores:"
docker compose ps

echo "==> Listo. Logs del backend:"
docker compose logs backend --tail=20

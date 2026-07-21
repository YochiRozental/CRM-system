#!/bin/sh
# Render "Pre-Deploy Command" — runs before the new release is promoted live.
# Keeps the database schema in sync with the code being deployed.
set -e

echo "Running database migrations..."
alembic upgrade head

echo "Seeding default roles/permissions/admin user (idempotent)..."
python -m app.db.seed

echo "Pre-deploy complete."

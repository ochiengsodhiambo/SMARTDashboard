#!/bin/bash
echo "superset-init.sh"

# create Admin user, you can read these values from env or anywhere else possible
superset fab create-admin --username "$ADMIN_USERNAME" --firstname Superset --lastname Admin --email "$ADMIN_EMAIL" --password "$ADMIN_PASSWORD"

# Upgrading Superset metastore
superset db upgrade

# setup roles and permissions
superset superset init 

#/bin/sh -c /app/import-templates.sh
# echo "[import] $POSTGRES_PASSWORD"
# # replace ${...} variables in /app/templates
# envsubst < /app/templates/databases/SMART.yaml > /app/templates/databases/SMART.yaml.tmp
# mv /app/templates/databases/SMART.yaml.tmp /app/templates/databases/SMART.yaml
# echo "[import] Replaced variables in /app/templates"
# # Import templates
superset import-directory /app/templates -o

# Starting server
#/bin/sh -c /usr/bin/run-server.sh

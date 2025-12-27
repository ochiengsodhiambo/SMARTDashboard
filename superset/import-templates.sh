#!/usr/bin/env bash
set -euo pipefail

echo "[import] start import template script"

WORK="/tmp/superset-import"
mkdir -p "$WORK/databases"



# Alle DB{N}_URI Variablen finden und je DB eine YAML schreiben
while IFS='=' read -r key _; do
  # key z.B. "DB1_URI" -> Index extrahieren
  idx="${key#DB}"; idx="${idx%_URI}"

  uri_var="DB${idx}_URI"
  name_var="DB${idx}_NAME"
  sqllab_var="DB${idx}_SQLLAB"
  extra_var="DB${idx}_EXTRA"

  uri="${!uri_var}"
  name="${!name_var:-DB${idx}}"
  sqllab="${!sqllab_var:-true}"
  extra="${!extra_var:-{}}"

  # YAML-Datei pro DB erzeugen
  cat > "${WORK}/databases/${name}.yaml" <<YAML
database_name: ${name}
sqlalchemy_uri: ${uri}
expose_in_sqllab: ${sqllab}
allow_dml: false
allow_run_async: true
extra: ${extra}
YAML

  echo "[import] Prepared ${WORK}/databases/${name}.yaml"
done < <(env | awk -F= '/^DB[0-9]+_URI=/ {print $1"="$2}')

# Import ausführen (überschreibt vorhandene Objekte mit gleichem Namen/UUID)
superset import-directory "${WORK}" --overwrite
echo "[import] Done."

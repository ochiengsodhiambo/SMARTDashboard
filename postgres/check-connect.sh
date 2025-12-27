#!/bin/bash
# This script is used by docker compose health checker  to verify that the connect database is available
#su postgres -c '/usr/local/bin/psql -d connect -c "update connect.connect_version set version = '8.0.1', last_updated = now() ,filestore_version = '8.0.0';"
echo "Test Postgres Health"
su postgres -c '/usr/local/bin/psql -d connect -c "select * from connect.connect_version;"' | grep "8\.0\.1"

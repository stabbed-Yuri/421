#!/bin/bash
# Idempotent PostgreSQL initialization for CinemaSeat.
# Runs inside the postgres container on first start (after entrypoint bootstraps).
# Environment variables are substituted here (psql does not expand them in SQL).

set -euo pipefail

: "${POSTGRES_USER:=cinemaseat}"
: "${POSTGRES_PASSWORD:=cinemaseat}"
: "${BROWSE_DB_NAME:=browse_db}"
: "${BROWSE_DB_USER:=browse_user}"
: "${BROWSE_DB_PASSWORD:=browse_pass}"
: "${BOOKING_DB_NAME:=booking_db}"
: "${BOOKING_DB_USER:=booking_user}"
: "${BOOKING_DB_PASSWORD:=booking_pass}"
: "${PAYMENT_DB_NAME:=payment_db}"
: "${PAYMENT_DB_USER:=payment_user}"
: "${PAYMENT_DB_PASSWORD:=payment_pass}"

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<EOSQL
DO \$\$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '${BROWSE_DB_USER}') THEN
        CREATE ROLE ${BROWSE_DB_USER} LOGIN PASSWORD '${BROWSE_DB_PASSWORD}';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '${BOOKING_DB_USER}') THEN
        CREATE ROLE ${BOOKING_DB_USER} LOGIN PASSWORD '${BOOKING_DB_PASSWORD}';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '${PAYMENT_DB_USER}') THEN
        CREATE ROLE ${PAYMENT_DB_USER} LOGIN PASSWORD '${PAYMENT_DB_PASSWORD}';
    END IF;
END\$\$;
EOSQL

create_db_if_missing () {
    local db="$1" owner="$2"
    local exists
    exists=$(psql -tA --username "$POSTGRES_USER" -c "SELECT 1 FROM pg_database WHERE datname='${db}'")
    if [ "$exists" != "1" ]; then
        psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" -c "CREATE DATABASE \"${db}\" OWNER \"${owner}\""
    fi
}

create_db_if_missing "$BROWSE_DB_NAME"  "$BROWSE_DB_USER"
create_db_if_missing "$BOOKING_DB_NAME" "$BOOKING_DB_USER"
create_db_if_missing "$PAYMENT_DB_NAME" "$PAYMENT_DB_USER"

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<EOSQL
GRANT ALL PRIVILEGES ON DATABASE ${BROWSE_DB_NAME}  TO ${BROWSE_DB_USER};
GRANT ALL PRIVILEGES ON DATABASE ${BOOKING_DB_NAME} TO ${BOOKING_DB_USER};
GRANT ALL PRIVILEGES ON DATABASE ${PAYMENT_DB_NAME} TO ${PAYMENT_DB_USER};
EOSQL
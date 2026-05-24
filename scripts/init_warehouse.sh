#!/bin/sh
set -e
psql "$WAREHOUSE_DSN" -f /schema/schema.sql
echo "Schéma warehouse initialisé."

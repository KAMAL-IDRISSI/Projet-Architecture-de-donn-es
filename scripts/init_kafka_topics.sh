#!/bin/sh
set -e
kafka-topics --bootstrap-server kafka:29092 --create --if-not-exists --topic news.stream --partitions 3 --replication-factor 1
kafka-topics --bootstrap-server kafka:29092 --create --if-not-exists --topic news.batch --partitions 3 --replication-factor 1
echo "Topics Kafka créés."

import json
import logging
from typing import List
from kafka import KafkaProducer
from kafka.errors import KafkaError
from config import KAFKA_BROKER, TOPIC_STREAM, TOPIC_BATCH   # ← TOPIC_BATCH ajouté

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NewsProducer:

    def __init__(self):
        self.producer = KafkaProducer(
            bootstrap_servers=KAFKA_BROKER,
            value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode("utf-8"),
            key_serializer=lambda k: k.encode("utf-8") if k else None,
            # Fiabilité : attendre l'accusé de réception de tous les replicas
            acks="all",
            retries=3,
        )

    # ------------------------------------------------------------------
    # STREAM  —  envoi immédiat article par article (événement temps réel)
    # ------------------------------------------------------------------
    def send_stream(self, article: dict):
        """Publie un article sur le topic news.stream (temps réel)."""
        key = article.get("source", "unknown")
        try:
            future = self.producer.send(TOPIC_STREAM, key=key, value=article)
            record_metadata = future.get(timeout=10)   # bloquant — confirme la livraison
            logger.info(
                "[STREAM] Envoyé → topic=%s partition=%s offset=%s | titre=%s",
                record_metadata.topic,
                record_metadata.partition,
                record_metadata.offset,
                article.get("title", ""),
            )
        except KafkaError as e:
            logger.error("[STREAM] Échec envoi article '%s' : %s", article.get("title"), e)
            raise
        finally:
            self.producer.flush()

    # ------------------------------------------------------------------
    # BATCH  —  envoi groupé toutes les heures (déclenché par cron)
    # ------------------------------------------------------------------
    def send_batch(self, articles: List[dict]):
        """Publie une liste d'articles sur le topic news.batch (batch horaire)."""
        if not articles:
            logger.warning("[BATCH] Aucun article à envoyer.")
            return

        futures = []
        for article in articles:
            key = article.get("source", "unknown")
            try:
                future = self.producer.send(TOPIC_BATCH, key=key, value=article)
                futures.append((future, article))
            except KafkaError as e:
                logger.error("[BATCH] Échec mise en file '%s' : %s", article.get("title"), e)

        # Attendre la confirmation de tous les messages en une seule passe
        success, failed = 0, 0
        for future, article in futures:
            try:
                future.get(timeout=10)
                success += 1
            except KafkaError as e:
                logger.error("[BATCH] Échec livraison '%s' : %s", article.get("title"), e)
                failed += 1

        self.producer.flush()
        logger.info("[BATCH] Résumé : %d envoyés, %d échoués sur %d articles.", success, failed, len(articles))

    def close(self):
        self.producer.close()
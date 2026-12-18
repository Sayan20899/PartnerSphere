import json,time
from kafka import KafkaProducer
from app.core.config import settings
from app.core.observability import logger
from app.db import SessionLocal
from app.models.entities import OutboxEvent

def connect():
    while True:
        try:
            return KafkaProducer(bootstrap_servers=settings.kafka_bootstrap_servers.split(","),
                value_serializer=lambda v:json.dumps(v).encode(),acks="all",retries=5)
        except Exception as exc:
            logger.warning("Kafka not ready: %s",exc); time.sleep(5)
def main():
    producer=connect()
    while True:
        db=SessionLocal()
        try:
            events=db.query(OutboxEvent).filter(OutboxEvent.published.is_(False)).order_by(OutboxEvent.created_at).limit(100).all()
            for event in events:
                try:
                    producer.send(settings.kafka_topic_bookings,key=event.aggregate_id.encode(),
                        value={"event_type":event.event_type,"event_id":event.id,"payload":json.loads(event.payload)}).get(timeout=10)
                    event.published=True; db.commit()
                except Exception:
                    db.rollback(); logger.exception("Outbox publish failed for %s",event.id); break
        except Exception:
            db.rollback(); logger.exception("Outbox polling error")
        finally: db.close()
        time.sleep(settings.outbox_poll_seconds)
if __name__=="__main__": main()

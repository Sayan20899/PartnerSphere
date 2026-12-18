import json,time
from decimal import Decimal,ROUND_HALF_UP
from kafka import KafkaConsumer
from app.core.config import settings
from app.core.observability import logger
from app.db import SessionLocal
from app.models.entities import Booking,CommissionLedger

def connect():
    while True:
        try:
            return KafkaConsumer(settings.kafka_topic_bookings,bootstrap_servers=settings.kafka_bootstrap_servers.split(","),
                group_id="partnersphere-commission-workers",auto_offset_reset="earliest",enable_auto_commit=False,
                value_deserializer=lambda v:json.loads(v.decode()))
        except Exception as exc:
            logger.warning("Kafka not ready: %s",exc); time.sleep(5)
def process_event(event):
    if event.get("event_type")!="booking.confirmed": return
    booking_id=event["payload"]["booking_id"]
    db=SessionLocal()
    try:
        booking=db.query(Booking).filter(Booking.id==booking_id).first()
        if not booking:
            logger.error("Booking not found for event %s",event.get("event_id")); return
        existing=db.query(CommissionLedger).filter(CommissionLedger.booking_id==booking.id,
            CommissionLedger.entry_type=="commission").first()
        if existing: return
        amount=(Decimal(str(booking.gross_amount))*Decimal(str(settings.commission_rate))).quantize(
            Decimal("0.01"),rounding=ROUND_HALF_UP)
        db.add(CommissionLedger(booking_id=booking.id,partner_id=booking.partner_id,entry_type="commission",
            amount=amount,currency=booking.currency,description=f"Partner commission at {settings.commission_rate:.2%}"))
        db.commit()
    except Exception:
        db.rollback(); raise
    finally: db.close()
def main():
    consumer=connect()
    for message in consumer:
        try:
            process_event(message.value); consumer.commit()
        except Exception:
            logger.exception("Commission processing failed; offset not committed")
if __name__=="__main__": main()

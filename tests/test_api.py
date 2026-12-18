
def register_login(client):
    r=client.post("/api/v1/auth/register",json={"name":"Test Partner","email":"test@example.com","password":"StrongPassword123!"})
    assert r.status_code==201
    token=client.post("/api/v1/auth/token",data={"username":"test@example.com","password":"StrongPassword123!"})
    assert token.status_code==200
    return {"Authorization":f"Bearer {token.json()['access_token']}"}

def test_health(client):
    r=client.get("/health")
    assert r.status_code==200
    assert r.json()["status"]=="healthy"

def test_partner_referral_booking_and_idempotency(client):
    headers=register_login(client)
    referral=client.post("/api/v1/referrals",headers=headers,json={"destination_url":"https://travel.example/paris","campaign":"summer"})
    assert referral.status_code==201
    code=referral.json()["code"]
    click=client.post(f"/api/v1/referrals/{code}/click")
    assert click.status_code==200 and click.json()["clicks"]==1
    payload={"referral_code":code,"booking_reference":"BOOK-TEST-1","gross_amount":250.00,"currency":"USD"}
    h={**headers,"Idempotency-Key":"test-booking-001"}
    first=client.post("/api/v1/bookings",headers=h,json=payload)
    second=client.post("/api/v1/bookings",headers=h,json=payload)
    assert first.status_code==201 and second.status_code==201
    assert first.json()["id"]==second.json()["id"]

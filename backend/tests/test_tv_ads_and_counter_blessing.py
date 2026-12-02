from datetime import date, timedelta

from app.models.pooja import Pooja

AD = {"advertiser": "Sri Lakshmi Jewellers", "image_url": "/ads/a.png"}


def test_only_running_ads_are_public(client, staff):
    _, headers = staff
    today = date.today()
    for name, extra in [("Running", {}), ("Expired", {"end_date": str(today - timedelta(1))}),
                        ("Future", {"start_date": str(today + timedelta(1))}), ("Off", {"is_active": False})]:
        assert client.post("/api/v1/tv-ads", json={**AD, "advertiser": name, **extra}, headers=headers).status_code == 201
    assert [a["advertiser"] for a in client.get("/api/v1/tv-ads").json()] == ["Running"]
    assert len(client.get("/api/v1/tv-ads/admin/all", headers=headers).json()) == 4


def test_ads_need_permission_and_safe_values(client, staff):
    _, headers = staff
    assert client.post("/api/v1/tv-ads", json=AD).status_code == 401
    assert client.post("/api/v1/tv-ads", json={**AD, "image_url": "javascript:alert(1)"}, headers=headers).status_code == 422
    backwards = {**AD, "start_date": "2026-02-02", "end_date": "2026-02-01"}
    assert client.post("/api/v1/tv-ads", json=backwards, headers=headers).status_code == 422


def test_ad_placement(client, staff):
    _, headers = staff
    r = client.post("/api/v1/tv-ads", json={**AD, "placement": "fullscreen"}, headers=headers)
    assert r.status_code == 201 and r.json()["placement"] == "fullscreen"
    assert client.post("/api/v1/tv-ads", json=AD, headers=headers).json()["placement"] == "banner"
    assert client.post("/api/v1/tv-ads", json={**AD, "placement": "popup"}, headers=headers).status_code == 422


def _seva(db, **kw):
    seva = Pooja(**kw)
    db.add(seva)
    db.commit()
    return seva


def _ticket(client, headers, seva_id, **extra):
    body = {"seva_id": seva_id, "devotee_name": "R. Anitha", "mobile_number": "9200000001",
            "seva_date": str(date.today()), "occasion": "Birthday", **extra}
    return client.post("/api/v1/seva-tickets/admin", json=body, headers=headers)


def test_counter_public_blessing_is_approved_and_shown(client, db, staff):
    _, headers = staff
    seva = _seva(db, name="Abhishekam", public_blessings=True)
    r = _ticket(client, headers, seva.id, show_publicly=True)
    assert r.status_code == 200 and r.json()["review_status"] == "APPROVED", r.text
    day = client.get(f"/api/v1/poojas/{seva.id}/calendar/{date.today()}").json()
    assert [e["devotee_name"] for e in day["entries"]] == ["R. Anitha"]


def test_counter_photo_stays_pending_without_storage(client, db, staff):
    _, headers = staff
    seva = _seva(db, name="Abhishekam", public_blessings=True)
    r = _ticket(client, headers, seva.id, show_publicly=True, photo_key="blessings-pending/" + "a" * 32 + ".jpg")
    assert r.status_code == 200 and r.json()["review_status"] == "PENDING", r.text


def test_counter_blessing_refused_for_other_sevas(client, db, staff):
    _, headers = staff
    seva = _seva(db, name="Archana")
    assert _ticket(client, headers, seva.id, show_publicly=True).status_code == 400

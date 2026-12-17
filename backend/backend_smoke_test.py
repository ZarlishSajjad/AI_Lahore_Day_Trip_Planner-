from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Test 1: Backend health
r = client.get("/")
assert r.status_code == 200, r.text
print("BACKEND HEALTH: PASS")

# Test 2: Route validation
r = client.post("/validate-route", json={
    "route_ids": [2, 3],
    "budget": 1500,
    "available_hours": 2,
    "preference": "any",
    "start_time": "09:00"
})
assert r.status_code == 200, r.text
assert r.json()["valid"] is True
print("ROUTE VALIDATION: PASS")

# Test 3: RAG search
r = client.post("/search-venues", json={
    "query": "Lahore Fort and Badshahi Mosque",
    "top_k": 3
})
assert r.status_code == 200, r.text
assert len(r.json()["sources"]) > 0
print("RAG API: PASS")

print("\nALL BACKEND TESTS PASSED!")

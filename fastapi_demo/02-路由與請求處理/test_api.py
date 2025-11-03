import requests

BASE_URL = "http://127.0.0.1:8000"

# 測試 GET
print("GET /items")
res = requests.get(f"{BASE_URL}/items")
print(res.json())

# 測試 POST
print("\nPOST /items")
res = requests.post(f"{BASE_URL}/items", json={"name": "Item 3"})
print(res.json())
new_id = res.json()["id"]

# 測試 PUT
print("\nPUT /items/{id}")
res = requests.put(f"{BASE_URL}/items/{new_id}", json={"name": "Updated Item 3"})
print(res.json())

# 測試 DELETE
print("\nDELETE /items/{id}")
res = requests.delete(f"{BASE_URL}/items/{new_id}")
print(res.json())


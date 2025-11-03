import requests

BASE_URL = "http://127.0.0.1:8000"

def test_put_item():
    item_id = 123
    payload = {
        "name": "Example Item",
        "description": "A test item for PUT method",
        "price": 49.99,
        "tax": 5.0
    }

    response = requests.put(f"{BASE_URL}/items/{item_id}", json=payload)
    
    print(f"🔁 PUT /items/{item_id}")
    print("➡️ Request payload:", payload)
    print("⬅️ Response:", response.status_code, response.json())

if __name__ == "__main__":
    test_put_item()

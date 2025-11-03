import requests

BASE_URL = "http://127.0.0.1:8000"

def test_create_item():
    payload = {
        "name": "USB-C Cable",
        "description": "Durable charging cable",
        "price": 12.5,
        "tax": 1.5
    }

    response = requests.post(f"{BASE_URL}/items/", json=payload)

    print("🔼 POST /items/")
    print("➡️ Request payload:", payload)
    print("⬅️ Response:", response.status_code, response.json())

if __name__ == "__main__":
    test_create_item()

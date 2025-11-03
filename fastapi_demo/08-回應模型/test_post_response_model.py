import requests

BASE_URL = "http://127.0.0.1:8000"

def test_post_item_response_model():
    payload = {
        "name": "SSD 1TB",
        "description": "Fast solid-state drive",
        "price": 100.0,
        "tax": 5.0
    }

    response = requests.post(f"{BASE_URL}/items/", json=payload)

    print("🚀 POST /items/")
    print("➡️ 請求內容:", payload)
    print("⬅️ 回應狀態:", response.status_code)
    print("⬅️ 回應內容:", response.json())

if __name__ == "__main__":
    test_post_item_response_model()


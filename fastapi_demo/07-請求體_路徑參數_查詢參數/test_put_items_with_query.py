import requests

BASE_URL = "http://127.0.0.1:8000"

def test_update_item_with_query():
    item_id = 456
    payload = {
        "name": "HDMI Cable",
        "description": "High-speed HDMI",
        "price": 25.0,
        "tax": 2.5
    }
    query_param = {"q": "search-keyword"}

    response = requests.put(
        f"{BASE_URL}/items/{item_id}",
        json=payload,
        params=query_param
    )

    print(f"📝 PUT /items/{item_id}?q=search-keyword")
    print("➡️ JSON payload:", payload)
    print("⬅️ Response:", response.status_code, response.json())

if __name__ == "__main__":
    test_update_item_with_query()


import requests

BASE_URL = "http://127.0.0.1:8000"

def test_items_no_query():
    print("📄 GET /items/ (無參數)")
    res = requests.get(f"{BASE_URL}/items/")
    print(res.json())

def test_items_with_q():
    print("\n🔍 GET /items/?q=test")
    res = requests.get(f"{BASE_URL}/items/", params={"q": "test"})
    print(res.json())

def test_items_with_short():
    print("\n🔍 GET /items/?short=true")
    res = requests.get(f"{BASE_URL}/items/", params={"short": "true"})
    print(res.json())

def test_items_with_q_and_short():
    print("\n🔍 GET /items/?q=abc&short=true")
    res = requests.get(f"{BASE_URL}/items/", params={"q": "abc", "short": "true"})
    print(res.json())

if __name__ == "__main__":
    test_items_no_query()
    test_items_with_q()
    test_items_with_short()
    test_items_with_q_and_short()


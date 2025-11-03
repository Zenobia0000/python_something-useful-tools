import requests

BASE_URL = "http://127.0.0.1:8000"

def test_read_user():
    print("📌 測試 /users/{user_id}")
    for user_id in [1, 42, 999]:
        res = requests.get(f"{BASE_URL}/users/{user_id}")
        print(f"GET /users/{user_id} => {res.json()}")

def test_get_model():
    print("\n📌 測試 /models/{model_name}")
    model_names = ["alexnet", "resnet", "lenet", "unknown"]
    for name in model_names:
        res = requests.get(f"{BASE_URL}/models/{name}")
        if res.status_code == 200:
            print(f"GET /models/{name} => {res.json()}")
        else:
            print(f"GET /models/{name} => ❌ 錯誤 ({res.status_code}): {res.text}")

if __name__ == "__main__":
    test_read_user()
    test_get_model()

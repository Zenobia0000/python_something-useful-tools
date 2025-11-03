import requests

BASE_URL = "http://127.0.0.1:8000"

def test_get_unset():
    print("🔎 Test: response_model_exclude_unset")
    res = requests.get(f"{BASE_URL}/items/unset")
    print(res.json(), "\n")

def test_get_defaults():
    print("🔎 Test: response_model_exclude_defaults")
    res = requests.get(f"{BASE_URL}/items/defaults")
    print(res.json(), "\n")

def test_get_none():
    print("🔎 Test: response_model_exclude_none")
    res = requests.get(f"{BASE_URL}/items/none")
    print(res.json(), "\n")


def test_get_include():
    print("🔎 Test: response_model_include={'name','price'}")
    res = requests.get(f"{BASE_URL}/items/include")
    print(res.json(), "\n")

def test_get_exclude():
    print("🔎 Test: response_model_exclude={'tax'}")
    res = requests.get(f"{BASE_URL}/items/exclude")
    print(res.json(), "\n")

if __name__ == "__main__":
    test_get_unset()
    test_get_defaults()
    test_get_none()
    test_get_include()
    test_get_exclude()

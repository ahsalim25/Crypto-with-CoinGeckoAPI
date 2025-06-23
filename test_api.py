import requests

BASE_URL = "http://127.0.0.1:8000"

def test_root_endpoint():
    response = requests.get(f"{BASE_URL}/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_crypto_endpoint_valid_symbol():
    symbol = "BTCUSDT"  # Make sure this symbol exists in your DB
    print(f"🔎 Looking up: {symbol}")
    response = requests.get(f"{BASE_URL}/crypto/{symbol}")
    print(f"🔎 Looking up: {symbol}")
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == symbol
    assert "price" in data
    assert "bid" in data and ("bid" not in data or data["bid"] is None or isinstance(data["bid"], float))
    assert "ask" in data and ("ask" not in data or data["ask"] is None or isinstance(data["ask"], float))
    
    
def test_crypto_endpoint_invalid_symbol():
    response = requests.get(f"{BASE_URL}/crypto/NOTACOIN")
    assert response.status_code == 404

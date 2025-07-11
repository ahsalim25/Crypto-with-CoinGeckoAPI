#### test get("/")
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_home_route():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "API is running"}


#### streaming fetcher

import pytest
from streaming_fetcher import fetch_current_price

def test_fetch_current_price_with_real_api():
    """Test that we can fetch real prices from CoinGecko"""
    # Test with Bitcoin (should always exist)
    btc_price = fetch_current_price("bitcoin")
    
    # Basic sanity checks
    assert btc_price is not None
    assert isinstance(btc_price, float)
    assert btc_price > 0  # Bitcoin price should always be positive

def test_fetch_current_price_with_invalid_coin():
    """Test with a coin that doesn't exist"""
    invalid_price = fetch_current_price("this-coin-does-not-exist-123")
    assert invalid_price is None

##### inference
from inference import (
    predict_btc_price,
    predict_eth_price,
    classify_btc_direction,
    classify_eth_direction
)

def test_predict_btc_price():
    input_data = {
        "TRUMP_return": 0.015,
        "TRUMP_volatility": 5.3
    }
    result = predict_btc_price(input_data)
    assert isinstance(result, float)
    assert result > 0

def test_predict_eth_price():
    input_data = {
        "TRUMP_return": -0.02,
        "TRUMP_volatility": 3.7
    }
    result = predict_eth_price(input_data)
    assert isinstance(result, float)
    assert result > 0 

def test_classify_btc_direction():
    input_data = {
        "TRUMP_return": 0.01,
        "TRUMP_volatility": 4.2
    }
    result = classify_btc_direction(input_data)
    assert result in [0, 1]

def test_classify_eth_direction():
    input_data = {
        "TRUMP_return": -0.005,
        "TRUMP_volatility": 2.9
    }
    result = classify_eth_direction(input_data)
    assert result in [0, 1]
def test_missing_input_fields():
    """Test error handling for missing input fields"""
    bad_input = {"TRUMP_return": 0.01}  # Missing volatility
    
    with pytest.raises(ValueError):
        predict_btc_price(bad_input)
    
    with pytest.raises(ValueError):
        classify_eth_direction(bad_input)
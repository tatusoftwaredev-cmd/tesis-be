from fastapi.testclient import TestClient
from app.app import app

client = TestClient(app)

def test_predict():
    response = client.post("/predict", json={"stock": 10, "ventas": 5, "clima": 25})
    assert response.status_code == 200
    assert "predicciones" in response.json()
 
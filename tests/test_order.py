import pytest
import requests
from helpers import register_new_courier_and_return_login_password


class TestOrder:

    @pytest.mark.parametrize("color", [
        ["BLACK"],
        ["GREY"],
        ["BLACK", "GREY"],
        []
    ])
    def test_create_order_with_color(self, base_url, color):
        payload = {
            "firstName": "Naruto",
            "lastName": "Uchiha",
            "address": "Konoha, 142 apt.",
            "metroStation": 4,
            "phone": "+7 800 355 35 35",
            "rentTime": 5,
            "deliveryDate": "2024-12-31",
            "comment": "Saske, come back to Konoha",
            "color": color
        }
        response = requests.post(f"{base_url}/api/v1/orders", json=payload)
        assert response.status_code == 201
        assert "track" in response.json()

    def test_get_orders_list(self, base_url):
        response = requests.get(f"{base_url}/api/v1/orders")
        assert response.status_code == 200
        assert "orders" in response.json()
        assert isinstance(response.json()["orders"], list)
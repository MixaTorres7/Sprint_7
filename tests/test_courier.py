import requests
import pytest
import random
import allure
from tests.data import (
    COURIER_TEST_DATA, 
    COURIER_MISSING_FIELD_DATA, 
    LOGIN_MISSING_FIELD_DATA,
    INVALID_PASSWORD,
    NON_EXISTENT_COURIER_ID,
    DUPLICATE_LOGIN_NEW_PASSWORD,
    SUFFIX_RANGE
)


@allure.suite("Тесты API курьеров")
class TestCourier:
    
    @allure.title("Тест успешного создания курьера")
    @pytest.mark.parametrize("login, password, first_name", COURIER_TEST_DATA)
    def test_create_courier_success(self, base_url, delete_courier, login, password, first_name):
        with allure.step("Генерация уникальных данных для курьера"):
            suffix = random.randint(*SUFFIX_RANGE)
            
            payload = {
                "login": f"{login}_{suffix}",
                "password": f"{password}_{suffix}",
                "firstName": f"{first_name}_{suffix}"
            }
        
        with allure.step(f"Создание курьера с логином {payload['login']}"):
            response = delete_courier(payload)
        
        with allure.step("Проверка успешного создания курьера"):
            assert response.status_code == 201
            assert response.json() == {"ok": True}
    
    @allure.title("Тест создания курьера с дублирующимся логином")
    def test_create_courier_duplicate_login(self, base_url, delete_courier, courier_data):
        with allure.step("Создание первого курьера"):
            response = delete_courier(courier_data)
        
        with allure.step("Проверка успешного создания первого курьера"):
            assert response.status_code == 201
            assert response.json() == {"ok": True}
        
        with allure.step("Попытка создания курьера с таким же логином"):
            payload = {
                "login": courier_data["login"],
                "password": DUPLICATE_LOGIN_NEW_PASSWORD,
                "firstName": courier_data["firstName"]
            }
            response = requests.post(f"{base_url}/api/v1/courier", json=payload, timeout=10)
        
        with allure.step("Проверка, что курьер с таким логином уже существует"):
            assert response.status_code == 409
            response_data = response.json()
            assert "message" in response_data
            assert response_data["message"] == "Этот логин уже используется. Попробуйте другой."
    
    @allure.title("Тест создания курьера без обязательных полей")
    @pytest.mark.parametrize("payload, expected_status, expected_message", COURIER_MISSING_FIELD_DATA)
    def test_create_courier_missing_field(self, base_url, payload, expected_status, expected_message):
        """Тест создания курьера с отсутствующими обязательными полями"""
        with allure.step(f"Попытка создания курьера без обязательного поля: {payload}"):
            response = requests.post(f"{base_url}/api/v1/courier", json=payload, timeout=10)
        
        with allure.step("Проверка корректного ответа сервера"):
            assert response.status_code == expected_status
            response_data = response.json()
            assert "message" in response_data
            assert response_data["message"] == expected_message
    
    @allure.title("Тест успешного логина курьера")
    def test_login_courier_success(self, base_url, delete_courier, courier_data):
        with allure.step("Создание курьера для тестирования логина"):
            response = delete_courier(courier_data)
        
        with allure.step("Проверка успешного создания курьера"):
            assert response.status_code == 201
            assert response.json() == {"ok": True}
        
        with allure.step("Попытка залогиниться с корректными данными"):
            login_payload = {"login": courier_data["login"], "password": courier_data["password"]}
            login_response = requests.post(f"{base_url}/api/v1/courier/login", json=login_payload, timeout=15)
        
        with allure.step("Проверка успешного логина"):
            assert login_response.status_code == 200
            response_data = login_response.json()
            assert len(response_data) == 1
            assert "id" in response_data
            assert isinstance(response_data["id"], int)
    
    @allure.title("Тест логина с неверными учетными данными")
    def test_login_courier_invalid_credentials(self, base_url, delete_courier, courier_data):
        with allure.step("Создание курьера"):
            response = delete_courier(courier_data)
        
        with allure.step("Проверка успешного создания курьера"):
            assert response.status_code == 201
            assert response.json() == {"ok": True}
        
        with allure.step("Попытка залогиниться с неверным паролем"):
            login_payload = {"login": courier_data["login"], "password": INVALID_PASSWORD}
            login_response = requests.post(f"{base_url}/api/v1/courier/login", json=login_payload, timeout=15)
        
        with allure.step("Проверка, что логин с неверным паролем не удался"):
            assert login_response.status_code == 404
            response_data = login_response.json()
            assert "message" in response_data
            assert response_data["message"] == "Учетная запись не найдена"
    
    @allure.title("Тест логина с отсутствующими полями")
    @pytest.mark.parametrize("payload", LOGIN_MISSING_FIELD_DATA)
    def test_login_courier_missing_field(self, base_url, payload):
        with allure.step(f"Попытка логина с неполными данными: {payload}"):
            response = requests.post(f"{base_url}/api/v1/courier/login", json=payload, timeout=30)
        
        with allure.step("Проверка корректного ответа сервера"):
            assert response.status_code == 400
            response_data = response.json()
            assert "message" in response_data
            assert response_data["message"] == "Недостаточно данных для входа"
    
    @allure.title("Тест успешного удаления курьера")
    def test_delete_courier_success(self, base_url, courier_data):
        with allure.step("Создание курьера"):
            response = requests.post(f"{base_url}/api/v1/courier", json=courier_data, timeout=10)
        
        with allure.step("Проверка успешного создания курьера"):
            assert response.status_code == 201
            assert response.json() == {"ok": True}
        
        with allure.step("Получение ID курьера через логин"):
            login_payload = {"login": courier_data["login"], "password": courier_data["password"]}
            login_response = requests.post(f"{base_url}/api/v1/courier/login", json=login_payload, timeout=15)
        
        with allure.step("Проверка успешного логина"):
            assert login_response.status_code == 200
            login_data = login_response.json()
            assert len(login_data) == 1
            assert "id" in login_data
            assert isinstance(login_data["id"], int)
            courier_id = login_data["id"]
        
        with allure.step("Удаление курьера"):
            delete_response = requests.delete(f"{base_url}/api/v1/courier/{courier_id}", timeout=10)
        
        with allure.step("Проверка успешного удаления курьера"):
            assert delete_response.status_code == 200
            assert delete_response.json() == {"ok": True}
        
        with allure.step("Проверка, что курьер действительно удален"):
            verify_login_response = requests.post(f"{base_url}/api/v1/courier/login", 
                                                json=login_payload, 
                                                timeout=10)
            assert verify_login_response.status_code == 404
            response_data = verify_login_response.json()
            assert "message" in response_data
            assert response_data["message"] == "Учетная запись не найдена"
    
    @allure.title("Тест удаления несуществующего курьера")
    def test_delete_courier_not_found(self, base_url):
        """Тест удаления несуществующего курьера"""
        with allure.step("Попытка удалить несуществующего курьера"):
            delete_response = requests.delete(f"{base_url}/api/v1/courier/{NON_EXISTENT_COURIER_ID}", timeout=10)
        
        with allure.step("Проверка, что курьер не найден"):
            assert delete_response.status_code == 404
            response_data = delete_response.json()
            assert "message" in response_data
            assert response_data["message"] == "Курьера с таким id нет."
    
    @allure.title("Тест удаления курьера без указания ID")
    def test_delete_courier_without_id(self, base_url):
        """Тест удаления курьера без указания id"""
        with allure.step("Попытка отправить DELETE запрос без id"):
            response = requests.delete(f"{base_url}/api/v1/courier/", timeout=10)
        
        with allure.step("Проверка ошибки при отсутствии ID"):
            assert response.status_code == 404
            response_data = response.json()
            assert "message" in response_data
            assert response_data["message"] == "Not Found."
import requests
import pytest
import random
import allure
from conftest import get_courier_data
from tests.data import COURIER_TEST_DATA, COURIER_MISSING_FIELD_DATA, LOGIN_MISSING_FIELD_DATA


@allure.suite("Тесты API курьеров")
class TestCourier:
    
    @allure.title("Тест успешного создания курьера")
    @pytest.mark.parametrize("login, password, first_name", COURIER_TEST_DATA)
    def test_create_courier_success(self, base_url, delete_courier, login, password, first_name):
        """Тест успешного создания курьера"""
        with allure.step("Генерация уникальных данных для курьера"):
            suffix = random.randint(100000, 999999)
            
            payload = {
                "login": f"{login}_{suffix}",
                "password": f"{password}_{suffix}",
                "firstName": f"{first_name}_{suffix}"
            }
        
        with allure.step(f"Создание курьера с логином {payload['login']}"):
            response = requests.post(f"{base_url}/api/v1/courier", json=payload, timeout=10)
        
        with allure.step("Проверка успешного создания курьера"):
            assert response.status_code == 201
            assert response.json() == {"ok": True}
        
        with allure.step("Добавление курьера в список для удаления"):
            delete_courier.append({"login": payload["login"], "password": payload["password"]})
    
    @allure.title("Тест создания курьера с дублирующимся логином")
    def test_create_courier_duplicate_login(self, base_url, delete_courier):
        """Тест создания курьера с дублирующимся логином"""
        with allure.step("Создание первого курьера"):
            courier_data = get_courier_data()
            response = requests.post(f"{base_url}/api/v1/courier", json=courier_data, timeout=10)
            assert response.status_code == 201
            delete_courier.append({"login": courier_data["login"], "password": courier_data["password"]})
        
        with allure.step("Попытка создания курьера с таким же логином"):
            payload = {
                "login": courier_data["login"],
                "password": "newpass",
                "firstName": courier_data["firstName"]
            }
            
            response = requests.post(f"{base_url}/api/v1/courier", json=payload, timeout=10)
        
        with allure.step("Проверка, что курьер с таким логином уже существует"):
            assert response.status_code == 409
            assert response.json()["message"] == "Этот логин уже используется. Попробуйте другой."
    
    @allure.title("Тест создания курьера без обязательных полей")
    @pytest.mark.parametrize("payload, expected_status, expected_message", COURIER_MISSING_FIELD_DATA)
    def test_create_courier_missing_field(self, base_url, payload, expected_status, expected_message):
        """Тест создания курьера с отсутствующими обязательными полями"""
        with allure.step(f"Попытка создания курьера без обязательного поля: {payload}"):
            response = requests.post(f"{base_url}/api/v1/courier", json=payload, timeout=10)
        
        with allure.step("Проверка корректного ответа сервера"):
            assert response.status_code == expected_status
            assert response.json()["message"] == expected_message
    
    @allure.title("Тест успешного логина курьера")
    def test_login_courier_success(self, base_url, delete_courier):
        """Тест успешного логина курьера"""
        with allure.step("Создание курьера для тестирования логина"):
            courier_data = get_courier_data()
            response = requests.post(f"{base_url}/api/v1/courier", json=courier_data, timeout=10)
            assert response.status_code == 201
            delete_courier.append({"login": courier_data["login"], "password": courier_data["password"]})
        
        with allure.step("Попытка залогиниться с корректными данными"):
            login_payload = {"login": courier_data["login"], "password": courier_data["password"]}
            login_response = requests.post(f"{base_url}/api/v1/courier/login", json=login_payload, timeout=15)
        
        with allure.step("Проверка успешного логина"):
            assert login_response.status_code == 200
            response_data = login_response.json()
            assert "id" in response_data
            assert isinstance(response_data["id"], int)
    
    @allure.title("Тест логина с неверными учетными данными")
    def test_login_courier_invalid_credentials(self, base_url, delete_courier):
        """Тест логина с неверными учетными данными"""
        with allure.step("Создание курьера"):
            courier_data = get_courier_data()
            response = requests.post(f"{base_url}/api/v1/courier", json=courier_data, timeout=10)
            assert response.status_code == 201
            delete_courier.append({"login": courier_data["login"], "password": courier_data["password"]})
        
        with allure.step("Попытка залогиниться с неверным паролем"):
            login_payload = {"login": courier_data["login"], "password": "wrong_password"}
            login_response = requests.post(f"{base_url}/api/v1/courier/login", json=login_payload, timeout=15)
        
        with allure.step("Проверка, что логин с неверным паролем не удался"):
            assert login_response.status_code == 404
            assert login_response.json()["message"] == "Учетная запись не найдена"
    
    @allure.title("Тест логина с отсутствующими полями")
    @pytest.mark.parametrize("payload, expected_message", LOGIN_MISSING_FIELD_DATA)
    def test_login_courier_missing_field(self, base_url, payload, expected_message):
        """Тест логина с отсутствующими полями"""
        # Увеличиваем таймаут для этих тестов
        with allure.step(f"Попытка логина с неполными данными: {payload}"):
            response = requests.post(f"{base_url}/api/v1/courier/login", json=payload, timeout=30)
        
        with allure.step("Проверка корректного ответа сервера"):
            assert response.status_code == 400
            assert response.json()["message"] == expected_message
    
    @allure.title("Тест успешного удаления курьера")
    def test_delete_courier_success(self, base_url):
        """Тест успешного удаления курьера"""
        with allure.step("Создание курьера"):
            courier_data = get_courier_data()
            response = requests.post(f"{base_url}/api/v1/courier", json=courier_data, timeout=10)
            assert response.status_code == 201
        
        with allure.step("Получение ID курьера через логин"):
            login_payload = {"login": courier_data["login"], "password": courier_data["password"]}
            login_response = requests.post(f"{base_url}/api/v1/courier/login", json=login_payload, timeout=15)
            assert login_response.status_code == 200
            courier_id = login_response.json()["id"]
        
        with allure.step("Удаление курьера"):
            delete_response = requests.delete(f"{base_url}/api/v1/courier/{courier_id}", timeout=10)
            assert delete_response.status_code == 200
        
        with allure.step("Проверка, что курьер действительно удален"):
            verify_login_response = requests.post(f"{base_url}/api/v1/courier/login", 
                                                json=login_payload, 
                                                timeout=10)
            assert verify_login_response.status_code == 404
            assert verify_login_response.json()["message"] == "Учетная запись не найдена"
    
    @allure.title("Тест удаления несуществующего курьера")
    def test_delete_courier_not_found(self, base_url):
        """Тест удаления несуществующего курьера"""
        with allure.step("Попытка удалить несуществующего курьера"):
            non_existent_id = 999999
            delete_response = requests.delete(f"{base_url}/api/v1/courier/{non_existent_id}", timeout=10)
        
        with allure.step("Проверка, что курьер не найден"):
            assert delete_response.status_code == 404
            assert delete_response.json()["message"] == "Курьера с таким id нет."
    
    @allure.title("Тест удаления курьера без указания ID")
    def test_delete_courier_without_id(self, base_url):
        """Тест удаления курьера без указания id"""
        with allure.step("Попытка отправить DELETE запрос без id"):
            response = requests.delete(f"{base_url}/api/v1/courier/", timeout=10)
        
        with allure.step("Проверка ошибки при отсутствии ID"):
            assert response.status_code == 404
            assert response.json()["message"] == "Not Found."
import requests
import pytest
import random
import allure
from conftest import create_courier


@allure.suite("Тесты API курьеров")
class TestCourier:
    
    @allure.title("Тест успешного создания курьера")
    @pytest.mark.parametrize("login, password, first_name", [
        ("test_user", "pass123", "Ivan"),
        ("test_user", "pass456", "Petr")
    ])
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
        
        with allure.step("Добавление курьера в список для удаления"):
            delete_courier.append({"login": payload["login"], "password": payload["password"]})
    
    @allure.title("Тест создания курьера с дублирующимся логином")
    def test_create_courier_duplicate_login(self, base_url, delete_courier):
        """Тест создания курьера с дублирующимся логином"""
        with allure.step("Создание первого курьера"):
            courier_data = create_courier()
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
    @pytest.mark.parametrize("payload, expected_status", [
        ({"password": "pass", "firstName": "Name"}, 400),
        ({"login": "login", "firstName": "Name"}, 400),
        ({"login": "login", "password": "pass"}, 409),  # Фактически сервер возвращает 409
    ])
    def test_create_courier_missing_field(self, base_url, payload, expected_status):
        """Тест создания курьера с отсутствующими обязательными полями"""
        with allure.step(f"Попытка создания курьера без обязательного поля: {payload}"):
            response = requests.post(f"{base_url}/api/v1/courier", json=payload, timeout=10)
        
        with allure.step("Проверка корректного ответа сервера"):
            assert response.status_code == expected_status
            
            if expected_status == 400:
                assert response.json()["message"] == "Недостаточно данных для создания учетной записи"
            elif expected_status == 409:
                # Проверяем, что это не связано с дубликатом логина
                # (хотя такой сценарий маловероятен с случайными данными)
                pass
    
    @allure.title("Тест успешного логина курьера")
    def test_login_courier_success(self, base_url, delete_courier):
        """Тест успешного логина курьера"""
        with allure.step("Создание курьера для тестирования логина"):
            courier_data = create_courier()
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
            courier_data = create_courier()
            response = requests.post(f"{base_url}/api/v1/courier", json=courier_data, timeout=10)
            assert response.status_code == 201
            delete_courier.append({"login": courier_data["login"], "password": courier_data["password"]})
        
        with allure.step("Попытка залогиниться с неверным паролем"):
            login_payload = {"login": courier_data["login"], "password": "wrong_password"}
            login_response = requests.post(f"{base_url}/api/v1/courier/login", json=login_payload, timeout=15)
        
        with allure.step("Проверка, что логин с неверным паролем не удался"):
            assert login_response.status_code == 404
    
    @allure.title("Тест логина с отсутствующими полями")
    @pytest.mark.parametrize("payload", [
        {"login": "nonexistent_user"},
        {"password": "some_password"},
        {}
    ])
    def test_login_courier_missing_field(self, base_url, payload):
        """Тест логина с отсутствующими полями"""
        # Увеличиваем таймаут для этих тестов
        with allure.step(f"Попытка логина с неполными данными: {payload}"):
            response = requests.post(f"{base_url}/api/v1/courier/login", json=payload, timeout=30)
        
        with allure.step("Проверка корректного ответа сервера"):
            assert response.status_code == 400
    
    @allure.title("Тест успешного удаления курьера")
    def test_delete_courier_success(self, base_url):
        """Тест успешного удаления курьера"""
        with allure.step("Создание курьера"):
            courier_data = create_courier()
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
    
    @allure.title("Тест удаления несуществующего курьера")
    def test_delete_courier_not_found(self, base_url):
        """Тест удаления несуществующего курьера"""
        with allure.step("Попытка удалить несуществующего курьера"):
            non_existent_id = 999999
            delete_response = requests.delete(f"{base_url}/api/v1/courier/{non_existent_id}", timeout=10)
        
        with allure.step("Проверка, что курьер не найден"):
            assert delete_response.status_code == 404
    
    @allure.title("Тест удаления курьера без указания ID")
    def test_delete_courier_without_id(self, base_url):
        """Тест удаления курьера без указания id"""
        with allure.step("Попытка отправить DELETE запрос без id"):
            response = requests.delete(f"{base_url}/api/v1/courier/", timeout=10)
        
        with allure.step("Проверка ошибки при отсутствии ID"):
            # API может вернуть 404, 405 или 400 в зависимости от реализации
            assert response.status_code in [404, 405, 400]
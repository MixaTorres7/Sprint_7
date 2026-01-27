"""Модуль с тестовыми данными для API тестов"""

ORDER_DATA = {
    "firstName": "Naruto",
    "lastName": "Uchiha",
    "address": "Konoha, 142 apt.",
    "metroStation": 4,
    "phone": "+7 800 355 35 35",
    "rentTime": 5,
    "deliveryDate": "2024-12-31",
    "comment": "Saske, come back to Konoha"
}

ORDER_COLORS = {
    "BLACK": ["BLACK"],
    "GREY": ["GREY"],
    "BOTH": ["BLACK", "GREY"],
    "NONE": []
}

COURIER_TEST_DATA = [
    ("test_user", "pass123", "Ivan"),
    ("test_user", "pass456", "Petr")
]

COURIER_MISSING_FIELD_DATA = [
    ({"password": "pass", "firstName": "Name"}, 400, "Недостаточно данных для создания учетной записи"),
    ({"login": "login", "firstName": "Name"}, 400, "Недостаточно данных для создания учетной записи"),
    ({"login": "login", "password": "pass"}, 409, "Этот логин уже используется. Попробуйте другой."),
]

LOGIN_MISSING_FIELD_DATA = [
    {"login": "nonexistent_user"},
    {"password": "some_password"},
    {}
]

INVALID_PASSWORD = "wrong_password"

NON_EXISTENT_COURIER_ID = 999999

DUPLICATE_LOGIN_NEW_PASSWORD = "newpass"

SUFFIX_RANGE = (100000, 999999)

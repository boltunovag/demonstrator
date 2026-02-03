#!/usr/bin/env python3
"""
Demonstrator - Шаблон конфигурационного файла
Скопируйте этот файл как config.py и заполните своими данными
"""

# Telegram Bot Token (получить у @BotFather)
# ЗАМЕНИТЕ НА ВАШ ТОКЕН!
BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN_HERE"

# ID пользователя Telegram, которому разрешён доступ
# 0 = все пользователи, или укажите конкретный ID
ALLOWED_USER_ID = 0

# URL видеорегистратора/камеры
KIOSK_URL = "http://192.168.1.100"

# Дисплей для запуска браузера (обычно :0)
DISPLAY_NUM = ":0"

# Путь к профилю Chromium (временный)
KIOSK_PROFILE = "/tmp/kiosk-profile-chromium"

# Учетные данные для авторизации
CREDENTIALS = {
    "username": "admin",
    "password": "your_password_here"
}

# Параметры задержек (в секундах)
DELAYS = {
    "browser_start": 7,
    "window_activate": 1,
    "between_tabs": 0.2,
    "after_type": 0.5,
    "before_enter": 1,
    "after_login": 2
}

# Настройки логирования
LOGGING = {
    "level": "INFO",
    "format": "%(asctime)s - %(levelname)s - %(message)s"
}

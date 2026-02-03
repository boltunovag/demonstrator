[200~Demonstrator - Telegram Bot для управления видеорегистратором в kiosk-режиме
Demonstrator - это Telegram-бот для автоматического запуска видеопотока с регистратора на экране компьютера в полноэкранном kiosk-режиме. Решение предназначено для демонстрационных стендов, ситуационных центров и систем видеонаблюдения.

✨ Возможности
✅ Управление через Telegram - простые команды для запуска и остановки

✅ Автоматическая авторизация на странице видеорегистратора

✅ Kiosk-режим Chromium - полноэкранный без интерфейса

✅ Systemd-сервис - автозапуск и управление как службой

✅ Защита доступа - возможность ограничить доступ по ID пользователя Telegram

✅ Кроссплатформенность - работает на Ubuntu, ROSA Linux и других дистрибутивах

📋 Требования
Linux с графическим окружением (X11)

Python 3.8+

Chromium/Google Chrome

Аккаунт Telegram и Bot Token

🚀 Быстрая установка
1. Клонирование репозитория
bash
git clone https://github.com/boltunovag/demonstrator.git
cd demonstrator
2. Установка зависимостей
Для ROSA Linux (dnf):

bash
sudo dnf install python3-pip python3-virtualenv xdotool xauth xorg-x11-server-utils chromium-browser
sudo pip3 install python-telegram-bot
Для Ubuntu/Debian (apt):

bash
sudo apt update
sudo apt install python3-pip python3-venv xdotool xauth x11-utils chromium-browser
sudo pip3 install python-telegram-bot
3. Настройка конфигурации
Отредактируйте файл config.py:

python
BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
ALLOWED_USER_ID = 0  # 0 = все пользователи, или укажите конкретный ID
KIOSK_URL = "http://your-camera-ip"
DISPLAY_NUM = ":0"
4. Установка и запуск сервиса
bash
sudo mkdir -p /opt/DEMONSTRATOR
sudo cp bot.py config.py /opt/DEMONSTRATOR/
sudo cp systemd/demonstrator.service /etc/systemd/system/

sudo chmod +x /opt/DEMONSTRATOR/bot.py
sudo systemctl daemon-reload
sudo systemctl enable --now demonstrator.service
🤖 Использование
Отправьте боту команды в Telegram:

/start - информация о боте и доступных командах

/kiosk - запустить видеопоток с авторизацией

/stop - остановить видеопоток

Бот автоматически:

Откроет Chromium в kiosk-режиме

Авторизуется с указанными credentials

Перейдёт в полноэкранный режим

⚙️ Конфигурация авторизации
По умолчанию используются учетные данные:

Логин: admin

Пароль: 12345678

Для изменения отредактируйте строки в функции kiosk() в bot.py:

python
# Ввод логина
xdotool type "ваш_логин"
# Ввод пароля  
xdotool type "ваш_пароль"
🔧 Расширенные настройки
Изменение параметров Chromium
В файле bot.py можно настроить аргументы запуска Chromium:

python
--kiosk                    # Полноэкранный режим без интерфейса
--incognito                # Режим инкогнито
--noerrdialogs             # Скрыть диалоги ошибок
--disable-pinch            # Отключить масштабирование жестами
--disable-component-update # Отключить обновления
Настройка прав доступа
Для ограничения доступа укажите ID пользователя Telegram:

python
ALLOWED_USER_ID = 123456789  # Ваш ID в Telegram
🐛 Устранение неполадок
Браузер не запускается
bash
# Проверьте доступ к X-серверу
echo :0
xhost +SI:localuser:texhuk

# Проверьте логи сервиса
sudo journalctl -u demonstrator.service -f
Авторизация не работает
Убедитесь, что:

Указаны правильные логин/пароль

Задержки в скрипте достаточны для загрузки страницы

Количество нажатий Tab соответствует интерфейсу

Проблемы с systemd
bash
# Перезагрузка сервиса
sudo systemctl daemon-reload
sudo systemctl restart demonstrator.service

# Просмотр логов
sudo journalctl -u demonstrator.service -n 50
📁 Структура проекта
text
demonstrator/
├── bot.py                 # Основной скрипт бота
├── config.py              # Конфигурация (токен, URL и т.д.)
├── requirements.txt       # Зависимости Python
├── README.md              # Эта документация
├── LICENSE                # Лицензия
└── systemd/
    └── demonstrator.service  # Конфигурация systemd
🛡️ Безопасность
Не храните токен бота в открытом виде - используйте переменные окружения

Ограничьте доступ по ID пользователя если бот публичный

Используйте firewall для ограничения доступа к видеорегистратору

Регулярно обновляйте зависимости

🤝 Вклад в проект
Приветствуются Pull Requests! Для значительных изменений, пожалуйста, сначала откройте Issue для обсуждения.

Форкните репозиторий

Создайте ветку для вашей функции (git checkout -b feature/amazing-feature)

Закоммитьте изменения (git commit -m 'Add amazing feature')

Запушьте в ветку (git push origin feature/amazing-feature)

Откройте Pull Request

📄 Лицензия
Распространяется под лицензией MIT. См. файл LICENSE.

⭐ Поддержка проекта
Если проект был полезен, поставьте звезду на GitHub!

💡 Дополнительные функции (в разработке)
Поддержка нескольких камер/регистраторов

Веб-интерфейс для управления

Логирование действий

Поддержка Wayland

Docker-контейнер

Примечание: Этот проект создан для легитимного использования в системах видеонаблюдения и демонстрационных стендах. Убедитесь, что у вас есть право на доступ к используемым видеорегистраторам.

📞 Поддержка
Для вопросов и предложений:

Открыть Issue

Email: boltunovag@gmail.com

*Последнее обновление: 2026-02-03*


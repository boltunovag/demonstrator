#!/bin/bash
# Demonstrator - скрипт установки
# Использование: sudo bash setup.sh

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "╔════════════════════════════════════════╗"
echo -e "║        Установка Demonstrator          ║"
echo -e "╚════════════════════════════════════════╝"

# Проверка прав root
if [ "1000" -ne 0 ]; then 
    echo -e "Ошибка: Запустите скрипт с правами root (sudo)"
    exit 1
fi

# Определение дистрибутива
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=
else
    echo -e "Не удалось определить дистрибутив"
    exit 1
fi

echo -e "Обнаружен дистрибутив: "

# Установка зависимостей
echo -e "\nУстановка системных зависимостей..."
case  in
    "rosa"|"fedora"|"centos"|"rhel")
        dnf install -y python3-pip python3-virtualenv xdotool xauth xorg-x11-server-utils chromium-browser
        ;;
    "ubuntu"|"debian"|"linuxmint")
        apt update
        apt install -y python3-pip python3-venv xdotool xauth x11-utils chromium-browser
        ;;
    *)
        echo -e "Дистрибутив не поддерживается"
        echo "Установите вручную: python3, pip3, xdotool, xauth, chromium"
        exit 1
        ;;
esac

# Установка Python зависимостей
echo -e "\nУстановка Python зависимостей..."
pip3 install python-telegram-bot

# Создание директорий
echo -e "\nСоздание структуры каталогов..."
mkdir -p /opt/DEMONSTRATOR
mkdir -p /etc/systemd/system

# Копирование файлов
echo -e "\nКопирование файлов..."
cp bot.py config.py /opt/DEMONSTRATOR/
cp systemd/demonstrator.service /etc/systemd/system/

# Настройка прав
chmod +x /opt/DEMONSTRATOR/bot.py
chown -R : /opt/DEMONSTRATOR

# Создание config.py если его нет
if [ ! -f /opt/DEMONSTRATOR/config.py ]; then
    echo -e "\nСоздание конфигурационного файла..."
    cat > /opt/DEMONSTRATOR/config.example.py << 'EOF'
#!/usr/bin/env python3
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
ALLOWED_USER_ID = 0
KIOSK_URL = "http://172.22.84.16"

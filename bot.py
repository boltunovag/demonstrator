#!/usr/bin/env python3
"""
Demonstrator - Telegram Bot для управления видеорегистратором в kiosk-режиме
Основной скрипт
"""

import subprocess
import logging
import time
import os
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Импорт конфигурации
try:
    from config import *
except ImportError:
    print("Ошибка: Создайте файл config.py на основе config.example.py")
    exit(1)

# Настройка логирования
logging.basicConfig(
    format=LOGGING["format"],
    level=getattr(logging, LOGGING["level"]),
    handlers=[logging.StreamHandler()]
)

def auth_required(func):
    """Декоратор для проверки прав доступа"""
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if ALLOWED_USER_ID != 0 and update.effective_user.id != ALLOWED_USER_ID:
            await update.message.reply_text("❌ Доступ запрещён")
            logging.warning(f"Попытка доступа от неавторизованного пользователя: {update.effective_user.id}")
            return
        return await func(update, context)
    return wrapper

@auth_required
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    help_text = (
        "✅ *Demonstrator* готов к работе\n\n"
        "*Команды:*\n"
        "/start - эта справка\n"
        "/kiosk - запустить видео с регистратора\n"
        "/stop - остановить видео\n"
        "/status - статус системы\n\n"
        f"URL: `{KIOSK_URL}`"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")
    logging.info(f"Команда /start от пользователя {update.effective_user.id}")

@auth_required
async def kiosk(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /kiosk - запуск видеопотока"""
    try:
        await update.message.reply_text("🔄 Запуск видеопотока...")
        
        # Очистка перед запуском
        subprocess.run(['pkill', '-9', '-f', 'chromium-browser'], timeout=2, capture_output=True)
        time.sleep(0.3)
        subprocess.run(['rm', '-rf', KIOSK_PROFILE], capture_output=True)
        time.sleep(0.3)
        
        # ЗАПУСК CHROMIUM с автоматической авторизацией
        cmd = f'''XAUTH_REAL=$(ls /run/user/1000/.mutter-Xwaylandauth.* 2>/dev/null | head -1)
[ -z "$XAUTH_REAL" ] && XAUTH_REAL="/home/alex/.Xauthority"

# Запускаем браузер
DISPLAY={DISPLAY_NUM} XAUTHORITY="$XAUTH_REAL" /usr/bin/chromium-browser \
  --no-first-run \
  --no-default-browser-check \
  --disable-session-crashed-bubble \
  --disable-infobars \
  --disable-translate \
  --user-data-dir={KIOSK_PROFILE} \
  --app="{KIOSK_URL}" &
sleep {DELAYS['browser_start']}

# Активируем окно браузера
DISPLAY={DISPLAY_NUM} XAUTHORITY="$XAUTH_REAL" /usr/bin/xdotool search --sync --onlyvisible --class "chromium-browser" windowactivate
sleep {DELAYS['window_activate']}

# Нажимаем Tab 2 раза для перехода к полю "Имя пользователя"
DISPLAY={DISPLAY_NUM} XAUTHORITY="$XAUTH_REAL" /usr/bin/xdotool key Tab
sleep {DELAYS['between_tabs']}
DISPLAY={DISPLAY_NUM} XAUTHORITY="$XAUTH_REAL" /usr/bin/xdotool key Tab
sleep {DELAYS['between_tabs']}

# Вводим логин
DISPLAY={DISPLAY_NUM} XAUTHORITY="$XAUTH_REAL" /usr/bin/xdotool type "{CREDENTIALS['username']}"
sleep {DELAYS['after_type']}

# Нажимаем Tab для перехода к полю "Пароль"
DISPLAY={DISPLAY_NUM} XAUTHORITY="$XAUTH_REAL" /usr/bin/xdotool key Tab
sleep {DELAYS['between_tabs']}

# Вводим пароль
DISPLAY={DISPLAY_NUM} XAUTHORITY="$XAUTH_REAL" /usr/bin/xdotool type "{CREDENTIALS['password']}"
sleep {DELAYS['after_type']}

# Нажимаем Enter для входа
DISPLAY={DISPLAY_NUM} XAUTHORITY="$XAUTH_REAL" /usr/bin/xdotool key Return
sleep {DELAYS['after_login']}

# Полноэкранный режим
DISPLAY={DISPLAY_NUM} XAUTHORITY="$XAUTH_REAL" /usr/bin/xdotool key F11 2>/dev/null || true'''
        
        subprocess.Popen(
            ['/bin/bash', '-c', cmd],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        await update.message.reply_text(f"✅ Видео запущено: {KIOSK_URL}")
        logging.info(f"Kiosk запущен для пользователя {update.effective_user.id}")
        
    except Exception as e:
        error_msg = f"❌ Ошибка запуска: {str(e)}"
        await update.message.reply_text(error_msg)
        logging.error(f"Ошибка kiosk: {e}")

@auth_required
async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /stop - остановка видеопотока"""
    try:
        subprocess.run(['pkill', '-9', '-f', 'chromium-browser'], timeout=2, capture_output=True)
        subprocess.run(['rm', '-rf', KIOSK_PROFILE], capture_output=True)
        await update.message.reply_text("⏹️ Видео остановлено")
        logging.info(f"Kiosk остановлен пользователем {update.effective_user.id}")
    except Exception as e:
        await update.message.reply_text(f"⚠️ {str(e)}")
        logging.error(f"Ошибка stop: {e}")

@auth_required
async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /status - проверка статуса"""
    try:
        # Проверяем, запущен ли браузер
        result = subprocess.run(['pgrep', '-f', 'chromium-browser'], capture_output=True, text=True)
        is_running = result.returncode == 0
        
        status_text = "🟢 *Система работает*\n" if is_running else "🔴 *Система остановлена*\n"
        status_text += f"\n*Текущий URL:* {KIOSK_URL}"
        status_text += f"\n*Пользователь:* {CREDENTIALS['username']}"
        
        await update.message.reply_text(status_text, parse_mode="Markdown")
        logging.info(f"Команда /status от пользователя {update.effective_user.id}")
    except Exception as e:
        await update.message.reply_text(f"⚠️ Ошибка проверки статуса: {str(e)}")

def main():
    """Основная функция запуска бота"""
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Регистрация обработчиков команд
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("kiosk", kiosk))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CommandHandler("status", status))
    
    logging.info("🚀 Demonstrator запущен")
    logging.info(f"URL: {KIOSK_URL}")
    logging.info(f"Доступ: {'Все пользователи' if ALLOWED_USER_ID == 0 else 'Только разрешённые пользователи'}")
    
    app.run_polling()

if __name__ == "__main__":
    main()

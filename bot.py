#!/usr/bin/env python3
"""
Demonstrator - Telegram Bot для управления видеорегистратором и камерами
Минималистичная рабочая версия для MOS12 (X11)
"""
import subprocess
import logging
import time
import os
import sys
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Импорт конфигурации
try:
    import config as cfg
except ImportError as e:
    print(f"❌ Ошибка: {e}", file=sys.stderr)
    print("Создайте config.py с переменными: BOT_TOKEN, ALLOWED_USER_ID, KIOSK_URL, CREDENTIALS, DISPLAY_NUM, KIOSK_PROFILE, DELAYS, LOGGING", file=sys.stderr)
    sys.exit(1)

# Проверка токена
if " " in cfg.BOT_TOKEN or cfg.BOT_TOKEN == "BOT_TOKEN":
    print("❌ ОШИБКА: Некорректный BOT_TOKEN в config.py", file=sys.stderr)
    print(f"   Текущее значение: '{cfg.BOT_TOKEN}'", file=sys.stderr)
    print("   Должно быть: '123456789:AAHd...' без пробелов", file=sys.stderr)
    sys.exit(1)

# Настройка логирования
logging.basicConfig(
    format=cfg.LOGGING["format"],
    level=getattr(logging, cfg.LOGGING["level"]),
    handlers=[logging.StreamHandler()]
)

# Камеры (локально, без конфликтов с config.py)
CAMERAS = {
    "cam1": "rtsp://subaccount:SubX30673P@10.165.255.207:554/cam/realmonitor?channel=1&subtype=0",
    "cam2": "rtsp://subaccount:SubX30673P@10.165.255.207:554/cam/realmonitor?channel=2&subtype=0",
    "cam3": "rtsp://subaccount:SubX30673P@10.165.255.207:554/cam/realmonitor?channel=3&subtype=0",
    "cam4": "rtsp://subaccount:SubX30673P@10.165.255.207:554/cam/realmonitor?channel=4&subtype=0",
}

CAMERA_NAMES = {
    "cam1": "ШО1:313",
    "cam2": "ШО1:314",
    "cam3": "ШО1:315",
    "cam4": "ШО1:316",
}

def auth_required(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if cfg.ALLOWED_USER_ID != 0 and update.effective_user.id != cfg.ALLOWED_USER_ID:
            await update.message.reply_text("❌ Доступ запрещён")
            return
        return await func(update, context)
    return wrapper

@auth_required
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "✅ *Demonstrator* готов к работе\n"
        "/kiosk - видео с регистратора\n"
        "/cam1, /cam2, /cam3, /cam4 - камеры\n"
        "/stop - остановить всё",
        parse_mode="Markdown"
    )

@auth_required
async def kiosk(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await update.message.reply_text("🔄 Запуск регистратора...")
        subprocess.run(['pkill', '-9', '-f', 'chromium-browser'], timeout=2, capture_output=True)
        time.sleep(0.3)
        subprocess.run(['rm', '-rf', cfg.KIOSK_PROFILE], capture_output=True)
        time.sleep(0.3)
        
        cmd = f'''DISPLAY={cfg.DISPLAY_NUM} /usr/bin/chromium-browser \
  --no-first-run \
  --no-default-browser-check \
  --disable-session-crashed-bubble \
  --disable-infobars \
  --disable-translate \
  --user-data-dir={cfg.KIOSK_PROFILE} \
  --app="{cfg.KIOSK_URL}" &
sleep {cfg.DELAYS['browser_start']}

DISPLAY={cfg.DISPLAY_NUM} /usr/bin/xdotool search --sync --onlyvisible --class "chromium-browser" windowactivate 2>/dev/null || true
sleep {cfg.DELAYS['window_activate']}

DISPLAY={cfg.DISPLAY_NUM} /usr/bin/xdotool key Tab 2>/dev/null || true
sleep {cfg.DELAYS['between_tabs']}
DISPLAY={cfg.DISPLAY_NUM} /usr/bin/xdotool key Tab 2>/dev/null || true
sleep {cfg.DELAYS['between_tabs']}

DISPLAY={cfg.DISPLAY_NUM} /usr/bin/xdotool type "{cfg.CREDENTIALS['username']}" 2>/dev/null || true
sleep {cfg.DELAYS['after_type']}

DISPLAY={cfg.DISPLAY_NUM} /usr/bin/xdotool key Tab 2>/dev/null || true
sleep {cfg.DELAYS['between_tabs']}

DISPLAY={cfg.DISPLAY_NUM} /usr/bin/xdotool type "{cfg.CREDENTIALS['password']}" 2>/dev/null || true
sleep {cfg.DELAYS['after_type']}

DISPLAY={cfg.DISPLAY_NUM} /usr/bin/xdotool key Return 2>/dev/null || true
sleep {cfg.DELAYS['after_login']}

DISPLAY={cfg.DISPLAY_NUM} /usr/bin/xdotool key F11 2>/dev/null || true'''
        
        subprocess.Popen(['/bin/bash', '-c', cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        await update.message.reply_text(f"✅ Регистратор запущен: {cfg.KIOSK_URL}")
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка: {str(e)[:100]}")

@auth_required
async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    subprocess.run(['pkill', '-9', '-f', 'chromium-browser'], timeout=2, capture_output=True)
    subprocess.run(['pkill', '-9', '-f', 'vlc'], timeout=2, capture_output=True)
    subprocess.run(['rm', '-rf', cfg.KIOSK_PROFILE], capture_output=True)
    await update.message.reply_text("⏹️ Всё остановлено")

def create_camera_handler(camera_name, camera_url):
    async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            subprocess.run(['pkill', '-9', '-f', 'vlc'], timeout=2, capture_output=True)
            time.sleep(0.5)
            
            # КРИТИЧЕСКОЕ ИСПРАВЛЕНИЕ: экранирование & → \& для оболочки
            safe_url = camera_url.replace('&', '\\&')
            
            # Простая команда как в рабочей SSH
            cmd = f'DISPLAY={cfg.DISPLAY_NUM} vlc --fullscreen "{safe_url}"'
            
            subprocess.Popen(['/bin/bash', '-c', cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(4)
            
            if subprocess.run(['pgrep', '-f', 'vlc'], capture_output=True).returncode == 0:
                await update.message.reply_text(f"✅ {CAMERA_NAMES.get(camera_name, camera_name)} запущена")
            else:
                await update.message.reply_text("❌ VLC не запустился (проверьте графическую сессию)")
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка: {str(e)[:100]}")
    return handler

def main():
    logging.info("🚀 Запуск Demonstrator Bot")
    logging.info(f"DISPLAY={cfg.DISPLAY_NUM}")
    logging.info(f"Токен: {'✓' if ':' in cfg.BOT_TOKEN and ' ' not in cfg.BOT_TOKEN else '✗ НЕКОРРЕКТНЫЙ'}")
    
    app = Application.builder().token(cfg.BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("kiosk", kiosk))
    app.add_handler(CommandHandler("stop", stop))
    
    for name, url in CAMERAS.items():
        app.add_handler(CommandHandler(name, create_camera_handler(name, url)))
        logging.info(f"Зарегистрирована команда /{name}")
    
    logging.info("✅ Бот запущен")
    app.run_polling()

if __name__ == "__main__":
    main()
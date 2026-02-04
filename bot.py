#!/usr/bin/env python3
"""
Demonstrator - Telegram Bot для управления видеорегистратором и камерами
Версия с кнопочной клавиатурой и безопасной системой регистрации
"""
import subprocess
import logging
import time
import os
import sys
import json
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

# Путь к файлу с авторизованным пользователем
AUTHORIZED_USER_FILE = "/opt/DEMONSTRATOR/authorized_user.id"

# Импорт конфигурации
try:
    import config as cfg
except ImportError as e:
    print(f"❌ Ошибка: {e}", file=sys.stderr)
    print("Создайте config.py с необходимыми переменными", file=sys.stderr)
    sys.exit(1)

# Проверка токена
if " " in cfg.BOT_TOKEN or cfg.BOT_TOKEN == "BOT_TOKEN":
    print("❌ ОШИБКА: Некорректный BOT_TOKEN в config.py", file=sys.stderr)
    print(f"   Текущее значение: '{cfg.BOT_TOKEN}'", file=sys.stderr)
    sys.exit(1)

# Настройка логирования
logging.basicConfig(
    format=cfg.LOGGING["format"],
    level=getattr(logging, cfg.LOGGING["level"]),
    handlers=[logging.StreamHandler()]
)

# Камеры (адаптировано под ваши ссылки из загруженного файла)
CAMERAS = {
    "cam1": "rtsp://subaccount:SubX30673P@10.165.255.207:554/cam/realmonitor?channel=1&subtype=0",
    "cam2": "rtsp://subaccount:SubX30673P@10.165.255.205:554/cam/realmonitor?channel=1&subtype=0",
    "cam3": "rtsp://subaccount:SubQ30673B@10.165.255.203:554/cam/realmonitor?channel=1&subtype=0",
    "cam4": "rtsp://subaccount:SubQ30673B@10.165.255.201:554/cam/realmonitor?channel=1&subtype=0",
}

CAMERA_NAMES = {
    "cam1": "313",
    "cam2": "304",
    "cam3": "302",
    "cam4": "114",
}

def get_authorized_user():
    """Получить данные авторизованного пользователя из файла"""
    try:
        if os.path.exists(AUTHORIZED_USER_FILE):
            with open(AUTHORIZED_USER_FILE, 'r') as f:
                return json.load(f)
    except Exception as e:
        logging.warning(f"Ошибка чтения файла авторизации: {e}")
    return None

def set_authorized_user(user_id, username=""):
    """Сохранить авторизованного пользователя"""
    try:
        os.makedirs(os.path.dirname(AUTHORIZED_USER_FILE), exist_ok=True)
        with open(AUTHORIZED_USER_FILE, 'w') as f:
            json.dump({
                'user_id': user_id,
                'username': username,
                'timestamp': time.time()
            }, f)
        logging.info(f"Авторизован пользователь: {username} (ID: {user_id})")
        return True
    except Exception as e:
        logging.error(f"Ошибка сохранения файла авторизации: {e}")
        return False

def clear_authorized_user():
    """Удалить файл авторизации"""
    try:
        if os.path.exists(AUTHORIZED_USER_FILE):
            os.remove(AUTHORIZED_USER_FILE)
            logging.info("Файл авторизации удалён — доступ открыт всем")
            return True
    except Exception as e:
        logging.error(f"Ошибка удаления файла авторизации: {e}")
    return False

def is_user_authorized(user_id):
    """Проверить, авторизован ли пользователь"""
    # Приоритет: явно заданный пользователь в конфиге
    if cfg.ALLOWED_USER_ID != 0:
        return user_id == cfg.ALLOWED_USER_ID
    
    # Проверка по файлу регистрации
    auth_data = get_authorized_user()
    if auth_data:
        return user_id == auth_data['user_id']
    
    # Если нет ограничений — разрешаем всем
    return True

def get_main_keyboard(user_id):
    """Создать клавиатуру с учётом прав пользователя"""
    auth_data = get_authorized_user()
    is_authorized = is_user_authorized(user_id)
    
    # Определяем, показывать ли кнопку "Удалить регистрацию"
    show_unregister = auth_data and user_id == auth_data['user_id']
    
    # Формируем клавиатуру
    keyboard = [
        [KeyboardButton("Регистратор"), KeyboardButton("Стоп")],
        [KeyboardButton("313"), KeyboardButton("304"), KeyboardButton("302"), KeyboardButton("114")],
    ]
    
    # Добавляем кнопку регистрации/удаления в зависимости от статуса
    if show_unregister:
        keyboard.append([KeyboardButton("Удалить регистрацию")])
    elif not auth_data:  # Регистрация доступна только если никто не зарегистрирован
        keyboard.append([KeyboardButton("Регистрация")])
    
    # Если пользователь не авторизован и есть зарегистрированный пользователь — показываем только сообщение
    if not is_authorized and auth_data:
        return ReplyKeyboardMarkup(
            [[KeyboardButton("ℹ️ Информация")]],
            resize_keyboard=True,
            one_time_keyboard=True
        )
    
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user_id = update.effective_user.id
    username = update.effective_user.username or update.effective_user.first_name
    
    auth_data = get_authorized_user()
    
    # Если пользователь не авторизован и есть зарегистрированный пользователь
    if not is_user_authorized(user_id) and auth_data:
        reg_user = auth_data.get('username', f"ID {auth_data['user_id']}")
        await update.message.reply_text(
            f"🔒 Доступ к боту ограничен.\n"
            f"Авторизован пользователь: {reg_user}\n\n"
            f"Для получения доступа обратитесь к владельцу бота.",
            reply_markup=get_main_keyboard(user_id)
        )
        return
    
    # Приветствие
    welcome_text = (
        "✅ *Demonstrator* готов к работе\n\n"
        "📺 *Регистратор* — видео с основного регистратора\n"
        "📹 *313/304/302/114* — прямые потоки с камер\n"
        "⏹ *Стоп* — остановить всё воспроизведение"
    )
    
    # Информация о регистрации
    if auth_data:
        reg_user = auth_data.get('username', f"ID {auth_data['user_id']}")
        welcome_text += f"\n\n🔒 Бот доступен только: {reg_user}"
        if user_id == auth_data['user_id']:
            welcome_text += "\n\nℹ️ Нажмите «Удалить регистрацию», чтобы открыть доступ всем."
    else:
        welcome_text += "\n\n🔓 Бот доступен всем пользователям"
        welcome_text += "\n\nℹ️ Нажмите «Регистрация», чтобы стать единственным пользователем."
    
    await update.message.reply_text(
        welcome_text,
        parse_mode="Markdown",
        reply_markup=get_main_keyboard(user_id)
    )
    logging.info(f"Пользователь {username} (ID: {user_id}) открыл бота")

async def handle_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатий на кнопки"""
    user_id = update.effective_user.id
    username = update.effective_user.username or update.effective_user.first_name
    text = update.message.text.strip()
    
    auth_data = get_authorized_user()
    
    # Обработка кнопки "Регистрация" — доступна ТОЛЬКО если никто не зарегистрирован
    if text == "Регистрация":
        if auth_data:
            # Уже есть зарегистрированный пользователь
            reg_user = auth_data.get('username', f"ID {auth_data['user_id']}")
            await update.message.reply_text(
                f"❌ Регистрация невозможна.\n"
                f"Бот уже привязан к пользователю: {reg_user}\n\n"
                f"Только этот пользователь может удалить регистрацию.",
                reply_markup=get_main_keyboard(user_id)
            )
            return
        
        # Регистрируем текущего пользователя
        if set_authorized_user(user_id, username):
            await update.message.reply_text(
                "✅ Вы успешно зарегистрированы как единственный пользователь бота!\n"
                "Теперь только вы можете управлять этим ботом.",
                reply_markup=get_main_keyboard(user_id)
            )
            logging.info(f"Пользователь {username} (ID: {user_id}) зарегистрировался")
        else:
            await update.message.reply_text(
                "❌ Ошибка регистрации. Проверьте права на запись в /opt/DEMONSTRATOR/",
                reply_markup=get_main_keyboard(user_id)
            )
        return
    
    # Обработка кнопки "Удалить регистрацию" — доступна ТОЛЬКО зарегистрированному пользователю
    if text == "Удалить регистрацию":
        if not auth_data:
            await update.message.reply_text(
                "ℹ️ Регистрация не требуется — бот доступен всем пользователям.",
                reply_markup=get_main_keyboard(user_id)
            )
            return
        
        if user_id != auth_data['user_id']:
            # Попытка удалить регистрацию неавторизованным пользователем
            reg_user = auth_data.get('username', f"ID {auth_data['user_id']}")
            await update.message.reply_text(
                "❌ У вас нет прав на удаление регистрации.\n"
                f"Только пользователь {reg_user} может удалить регистрацию.",
                reply_markup=get_main_keyboard(user_id)
            )
            logging.warning(f"Пользователь {username} (ID: {user_id}) попытался удалить регистрацию чужого пользователя (ID: {auth_data['user_id']})")
            return
        
        # Удаляем регистрацию
        if clear_authorized_user():
            await update.message.reply_text(
                "✅ Регистрация удалена.\n"
                "Теперь ботом могут пользоваться все пользователи.",
                reply_markup=get_main_keyboard(user_id)
            )
            logging.info(f"Пользователь {username} (ID: {user_id}) удалил регистрацию")
        else:
            await update.message.reply_text(
                "❌ Ошибка удаления регистрации.",
                reply_markup=get_main_keyboard(user_id)
            )
        return
    
    # Обработка кнопки "ℹ️ Информация" для неавторизованных пользователей
    if text == "ℹ️ Информация":
        if auth_data:
            reg_user = auth_data.get('username', f"ID {auth_data['user_id']}")
            await update.message.reply_text(
                f"🔒 Доступ к боту ограничен пользователем:\n{reg_user}\n\n"
                f"Для получения доступа обратитесь к владельцу бота."
            )
        else:
            await update.message.reply_text(
                "🔓 Бот доступен всем пользователям.\n"
                "Нажмите /start для получения клавиатуры управления."
            )
        return
    
    # Проверка авторизации для всех остальных действий
    if not is_user_authorized(user_id):
        if auth_data:
            reg_user = auth_data.get('username', f"ID {auth_data['user_id']}")
            await update.message.reply_text(
                f"❌ Доступ запрещён.\n"
                f"Бот привязан к пользователю: {reg_user}",
                reply_markup=get_main_keyboard(user_id)
            )
        else:
            await update.message.reply_text(
                "❌ Доступ запрещён. Нажмите /start для авторизации.",
                reply_markup=get_main_keyboard(user_id)
            )
        return
    
    # Обработка остальных кнопок (только для авторизованных)
    if text == "Регистратор":
        await kiosk_action(update, context)
        return
    
    if text == "Стоп":
        await stop_action(update, context)
        return
    
    # Обработка кнопок камер
    camera_map = {"313": "cam1", "304": "cam2", "302": "cam3", "114": "cam4"}
    if text in camera_map:
        camera_name = camera_map[text]
        await camera_action(update, context, camera_name, CAMERAS[camera_name])
        return
    
    # Неизвестная команда
    await update.message.reply_text(
        "❓ Неизвестная команда. Используйте кнопки для управления.",
        reply_markup=get_main_keyboard(user_id)
    )

async def kiosk_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Запуск видеопотока с регистратора"""
    try:
        await update.message.reply_text("🔄 Запуск видеопотока с регистратора...")
        
        # Очистка перед запуском
        subprocess.run(['pkill', '-9', '-f', 'chromium-browser'], timeout=2, capture_output=True)
        time.sleep(0.3)
        subprocess.run(['rm', '-rf', cfg.KIOSK_PROFILE], capture_output=True)
        time.sleep(0.3)
        
        # Запуск Chromium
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
        await update.message.reply_text(f"✅ Видео запущено: {cfg.KIOSK_URL}")
        logging.info(f"Регистратор запущен пользователем {update.effective_user.id}")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка запуска: {str(e)[:100]}")

async def stop_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Остановка всего видео"""
    try:
        subprocess.run(['pkill', '-9', '-f', 'chromium-browser'], timeout=2, capture_output=True)
        subprocess.run(['pkill', '-9', '-f', 'vlc'], timeout=2, capture_output=True)
        subprocess.run(['rm', '-rf', cfg.KIOSK_PROFILE], capture_output=True)
        await update.message.reply_text("⏹️ Всё видео остановлено")
        logging.info(f"Всё видео остановлено пользователем {update.effective_user.id}")
    except Exception as e:
        await update.message.reply_text(f"⚠️ {str(e)}")

async def camera_action(update: Update, context: ContextTypes.DEFAULT_TYPE, camera_name, camera_url):
    """Запуск камеры через VLC"""
    try:
        # Останавливаем предыдущие экземпляры VLC
        subprocess.run(['pkill', '-9', '-f', 'vlc'], timeout=2, capture_output=True)
        time.sleep(0.5)
        
        ru_name = CAMERA_NAMES.get(camera_name, camera_name)
        await update.message.reply_text(f"🎥 Запуск камеры {ru_name}...")
        logging.info(f"Запуск камеры {camera_name}: {camera_url}")
        
        # Экранирование & для оболочки
        safe_url = camera_url.replace('&', '\\&')
        
        # Запуск VLC (точная копия рабочей SSH-команды)
        cmd = f'DISPLAY={cfg.DISPLAY_NUM} vlc --fullscreen --no-video-title-show --rtsp-tcp "{safe_url}"'
        
        subprocess.Popen(['/bin/bash', '-c', cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(4)
        
        # Проверка запуска
        if subprocess.run(['pgrep', '-f', 'vlc'], capture_output=True).returncode == 0:
            ip_address = camera_url.split('@')[1].split(':')[0] if '@' in camera_url else "неизвестен"
            await update.message.reply_text(f"✅ Камера {ru_name} запущена\nIP: {ip_address}")
            logging.info(f"Камера {camera_name} запущена")
        else:
            await update.message.reply_text("❌ VLC не запустился. Проверьте графическую сессию и доступность потока.")
            logging.error(f"VLC не запустился для камеры {camera_name}")
            
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка: {str(e)[:100]}")
        logging.exception(f"Исключение в камере {camera_name}:")

def main():
    """Основная функция запуска бота"""
    logging.info("="*60)
    logging.info("🚀 Запуск Demonstrator Bot с кнопочной клавиатурой")
    logging.info(f"DISPLAY={cfg.DISPLAY_NUM}")
    logging.info(f"Регистратор: {cfg.KIOSK_URL}")
    logging.info(f"Доступно камер: {len(CAMERAS)}")
    
    # Проверка файла авторизации
    auth_data = get_authorized_user()
    if auth_data:
        user_info = auth_data.get('username', f"ID {auth_data['user_id']}")
        logging.info(f"🔒 Режим: только авторизованный пользователь ({user_info})")
    else:
        logging.info("🔓 Режим: доступ всем пользователям")
    logging.info("="*60)
    
    app = Application.builder().token(cfg.BOT_TOKEN).build()
    
    # Обработчики
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_button))
    
    logging.info("✅ Бот запущен. Отправьте /start для получения клавиатуры")
    app.run_polling()

if __name__ == "__main__":
    main()
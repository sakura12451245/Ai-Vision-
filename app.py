"""Сервер: отдаёт страницу и принимает фото."""
import hmac
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, abort, jsonify, request, send_file

from ai import ask_ai

load_dotenv()
app = Flask(__name__, static_folder=None)
BASE = Path(__file__).resolve().parent  # папка, где лежит app.py
app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024  # фото не больше 6 МБ


def send_page_file(folder, name):
    """Ищет файл страницы, даже если папка или регистр букв отличаются."""
    normal = BASE / folder / name
    if normal.is_file():
        return send_file(normal)
    for path in sorted(BASE.rglob("*")):
        hidden = any(part.startswith(".") for part in path.relative_to(BASE).parts)
        if not hidden and path.is_file() and path.name.lower() == name:
            return send_file(path)
    app.logger.error("Нет файла %s. В проекте есть: %s", name,
                     [p.name for p in BASE.iterdir()])
    abort(404, f"Файл {name} не загружен в репозиторий.")


@app.get("/")
def index():
    return send_page_file("templates", "index.html")


@app.get("/static/<name>")
def static_file(name):
    if name not in ("style.css", "app.js"):  # другие файлы наружу не отдаём
        abort(404)
    return send_page_file("static", name)


@app.post("/analyze")
def analyze():
    # Пароль нужен, чтобы чужие люди не тратили твои деньги на API
    password = os.getenv("APP_PASSWORD", "")
    given = request.form.get("password", "")
    if not password or not hmac.compare_digest(given.encode(), password.encode()):
        return jsonify(error="Неверный пароль."), 401

    photo = request.files.get("photo")
    data = photo.read() if photo else b""
    if not data.startswith(b"\xff\xd8"):  # так начинается любой JPEG
        return jsonify(error="Не получилось прочитать фото. Выбери другое."), 400

    try:
        with_price = request.form.get("mode") == "price"
        return jsonify(ask_ai(data, with_price))
    except Exception:
        app.logger.exception("Ошибка ИИ")  # подробности видны в логах Render
        return jsonify(error="ИИ не ответил. Проверь ключ, баланс и логи сервера."), 502


@app.errorhandler(413)
def too_big(_):
    return jsonify(error="Фото слишком большое."), 413

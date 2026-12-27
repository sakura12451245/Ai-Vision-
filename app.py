"""Сервер: отдаёт страницу и принимает фото."""
import hmac
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from ai import ask_ai

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024  # фото не больше 6 МБ


@app.get("/")
def index():
    return render_template("index.html")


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

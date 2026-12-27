"""Всё общение с ИИ."""
import base64
import os

from openai import OpenAI

DESCRIBE = ("Отвечай по-русски, простым текстом без Markdown. Что на фото? Назови предмет, "
            "бренд и модель, если их можно определить, по каким признакам ты это понял, "
            "и особенности. Если не уверен, так и скажи. Ничего не выдумывай.")
PRICE = ("Отвечай по-русски, простым текстом без Markdown. Определи главный предмет на фото "
         "и найди в интернете актуальные цены на него или похожие. Дай примерный диапазон "
         "в рублях, отдельно новый и б/у, если нашлись данные. Объясни, на чём основана "
         "оценка: какие предложения найдены, насколько они совпадают с предметом и что "
         "влияет на цену. Цены объявлений не равны ценам продаж. Если данных мало, "
         "скажи это и не называй цифр.")


def ask_ai(jpg_bytes, with_price):
    image = base64.b64encode(jpg_bytes).decode()
    options = {"tools": [{"type": "web_search"}]} if with_price else {}
    response = OpenAI(timeout=100).responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-5.6"),
        input=[{"role": "user", "content": [
            {"type": "input_text", "text": PRICE if with_price else DESCRIBE},
            {"type": "input_image", "image_url": f"data:image/jpeg;base64,{image}"},
        ]}],
        **options,
    )
    # Собираем ссылки на источники, которыми пользовался ИИ
    sources = {}
    for item in response.output:
        if item.type == "message":
            for part in item.content:
                for note in getattr(part, "annotations", None) or []:
                    if note.type == "url_citation":
                        sources[note.url] = note.title or note.url
    return {"text": response.output_text,
            "sources": [{"url": u, "title": t} for u, t in sources.items()]}

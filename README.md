# AI Vision Web

## Проверка на компьютере (Windows)
    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
Создай .env по образцу env.example.txt, заполни ключ и пароль.
    .venv\Scripts\python -m flask --app app run
Открой http://127.0.0.1:5000

## Размещение на Render
1. Создай на github.com приватный репозиторий и загрузи файлы этой папки
   (Add file -> Upload files), вместе с папками static и templates. Файл .env не загружай.
2. На render.com: New -> Blueprint -> выбери репозиторий.
3. Введи OPENAI_API_KEY и APP_PASSWORD (длинный, не угадываемый).
4. Открой в Safari ссылку вида https://....onrender.com
5. Поделиться -> "На экран Домой", чтобы запускать как приложение.

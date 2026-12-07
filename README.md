# SE Pixel Battle

Flask-приложение, объединяющее личную страницу-портфолио и совместный пиксельный холст. Пользователь входит через Яндекс, получает ограниченный запас «зарядов» и закрашивает клетки на общем холсте 45×45. Заряды восстанавливаются со временем, а на странице `/magic` отображаются онлайн, лидеры по захваченным пикселям и лента последних ходов.

## Возможности

- портфолио-страница с темами и переключением языка;
- авторизация через Yandex OAuth 2.0;
- общий пиксельный холст 45×45;
- 15 зарядов на пользователя, восстановление 1 заряда каждые 1.5 секунды;
- топ-5 игроков по количеству закрашенных клеток;
- лента событий: кто и какую клетку закрасил или отбил;
- счётчик пользователей онлайн;
- светлая и тёмная темы;
- экспорт текущего холста в PNG;
- адаптивная вёрстка и отдельная favicon для `/magic`.

## Стек

- Python 3.9+
- Flask 3.1
- SQLite
- SQLAlchemy 2.x ORM
- requests
- python-dotenv
- Vanilla JavaScript
- Tailwind CSS (CDN) для страницы портфолио

## Структура проекта

```text
SE-Pixel-Battle/
├── app.py              # фабрика приложения, blueprint'ы, обработчики ошибок
├── config.py           # конфигурация из переменных окружения
├── db.py               # engine, сессии, миграции и жизненный цикл БД
├── models.py           # ORM-модели User, Pixel, Event
├── services.py         # пользователи, заряды, холст, события
├── security.py         # CSRF и login_required
├── auth.py             # Yandex OAuth: login / callback / logout
├── main.py             # главная страница и /magic
├── board.py            # API холста и покраски
├── requirements.txt
├── .env.example
├── instance/
│   └── place.db        # рабочая БД, не коммитится
├── templates/
│   ├── index.html
│   ├── magic.html
│   └── error.html
└── static/
    ├── css/
    ├── fonts/
    ├── images/
    └── js/
```

## Быстрый старт

### 1. Клонирование и зависимости

```powershell
git clone https://github.com/AndyBarnv/SE-Pixel-Battle.git
cd SE-Pixel-Battle
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Для Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Настройка окружения

Создайте `.env` на основе шаблона:

```powershell
Copy-Item .env.example .env
```

Сгенерируйте `SECRET_KEY`:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Полученное значение запишите в `.env`. Файл `.env` уже добавлен в `.gitignore` и не должен попадать в репозиторий.

### 3. Yandex OAuth

Создайте приложение в [Яндекс OAuth](https://oauth.yandex.ru/) и укажите redirect URI:

```text
http://127.0.0.1:5000/callback
```

Для локального запуска в `.env` должны быть заполнены:

```dotenv
YANDEX_CLIENT_ID=...
YANDEX_CLIENT_SECRET=...
YANDEX_REDIRECT_URI=http://127.0.0.1:5000/callback
```

Redirect URI в настройках приложения и в `.env` должен совпадать символ в символ.

### 4. Запуск

```powershell
python app.py
```

Или через Flask CLI:

```powershell
flask --app app run
```

Приложение будет доступно по адресу:

```text
http://127.0.0.1:5000
```

## Переменные окружения

| Переменная | Обязательна | Назначение | По умолчанию |
| --- | --- | --- | --- |
| `SECRET_KEY` | Да, для production | Подпись Flask-сессий | Временный dev-ключ |
| `YANDEX_CLIENT_ID` | Да, для входа | Client ID приложения Яндекс | — |
| `YANDEX_CLIENT_SECRET` | Да, для входа | Client Secret приложения Яндекс | — |
| `YANDEX_REDIRECT_URI` | Да, для входа | Redirect URI для OAuth | `http://127.0.0.1:5000/callback` |
| `DATABASE_PATH` | Нет | Путь к SQLite-базе | `instance/place.db` |
| `FLASK_DEBUG` | Нет | Режим отладки Flask (`1` / `0`) | `0` |
| `SESSION_COOKIE_SECURE` | Нет | Передавать cookie только по HTTPS (`1` / `0`) | `0` |

## База данных

Приложение использует SQLite. По умолчанию база создаётся в `instance/place.db`.

- Схема создаётся автоматически при старте.
- Недостающие колонки добавляются через неразрушающие миграции `ALTER TABLE`.
- При первом запуске старый `place.db` из корня проекта копируется в `instance/place.db`, если целевой базы ещё нет.
- Используются таблицы `users`, `pixels` и `events`.
- Рабочая база и каталог `instance/` не коммитятся.

## Маршруты

| Метод | Маршрут | Доступ | Описание |
| --- | --- | --- | --- |
| `GET` | `/` | Публичный | Страница-портфолио |
| `GET` | `/magic` | Авторизация | Пиксельный холст |
| `GET` | `/login` | Публичный | Начало Yandex OAuth |
| `GET` | `/callback` | Публичный | Callback Yandex OAuth |
| `POST` | `/logout` | CSRF | Выход из аккаунта |
| `GET` | `/api/board` | Авторизация | Состояние холста, заряды, лидеры, события |
| `POST` | `/api/paint` | Авторизация + CSRF | Закрашивание клетки |

### POST `/api/paint`

Заголовки:

```http
Content-Type: application/json
X-CSRF-Token: <токен из meta name="csrf-token">
```

Тело запроса:

```json
{
  "x": 12,
  "y": 7,
  "color": "#ff4500"
}
```

Успешный ответ:

```json
{
  "status": "ok",
  "author": "Andrew",
  "charges": 14.0
}
```

Ошибки:

- `400` — некорректный JSON, координаты или цвет;
- `401` — пользователь не авторизован;
- `429` — заряды закончились. В ответе есть заголовок `Retry-After`.

## Правила холста

- Размер холста: `45 × 45`.
- Максимум зарядов: `15`.
- Один заряд тратится на одну покраску.
- Восстановление: `1` заряд каждые `1.5` секунды.
- Повторная покраска клетки тем же цветом на клиенте не отправляется.
- ПКМ по клетке копирует её цвет в палитру.

## Безопасность

- Секреты хранятся только в `.env`.
- OAuth защищён параметром `state`.
- Для `POST /api/paint` и `POST /logout` проверяется CSRF-токен.
- Координаты и HEX-цвет валидируются на сервере.
- HTML-ответы и API отдаются с `Cache-Control: no-store`.
- Установлены базовые security-заголовки: `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`.

Если секрет когда-либо попадал в репозиторий или переписку, его нужно перевыпустить в Яндекс OAuth и заменить в `.env`.

## Деплой

Для production не используйте встроенный сервер Flask.

1. Установите WSGI-сервер, например Waitress или Gunicorn.
2. Отключите debug:
   ```dotenv
   FLASK_DEBUG=0
   SESSION_COOKIE_SECURE=1
   ```
3. Работайте только через HTTPS.
4. Убедитесь, что каталог `instance/` доступен для записи.
5. Для SQLite используйте один процесс приложения или небольшое число потоков. При росте нагрузки рассмотрите переход на PostgreSQL.

Пример для Waitress:

```powershell
pip install waitress
waitress-serve --call --listen=127.0.0.1:8000 app:create_app
```

## Ассеты

- Стили и скрипты страницы портфолио: `static/css/style.css`, `static/js/main.js`.
- Стили и скрипты холста: `static/css/magic.css`, `static/js/magic.js`.
- Изображения сгруппированы по каталогам `books`, `music`, `icons`, `svg`.
- Шрифт `Soledago` подключён через `@font-face`. Перед публичным деплоем проверьте условия его лицензии.

## Лицензия

Проект распространяется по лицензии MIT. Подробности — в файле [LICENSE](LICENSE).

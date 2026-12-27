# Интернет-магазин антиквариата

Курсовая работа по Django, вариант 20, на оценку «4».

Коллекционер смотрит каталог, выбирает предмет и отправляет ценовое
предложение. Менеджер ведёт каталог в админке.

## Запуск

Версии: Python 3.11, Django 5.2.20, DRF 3.18.3, остальные в `requirements.txt`.
Команды для PowerShell, выполнять в папке проекта:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py load_demo
.venv\Scripts\python manage.py runserver
```

Каталог: http://127.0.0.1:8000/api/items/

`load_demo` загружает 4 эпохи и 17 предметов из `catalog/fixtures/demo.json`,
создаёт пользователей и 4 предложения.

## Пользователи

Пароль у всех `Antik-2026`, он только для учебной базы.

| Логин | Кто это |
|---|---|
| anna, boris | коллекционеры |
| manager | менеджер: каталог в админке, просмотр предложений |
| admin | администратор |

Вход в API: http://127.0.0.1:8000/api-auth/login/

Вход в админку: http://127.0.0.1:8000/admin/

## Примеры запросов

Войдите как `anna`, откройте http://127.0.0.1:8000/api/offers/ и отправьте
JSON через вкладку «Raw data» внизу страницы.

Успешный запрос, ответ `201 Created`:

```
POST /api/offers/
{"item": 7, "amount": "15000.00"}
```

Ошибка бизнес-правила, ответ `400 Bad Request`:

```
POST /api/offers/
{"item": 7, "amount": "14999.99"}
```

```json
{"amount": ["Предложение должно быть не ниже 15000.00 ₽."]}
```

## Что ещё проверить

| Что | Запрос |
|---|---|
| Карточка предмета | `GET /api/items/7/` |
| Вторая страница | `GET /api/items/?page=2` |
| Фильтры | `?era=2`, `?certified=true`, `?year_max=1900`, `?price_max=20000`, `?sold=false` |
| Два фильтра вместе | `GET /api/items/?era=2&certified=true` |
| Поиск | `GET /api/items/?search=ваза` |
| Предметы с сертификатом | `GET /api/items/certified/` |
| Предложение по предмету | `POST /api/items/7/create-offers/` с `{"amount": "16000.00"}` |
| Проданный предмет, ответ 400 | `POST /api/offers/` с `{"item": 3, "amount": "130000.00"}` |
| Удалить своё предложение | `DELETE /api/offers/1/` под `anna` |

Адрес `create-offers` принимает только POST. При открытии в браузере он
покажет 405, форма для отправки JSON будет ниже на той же странице.

Нулевая минимальная цена, ответ 400, проверяется под `manager`:

```
POST /api/items/
{"title": "Монета", "era": 1, "min_offer": "0.00", "year": 1750}
```

В админке под `manager`: измените цену предмета и нажмите «История», чтобы
увидеть старое и новое значения. Кнопка «Экспорт» скачивает Excel.

Запросы с Q-объектами: `.venv\Scripts\python manage.py show_q`

## Тесты

```powershell
.venv\Scripts\python manage.py test
```

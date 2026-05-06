#  Digital Library System — MongoDB Demo

Конзолна програма на **Python + MongoDB**, която демонстрира:
- **References** (ръчен join между колекции)
- **Aggregation** ($lookup, $group, $match, $sort, Full-text search)
- **Indexing** (single-field, compound, unique, text)

---

# Структура на проекта

```
digital_library/
│
├── library.py          - главна програма
├── requirements.txt    - зависимости
├── docker-compose.yml  - алтернативно стартиране на MongoDB чрез Docker
└── .vscode/
    ├── launch.json     - Run/Debug конфигурация
    └── settings.json   - VS Code настройки
```

---

# Схема на базата данни

```
authors          books                  members
──────────       ──────────────         ───────────
_id  ◄───────── author_id  (Ref)       _id  ◄──────
name             title                  name        │
nationality      isbn                   email       │
born             year                               │
                 pages                  loans       │
                 copies        ─────── ──────────   │
                 description   │       _id          │
                               │       book_id ─────
                               │       member_id ───
                               │       loaned_at
                               └───    due_date
                                       returned_at
```

---

##  Инсталация и стартиране

### 1. MongoDB — два варианта

# Вариант A: Локална инсталация
- Свалете от https://www.mongodb.com/try/download/community
- Стартирайте: `mongod`

### 2. Python среда
```bash
# Създайте виртуална среда
python -m venv venv

# Активирайте (Windows)
venv\Scripts\activate

# Инсталирайте зависимостите
pip install -r requirements.txt
```

### 3. Стартиране във VS Code
- Отворете папката: `File → Open Folder`
- Изберете Python интерпретатора от venv
- Натиснете **F5** или изберете `Digital Library` от Run панела

**Или от терминал:**
```bash
python library.py
```

---

## Меню на програмата

| Опция | Функция |
|-------|---------|
| 1 | Зарежда начални данни: 18 книги, 10 автори, 5 членове, 16 заемания |
| 2 | Демо: References — активни заемания с manual join |
| 3 | Демо: Aggregation — 5 pipeline-а, включително просрочени заемания |
| 4 | Демо: Indexing — списък + explain() |
| 5 | Заеми книга (по email + ISBN) |
| 6 | Върни книга (по email + ISBN) |
| 7 | Добави нова книга по име на автор |
| 8 | Покажи всички книги |
| 9 | Покажи всички автори |
| 10 | Добави автор |
| 11 | Премахни книга по ISBN |
| 12 | Покажи данните за конкретна книга по ISBN или заглавие |

---

## Основни функции

- Авторите се идентифицират по име
- При добавяне на книга се въвежда име на автора
- Seed данните включват активни и върнати заемания, включително просрочени активни книги.
- Премахването на книга отказва изтриване, ако книгата има активно заемане.
- Показването на книга изписва библиографски данни, налични копия и активни заемания.

---

## MongoDB концепции в кода

### References
```python
# books.author_id → authors._id
book = db.books.find_one({"isbn": "..."})
author = db.authors.find_one({"_id": book["author_id"]})  # manual join
```

### Aggregation — $lookup (JOIN)
```python
pipeline = [
    {"$lookup": {
        "from": "authors",
        "localField": "author_id",
        "foreignField": "_id",
        "as": "author"
    }},
    {"$unwind": "$author"},
    {"$group": {"_id": "$author.name", "total": {"$sum": 1}}},
    {"$sort": {"total": -1}},
]
```

### Indexing
```python
db.authors.create_index([("name", 1)], unique=True,
                        name="idx_author_name")      # unique author name
db.books.create_index([("genre", 1), ("year", -1)],
                       name="idx_book_genre_year")   # compound
db.books.create_index([("isbn", 1)], unique=True)    # unique
db.books.create_index([("title", "text"),
                       ("description", "text")],     # full-text
                       name="idx_book_text")
```

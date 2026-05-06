"""
Digital Library System - MongoDB
Демонстрира: References, Aggregation, Indexing
"""

from pymongo import MongoClient, ASCENDING, DESCENDING, TEXT
from pymongo.errors import ConnectionFailure, DuplicateKeyError, OperationFailure
from bson import ObjectId
from datetime import UTC, datetime, timedelta
import random


def utc_now():
    return datetime.now(UTC).replace(tzinfo=None)


#  CONNECTION
def get_db():
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000)
    client.admin.command("ping")          # raises ConnectionFailure if down
    return client["digital_library"]


#  INDEXES  (демонстрация на Indexing)
def create_indexes(db):
    # Authors
    for index_name in ["idx_author_email", "idx_author_name"]:
        try:
            db.authors.drop_index(index_name)
        except OperationFailure:
            pass
    db.authors.create_index([("name", ASCENDING)], unique=True, name="idx_author_name")

    # Books
    db.books.create_index([("isbn", ASCENDING)], unique=True, name="idx_book_isbn")
    db.books.create_index([("author_id", ASCENDING)], name="idx_book_author")
    db.books.create_index([("genre", ASCENDING), ("year", DESCENDING)], name="idx_book_genre_year")
    db.books.create_index([("title", TEXT), ("description", TEXT)], name="idx_book_text")

    # Members
    db.members.create_index([("email", ASCENDING)], unique=True, name="idx_member_email")

    # Loans  (Reference: member_id → members, book_id → books)
    db.loans.create_index([("book_id", ASCENDING), ("returned_at", ASCENDING)], name="idx_loan_book")
    db.loans.create_index([("member_id", ASCENDING)], name="idx_loan_member")
    db.loans.create_index([("due_date", ASCENDING)], name="idx_loan_due")

    print(" Индексите са създадени.")


#  SEED DATA
def seed_data(db):
    db.authors.drop()
    db.books.drop()
    db.members.drop()
    db.loans.drop()

    # --- Authors ---
    authors_data = [
        {"name": "Иван Вазов",        "nationality": "Bulgarian", "born": 1850},
        {"name": "Алеко Константинов", "nationality": "Bulgarian", "born": 1863},
        {"name": "Елин Пелин",         "nationality": "Bulgarian", "born": 1877},
        {"name": "Йордан Йовков",      "nationality": "Bulgarian", "born": 1880},
        {"name": "Христо Смирненски",  "nationality": "Bulgarian", "born": 1898},
        {"name": "Пейо Яворов",        "nationality": "Bulgarian", "born": 1878},
        {"name": "Пенчо Славейков",    "nationality": "Bulgarian", "born": 1866},
        {"name": "Димитър Димов",      "nationality": "Bulgarian", "born": 1909},
        {"name": "Димитър Талев",      "nationality": "Bulgarian", "born": 1898},
        {"name": "Никола Вапцаров",    "nationality": "Bulgarian", "born": 1909},
    ]
    author_ids = db.authors.insert_many(authors_data).inserted_ids

    # --- Books (author_id е Reference към authors._id) ---
    genres = ["Роман", "Поезия", "Разкази", "Пътепис", "Драма"]
    books_data = [
        {"title": "Под игото",          "isbn": "978-954-01-0001-1", "author_id": author_ids[0],
         "genre": "Роман",    "year": 1894, "pages": 512, "copies": 5,
         "description": "Класически роман за Априлското въстание"},
        {"title": "Епопея на забравените", "isbn": "978-954-01-0002-2", "author_id": author_ids[0],
         "genre": "Поезия",   "year": 1881, "pages": 128, "copies": 3,
         "description": "Цикъл оди за героите на България"},
        {"title": "Бай Ганьо",          "isbn": "978-954-01-0003-3", "author_id": author_ids[1],
         "genre": "Разкази",  "year": 1895, "pages": 256, "copies": 7,
         "description": "Сатирични разкази за Бай Ганьо Балкански"},
        {"title": "До Чикаго и назад",  "isbn": "978-954-01-0004-4", "author_id": author_ids[1],
         "genre": "Пътепис",  "year": 1893, "pages": 180, "copies": 2,
         "description": "Пътепис от Чикагското изложение"},
        {"title": "Гераците",           "isbn": "978-954-01-0005-5", "author_id": author_ids[2],
         "genre": "Разкази",  "year": 1911, "pages": 96,  "copies": 4,
         "description": "Разкази за живота в провинцията"},
        {"title": "Земя",               "isbn": "978-954-01-0006-6", "author_id": author_ids[2],
         "genre": "Роман",    "year": 1922, "pages": 320, "copies": 3,
         "description": "Роман за селския живот"},
        {"title": "Старопланински легенди", "isbn": "978-954-01-0007-7", "author_id": author_ids[3],
         "genre": "Разкази",  "year": 1927, "pages": 210, "copies": 6,
         "description": "Легенди от Балкана"},
        {"title": "Вечери в Антимовския хан", "isbn": "978-954-01-0008-8", "author_id": author_ids[3],
         "genre": "Разкази",  "year": 1928, "pages": 188, "copies": 4,
         "description": "Разкази от Добруджа"},
        {"title": "Да бъде ден!",       "isbn": "978-954-01-0009-9", "author_id": author_ids[4],
         "genre": "Поезия",   "year": 1922, "pages": 80,  "copies": 5,
         "description": "Революционна поезия"},
        {"title": "Зимни вечери",       "isbn": "978-954-01-0010-0", "author_id": author_ids[4],
         "genre": "Поезия",   "year": 1923, "pages": 64,  "copies": 3,
         "description": "Лирични стихотворения"},
        {"title": "Градушка",           "isbn": "978-954-01-0011-7", "author_id": author_ids[5],
         "genre": "Поезия",   "year": 1901, "pages": 48,  "copies": 3,
         "description": "Поема за човешката съдба и природната стихия"},
        {"title": "Хайдушки песни",     "isbn": "978-954-01-0012-4", "author_id": author_ids[5],
         "genre": "Поезия",   "year": 1903, "pages": 72,  "copies": 2,
         "description": "Стихотворения с бунтовен и лиричен тон"},
        {"title": "Кървава песен",      "isbn": "978-954-01-0013-1", "author_id": author_ids[6],
         "genre": "Поезия",   "year": 1911, "pages": 240, "copies": 2,
         "description": "Епическа поема за борбата и националната памет"},
        {"title": "Тютюн",              "isbn": "978-954-01-0014-8", "author_id": author_ids[7],
         "genre": "Роман",    "year": 1951, "pages": 520, "copies": 4,
         "description": "Роман за обществените промени и света на тютюневата индустрия"},
        {"title": "Осъдени души",       "isbn": "978-954-01-0015-5", "author_id": author_ids[7],
         "genre": "Роман",    "year": 1945, "pages": 360, "copies": 3,
         "description": "Роман за страст, вина и морален избор"},
        {"title": "Железният светилник", "isbn": "978-954-01-0016-2", "author_id": author_ids[8],
         "genre": "Роман",    "year": 1952, "pages": 430, "copies": 4,
         "description": "Роман за българското възраждане и семейната памет"},
        {"title": "Илинден",            "isbn": "978-954-01-0017-9", "author_id": author_ids[8],
         "genre": "Роман",    "year": 1953, "pages": 480, "copies": 3,
         "description": "Исторически роман за борбите в Македония"},
        {"title": "Моторни песни",      "isbn": "978-954-01-0018-6", "author_id": author_ids[9],
         "genre": "Поезия",   "year": 1940, "pages": 96,  "copies": 3,
         "description": "Стихосбирка за труда, машините и човешката надежда"},
    ]
    book_ids = db.books.insert_many(books_data).inserted_ids

    # --- Members ---
    members_data = [
        {"name": "Мария Иванова",  "email": "maria@example.com",  "joined": datetime(2022, 3, 15)},
        {"name": "Георги Петров",  "email": "georgi@example.com", "joined": datetime(2023, 1, 10)},
        {"name": "Елена Стоянова", "email": "elena@example.com",  "joined": datetime(2021, 7, 22)},
        {"name": "Димитър Колев",  "email": "dimitar@example.com","joined": datetime(2023, 6, 5)},
        {"name": "Анна Тодорова",  "email": "anna@example.com",   "joined": datetime(2020, 11, 3)},
    ]
    member_ids = db.members.insert_many(members_data).inserted_ids

    # --- Loans (References: member_id, book_id) ---
    now = utc_now()
    loans_data = []
    combos = [
        (member_ids[0], book_ids[0], -20, True),
        (member_ids[0], book_ids[2], -5,  False),
        (member_ids[1], book_ids[1], -30, True),
        (member_ids[1], book_ids[4], -3,  False),
        (member_ids[2], book_ids[6], -15, True),
        (member_ids[2], book_ids[3], -8,  False),
        (member_ids[3], book_ids[7], -10, True),
        (member_ids[4], book_ids[9], -2,  False),
        (member_ids[0], book_ids[5], -40, True),
        (member_ids[3], book_ids[8], -1,  False),
        (member_ids[4], book_ids[10], -25, False),  # overdue
        (member_ids[1], book_ids[11], -19, False),  # overdue
        (member_ids[2], book_ids[13], -35, True),
        (member_ids[0], book_ids[14], -31, False),  # overdue
        (member_ids[3], book_ids[15], -12, False),
        (member_ids[4], book_ids[17], -50, True),
    ]
    for member_id, book_id, days_ago, returned in combos:
        loan_date = now + timedelta(days=days_ago)
        due = loan_date + timedelta(days=14)
        loan = {
            "member_id": member_id,          # Reference → members
            "book_id":   book_id,            # Reference → books
            "loaned_at": loan_date,
            "due_date":  due,
            "returned_at": (due + timedelta(days=-2)) if returned else None,
        }
        loans_data.append(loan)

    db.loans.insert_many(loans_data)
    create_indexes(db)
    print(f" Данните са заредени: {len(authors_data)} автори, {len(books_data)} книги, "
          f"{len(members_data)} членове, {len(loans_data)} заемания.")


#  REFERENCES DEMO
def demo_references(db):
    print(" REFERENCES (Manual Join)")

    # Намери активните заемания → manual reference lookup
    active_loans = list(db.loans.find({"returned_at": None}))
    print(f"\n Активни заемания: {len(active_loans)}\n")

    for loan in active_loans:
        book   = db.books.find_one({"_id": loan["book_id"]})
        member = db.members.find_one({"_id": loan["member_id"]})
        overdue = "ПРОСРОЧЕНА" if loan["due_date"] < utc_now() else "+"
        print(f"  [{overdue}]  '{book['title']}' → {member['name']}  "
              f"(краен срок: {loan['due_date'].strftime('%d.%m.%Y')})")


#  AGGREGATION DEMO
def demo_aggregation(db):
    print(" AGGREGATION PIPELINES")

    # 1. Книги по жанр
    print("\n── 1. Брой книги по жанр ──")
    pipeline1 = [
        {"$group": {"_id": "$genre", "count": {"$sum": 1}, "avg_pages": {"$avg": "$pages"}}},
        {"$sort":  {"count": DESCENDING}},
        {"$project": {"_id": 0, "жанр": "$_id", "брой": "$count",
                       "средно_стр": {"$round": ["$avg_pages", 0]}}},
    ]
    for doc in db.books.aggregate(pipeline1):
        print(f"  {doc['жанр']:<20} {doc['брой']} книги  |  средно {doc['средно_стр']} стр.")

    # 2. Топ автори по брой заемания ($lookup = JOIN) ─
    print("\n── 2. Топ автори по брой заемания (lookup / join) ──")
    pipeline2 = [
        # join books → loans
        {"$lookup": {
            "from":         "loans",
            "localField":   "_id",
            "foreignField": "book_id",
            "as":           "loans",
        }},
        {"$addFields": {"loan_count": {"$size": "$loans"}}},
        # join books → authors
        {"$lookup": {
            "from":         "authors",
            "localField":   "author_id",
            "foreignField": "_id",
            "as":           "author",
        }},
        {"$unwind": "$author"},
        # group by author
        {"$group": {
            "_id":        "$author.name",
            "total_loans": {"$sum": "$loan_count"},
            "titles":     {"$push": "$title"},
        }},
        {"$sort": {"total_loans": DESCENDING}},
        {"$limit": 5},
    ]
    for doc in db.books.aggregate(pipeline2):
        print(f"  {doc['_id']:<25} → {doc['total_loans']} заем.  |  {', '.join(doc['titles'])}")

    # 3. Просрочени заемания с $lookup 
    print("\n── 3. Просрочени заемания ──")
    pipeline3 = [
        {"$match": {"returned_at": None, "due_date": {"$lt": utc_now()}}},
        {"$lookup": {"from": "books",   "localField": "book_id",   "foreignField": "_id", "as": "book"}},
        {"$lookup": {"from": "members", "localField": "member_id", "foreignField": "_id", "as": "member"}},
        {"$unwind": "$book"},
        {"$unwind": "$member"},
        {"$project": {
            "_id": 0,
            "книга":  "$book.title",
            "член":   "$member.name",
            "краен":  "$due_date",
            "закъснение": {
                "$dateDiff": {"startDate": "$due_date", "endDate": "$$NOW", "unit": "day"}
            },
        }},
        {"$sort": {"закъснение": DESCENDING}},
    ]
    for doc in db.loans.aggregate(pipeline3):
        print(f" '{doc['книга']}' — {doc['член']}  "
              f"({doc['закъснение']} дни закъснение, краен: {doc['краен'].strftime('%d.%m.%Y')})")

    # 4. Статистика на членовете 
    print("\n── 4. Статистика на членовете ──")
    pipeline4 = [
        {"$lookup": {"from": "loans", "localField": "_id", "foreignField": "member_id", "as": "loans"}},
        {"$addFields": {
            "total_loans": {"$size": "$loans"},
            "active_loans": {
                "$size": {
                    "$filter": {
                        "input": "$loans",
                        "as": "loan",
                        "cond": {"$eq": ["$$loan.returned_at", None]},
                    }
                }
            },
        }},
        {"$project": {
            "_id": 0,
            "name": 1,
            "total_loans": 1,
            "active_loans": 1,
        }},
        {"$sort": {"total_loans": DESCENDING}},
    ]
    for doc in db.members.aggregate(pipeline4):
        print(f"  {doc['name']:<20} | заемания: {doc['total_loans']} | активни: {doc['active_loans']}")

    #  5. Full-text search 
    print("\n── 5. Full-text search: 'разкази България' ──")
    pipeline5 = [
        {"$match": {"$text": {"$search": "разкази България"}}},
        {"$addFields": {"score": {"$meta": "textScore"}}},
        {"$sort": {"score": DESCENDING}},
        {"$project": {"_id": 0, "title": 1, "genre": 1, "score": {"$round": ["$score", 2]}}},
    ]
    results = list(db.books.aggregate(pipeline5))
    if results:
        for r in results:
            print(f"  '{r['title']}' ({r['genre']})  score={r['score']}")
    else:
        print("  (няма резултати — full-text index работи само с латиница в community edition)")


#  INDEXING
def demo_indexing(db):
    print("    INDEXING")

    # Покажи всички индекси
    for coll_name in ["authors", "books", "members", "loans"]:
        coll = db[coll_name]
        indexes = list(coll.list_indexes())
        print(f"\n  Колекция '{coll_name}' — {len(indexes)} индекса:")
        for idx in indexes:
            keys   = ", ".join(f"{k}:{v}" for k, v in idx["key"].items())
            unique = "  [UNIQUE]" if idx.get("unique") else ""
            print(f"    • {idx['name']:<35} [{keys}]{unique}")

    # explain() за compound index
    print("\n    explain() за заявка с compound index (genre + year):")
    explain = db.command(
        "explain",
        {
            "find": "books",
            "filter": {"genre": "Разкази", "year": {"$gte": 1900}},
            "projection": {"title": 1, "year": 1, "_id": 0},
        },
        verbosity="executionStats",
    )

    stage = explain["executionStats"]
    winning = explain.get("queryPlanner", {}).get("winningPlan", {})
    print(f"    Разгледани документи : {stage['totalDocsExamined']}")
    print(f"    Върнати документи    : {stage.get('totalDocsReturned', stage.get('nReturned', 0))}")
    print(f"    Изпълнение (мс)      : {stage['executionTimeMillis']}")

    # Резултат
    books = list(db.books.find(
        {"genre": "Разкази", "year": {"$gte": 1900}},
        {"title": 1, "year": 1, "_id": 0}
    ))
    print(f"    Намерени книги       : {[b['title'] for b in books]}")


#  CRUD helpers
def list_books(db):
    print(" ВСИЧКИ КНИГИ")

    pipeline = [
        {"$lookup": {
            "from": "authors",
            "localField": "author_id",
            "foreignField": "_id",
            "as": "author",
        }},
        {"$unwind": {"path": "$author", "preserveNullAndEmptyArrays": True}},
        {"$sort": {"title": ASCENDING}},
        {"$project": {
            "_id": 0,
            "title": 1,
            "isbn": 1,
            "genre": 1,
            "year": 1,
            "pages": 1,
            "copies": 1,
            "author": {"$ifNull": ["$author.name", "неизвестен автор"]},
        }},
    ]

    books = list(db.books.aggregate(pipeline))
    if not books:
        print("  Няма въведени книги.")
        return

    for book in books:
        print(
            f"  {book['title']} — {book['author']} | "
            f"{book['genre']}, {book['year']}, {book['pages']} стр., "
            f"копия: {book['copies']} | ISBN: {book['isbn']}"
        )


def show_book(db, search_text):
    print(" ДАННИ ЗА КНИГА")

    book = db.books.find_one({"isbn": search_text})
    if not book:
        book = db.books.find_one({"title": search_text})
    if not book:
        print(f"  Книга с ISBN или заглавие '{search_text}' не е намерена.")
        return

    author = db.authors.find_one({"_id": book["author_id"]})
    active_loans = list(db.loans.find({"book_id": book["_id"], "returned_at": None}))
    returned_loans = db.loans.count_documents({"book_id": book["_id"], "returned_at": {"$ne": None}})
    available = book["copies"] - len(active_loans)

    print(f"  Заглавие        : {book['title']}")
    print(f"  Автор           : {author['name'] if author else 'неизвестен автор'}")
    print(f"  ISBN            : {book['isbn']}")
    print(f"  Жанр            : {book['genre']}")
    print(f"  Година          : {book['year']}")
    print(f"  Страници        : {book['pages']}")
    print(f"  Общо копия      : {book['copies']}")
    print(f"  Налични копия   : {available}")
    print(f"  Върнати заемания: {returned_loans}")
    print(f"  Описание        : {book.get('description', '')}")

    if not active_loans:
        print("  Активни заемания: няма")
        return

    print("  Активни заемания:")
    for loan in active_loans:
        member = db.members.find_one({"_id": loan["member_id"]})
        status = "ПРОСРОЧЕНА" if loan["due_date"] < utc_now() else "в срок"
        print(
            f"    - {member['name'] if member else 'неизвестен член'} | "
            f"заета: {loan['loaned_at'].strftime('%d.%m.%Y')} | "
            f"краен срок: {loan['due_date'].strftime('%d.%m.%Y')} | {status}"
        )


def list_authors(db):
    print(" ВСИЧКИ АВТОРИ")

    pipeline = [
        {"$lookup": {
            "from": "books",
            "localField": "_id",
            "foreignField": "author_id",
            "as": "books",
        }},
        {"$addFields": {"book_count": {"$size": "$books"}}},
        {"$sort": {"name": ASCENDING}},
        {"$project": {"_id": 0, "name": 1, "nationality": 1, "born": 1, "book_count": 1}},
    ]

    authors = list(db.authors.aggregate(pipeline))
    if not authors:
        print("  Няма въведени автори.")
        return

    for author in authors:
        print(
            f"  {author['name']} | {author.get('nationality', 'неизвестна националност')}, "
            f"роден: {author.get('born', 'неизвестно')} | книги: {author['book_count']}"
        )


def add_author(db, name, nationality="Bulgarian", born=None):
    author = {"name": name, "nationality": nationality or "Bulgarian"}
    if born is not None:
        author["born"] = born

    try:
        result = db.authors.insert_one(author)
        print(f"  Авторът '{name}' е добавен (id={result.inserted_id}).")
    except DuplicateKeyError:
        print(f"  Автор с име '{name}' вече съществува.")


def add_book(db, title, isbn, author_name, genre, year, pages, copies=1, description=""):
    author = db.authors.find_one({"name": author_name})
    if not author:
        print(f" Авторът '{author_name}' не е намерен. Първо го добавете от менюто.")
        return
    try:
        result = db.books.insert_one({
            "title": title, "isbn": isbn, "author_id": author["_id"],
            "genre": genre, "year": year, "pages": pages,
            "copies": copies, "description": description,
        })
        print(f"  Книгата '{title}' е добавена (id={result.inserted_id}).")
    except DuplicateKeyError:
        print(f"  Книга с ISBN '{isbn}' вече съществува.")


def remove_book(db, isbn):
    book = db.books.find_one({"isbn": isbn})
    if not book:
        print(f"  Книга с ISBN '{isbn}' не е намерена.")
        return

    active_loans = db.loans.count_documents({"book_id": book["_id"], "returned_at": None})
    if active_loans:
        print(f"  Книгата '{book['title']}' има активни заемания и не може да бъде премахната.")
        return

    db.loans.delete_many({"book_id": book["_id"]})
    db.books.delete_one({"_id": book["_id"]})
    print(f"  Книгата '{book['title']}' е премахната.")


def loan_book(db, member_email, isbn, days=14):
    member = db.members.find_one({"email": member_email})
    book   = db.books.find_one({"isbn": isbn})
    if not member:
        print(f"  Член '{member_email}' не е намерен.")
        return
    if not book:
        print(f"  Книга с ISBN '{isbn}' не е намерена.")
        return
    active = db.loans.count_documents({"book_id": book["_id"], "returned_at": None})
    if active >= book["copies"]:
        print(f"  Всички копия на '{book['title']}' са заети.")
        return
    now = utc_now()
    db.loans.insert_one({
        "member_id":   member["_id"],
        "book_id":     book["_id"],
        "loaned_at":   now,
        "due_date":    now + timedelta(days=days),
        "returned_at": None,
    })
    print(f"  '{book['title']}' е заета от {member['name']} (до {(now+timedelta(days=days)).strftime('%d.%m.%Y')}).")


def return_book(db, member_email, isbn):
    member = db.members.find_one({"email": member_email})
    book   = db.books.find_one({"isbn": isbn})
    if not member or not book:
        print("  Невалиден член или ISBN.")
        return
    result = db.loans.update_one(
        {"member_id": member["_id"], "book_id": book["_id"], "returned_at": None},
        {"$set": {"returned_at": utc_now()}},
    )
    if result.modified_count:
        print(f"'{book['title']}' е върната от {member['name']}.")
    else:
        print("  Няма активно заемане за тази комбинация.")


#  MENU
MENU = """
╔══════════════════════════════════════════╗
║         DIGITAL LIBRARY SYSTEM           ║
║            MongoDB — Python              ║
╠══════════════════════════════════════════╣
║  1. Зареди начални данни (seed)          ║
║  2. References                           ║
║  3. Aggregation                          ║
║  4. Indexing                             ║
║  5. Заеми книга                          ║
║  6. Върни книга                          ║
║  7. Добави книга                         ║
║  8. Покажи всички книги                  ║
║  9. Покажи всички автори                 ║
║ 10. Добави автор                         ║
║ 11. Премахни книга                       ║
║ 12. Покажи книга                         ║
║  0. Изход                                ║
╚══════════════════════════════════════════╝
"""

def main():
    print("\n Свързване с MongoDB...")
    try:
        db = get_db()
        print("  Свързан с digital_library\n")
    except ConnectionFailure:
        print("  MongoDB не е достъпна на localhost:27017")
        print("   Стартирайте: mongod  (или проверете docker-compose.yml)")
        return

    create_indexes(db)

    while True:
        print(MENU)
        choice = input("Избор: ").strip()

        if choice == "1":
            seed_data(db)
        elif choice == "2":
            demo_references(db)
        elif choice == "3":
            demo_aggregation(db)
        elif choice == "4":
            demo_indexing(db)
        elif choice == "5":
            email = input("Email на члена  : ").strip()
            isbn  = input("ISBN на книгата : ").strip()
            loan_book(db, email, isbn)
        elif choice == "6":
            email = input("Email на члена  : ").strip()
            isbn  = input("ISBN на книгата : ").strip()
            return_book(db, email, isbn)
        elif choice == "7":
            title  = input("Заглавие        : ").strip()
            isbn   = input("ISBN            : ").strip()
            author = input("Име на автора   : ").strip()
            genre  = input("Жанр            : ").strip()
            year   = int(input("Година          : ").strip())
            pages  = int(input("Страници        : ").strip())
            copies_text = input("Копия           : ").strip()
            description = input("Описание        : ").strip()
            copies = int(copies_text) if copies_text else 1
            add_book(db, title, isbn, author, genre, year, pages, copies, description)
        elif choice == "8":
            list_books(db)
        elif choice == "9":
            list_authors(db)
        elif choice == "10":
            name = input("Име на автора   : ").strip()
            nationality = input("Националност    : ").strip() or "Bulgarian"
            born_text = input("Година на ражд. : ").strip()
            born = int(born_text) if born_text else None
            add_author(db, name, nationality, born)
        elif choice == "11":
            isbn = input("ISBN на книгата : ").strip()
            remove_book(db, isbn)
        elif choice == "12":
            search_text = input("ISBN или заглавие: ").strip()
            show_book(db, search_text)
        elif choice == "0":
            print("\n Довиждане!\n")
            break
        else:
            print(" Невалиден избор.")


if __name__ == "__main__":
    main()

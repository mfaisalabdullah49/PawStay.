import pymysql
from pymysql.cursors import DictCursor
from config import Config

def get_db():
    return pymysql.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=False
    )

def query_all(sql, params=()):
    connection = get_db()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()
    finally:
        connection.close()

def query_one(sql, params=()):
    connection = get_db()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchone()
    finally:
        connection.close()

def execute(sql, params=()):
    connection = get_db()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            connection.commit()
            return cursor.lastrowid
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

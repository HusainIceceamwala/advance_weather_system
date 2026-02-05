import mysql.connector
from setting import DB_CONFIG

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

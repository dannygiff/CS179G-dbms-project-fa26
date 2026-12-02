import os
from flask import Flask
import mysql.connector
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

def get_db():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", 3306)),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DB", "steamReviews")
    )

def rq7_inner():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM rq7_cpu_data")
    cpu_data = cur.fetchall()
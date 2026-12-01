# from flask import Flask
# app = Flask(__name__)
# @app.route("/")
# def home():
#   return "Hello, Md taukir Azam Chowdhury!"
# if __name__ == "__main__":
#   app.run(debug=True) # dev only
import os
import mysql.connector
from dotenv import load_dotenv
from flask import Flask, render_template
load_dotenv()
app = Flask(__name__)
# --- Utility function to connect ---
def get_db():
  return mysql.connector.connect(
    host=os.getenv("MYSQL_HOST", "127.0.0.1"),
    port=int(os.getenv("MYSQL_PORT", "3306")),
    user=os.getenv("MYSQL_USER", "root"),
    password=os.getenv("MYSQL_PASSWORD", ""),
    database=os.getenv("MYSQL_DB", "mysql")
)
# --- Route to view Wines table ---
@app.route("/wines")
def wines():
  conn = get_db()
  cur = conn.cursor()
  cur.execute("SELECT * FROM Wines LIMIT 20;") # just show first 20 rows
  rows = cur.fetchall()
  columns = [desc[0] for desc in cur.description] # column names
  cur.close()
  conn.close()
  return render_template("wines.html", rows=rows, columns=columns)

if __name__ == "__main__":
  app.run(debug=True)
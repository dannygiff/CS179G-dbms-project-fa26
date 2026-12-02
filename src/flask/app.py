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
from flask import Flask, render_template, url_for, request
load_dotenv()
app = Flask(__name__)
# --- Utility function to connect ---
def get_db():
  return mysql.connector.connect(
    host=os.getenv("MYSQL_HOST", "127.0.0.1"),
    port=int(os.getenv("MYSQL_PORT", "3306")),
    user=os.getenv("MYSQL_USER", "root"),
    database=os.getenv("MYSQL_DB", "steamReviews")
)
# --- Route to view Wines table ---
@app.post("/rq6")
def form_post():
  start = request.form["start"]
  end = request.form["end"]
  conn = get_db()
  cur = conn.cursor()
  cur.execute("SELECT * FROM rq6_data WHERE raw_word_count > 10 AND timestamp_updated BETWEEN " + str(start) + " AND " + str(end) + " ORDER BY RAND() LIMIT 20;") # just show first 20 rows
  rows = cur.fetchall()
  columns = [desc[0] for desc in cur.description] # column names
  cur.close()
  conn.close()
  return render_template("rq6.html", rows=rows, columns=columns)

@app.get("/rq6")
def rq6():
  conn = get_db()
  cur = conn.cursor()
  cur.execute("SELECT * FROM rq6_data WHERE timestamp_updated BETWEEN 1000000000 AND 1600000000 ORDER BY RAND() LIMIT 20;") # just show first 20 rows
  rows = cur.fetchall()
  columns = [desc[0] for desc in cur.description] # column names
  cur.close()
  conn.close()
  return render_template("rq6.html", rows=rows, columns=columns)

if __name__ == "__main__":
  app.run(debug=True)
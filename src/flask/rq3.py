import mysql.connector

from flask import render_template


def rq3_page_inner():
    conn = mysql.connector.connect(
        host="127.0.0.1", user="root", database="steamReviews"
    )

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM rq3_data ORDER BY avg_review_timing")
    data = cursor.fetchall()
    return render_template("rq3.html", table=data)

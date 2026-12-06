import mysql.connector

from flask import render_template


def rq7_page_inner():
    conn = mysql.connector.connect(
        host="127.0.0.1", user="root", database="steamReviews"
    )

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM rq7_cpu_data ORDER BY count DESC LIMIT 20")
    cpu_data = cursor.fetchall()
    cursor.execute("SELECT * FROM rq7_gpu_data ORDER BY count DESC LIMIT 20")
    gpu_data = cursor.fetchall()
    conn.close()

    return render_template("rq7.html", cpu_table=cpu_data, gpu_table=gpu_data)
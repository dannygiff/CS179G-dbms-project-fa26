import mysql.connector

from flask import render_template, request


def rq2_page_inner():
    sort = request.args.get("sort")
    conn = mysql.connector.connect(
        host="127.0.0.1", user="root", database="steamReviews"
    )

    match sort:
        case "count0":
            order_str = "ORDER BY num_le_50hrs"
        case "count1":
            order_str = "ORDER BY num_50_to_200hrs"
        case "count2":
            order_str = "ORDER BY num_200_to_2000hrs"
        case "count3":
            order_str = "ORDER BY num_2000_to_20000hrs"
        case "totalcount":
            order_str = "ORDER BY total_in_topic"
        case "percent0":
            order_str = "ORDER BY percent_le_50hrs"
        case "percent1":
            order_str = "ORDER BY percent_50_to_200hrs"
        case "percent2":
            order_str = "ORDER BY percent_200_to_2000hrs"
        case "percent3":
            order_str = "ORDER BY percent_2000_to_20000hrs"
        case _:
            order_str = "ORDER BY percent_2000_to_20000hrs"

    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM rq2_data_by_topic {order_str};")
    data = cursor.fetchall()

    totals = [0, 0, 0, 0, 0]
    for topic in data:
        totals[0] += topic[1]
        totals[1] += topic[2]
        totals[2] += topic[3]
        totals[3] += topic[4]
        totals[4] += topic[5]

    percents = [x / totals[4] for x in totals]

    return render_template("rq2.html", table=data, totals=totals, percents=percents)

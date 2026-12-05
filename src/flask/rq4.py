import mysql.connector

from flask import render_template, request


def rq4_page_inner():
    sort = request.args.get("sort")

    conn = mysql.connector.connect(
        host="127.0.0.1", user="root", database="steamReviews"
    )

    col_titles = [
        "Topic Name",
        "Average Votes Up",
        "Standard Deviation Votes Up",
        "Average Voted Up",
        "Standard Deviation Voted Up",
        "Average Votes Funny",
        "Standard Deviation Votes Funny",
        "Average Weighted Vote Score",
        "Standard Deviation Weighted Vote Score",
    ]

    match sort:
        case None | "none":
            select_str = "*"
            order_str = ""
        case x:
            if x == "votes_up":
                i = 1
            elif x == "voted_up":
                i = 3
            elif x == "votes_funny":
                i = 5
            elif x == "weighted_vote_score":
                i = 7
            else:
                i = 8
            col_titles = [col_titles[0], col_titles[i], col_titles[i + 1]]
            select_str = f"topic_name, avg_{x}, stddev_{x}"
            order_str = f" ORDER BY avg_{x}"

    cursor = conn.cursor()
    cursor.execute(f"SELECT {select_str} FROM rq4_data{order_str}")
    data = cursor.fetchall()
    conn.close()

    return render_template("rq4.html", table=data, col_titles=col_titles)

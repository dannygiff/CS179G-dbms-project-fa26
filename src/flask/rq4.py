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
        case "votes_up":
            col_titles = [col_titles[0], col_titles[1], col_titles[2]]
            select_str = "topic_name, avg_votes_up, stddev_votes_up"
            order_str = " ORDER BY avg_votes_up"
        case "voted_up":
            col_titles = [col_titles[0], col_titles[3], col_titles[4]]
            select_str = "topic_name, avg_voted_up, stddev_voted_up"
            order_str = " ORDER BY avg_voted_up"
        case "votes_funny":
            col_titles = [col_titles[0], col_titles[5], col_titles[6]]
            select_str = "topic_name, avg_votes_funny, stddev_votes_funny"
            order_str = " ORDER BY avg_votes_funny"
        case "weighted_vote_score":
            col_titles = [col_titles[0], col_titles[7], col_titles[8]]
            select_str = (
                "topic_name, avg_weighted_vote_score, stddev_weighted_vote_score"
            )
            order_str = " ORDER BY avg_weighted_vote_score"
        case _:
            select_str = "*"
            order_str = ""

    cursor = conn.cursor()
    cursor.execute(f"SELECT {select_str} FROM rq4_data{order_str}")
    data = cursor.fetchall()
    conn.close()

    return render_template("rq4.html", table=data, col_titles=col_titles)

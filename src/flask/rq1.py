import mysql.connector
from flask import render_template, request

def rq1_page_inner():
  conn = mysql.connector.connect(
        host="127.0.0.1", user="root", database="steamReviews"
    )

  cursor = conn.cursor()
  cursor.execute(
    """
    SELECT update_id, update_name, update_date, update_type, before_count, after_count, before_upvote_percent, after_upvote_percent, upvote_percent_shift
    FROM rq1_summary ORDER BY update_type ASC, update_date ASC
    """
  )
  summary_data = cursor.fetchall()

  selected_update = request.args.get("update", "cs2_launch_2023")
  cursor.execute(
    """
    SELECT topic_name, before_prev, after_prev, prev_shift, before_upvote_percent, after_upvote_percent
    FROM rq1_topics WHERE update_id = %s ORDER BY prev_shift DESC
    """, (selected_update,)
  )

  topic_data = cursor.fetchall()

  topics = [t for t in topic_data]

  print(topic_data[0] if topic_data else "hi")

  cursor.close()
  conn.close()

  chart_topics = sorted(((r[0], float(r[3])) for r in topics), key=lambda x: x[1])


  selected_label = next(
        (f"{r[1]} ({r[2]})" for r in summary_data if r[0] == selected_update),
        selected_update,
    )

  chart_data = {
    "labels": [f"{row[1].split(' ', 1)[1]}<br>({row[3]}, {row[2]})" for row in summary_data],
    "before_upvote_percent": [float(row[6]) for row in summary_data],
    "after_upvote_percent": [float(row[7]) for row in summary_data],
    "upvote_percent_shift": [float(row[8]) for row in summary_data],
    "topic_names": [t for t, _ in chart_topics],
    "topic_shifts": [v for _, v in chart_topics],
    "selected_label": selected_label
  }

  return render_template("rq1.html", summary_table=summary_data, topic_table=topic_data, selected_update = selected_update, chart_data = chart_data)
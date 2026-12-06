from datetime import datetime, timezone
from pathlib import Path
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
import matplotlib

WINDOW = 14
WINDOW_SECONDS = WINDOW * 86400

UPDATES = [
  ("arms_deal_2013", "CSGO Arms Deal", "2013-08-14", "Minor"),
  ("hitbox_2015", "CSGO Hitboxes and Netcode", "2015-09-15", "Minor"),
  ("prime_2016", "CSGO Prime Matchmaking", "2016-06-15", "Minor"),
  ("r8_revolver_2015", "CSGO R8 Revolver", "2015-12-08", "Major"),
  ("f2p_2018", "CSGO Free-to-Play & Danger Zone", "2018-12-06", "Major"),
  ("riptide_2021", "CSGO Operation Riptide", "2021-09-21", "Minor"),
  ("cs2_launch_2023", "CS2 CS2 Launch", "2023-09-27", "Major"),
  ("call_to_arms_2024", "CS2 Call to Arms", "2024-02-06", "Major")
]



def run(labeled_reviews, spark):
  jdbc_url = "jdbc:mysql://127.0.0.1:3306/steamReviews"
  properties = {"user": "root", "driver": "com.mysql.cj.jdbc.Driver"}
  # spark = labeled_reviews.sparkSession

  updates_rows = [(uid, name, date, upd_type) for uid, name, date, upd_type in UPDATES]
  updates_df = spark.createDataFrame(updates_rows, ["update_id", "update_name", "update_date", "update_type"])
  updates_df = updates_df.withColumn("update_timestamp", F.unix_timestamp("update_date", 'yyyy-MM-dd'))

  windowed_reviews = (labeled_reviews.select("topic_name", "timestamp_created", "voted_up")
    .join(
      updates_df,
      (F.col("timestamp_created") >= F.col("update_timestamp") - WINDOW_SECONDS) & (F.col("timestamp_created") < F.col("update_timestamp") + WINDOW_SECONDS)
    )
    .withColumn(
      "period", F.when(F.col("timestamp_created") < F.col("update_timestamp"), F.lit("before")).otherwise(F.lit("after"))
    )
  ).cache()

  total_counts = windowed_reviews.groupby("update_id", "update_name", "update_date", "update_type", "period").agg(
    F.count("*").alias("review_count"), F.round(F.avg(F.col("voted_up").cast("double")) * 100.0, 2).alias("upvote_percent")
  )

  # windowed_reviews.show()
  # total_counts.show()

  before_df = total_counts.filter(F.col("period") == "before").select(
    "update_id",
    "update_name",
    "update_date",
    "update_type",
    F.col("review_count").alias("before_count"),
    F.col("upvote_percent").alias("before_upvote_percent")
  )

  after_df = total_counts.filter(F.col("period") == "after").select(
      "update_id",
      "update_name",
      "update_date",
      "update_type",
      F.col("review_count").alias("after_count"),
      F.col("upvote_percent").alias("after_upvote_percent")
    )

  overall_summary_df = (before_df.join(after_df, on=["update_id", "update_name", "update_date", "update_type"])
    .withColumn("upvote_percent_shift", F.round(F.col("after_upvote_percent") - F.col("before_upvote_percent"), 2))
    .orderBy("update_type", "update_date")
  )

  overall_summary_df.show()
  overall_summary_df.write.jdbc(url = jdbc_url, table="rq1_summary", mode='overwrite', properties=properties)
  print("rq1_summary written")

  topics_totals_df = windowed_reviews.groupby("update_id", "topic_name", "period").agg(
    F.count("*").alias("review_count"), F.round(F.avg(F.col("voted_up").cast("double")) * 100.0, 2).alias("upvote_percent")
  )

  topics_before_df = topics_totals_df.filter(F.col("period") == "before").select(
    "update_id",
    "topic_name",
    F.col("review_count").alias("topic_before_count"),
    F.col("upvote_percent").alias("before_upvote_percent")
  )

  topics_after_df = topics_totals_df.filter(F.col("period") == "after").select(
    "update_id",
    "topic_name",
    F.col("review_count").alias("topic_after_count"),
    F.col("upvote_percent").alias("after_upvote_percent")
  )

  topics_before_df.show()
  topics_after_df.show()
  topics_df = (
    topics_before_df.join(topics_after_df, on=["update_id", "topic_name"])
    .join(overall_summary_df.select("update_id", "before_count", "after_count"), on =["update_id"],)
    .select("update_id", "topic_name",
      F.round((F.col("topic_before_count")/F.col("before_count")) * 100.0, 2).alias("before_prev"),
      F.round((F.col("topic_after_count")/F.col("after_count")) * 100.0, 2).alias("after_prev"),
      "after_upvote_percent",
      "before_upvote_percent"
    ).withColumn("prev_shift", F.round(F.col("after_prev") - F.col("before_prev"), 2))
  )
  topics_df.show()
  topics_df.write.jdbc(url = jdbc_url, table="rq1_topics", mode='overwrite', properties=properties)
  print("rq1_topics written")

if __name__ == "__main__":
  spark = (
        SparkSession.builder.appName("RQ1")
        .config("spark.driver.memory", "8g")
        .config("spark.executor.memory", "8g")
        .getOrCreate()
    )
  spark.sparkContext.setLogLevel("WARN")
  run(spark.read.parquet("/home/cs179g/repo/data/labeled_reviews_complete.parquet"), spark)
  
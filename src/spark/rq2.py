import matplotlib.pyplot as plt
import mysql.connector
import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

labeled_reviews_path = "/home/cs179g/repo/data/labeled_reviews.parquet"
jdbc_url = "jdbc:mysql://127.0.0.1:3306/steamReviews"
properties = {"user": "root", "driver": "com.mysql.cj.jdbc.Driver"}

spark = (
    SparkSession.builder.appName("Phase2 Research Questions")
    .config("spark.driver.memory", "8g")
    .config("spark.executor.memory", "8g")
    .config("spark.sql.debug.maxToStringFields", "100")
    .getOrCreate()
)
labeled_reviews = spark.read.format("parquet").load(labeled_reviews_path)

playtime_separators = [0, 50 * 60, 200 * 60, 2000 * 60, 20000 * 60]

labeled_reviews.select(
    [F.col("topic_name"), F.col("steamid")]
    + [
        F.col("playtime_at_review")
        .between(playtime_separators[i], playtime_separators[i + 1])
        .alias(f"playtime_group_{i}")
        for i in range(len(playtime_separators) - 1)
    ]
).groupby("topic_name").agg(
    # unfortunately you have to add each group manually here
    F.count_if(F.col("playtime_group_0")).alias("num_le_50hrs"),
    F.count_if(F.col("playtime_group_1")).alias("num_50_to_200hrs"),
    F.count_if(F.col("playtime_group_2")).alias("num_200_to_2000hrs"),
    F.count_if(F.col("playtime_group_3")).alias("num_2000_to_20000hrs"),
    F.count("playtime_group_0").alias("total_in_topic"),
).withColumns(
    {
        "percent_le_50hrs": F.col("num_le_50hrs") / F.col("total_in_topic"),
        "percent_50_to_200hrs": F.col("num_50_to_200hrs") / F.col("total_in_topic"),
        "percent_200_to_2000hrs": F.col("num_200_to_2000hrs") / F.col("total_in_topic"),
        "percent_2000_to_20000hrs": F.col("num_2000_to_20000hrs")
        / F.col("total_in_topic"),
    }
).write.jdbc(
    url=jdbc_url, table="rq2_data_by_topic", mode="overwrite", properties=properties
)

# analysis pictures
with mysql.connector.connect(
    host="127.0.0.1", user="root", database="steamReviews"
) as conn:
    cursor = conn.cursor()
    cursor.execute(
        "SELECT topic_name, percent_le_50hrs, percent_50_to_200hrs, percent_200_to_2000hrs, percent_2000_to_20000hrs FROM rq2_data_by_topic;"
    )
    data = cursor.fetchall()

    topics = [x[0].split("_")[0] for x in data]
    nums = [x[1:] for x in data]

    df = pd.DataFrame(nums)
    df.columns = [
        "% <50hrs",
        "% <200hrs",
        "% <2000hrs",
        "% <20000hrs",
    ]
    df.index = topics


plot = df.plot.bar(
    stacked=True, title="Topics, with separated playtime brackets"
).legend(loc="center left", bbox_to_anchor=(0.0, 0.70))

plot.get_figure().savefig("playtime_groups_by_topic.png")

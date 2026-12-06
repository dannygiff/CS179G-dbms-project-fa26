from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = (
    SparkSession.builder.appName("Phase2 Research Questions")
    .config("spark.driver.memory", "8g")
    .config("spark.executor.memory", "8g")
    .config("spark.sql.debug.maxToStringFields", "100")
    .getOrCreate()
)
labeled_reviews_path = "/home/cs179g/repo/data/labeled_reviews.parquet"
labeled_reviews = spark.read.format("parquet").load(labeled_reviews_path)

jdbc_url = "jdbc:mysql://127.0.0.1:3306/steamReviews"
properties = {"user": "root", "driver": "com.mysql.cj.jdbc.Driver"}

# labeled_reviews.printSchema()


# finding the negative overflow reviews because of ridiculous stddevs
# labeled_reviews.groupby("votes_funny").agg(F.count("steamid")).sort("votes_funny").tail(10)

# extra_funny_reviews = labeled_reviews.filter(F.col("votes_funny") > 40000).select("votes_funny", "review")

# extra_funny_reviews.count()

# extra_funny_reviews.agg(F.max("votes_funny")).collect()[0][0]
# extra_funny_reviews.agg(F.min("votes_funny")).collect()[0][0]

# extra_funny_reviews.show(n=80, truncate=100)

selected_columns = (
    labeled_reviews.select(
        "topic_name",
        "votes_up",
        F.col("voted_up").cast("integer").alias("voted_up"),
        "votes_funny",
        "weighted_vote_score",
    )
    .filter(F.col("votes_funny") < 40000)
    .filter("votes_up > 0 OR votes_funny > 0 OR weighted_vote_score != 0.5")
)

total_reviews = labeled_reviews.count()
reviews_recommending = labeled_reviews.filter("voted_up").count()
ratio_recommending = reviews_recommending / total_reviews
reviews_funny = labeled_reviews.filter(F.col("votes_funny") > 0).count()
ratio_funny = reviews_funny / total_reviews
reviews_liked = labeled_reviews.filter(F.col("votes_up") > 0).count()
ratio_liked = reviews_liked / total_reviews
reviews_weighted_gt_50 = labeled_reviews.filter(
    F.col("weighted_vote_score") > 0.5
).count()
ratio_weighted_gt_50 = reviews_weighted_gt_50 / total_reviews
kept_reviews = selected_columns.count()
percent_kept = kept_reviews / total_reviews
print(f"total reviews: {total_reviews}")
print(f"reviews recommending: {reviews_recommending} ({ratio_recommending:0.2%})")
print(f"funny reviews: {reviews_funny} ({ratio_funny:0.2%})")
print(f"liked reviews: {reviews_liked} ({ratio_liked:0.2%})")
print(
    f"weighted vote score >50% reviews: {reviews_weighted_gt_50} ({ratio_weighted_gt_50:0.2%})"
)
print(f"kept reviews: {kept_reviews} ({percent_kept:0.2%})")

# selected_columns.createOrReplaceTempView("selected_columns")
# spark.sql("""
#     SELECT topic_name, votes_up, count(votes_up), avg(votes_up), avg(voted_up), avg(votes_funny), avg(weighted_vote_score)
#     FROM selected_columns
#     GROUP BY GROUPING SETS (
#         (topic_name, votes_up),
#         (topic_name),
#         ()
#     )
# """).filter(F.col("topic_name").startswith("1_")).show()

rq4_data = selected_columns.groupby("topic_name").agg(
    F.avg(F.col("votes_up")).alias("avg_votes_up"),
    F.stddev(F.col("votes_up")).alias("stddev_votes_up"),
    F.avg(F.col("voted_up")).alias("avg_voted_up"),
    F.stddev(F.col("voted_up")).alias("stddev_voted_up"),
    F.avg(F.col("votes_funny")).alias("avg_votes_funny"),
    F.stddev(F.col("votes_funny")).alias("stddev_votes_funny"),
    F.avg(F.col("weighted_vote_score")).alias("avg_weighted_vote_score"),
    F.stddev(F.col("weighted_vote_score")).alias("stddev_weighted_vote_score"),
)

# rq4_data.select("topic_name", "avg(voted_up)", "stddev(voted_up)").orderBy("avg(voted_up)").show()

rq4_data.write.jdbc(
    url=jdbc_url,
    table="rq4_data",
    mode="overwrite",
    properties=properties,
)

# apparently only like 613 unique number of upvotes lmao
grouped_by_votes = (
    selected_columns.groupby("votes_up")
    .agg(F.count("votes_up").alias("num_reviews"))
    .sort("votes_up")
)
gbv_pd = grouped_by_votes.toPandas()
example_voted_up_distribution = gbv_pd.plot.line(x="votes_up", y="num_reviews")
example_voted_up_distribution.get_figure().savefig(
    "src/flask/static/rq4/voted_up_distribution_chart.png"
)

# attempted histogram stuff, failed

# # only need to compute for votes_* because voted_up and weighted_review_score are [0, 1]
# maxes = selected_columns.agg(F.max("votes_up"), F.max("votes_funny")).collect()[0]
# bucket_sizes = [x / 100 for x in maxes]

# import math

# buckets, counts = selected_columns.rdd.map(
#     lambda x: 0 if x["votes_up"] <= 1 else math.log(x["votes_up"])
# ).histogram(50)
# buckets = [(a + buckets[i + 1]) / 2.0 for i, a in enumerate(buckets[0:-1])]
# hist = pd.Series(counts, buckets)

# hist.head(10)

# # Plot previously histogrammed data
# w = abs(hist.index[1]) - abs(hist.index[0])
# hist.plot.bar(hist.index, hist.values, width=w, alpha=0.5, align="center")
# ax.legend(["PDF", "Random Samples"])

# histogram_cols = selected_columns.select(
#     ["topic_name"]
#     + [
#         F.col("votes_up")
#         .between(i * bucket_sizes[0], (i + 1) * bucket_sizes[0])
#         .cast("integer")
#         .alias("votes_up_" + str(i))
#         for i in range(100)
#     ]
#     + [
#         F.col("voted_up")
#         .between(i / 100, (i + 1) / 100)
#         .cast("integer")
#         .alias("voted_up_" + str(i))
#         for i in range(100)
#     ]
#     + [
#         F.col("votes_funny")
#         .between(i * bucket_sizes[1], (i + 1) * bucket_sizes[1])
#         .cast("integer")
#         .alias("votes_funny_" + str(i))
#         for i in range(100)
#     ]
#     # + [
#     #     F.col("weighted_review_score")
#     #     .between(i / 100, (i + 1) / 100)
#     #     .cast("integer")
#     #     .alias("weighted_review_score_" + str(i))
#     #     for i in range(100)
#     # ]
# )
# histogram_data = histogram_cols.groupby("topic_name").agg(
#     {x: "sum" for x in histogram_cols.columns if x is not histogram_cols.columns[0]}
# )

# histogram_data.select("votes_up_1").show()

# histogram_data.write.jdbc(
#     url=jdbc_url, table="rq3_hist_data", mode="overwrite", properties=properties
# )
# print("rq3_hist_data written")

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
import mysql.connector

spark = SparkSession.builder \
    .appName("researchQuestion7") \
    .master("local[2]") \
    .getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet("/home/cs179g/repo/data/labeled_reviews_complete.parquet").select(
    "timestamp_created", 
    "voted_up", 
    "has_hardware",
    "adapter_description",
    "cpu_name").filter(F.col("has_hardware") == True)

# cpu_count = df.groupBy(F.col("cpu_name")).count().orderBy(F.desc("count"))
# gpu_count = df.groupBy(F.col("adapter_description")).count().orderBy(F.desc("count"))

# vendor classification
# cpu_l = F.lower(F.col("cpu_name"))
# gpu_l = F.lower(F.col("adapter_description"))

# df = df.withColumn(
#     "cpu_vendor",
#     F.when(cpu_l.rlike("intel"), "Intel")
#      .when(cpu_l.rlike("amd|ryzen"), "AMD")
#      .when(cpu_l.rlike("apple"), "Apple")
#      .otherwise("Other"))

# df = df.withColumn(
#     "gpu_vendor",
#     F.when(gpu_l.rlike("nvidia|geforce|quadro"), "NVIDIA")
#      .when(gpu_l.rlike("radeon|amd"), "AMD")
#      .when(gpu_l.rlike("intel"), "Intel")
#      .when(gpu_l.rlike("apple"), "Apple")
#      .otherwise("Other"))

cpu_count = df.groupBy(F.col("cpu_name")).agg(
    F.count("*").alias("count"),
    F.sum(F.col("voted_up").cast("int")).alias("voted_up")
).withColumn(
    "voted_down", F.col("count") - F.col("voted_up")
).orderBy(F.desc("count"))

gpu_count = df.groupBy(F.col("adapter_description")).agg(
    F.count("*").alias("count"),
    F.sum(F.col("voted_up").cast("int")).alias("voted_up")
).withColumn(
    "voted_down", F.col("count") - F.col("voted_up")
).orderBy(F.desc("count"))

# cpu_count.show(20, truncate=False)
# gpu_count.show(20, truncate=False)

jdbc_url = "jdbc:mysql://127.0.0.1:3306/steamReviews"
properties = {"user": "root", "driver": "com.mysql.cj.jdbc.Driver"}

cpu_count.write.jdbc(
        url=jdbc_url,
        table="rq7_cpu_data",
        mode="overwrite",
        properties=properties,
    )
print("wrote cpu data to SQL")
gpu_count.write.jdbc(
        url=jdbc_url,
        table="rq7_gpu_data",
        mode="overwrite",
        properties=properties,
    )
print("wrote gpu data to SQL")
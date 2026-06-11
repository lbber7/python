"""PySpark Installation Verification Script"""
import findspark
findspark.init()

from pyspark.sql import SparkSession

# Create local Spark Session
spark = SparkSession.builder \
    .appName('pyspark_install_test') \
    .master('local[1]') \
    .config('spark.driver.host', '127.0.0.1') \
    .getOrCreate()

print('Spark Version:', spark.version)
print('Spark Context:', spark.sparkContext.appName)

# Test basic DataFrame operations
df = spark.createDataFrame(
    [(1, 'Alice', 25), (2, 'Bob', 30), (3, 'Charlie', 35)],
    ['id', 'name', 'age']
)
print('\n--- Test DataFrame ---')
df.show()

# Test Pandas interop
print('\n--- Pandas Conversion Test ---')
pdf = df.toPandas()
print(pdf)
print('Pandas DataFrame type:', type(pdf))

# Test Spark SQL
df.createOrReplaceTempView('people')
result = spark.sql('SELECT name, age FROM people WHERE age > 28')
print('\n--- Spark SQL Test ---')
result.show()

spark.stop()
print('\n*** PySpark installation verification PASSED! ***')

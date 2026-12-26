# Week 8 Labs — MapReduce Trace & Spark PageRank

## Run Commands

```bash
python3 weeks/week08_mapreduce_spark_kafka/labs/mapreduce_sim.py
python3 weeks/week08_mapreduce_spark_kafka/labs/spark_pagerank.py
```

## Notes
- `mapreduce_sim.py` uses pure Python 3 standard library and verifies the classic NPTEL prime-divisor trace (`[(2, 54), (3, 90), (5, 45), (7, 21)]`) plus word count.
- `spark_pagerank.py` automatically runs on real **PySpark RDDs (`local[2]`)** if `pyspark` + OpenJDK 17 are installed, and falls back gracefully to the identical pure-Python implementation otherwise.

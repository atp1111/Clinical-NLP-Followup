import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import spearmanr

# Text analysis and visualization libraries
from sklearn.feature_extraction.text import TfidfVectorizer
from wordcloud import WordCloud

# PySpark libraries for data retrieval and time series aggregation
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, avg

# --- PHI REMOVAL & Configuration ---
# Replaced specific internal project scopes and server keys to prevent 
# unauthorized access to the original clinical data source.
scope = "confidential_project_scope"
key = "sanitized_server_key"
storage_account_name = "clinical_data_storage"

# Sanitized file paths to hide internal directory structures and user IDs
main_parquet_file_name = "clinical_records/imaging_studies.parquet"
sample_csv_path = 'file:///Workspace/Analytics/clinical_followup_analyzed_sample.csv'

# COMMAND ----------

# MAGIC %md
# MAGIC ### 2. Load and Analyze Sample Data (Pandas)
# MAGIC This section loads the analyzed sample data and performs statistical analysis 
# MAGIC on follow-up requirements identified from clinical notes.

# COMMAND ----------

try:
    df = pd.read_csv(sample_csv_path)
    print("Successfully loaded clinical sample data")
except FileNotFoundError:
    print(f"ERROR: File not found: {sample_csv_path}")
    dbutils.notebook.exit("Stopping script due to missing file.")

# Rename the first column if it's unnamed (standard cleanup for exported CSVs)
if df.columns[0].startswith('Unnamed'):
    df.rename(columns={df.columns[0]: 'num'}, inplace=True)

# Create YES/NO flag based on follow-up score
df['follow_up_flag'] = df['follow_up_required'].apply(lambda x: 'YES' if x > 0.0 else 'NO')

# Create score buckets for categorical analysis
def bucket(score):
    if score == 0: return 'No follow-up (0)'
    elif score < 0.3: return 'Low (0.01–0.29)'
    elif score < 0.7: return 'Medium (0.30–0.69)'
    else: return 'High (0.70–1.00)'
df['score_bucket'] = df['follow_up_required'].apply(bucket)

# Feature Engineering: Calculate note length for correlation testing
df['note_length'] = df['original_note'].apply(lambda x: len(str(x)))

# --- Initial Statistics ---
print("\n--- Follow-up Requirement Distribution ---")
print(df['follow_up_flag'].value_counts())

print("\n--- Summary Statistics of Scores ---")
print(df['follow_up_required'].describe())

# Histogram of scores
plt.figure(figsize=(10, 6))
sns.histplot(df['follow_up_required'], bins=20, kde=True)
plt.title("Distribution of Follow-up Probability Scores")
plt.xlabel("Follow-up Score")
plt.ylabel("Frequency")
plt.grid(axis='y', alpha=0.75)
plt.tight_layout()
display(plt.gcf())

# --- Correlation Analysis ---
# Checking if longer notes imply a higher probability of follow-up
print("\n--- Spearman Correlation Analysis ---")
corr, p_value = spearmanr(df['note_length'], df['follow_up_required'])
print(f"Spearman correlation (Note Length vs Score): {corr:.3f}")
if p_value < 0.05:
    print("→ Correlation is statistically significant.")
else:
    print("→ Correlation is not statistically significant.")

# --- Text Analysis & Word Clouds ---
# Generating word clouds to visualize clinical keywords in high vs low follow-up cases
print("\n--- Clinical Keyword Visualization ---")
high_follow_up_notes = df[df['score_bucket'] == 'High (0.70–1.00)']['original_note'].astype(str)
low_follow_up_notes = df[df['score_bucket'] == 'No follow-up (0)']['original_note'].astype(str)

if not high_follow_up_notes.empty:
    wordcloud_high = WordCloud(width=800, height=400, background_color='white').generate(' '.join(high_follow_up_notes))
    plt.figure(figsize=(12, 6))
    plt.imshow(wordcloud_high, interpolation='bilinear')
    plt.axis('off')
    plt.title('Keywords in High Follow-up Notes')
    display(plt.gcf())

# COMMAND ----------

# MAGIC %md
# MAGIC ### 3. Retrieve Order Dates from Main Dataset (PySpark)
# MAGIC Converting to Spark to handle large-scale joins with the master imaging study dataset.

# COMMAND ----------

def get_order_dates_for_ids(scope, key, storage_account_name, file_name, sample_spark_df):
    """
    Retrieves the master order dates for the IDs found in our analyzed sample.
    """
    service_credential = dbutils.secrets.get(scope=scope, key=key)
    spark.conf.set(f"fs.azure.account.key.{storage_account_name}.blob.core.windows.net", service_credential)
    
    # Accessing the master 'bronze' storage layer
    input_df = spark.read.parquet(f"wasbs://bronze@{storage_account_name}.blob.core.windows.net/{file_name}")
    
    # Join clinical sample with master dates
    matched_df = input_df.join(sample_spark_df, on='ORDERID', how='inner')
    
    return matched_df.select(input_df['ORDERID'], input_df['ORDORDERDATE'])

# Converting pandas analysis back to Spark for big-data joins
sample_spark_df = spark.createDataFrame(df)
order_dates_df = get_order_dates_for_ids(scope, key, storage_account_name, main_parquet_file_name, sample_spark_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ### 4. Time Series Analysis of Follow-up Trends
# MAGIC Analyzing the volume and intensity of follow-up requirements over time.

# COMMAND ----------

# Enriched dataset: Joining dates back to our classified notes
final_combined_df = sample_spark_df.join(order_dates_df, on="ORDERID", how="left")

# Aggregate trends by day
follow_ups_by_day = final_combined_df.filter(col("follow_up_required") > 0).groupBy("ORDORDERDATE").agg(
    count("*").alias("follow_up_count"),
    avg("follow_up_required").alias("average_score")
).orderBy("ORDORDERDATE")

time_series_pd = follow_ups_by_day.toPandas()
time_series_pd['ORDORDERDATE'] = pd.to_datetime(time_series_pd['ORDORDERDATE'])
time_series_pd.set_index('ORDORDERDATE', inplace=True)

# --- Plot: Daily Volume & Rolling Average ---
plt.style.use('seaborn-v0_8-whitegrid')
fig, ax = plt.subplots(figsize=(14, 7))
ax.plot(time_series_pd.index, time_series_pd['follow_up_count'], alpha=0.5, label='Daily Follow-up Count')

# Calculate 7-day rolling average to smooth trends
time_series_pd['rolling_avg_7d'] = time_series_pd['follow_up_count'].rolling(window=7).mean()
ax.plot(time_series_pd.index, time_series_pd['rolling_avg_7d'], linestyle='--', color='red', label='7-Day Trend')

ax.set_title('Clinical Follow-up Activity Trends')
ax.set_xlabel('Order Date')
ax.set_ylabel('Number of Identified Follow-ups')
ax.legend()
display(fig)

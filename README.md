Clinical Note Follow-up Intelligence
This project provides an automated NLP pipeline designed to identify patient follow-up requirements from unstructured radiologist clinical notes. By extracting actionable insights from medical documentation, the system helps prioritize patient care and ensures that critical follow-up recommendations are not missed.

🏗️ Technical Architecture
The pipeline utilizes a hybrid approach to balance deep statistical analysis with scalable data processing:

Exploratory Data Analysis (Pandas): Performs granular statistical analysis, including Spearman correlation testing between note length and follow-up probability.

Acoustic & Textual Visualization: Generates word clouds and frequency distributions to identify high-risk clinical keywords.

Big Data Integration (PySpark): Connects to Azure Blob Storage (Bronze Layer) to join classified notes with master imaging study datasets, enabling large-scale time-series analysis.

Time Series Forecasting: Aggregates follow-up volume by date with 7-day rolling averages to monitor clinical activity trends.

🛠️ Tech Stack & Skills
Languages: Python (Pandas, Scikit-learn), SQL, R.

Frameworks: PySpark, Hugging Face Transformers.

Visualization: Matplotlib, Seaborn, WordCloud.

Infrastructure: Databricks, Azure Blob Storage (WASBS).

Statistics: Correlation analysis, P-value significance testing, and trend aggregation.

🏥 Clinical Impact
Risk Mitigation: Automatically flags "High" and "Medium" urgency notes that require immediate radiologist or physician attention.

Operational Insight: Tracks daily and monthly follow-up volumes to assist in hospital resource allocation.

Data Enrichment: Bridges the gap between unstructured clinical text and structured administrative order dates.







🏥 Clinical Note Follow-up IntelligenceThis repository provides an automated NLP classification pipeline designed to identify patient follow-up requirements from unstructured radiologist clinical notes. Developed during my Data Science Internship at OhioHealth, this project bridges the gap between medical documentation and proactive patient care.🏗️ Technical ArchitectureThe pipeline utilizes a hybrid approach to balance deep statistical analysis with scalable data processing:Exploratory Data Analysis (Pandas): Performs granular statistical analysis, including Spearman correlation testing between clinical note length and follow-up probability.Acoustic & Textual Visualization: Generates Word Clouds and frequency distributions to identify high-risk clinical keywords and linguistic markers.Big Data Integration (PySpark): Connects to Azure Blob Storage (Bronze Layer) to join classified notes with master imaging study datasets, enabling large-scale analysis across 6,400+ records.Time Series Analytics: Aggregates follow-up volume by date using 7-day rolling averages to monitor clinical activity trends and identify workload surges.🛠️ Tech Stack & SkillsCategoryTools & CompetenciesLanguagesPython (Pandas, Scikit-learn), SQL, R FrameworksPySpark, Hugging Face TransformersVisualizationMatplotlib, Seaborn, WordCloudInfrastructureDatabricks, Azure Blob Storage (WASBS)StatisticsCorrelation analysis, P-value significance testing, and trend aggregation 🏥 Clinical ImpactBy automating the identification of follow-up needs, this system directly supports patient safety and hospital operations.Risk Mitigation: Automatically flags "High" and "Medium" urgency notes that require immediate radiologist or physician attention to prevent patients from "falling through the cracks".Operational Insight: Tracks daily and monthly follow-up volumes to assist in hospital resource allocation and staffing.Data Enrichment: Integrates unstructured clinical text with structured administrative order dates, providing a 360-degree view of the patient's diagnostic journey.

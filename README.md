# 📊 TrendPulse — Event-Driven Serverless Data Pipeline (AWS)
TrendPulse is an **event-driven, serverless data pipeline** built on AWS that ingests real-time YouTube trending data, processes it automatically, and visualizes insights through Power BI. Built as part of a SMIT (Saylani Mass IT Training) hackathon/exam project.

---

## 🏗️ Architecture

```
YouTube Data API v3 → Python (Ingestion) → S3 Bucket → S3 Event Trigger 
        → AWS Lambda (Processing) → DynamoDB → Power BI (Visualization)
```
![Architecture Diagram](Serverless_Project_Arcitecture_drawio.png)
The pipeline is fully **event-driven** — as soon as new data lands in S3, it automatically triggers Lambda for processing, with zero manual intervention or server management.
---

## ⚙️ Tech Stack

| Component | Technology |
|---|---|
| Data Source | YouTube Data API v3 |
| Ingestion | Python (`boto3`) |
| Storage | Amazon S3 |
| Trigger | S3 Event Notification |
| Compute | AWS Lambda |
| Database | Amazon DynamoDB |
| Visualization | Power BI |

---

## 🔄 How It Works

1. **Data Ingestion** — A Python script calls the YouTube Data API v3 to fetch trending video data (e.g., anime category).
2. **Raw Storage** — The fetched JSON data is uploaded to an S3 bucket (`youtube-data-by-sani`) under the path `raw/anime/`.
3. **Event Trigger** — An S3 event notification automatically triggers a Lambda function whenever a new file lands in the bucket.
4. **Processing** — The Lambda function (`lambda_function.py`) parses the JSON, transforms it, and writes structured records to DynamoDB.
5. **Storage Layer** — DynamoDB table `youtube-table-DB` stores the data with:
   - **Partition Key:** `video_id`
   - **Sort Key:** `fetch_date`
6. **Visualization** — Data is exported and connected to Power BI for building interactive dashboards and trend analysis.

---

## 📁 Project Structure

```
TrendPulse/
├── ingestion/
│   └── youtube_fetch.py        # Fetches data from YouTube API, uploads to S3
├── lambda/
│   └── lambda_function.py      # Triggered on S3 upload, writes to DynamoDB
├── export/
│   └── dynamodb_to_csv.py      # Exports DynamoDB data to CSV for Power BI
├── Serverless_Project_Arcitecture_drawio.png
└── README.md
```

---

## 🔑 Key AWS Resources

- **S3 Bucket:** `youtube-data-by-sani` (prefix: `raw/anime/`)
- **Lambda Function:** `lambda_function.py`
- **DynamoDB Table:** `youtube-table-DB`

---

## 🚀 Features

- ✅ Fully serverless — no infrastructure to manage
- ✅ Event-driven architecture — automatic processing on new data arrival
- ✅ Scalable NoSQL storage with DynamoDB
- ✅ Real-time trending data insights via Power BI

---

## 📌 Future Improvements

- Add scheduled ingestion via EventBridge (hourly/daily runs)
- Add SNS notifications for pipeline failures
- Extend to multiple YouTube categories beyond anime
- Add data validation layer before DynamoDB writes

---

## 👤 Author

**Abdul Rehman Sani**
Cloud Data Engineering (AI/ML) — SMIT

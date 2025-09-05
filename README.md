# Keye Financial - Concentration Analysis POC

This is a **Proof of Concept (POC)** system to perform **concentration analysis** on financial datasets. It allows users to upload Excel files, automatically normalizes and processes the data, and produces aggregated insights with top 10%, 20%, and 50% concentration analysis.


## Key Features
- **Dynamic Schema Handling**  
  - Incoming data often varies in column naming conventions.  
  - We use **fuzzy string matching** + **type heuristics** to automatically map columns into a unified schema.  
  - Example: `"Product Mix"` → `product`, `"Gross Profit"` → `gross_profit`.

- **Concentration Analysis**  
  - Groups data by a chosen dimension (e.g., `Product`, `Customer`) and calculates how many entities make up the top 10%, 20%, and 50% of revenue.  
  - Provides a quantitative view of concentration risk.

- **AI-Like Insights (Rules-Based)**  
  - The following functions generate insights using threshold-based rules:  
    - `detect_anomalies`: Flags periods where concentration counts deviate significantly from historical averages.  
    - `ai_insights`: Assigns simple **traffic-light flags (RED/YELLOW/GREEN)** for risk levels.  
    - `ai_narrative`: Produces human-readable narrative text for each period.  
  - While rules-based, this provides explainable and auditable output — easy to extend with true ML/AI models later.

- **Background Processing**  
  - File processing is executed in a background thread to avoid blocking API requests.  
  - Uploaded files are stored locally in a dedicated directory for traceability.

- **Frontend + Backend**  
  - **FastAPI backend** for file ingestion and analysis.  
  - **React (Vite + TailwindCSS)** frontend for file upload, parameter selection, and displaying results in a table with insights.

## Prerequisites

- [Docker](https://www.docker.com/get-started)
- [Docker Compose](https://docs.docker.com/compose/install/)


## Running the POC

1. **Clone the repository**

```bash
git clone <repo-url>
cd keye-concentration-poc
```
2. **Build and start containers**

```bash
docker-compose build
docker-compose up
```

3. **Access the frontend and backend API**

Open your browser at:
```bash
http://localhost:5173
```

The FastAPI server is available at:
```bash
http://localhost:8000
```

## Usage

1. Upload the provided Excel file in take-home assignment notion page.
2. Select a **categorical column** to group by (e.g., `Product`).
3. Select a **numeric column** to aggregate (e.g., `Gross Profit`).
4. Click **Analyze**.
5. View the resulting **concentration table** and **insights**.

## Future Enhancements & Envisions

### Architectural Direction ###
   - Move toward a **unified schema** to standardize how dynamic, incoming data is structured and interpreted.  
   - Leverage **Apache Spark** for distributed data processing, enabling the system to handle large-scale datasets and generate multiple forms of analytics efficiently.  
   - Introduce a **data ingestion service** backed by **Kafka** to ensure reliable, fault-tolerant ingestion with queueing to prevent data loss.  
   - Store ingested and processed data in **Databricks**, providing governance, lineage tracking, and extensibility for ML/AI workflows.  
   - Handle dynamic column mapping in one of two ways:  
     - **Elasticsearch-based relevance search** for fast, scalable string matching.  
     - **NLP embeddings / semantic similarity models** (e.g., Sentence-BERT, OpenAI embeddings) for more accurate matching when column names differ semantically (e.g., "revenue" vs "turnover" vs "sales").
   - Hybrid approach for **rules-based insights** (`Anomalies Detection`, `AI Insights`, and `AI Narrative`) 
     - Retain rules-based logic for baseline, real-time insights.
     - Introduce **ML/AI models** for predictive anomaly detection, clustering, and richer natural language narratives.
     - Store historical metrics and features to train models and support adaptive analytics.
     - Deploy inference service via FastAPI for real-time predictions.

### Documented Trade-Offs ###

1. **Schema Inference & Mapping**
   - *Trade-off:* Using fuzzy matching / synonyms for dynamic column mapping works for a POC, but accuracy may degrade with noisy real-world data.  
   - *Alternative:* Elasticsearch or NLP embeddings (semantic similarity) can improve robustness, at the cost of increased infrastructure and operational complexity.

2. **Processing Engine**
   - *Trade-off:* Pandas is fast and simple for small datasets, but does not scale well to millions of rows.  
   - *Alternative:* Apache Spark offers distributed processing at scale, but introduces cluster management overhead and higher operational costs.

3. **Data Ingestion & Async Task Processing**
   - *Trade-off:* Direct file upload into FastAPI and using BackgroundTasks is simple and fast for prototyping, but lacks reliability guarantees.  
   - *Alternative:* Introducing Kafka (or similar message queues) adds durability, replayability, and fault tolerance — but adds deployment complexity.

4. **Storage**
   - *Trade-off:* Local csv, excel, and other data inputs and JSON outputs are quick to implement and easy to debug, but don’t scale across multiple nodes or analysts.  
   - *Alternative:* Using Blob Storage and Databricks / Delta Lake ensures governance, lineage, versioning, and opens ML/AI use cases, but comes with vendor lock-in and cost.

5. **AI-Like Insights**
   - *Trade-off:* `Anomalies Detection`, `AI Insights`, and `AI Narrative` are **rules-based**, not true ML/AI.  
   - *Alternative:* Replace with **ML/AI models** for predictive analytics, adaptive insights, and more nuanced anomaly detection.

5. **Deployment**
   - *Trade-off:* Docker Compose is excellent for local demos, but unsuitable for production at scale.  
   - *Alternative:* Kubernetes (or Databricks Jobs) would allow scaling services independently, but requires orchestration expertise.


### Future Scalability ###

- **Unified Schema Approach**: By enforcing a canonical schema (with synonym/embedding matching), new datasets can be onboarded consistently without rewriting transformations.  
- **Distributed Processing (Spark)**: Migrating from Pandas → Spark provides a clear scalability path from thousands → billions of rows without rewriting business logic.  
- **Reliable Ingestion (Kafka)**: Adding a Kafka ingestion layer ensures the system can handle bursty investor uploads, guarantee no data loss, and enable real-time streaming use cases.  
- **Governance & ML/AI (Databricks)**: Centralizing outputs in Blob Storage and Databricks provides scalability, observability, reproducibility, and unlocks downstream ML models (e.g., anomaly detection on concentration risk).  
- **Dynamic Column Matching (Elasticsearch/NLP)**: Replacing naive fuzzy matching with semantic similarity provides long-term robustness as datasets and naming conventions grow.  
- **Rules-Based Insights (`Anomalies Detection`, `AI Insights`, and `AI Narrative`)**: Provides explainable, auditable, and fast insights for current datasets. Rules-based approach scales safely without model retraining, while still providing meaningful analytics for users. Later, it can or should be replaced or augmented with ML/AI models in the future for predictive capabilities.
- **Containerization & Orchestration**: The POC runs via Docker, but the same services can be deployed on Kubernetes for elastic scaling, high availability, and multi-tenant workloads.




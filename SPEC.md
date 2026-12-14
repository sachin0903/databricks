# Customer Data Pipeline – Specification

## 1. Architecture Requirements

The solution must follow the Medallion Architecture.

### Raw Layer
- Store original CSV files in Unity Catalog Volumes.
- Preserve original file contents.
- Organise files by source and ingestion date.
- Maintain file-level metadata.

### Bronze Layer
- Ingest Raw files into Delta tables.
- Preserve source attributes.
- Add ingestion metadata.
- Support incremental ingestion.
- Prevent duplicate ingestion.

### Silver Layer
- Validate incoming data.
- Standardise schemas and data types.
- Handle missing and invalid values.
- Deduplicate records using business keys.
- Capture rejected records.
- Support historical corrections where required.

### Gold Layer
- Produce business-ready datasets.
- Implement business transformations and aggregations.
- Provide consistent datasets for reporting and analytics.

## 2. Functional Requirements

### External Data Ingestion
- Support CSV files from external storage.
- Support multiple files per ingestion batch.
- Support configurable source locations.
- Handle incomplete and malformed files.
- Support safe retries and recovery.

### Data Processing
- Support incremental processing.
- Ensure idempotent execution.
- Track processing status.
- Maintain source-to-target lineage.
- Support reprocessing of historical data.

### Data Quality
- Validate mandatory fields.
- Validate data types and formats.
- Detect duplicate records.
- Identify invalid records.
- Maintain data quality metrics.

### Pipeline Orchestration
- Support scheduled execution.
- Define dependencies between processing stages.
- Handle failures and retries.
- Track execution status.

## 3. Non-Functional Requirements

### Reliability
- No silent data loss.
- Safe retries.
- Recoverable failures.
- Consistent processing state.

### Scalability
- Support increasing file volumes.
- Use distributed Spark processing.
- Avoid unnecessary data shuffling.

### Security
- Use Unity Catalog governance.
- Apply least-privilege access.
- Never hardcode credentials.
- Protect sensitive customer information.

### Observability
Capture:
- Pipeline execution status.
- Processing duration.
- Records read and written.
- Records rejected.
- Failure reasons.

## 4. Technology Requirements

- Databricks
- Python and PySpark
- Delta Lake
- Unity Catalog
- Databricks Workflows
- Databricks Asset Bundles
- pytest

## 5. Out of Scope

- Real-time streaming ingestion.
- Machine learning model development.
- Reporting frontend development.
- External provider system management.

## 6. Acceptance Criteria

- External CSV files can be ingested reliably.
- Bronze, Silver and Gold datasets are populated correctly.
- Reprocessing does not introduce duplicates.
- Invalid records can be identified and investigated.
- Failed pipeline executions can be recovered.
- Data lineage is maintained.

## 7. Open Questions

- Which external storage providers must be supported?
- What are the expected file volumes and sizes?
- What is the ingestion frequency?
- What are the business keys for deduplication?
- Should Silver support SCD Type 2?
- What are the retention requirements?
- What are the business definitions for Gold metrics?
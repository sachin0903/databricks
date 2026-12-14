# Customer Data Pipeline – Intent

## Purpose

Build a reliable, scalable and maintainable data engineering platform on Databricks to ingest external customer data and make it available for analytics and reporting.

## Business Problem

Customer data arrives from external providers in CSV format. The data may contain inconsistencies, duplicates, missing values and changing schemas.

We need a standardised platform to ingest, validate, transform and reconcile this data.

## Desired Outcome

Establish an automated data pipeline following the Medallion Architecture:

- Raw: Preserve original source files.
- Bronze: Store ingested source data.
- Silver: Produce cleansed and validated datasets.
- Gold: Provide business-ready datasets for analytics.

## Engineering Principles

- Reliable and idempotent processing.
- Incremental data ingestion.
- Data quality and traceability.
- Secure data access and governance.
- Recoverable pipeline failures.
- Observable processing.
- Maintainable and testable code.

## Technology Direction

- Databricks
- Python and PySpark
- Delta Lake
- Unity Catalog
- Databricks Workflows
- Databricks Asset Bundles

## Success Criteria

Deliver a reliable data platform that can process growing data volumes without data loss, support safe reprocessing and provide trusted datasets for downstream consumers.
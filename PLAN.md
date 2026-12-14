# Customer Data Pipeline – Implementation Plan

## 1. Proposed Architecture

Implement independent processing components for each Medallion layer.

Separate external file landing from Bronze ingestion to allow independent execution, monitoring and recovery.

## 2. Repository Structure

```text
customer-data-pipeline/
├── src/
│   └── customer_data_pipeline/
│       ├── ingestion/
│       ├── bronze/
│       ├── silver/
│       ├── gold/
│       └── common/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── resources/
│   └── jobs/
├── config/
│   ├── dev/
│   ├── test/
│   └── prod/
├── docs/
├── INTENT.md
├── SPEC.md
├── PLAN.md
├── CLAUDE.md
├── databricks.yml
└── pyproject.toml
```

Environment settings such as catalog names belong in the bundle targets in
`databricks.yml`. The `config/` directories hold only source definitions.

## 3. Implementation Phases

### Phase 1: Infrastructure and Foundation

- Configure Databricks workspace access.
- Configure Unity Catalog.
- Create catalogs and schemas.
- Create Raw Volumes.
- Configure environment-specific settings.
- Establish project structure and CI/CD.

### Phase 2: External File Ingestion

- Implement external source connectors.
- Implement file discovery and downloading.
- Validate file completeness.
- Calculate file checksums.
- Transfer files into Raw Volumes.
- Maintain file ingestion metadata.
- Implement retry and recovery mechanisms.

### Phase 3: Bronze Processing

- Read CSV files from Raw Volumes.
- Define source schemas.
- Ingest records into Delta tables.
- Add ingestion metadata.
- Implement incremental processing.
- Implement duplicate detection.
- Maintain ingestion checkpoints or processing state.

### Phase 4: Silver Processing

- Implement schema validation.
- Standardise column names and data types.
- Handle null and invalid values.
- Implement deduplication.
- Capture rejected records.
- Implement historical data handling where required.

### Phase 5: Gold Processing

- Define business datasets.
- Implement business transformations.
- Create aggregations and reporting metrics.
- Optimise tables based on query patterns.
- Document Gold datasets.

### Phase 6: Orchestration and Observability

- Create Databricks Workflows.
- Configure task dependencies.
- Configure retries and failure handling.
- Implement execution monitoring.
- Capture processing metrics.
- Configure alerts.

### Phase 7: Testing and Deployment

- Implement unit tests.
- Implement integration tests.
- Validate idempotency.
- Test failure recovery.
- Deploy using Databricks Asset Bundles.
- Validate development, test and production environments.

## 4. Technical Decisions Requiring Approval

Before implementation, evaluate:

- Auto Loader versus batch file ingestion.
- External storage connectivity approach.
- File processing and checkpoint strategy.
- Delta MERGE versus append-based ingestion.
- Schema evolution strategy.
- Deduplication and business key strategy.
- SCD Type 1 versus SCD Type 2.
- Partitioning and optimisation strategy.

## 5. Implementation Guidelines

- Implement one phase at a time.
- Break phases into small, reviewable tasks.
- Do not implement unresolved business rules.
- Keep infrastructure and business logic separate.
- Write tests alongside implementation.
- Update documentation when architecture changes.

## 6. Approval Process

This is a proposed implementation plan.

Review and approve the architecture and implementation approach before making code changes.

If implementation reveals missing requirements or architectural changes, update the relevant documentation and obtain approval before proceeding.
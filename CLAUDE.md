# Claude Code – Project Instructions

## Documentation

Always read these files before starting work:

1. INTENT.md – Understand project objectives.
2. SPEC.md – Understand functional and non-functional requirements.
3. PLAN.md – Understand the agreed implementation approach.

Treat these documents as the project source of truth.

## Development Principles

- Use Python and PySpark.
- Follow Medallion Architecture.
- Use Delta Lake for data tables.
- Use Unity Catalog for governance.
- Follow modular and testable design.
- Prioritise correctness and maintainability.

## Coding Standards

- Prefer DataFrame APIs over RDD APIs.
- Avoid unnecessary collect() and Pandas conversions.
- Use explicit schemas where practical.
- Avoid unnecessary Spark shuffles.
- Keep transformations modular.
- Never hardcode credentials or environment-specific settings.

## Data Engineering Standards

- Design processing to be idempotent.
- Handle incremental ingestion correctly.
- Preserve source lineage.
- Handle schema evolution deliberately.
- Capture invalid and rejected records.
- Ensure safe retries and recovery.
- Never silently discard data.

## Testing

Use pytest for unit tests.

Test valid records, invalid records, duplicates, empty files, malformed input, schema changes and retry scenarios.

Never claim tests have passed unless they were actually executed.

## Mandatory Development Workflow

Before writing or modifying code:

1. Read the relevant documentation.
2. Inspect the existing implementation.
3. Identify affected components.
4. Identify missing requirements and assumptions.
5. Propose a detailed implementation plan.
6. Explain risks and trade-offs.
7. Wait for explicit approval.

During implementation:

- Follow the approved plan.
- Make small, focused changes.
- Avoid unrelated refactoring.
- Do not silently change architecture.

After implementation:

- Run relevant tests.
- Review changes.
- Report files changed.
- Report tests executed and results.
- Highlight outstanding issues.

If requirements or architecture need to change, stop and propose documentation updates before proceeding.

Never assume that the existence of a plan means it has been approved.
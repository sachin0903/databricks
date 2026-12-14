# Customer Data Pipeline

Ingests customer CSV files from external providers into Databricks through Raw,
Bronze, Silver and Gold layers.

- [INTENT.md](INTENT.md): objectives
- [SPEC.md](SPEC.md): requirements and open questions
- [PLAN.md](PLAN.md): implementation plan

**Status:** foundation only. No ingestion or transformation code exists yet.

## Local setup (macOS)

```sh
brew install uv openjdk@17
export JAVA_HOME="$(brew --prefix openjdk@17)/libexec/openjdk.jdk/Contents/Home"
uv sync
```

`uv` downloads Python 3.12 if needed. Java is used only by local Spark tests.
The first Spark test also downloads the Delta Lake libraries (about 85 MB).

## Checks

```sh
uv run ruff format --check .
uv run ruff check .
uv run pytest                  # everything
uv run pytest -m "not spark"   # skips the tests that start Spark
```

Local tests use the Spark, Delta and Python versions of Databricks Runtime 18 LTS.
That runtime uses Java 21; local tests use Java 17.

## Source configuration

Each environment lists its sources in `config/<environment>/sources.yml`:

```yaml
sources:
  - name: crm                       # lower snake_case, unique
    location: s3://example-bucket/crm
    file_pattern: "*.csv"           # optional, this is the default
```

Never put credentials in this file. Locations containing a password or a query
string are rejected.

## Deployment

The bundle creates the four schemas and the Raw Volume. The catalog must already
exist. Deployment needs the Databricks CLI and these settings:

| Setting | Targets | Purpose |
|---|---|---|
| `DATABRICKS_HOST` or a CLI profile | all | Workspace to deploy to |
| `BUNDLE_VAR_catalog` | all | Catalog for the environment |
| `BUNDLE_VAR_service_principal` | all (any value in dev) | Identity that runs test and prod |

```sh
databricks bundle validate --target dev
databricks bundle deploy --target dev
```

The host is not tied to the target, so check the workspace shown by `validate`
before deploying.

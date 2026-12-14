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

The bundle creates the four schemas and the Raw Volume. Each catalog must already
exist.

| Workflow | Runs | Deploys to |
|---|---|---|
| `ci.yml` | On pull requests, and before dev and test deployments | Nothing |
| `deploy-dev.yml` | On every merge to `main` | dev |
| `deploy-test.yml` | On demand, from `main` | test |
| `deploy-prod.yml` | On demand, for a commit already deployed to test | prod |

To redeploy an earlier version to prod, give `deploy-prod.yml` its full commit SHA.

A deployment that would delete a schema or volume fails. Review and run such a
change by hand.

### One-time setup

Do this for each of `dev`, `test` and `prod`:

1. In Databricks, create a service principal with access to the workspace, and
   grant it `USE CATALOG` and `CREATE SCHEMA` on that environment's catalog only.
2. In GitHub, create an environment with the same name. Allow deployments only
   from `main`, and add a required reviewer to `prod`.
3. Add these variables to the GitHub environment. None of them is a secret.

   | Variable | Value |
   |---|---|
   | `DATABRICKS_HOST` | Workspace URL |
   | `DATABRICKS_CLIENT_ID` | Application ID of the service principal |
   | `BUNDLE_VAR_CATALOG` | Catalog name |

4. Let the GitHub environment sign in as the service principal:

   ```sh
   databricks account service-principal-federation-policy create <SP_NUMERIC_ID> --json '{
     "oidc_policy": {
       "issuer": "https://token.actions.githubusercontent.com",
       "audiences": ["<DATABRICKS_ACCOUNT_ID>"],
       "subject": "repo:<org>@<org-id>/<repo>@<repo-id>:environment:<environment>"
     }
   }'
   ```

   Repositories created before 15 July 2026 use `repo:<org>/<repo>:environment:<environment>`.
   See [Databricks: GitHub Actions authentication](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github).

### From your own machine

Deploy only to dev. This creates your own copy, separate from the one GitHub deploys.

```sh
databricks auth login --host https://<workspace-url>
export BUNDLE_VAR_catalog=<dev-catalog>
export BUNDLE_VAR_service_principal=unused   # required by the bundle, ignored in dev
databricks bundle validate --target dev
databricks bundle deploy --target dev
```

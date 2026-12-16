<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Schema Migrations and Versioning · fetched 2026-11-17 -->

# Schema Migrations and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/migrations.yml](.github/workflows/migrations.yml)
- [cmd/migrate/clickhouse.go](cmd/migrate/clickhouse.go)
- [cmd/migrate/postgres.go](cmd/migrate/postgres.go)
- [internal/pdf/service.go](internal/pdf/service.go)
- [internal/pdf/service_test.go](internal/pdf/service_test.go)
- [internal/testutil/mock_pdf_generator.go](internal/testutil/mock_pdf_generator.go)
- [internal/typst/typst.go](internal/typst/typst.go)
- [migrations/.hashes](migrations/.hashes)
- [migrations/versioned/README.md](migrations/versioned/README.md)
- [migrations/versioned/postgres/20260819000000_baseline.sql](migrations/versioned/postgres/20260819000000_baseline.sql)
- [scripts/internal/events.csv](scripts/internal/events.csv)
- [scripts/internal/replay_events_csv.go](scripts/internal/replay_events_csv.go)
- [scripts/migrations/adopt.sh](scripts/migrations/adopt.sh)
- [scripts/migrations/checksum-check.sh](scripts/migrations/checksum-check.sh)
- [scripts/migrations/generate.sh](scripts/migrations/generate.sh)
- [scripts/migrations/synccheck.sh](scripts/migrations/synccheck.sh)

</details>



This wiki page documents the schema migration and versioning architecture in the FlexPrice codebase. FlexPrice utilizes a deterministic, versioned migration pipeline combining `dbmate` for PostgreSQL and custom statement-split executioners for ClickHouse. This architecture replaces fragile runtime auto-migration mechanisms with reviewed, immutable SQL migration files while maintaining Ent as the declarative schema model and CI validation oracle.

---

## 1. The `migrations/` Directory Structure

The migration assets are organized under the `migrations/` directory. Versioned PostgreSQL migrations form a strict chronological timeline, beginning with a baseline snapshot.

```text
migrations/
├── .hashes                                  # SHA-256 checksum manifest for migration files
├── versioned/
│   ├── postgres/
│   │   ├── 20260819000000_baseline.sql     # Full schema baseline for fresh installs
│   │   └── 20260825000100_*.sql            # Incremental reviewed DDL changes
│   └── README.md                            # Operational guide for versioned migrations
└── clickhouse/                              # ClickHouse incremental migration scripts
```

*   **PostgreSQL Baseline (`20260819000000_baseline.sql`)**: Represents the complete schema snapshot derived from Ent [migrations/versioned/postgres/20260819000000_baseline.sql:1-20](). It is applied exclusively to fresh installations. Existing databases skip the baseline via an explicit adoption step and record subsequent version files [migrations/versioned/README.md:14-41]().
*   **Checksum Manifest (`.hashes`)**: Records SHA-256 hashes for all files in `migrations/versioned/postgres/`. This prevents silent modifications to migration files that have already been executed on target environments [migrations/.hashes:1-14](), [scripts/migrations/checksum-check.sh:3-4]().

Sources: `migrations/versioned/README.md`, `migrations/.hashes`, `migrations/versioned/postgres/20260819000000_baseline.sql`.

---

## 2. CLI Migration Entrypoints (`cmd/migrate`)

Migration execution is handled by dedicated CLI subcommands under `cmd/migrate`. These entrypoints enforce strict safety guards around timeouts, transaction boundaries, and index mutations.

### PostgreSQL Migrations (`cmd/migrate/postgres.go`)
The PostgreSQL migration command (`newPostgresCmd`) supports standard execution, dry-run previews, raw SQL file application (`runPostgresSQLFile`), and incremental deployment via `migrate postgres up` [cmd/migrate/postgres.go:21-53]().

To prevent production degradation, Ent auto-migration safety guards skip destructive operations (`schema.DropIndex`, `schema.DropColumn`, `schema.ModifyIndex`) unless explicit unsafe environment overrides are active (`FLEXPRICE_MIGRATE_UNSAFE=1` alongside `--allow-index-changes`) [cmd/migrate/postgres.go:143-162]().

### ClickHouse Migrations (`cmd/migrate/clickhouse.go`)
The ClickHouse entrypoint (`newClickHouseCmd`) scans `migrations/clickhouse` or applies a single `.sql` file [cmd/migrate/clickhouse.go:21-57](). It guarantees database creation (`CREATE DATABASE IF NOT EXISTS`) and executes statements individually using the native `clickhouse-go` protocol [cmd/migrate/clickhouse.go:64-105]().

`execWithRetry` handles transient ClickHouse Cloud replication lags (e.g., error code 517 `CANNOT_ASSIGN_ALTER` or "doesn't catchup with latest ALTER") by backing off and retrying automatically until replicas converge [cmd/migrate/clickhouse.go:153-179]().

```mermaid
graph TD
    subinfo["CLI Entrypoint Space"]
    CLI["cmd/migrate postgres / clickhouse"] --> PG[cmd/migrate/postgres.go runPostgresMigration]
    CLI --> CH[cmd/migrate/clickhouse.go runClickHouseMigrations]
    
    subengine["Execution Engine Space"]
    PG --> DBMate["dbmate / Ent Auto-Migrate"]
    CH --> CHDriver["clickhouse-go/v2 driver execWithRetry"]
    
    subdb["Database Storage Space"]
    DBMate --> PostgresDB[(PostgreSQL Database)]
    CHDriver --> ClickHouseDB[(ClickHouse Database)]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Migration CLI Execution Architecture mapping commands to database storage layers.*

Sources: `cmd/migrate/postgres.go`, `cmd/migrate/clickhouse.go`.

---

## 3. Automation Scripts and Developer Tooling

Developers and CI pipelines rely on helper scripts located under `scripts/migrations/` to draft, verify, and adopt database migrations.

*   **Migration Drafting (`scripts/migrations/generate.sh`)**: Builds a throwaway scratch database (`mig_draft`) from committed migrations, queries Ent for missing schema elements via `cmd/migrate postgres --dry-run`, and generates a reviewed SQL template populated with `IF NOT EXISTS` clauses for columns and tables [scripts/migrations/generate.sh:10-120]().
*   **Checksum Verification (`scripts/migrations/checksum-check.sh`)**: Computes SHA-256 digests of all versioned `.sql` files and asserts exact equality against `migrations/.hashes`, failing if any historical migration file was altered [scripts/migrations/checksum-check.sh:38-66]().
*   **Sync Check (`scripts/migrations/synccheck.sh`)**: Ensures that the migration timeline covers all schema requirements defined in the Ent models. It provisions two throwaway databases (`sync_a` via migration files, `sync_b` via migration files plus Ent auto-migration) and compares their structural fingerprints using `fingerprint.sql` [scripts/migrations/synccheck.sh:25-50]().
*   **Migration Adoption (`scripts/migrations/adopt.sh`)**: This script is used to mark existing databases as having applied a set of migrations without actually executing the DDL. This is crucial for existing deployments that have evolved their schema through other means (e.g., Ent AutoMigrate, DMS migration) and should not re-run historical migrations. It supports a `--dry-run` mode to preview the changes and can compare the target database's fingerprint against a reference [scripts/migrations/adopt.sh:1-116]().

```mermaid
graph TD
    sub_scripts["Script & Oracle Space"]
    Script["scripts/migrations/synccheck.sh"] --> DB_A[(Database sync_a: Migrations Only)]
    Script --> DB_B[(Database sync_b: Migrations + Ent Schema)]
    
    sub_oracle["Fingerprint Oracle Space"]
    DB_A --> FP_A[scripts/migrations/fingerprint.sql]
    DB_B --> FP_B[scripts/migrations/fingerprint.sql]
    
    FP_A --> Diff{diff -q}
    FP_B --> Diff
    Diff -- "Identical" --> Pass[Sync Check: OK]
    Diff -- "Mismatch" --> Fail[Sync Check: FAIL]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Sync-Check verification pipeline comparing migration end-states with Ent declarations.*

Sources: `scripts/migrations/generate.sh`, `scripts/migrations/checksum-check.sh`, `scripts/migrations/synccheck.sh`, `migrations/.hashes`, `scripts/migrations/adopt.sh`.

---

## 4. Continuous Integration Pipeline (`.github/workflows/migrations.yml`)

Migration integrity is enforced on every pull request and push to main/develop branches via GitHub Actions [.github/workflows/migrations.yml:1-30]().

The workflow executes the following sequential validation jobs:
1.  **Ent Codegen Check**: Runs `make generate-ent` and verifies that no uncommitted changes exist in `ent/` [.github/workflows/migrations.yml:86-96]().
2.  **Sync Check (`make migrate-check-sync`)**: Executes `synccheck.sh` to guarantee no schema additions were made in Ent without an accompanying migration [.github/workflows/migrations.yml:97-99]().
3.  **Checksum Check (`make migrate-check-checksum`)**: Validates that historical migrations remain untampered against `migrations/.hashes` [.github/workflows/migrations.yml:100-102]().
4.  **Chronological Order Check**: Runs `order-check.sh` to ensure new migration timestamps sort strictly after base branch commits [.github/workflows/migrations.yml:103-107]().
5.  **Replay from Zero**: Installs the entire migration timeline from an empty database using `dbmate` to confirm a fresh environment provisions cleanly [.github/workflows/migrations.yml:117-126]().
6.  **Deploy Command Simulation**: Executes `go run ./cmd/migrate postgres up` against fresh and legacy unadopted databases, asserting that legacy databases are correctly rejected with the expected adoption refusal message rather than silently corrupted [.github/workflows/migrations.yml:127-159]().

Sources: `.github/workflows/migrations.yml`.

---


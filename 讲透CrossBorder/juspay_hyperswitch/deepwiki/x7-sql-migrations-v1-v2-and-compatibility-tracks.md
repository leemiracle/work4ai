<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · extra page SQL Migrations (V1, V2, and Compatibility Tracks) · fetched 2026-11-17 -->

# SQL Migrations (V1, V2, and Compatibility Tracks)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/data/gateway_status_map.csv](.github/data/gateway_status_map.csv)
- [.github/workflows/CI-pr.yml](.github/workflows/CI-pr.yml)
- [.github/workflows/CI-push.yml](.github/workflows/CI-push.yml)
- [.github/workflows/cypress-tests-runner.yml](.github/workflows/cypress-tests-runner.yml)
- [.github/workflows/hotfix-pr-check.yml](.github/workflows/hotfix-pr-check.yml)
- [.github/workflows/migration-check.yaml](.github/workflows/migration-check.yaml)
- [.github/workflows/postman-collection-runner.yml](.github/workflows/postman-collection-runner.yml)
- [.github/workflows/pr-convention-checks.yml](.github/workflows/pr-convention-checks.yml)
- [.github/workflows/pr-title-spell-check.yml](.github/workflows/pr-title-spell-check.yml)
- [.github/workflows/validate-openapi-spec.yml](.github/workflows/validate-openapi-spec.yml)
- [justfile](justfile)
- [scripts/execute_cypress.sh](scripts/execute_cypress.sh)
- [v2_compatible_migrations/2024-07-29-155137_add_v2_soft_delete_db_enum/down.sql](v2_compatible_migrations/2024-07-29-155137_add_v2_soft_delete_db_enum/down.sql)
- [v2_compatible_migrations/2024-07-29-155137_add_v2_soft_delete_db_enum/up.sql](v2_compatible_migrations/2024-07-29-155137_add_v2_soft_delete_db_enum/up.sql)
- [v2_compatible_migrations/2024-08-28-081721_add_v2_columns/down.sql](v2_compatible_migrations/2024-08-28-081721_add_v2_columns/down.sql)
- [v2_compatible_migrations/2024-08-28-081721_add_v2_columns/up.sql](v2_compatible_migrations/2024-08-28-081721_add_v2_columns/up.sql)
- [v2_compatible_migrations/2024-08-28-081747_recreate_ids_for_v2/down.sql](v2_compatible_migrations/2024-08-28-081747_recreate_ids_for_v2/down.sql)
- [v2_compatible_migrations/2024-08-28-081747_recreate_ids_for_v2/up.sql](v2_compatible_migrations/2024-08-28-081747_recreate_ids_for_v2/up.sql)
- [v2_compatible_migrations/2024-08-28-081757_drop_not_null_constraints_on_v1_columns/down.sql](v2_compatible_migrations/2024-08-28-081757_drop_not_null_constraints_on_v1_columns/down.sql)
- [v2_compatible_migrations/2024-08-28-081757_drop_not_null_constraints_on_v1_columns/up.sql](v2_compatible_migrations/2024-08-28-081757_drop_not_null_constraints_on_v1_columns/up.sql)

</details>



This page documents the architecture and management of SQL migrations in HyperSwitch. To support the transition from the V1 API to the V2 API while maintaining data integrity and enabling a gradual migration path, the codebase utilizes three distinct migration tracks.

## Migration Tracks Overview

HyperSwitch manages database schema evolution through three separate directories, each serving a specific phase of the application lifecycle with ownership assigned to the `hyperswitch-framework` and `hyperswitch-kv-team` teams [[.github/CODEOWNERS:20-22]]().

| Track | Directory | Purpose |
|---|---|---|
| **Primary (V1)** | `migrations/` | Contains all migrations for the V1 production schema. This track is used to generate the primary Diesel schema `schema.rs`. |
| **Bridge (Compatibility)** | `v2_compatible_migrations/` | Contains migrations that augment V1 tables with V2-specific columns and relax constraints (like dropping `NOT NULL`), allowing V1 and V2 logic to coexist on the same database instance. |
| **V2 Native** | `v2_migrations/` | Contains fresh schema definitions for the V2-native environment used to generate the Diesel schema `schema_v2.rs`. |

### Data Flow and Schema Consistency

Diesel ORM is used to manage these migration tracks and generate corresponding schema files that reflect the evolving database structure for V1 and V2 code paths. The application chooses which schema and logic to use at compile time by Cargo feature flags: `v1` or `v2`.

This distinct organization allows the codebase to:

- Maintain the stable V1 schema and migrations for current production.
- Gradually introduce and maintain V2 schema changes and domain models in parallel.
- Support a compatibility track where V1 and V2 models coexist in the same database instance.

This is reflected in the `justfile` which defines recipes that dynamically select features, excluding or including V2 via `jq` filtering, for different CI checks (`clippy`, `check_v2`, `build_v2`, etc.) [[justfile:24-31]]() [[justfile:43-50]]() [[justfile:79-84]]().

**Schema Generation Flow:**

```mermaid
graph LR
    MigrationsV1["migrations/ (V1)"]
    MigrationsV2["v2_migrations/ (V2)"]
    DieselSchemaV1["crates/diesel_models/src/schema.rs"]
    DieselSchemaV2["crates/diesel_models/src/schema_v2.rs"]

    MigrationsV1 --> DieselSchemaV1
    MigrationsV2 --> DieselSchemaV2
```

- `migrations/` folder migrations produce `schema.rs` for V1 builds.
- `v2_migrations/` folder migrations produce `schema_v2.rs` for V2-native builds.

**Sources:**

- [[.github/CODEOWNERS:20-22]]()
- [[justfile:24-31]]()
- [[justfile:43-50]]()
- [[justfile:79-84]]()

---

## Compatibility Track Implementation

The compatibility track located in `v2_compatible_migrations/` enables a "blue-green" style upgrade where the same database instance supports both V1 and V2 logic simultaneously, easing migration by bridging schema differences.

### Key Operations in Compatibility Track

- **Adding V2 Columns:** E.g., introducing new identifiers as `VARCHAR` columns replacing `SERIAL` surrogate keys, allowing V2 logic to function alongside V1 [[v2_compatible_migrations/2024-08-28-081747_recreate_ids_for_v2/up.sql:1-23]]().

- **Relaxing Constraints:** Dropping `NOT NULL` from legacy V1 columns to allow nulls, making the schema flexible for both V1 and V2 (e.g., `org_id` in `organization` table, `merchant_id` in `merchant_account`) [[v2_compatible_migrations/2024-08-28-081757_drop_not_null_constraints_on_v1_columns/up.sql:3-51]]().

- **Index and Constraint Management:** Indexes and constraints adjusted or added to maintain query perf and data integrity on nullable columns shared by both tracks [[v2_compatible_migrations/2024-08-28-081757_drop_not_null_constraints_on_v1_columns/up.sql:6-20]]().

### Bridge Logic Diagram

This diagram illustrates how the Compatibility Track acts as a schema bridge facilitating simultaneous support for both V1 and V2 data models in the application code:

```mermaid
graph TD
    subgraph "V1_Domain_Space"
        V1_Code["router (feature=v1)"]
        V1_Schema["crates/diesel_models/src/schema.rs"]
    end

    subgraph "Compatibility_Bridge"
        Mig_AddCol["v2_compatible_migrations (Add V2 Columns)"]
        Mig_Relax["v2_compatible_migrations (Relax V1 Constraints)"]
    end

    subgraph "V2_Domain_Space"
        V2_Code["router (feature=v2)"]
        V2_Schema["crates/diesel_models/src/schema_v2.rs"]
    end

    V1_Schema -.->|"Relax V1 Constraints"| Mig_Relax
    Mig_AddCol -.->|"Add V2 Columns"| V2_Schema
    V1_Code -->|"Uses"| V1_Schema
    V2_Code -->|"Uses"| V2_Schema

    style Mig_AddCol stroke-dasharray: 5 5
    style Mig_Relax stroke-dasharray: 5 5
```

- The `Compatibility_Bridge` track contains migrations applied on top of V1 schema, modifying it to simultaneously serve V2 needs.
- This approach allows safe coexistence of V1 and V2 logics accessing the database, easing migration.

**Sources:**

- [[v2_compatible_migrations/2024-08-28-081747_recreate_ids_for_v2/up.sql:1-23]]()
- [[v2_compatible_migrations/2024-08-28-081757_drop_not_null_constraints_on_v1_columns/up.sql:1-79]]()
- [[justfile:75-89]]()

---

## Migration CI Checks

Automated CI workflows verify that migrations maintain schema integrity, are reversible, and keep Diesel schema files synchronized with the database state.

### Workflow: `migration-check.yaml`

The key CI job `migration_verify` validates the correctness and consistency of migrations through:

1. **V1 Track Validation:**
   - Running all V1 migrations via `just migrate run --locked-schema`.
   - Validating reversibility by `just migrate redo --locked-schema --all`, ensuring `up.sql` and `down.sql` files are always in sync [[.github/workflows/migration-check.yaml:71-77]]().

2. **Database Reset:**
   - Cleanly dropping and recreating the test database between V1 and V2 runs using `just resurrect hyperswitch_db` to avoid interference [[.github/workflows/migration-check.yaml:67-81]]().

3. **V2 Track Validation:**
   - Running all V2 migrations using `just migrate_v2 run --locked-schema`.
   - Running `just migrate_v2 redo --locked-schema --all` for reversibility checks [[.github/workflows/migration-check.yaml:83-89]]().

### Integration with Postman Tests

The `postman-collection-runner.yml` workflow sets up a Postgres database, applies migrations, and then runs Postman-based integration tests against the local server. This validates that migrations result in a consistent schema usable by the server and API clients [[.github/workflows/postman-collection-runner.yml:36-48]]() [[.github/workflows/postman-collection-runner.yml:123-123]]().

**Sources:**
- [[.github/workflows/migration-check.yaml:71-77]]()
- [[.github/workflows/migration-check.yaml:67-81]]()
- [[.github/workflows/migration-check.yaml:83-89]]()
- [[.github/workflows/postman-collection-runner.yml:36-48]]()
- [[.github/workflows/postman-collection-runner.yml:123-123]]()

---

## Domain Model and Schema Mapping

This diagram maps the three migration directory tracks to their generated Diesel schema files, and how those feed into the respective compiled `router` binaries which depend on specific feature flags.

```mermaid
graph LR
    subgraph "Database_Tracks"
        Table_Migrations["migrations/ (V1 Primary)"]
        Table_V2_Mig["v2_migrations/ (V2 Native)"]
        Table_Comp_Mig["v2_compatible_migrations/ (Bridge)"]
    end

    subgraph "Crate_Diesel_Models"
        Schema_V1["crates/diesel_models/src/schema.rs"]
        Schema_V2["crates/diesel_models/src/schema_v2.rs"]
    end

    subgraph "Application_Logic"
        V1_Router["router binary (feature=v1)"]
        V2_Router["router binary (feature=v2)"]
    end

    Table_Migrations --> Schema_V1
    Table_Comp_Mig -.-> Schema_V1
    Table_V2_Mig --> Schema_V2

    Schema_V1 --> V1_Router
    Schema_V2 --> V2_Router
```

- `migrations/` and `v2_compatible_migrations/` together produce the V1 schema (`schema.rs`).
- `v2_migrations/` produces the V2-native schema (`schema_v2.rs`).
- The `router` binaries conditionally compile against `schema.rs` or `schema_v2.rs` based on the enabled Cargo feature (`v1` or `v2`).

This separation allows maintaining clean boundaries between legacy and next-generation platform logic with distinct schema representations.

**Sources:**

- [[.github/CODEOWNERS:20-22]]()
- [[justfile:24-50]]()
- [[justfile:75-89]]()

---

## Best Practices for Adding Migrations

When adding or modifying SQL migrations, the following guidelines should be followed:

1. **Correct Track Placement:**
   - Add migrations to the correct directory aligned with target API and schema:
     - Use `migrations/` for primary V1 schema changes.
     - Use `v2_compatible_migrations/` for compatibility bridge changes.
     - Use `v2_migrations/` for clean V2 schema deployments [[.github/CODEOWNERS:20-22]]().

2. **Migration Reversibility:**
   - Each migration's `up.sql` must be complemented by a proper `down.sql` to enable reversible migrations, crucial for rollback and development cycles [[v2_compatible_migrations/2024-08-28-081757_drop_not_null_constraints_on_v1_columns/down.sql:1-59]]().

3. **Schema Locking During Migration:**
   - Always run `just migrate run --locked-schema` (and `just migrate_v2 run --locked-schema`) to generate Diesel schema files locked exactly to the applied migrations, preventing schema drift [[.github/workflows/migration-check.yaml:73-89]]().

4. **OpenAPI Spec Synchronization:**
   - If migrations add or change public API schema elements, regenerate OpenAPI specs for V1 and V2 with:
     ```bash
     cargo run -p openapi --features v1
     cargo run -p openapi --features v2
     ```
   - Validate the specs using `swagger-cli` and commit updated JSON specs to keep client docs in sync [[.github/workflows/validate-openapi-spec.yml:61-84]]().

**Sources:**
- [[.github/CODEOWNERS:20-22]]()
- [[v2_compatible_migrations/2024-08-28-081757_drop_not_null_constraints_on_v1_columns/down.sql:1-59]]()
- [[.github/workflows/migration-check.yaml:73-89]]()
- [[.github/workflows/validate-openapi-spec.yml:61-84]]()

---

This structured and multi-track migration strategy ensures that HyperSwitch can evolve safely and incrementally, supporting stable legacy workloads alongside next-generation platform features with strong CI validation and developer confidence.

# END of 5.2.1 SQL Migrations (V1, V2, and Compatibility Tracks)

---

### Mermaid Diagrams Summary

```mermaid
graph LR
    MigrationsV1["migrations/ (V1)"]
    MigrationsV2["v2_migrations/ (V2)"]
    DieselSchemaV1["crates/diesel_models/src/schema.rs"]
    DieselSchemaV2["crates/diesel_models/src/schema_v2.rs"]

    MigrationsV1 --> DieselSchemaV1
    MigrationsV2 --> DieselSchemaV2
```

```mermaid
graph TD
    subgraph "V1_Domain_Space"
        V1_Code["router (feature=v1)"]
        V1_Schema["crates/diesel_models/src/schema.rs"]
    end

    subgraph "Compatibility_Bridge"
        Mig_AddCol["v2_compatible_migrations (Add V2 Columns)"]
        Mig_Relax["v2_compatible_migrations (Relax V1 Constraints)"]
    end

    subgraph "V2_Domain_Space"
        V2_Code["router (feature=v2)"]
        V2_Schema["crates/diesel_models/src/schema_v2.rs"]
    end

    V1_Schema -.->|"Relax V1 Constraints"| Mig_Relax
    Mig_AddCol -.->|"Add V2 Columns"| V2_Schema
    V1_Code -->|"Uses"| V1_Schema
    V2_Code -->|"Uses"| V2_Schema

    style Mig_AddCol stroke-dasharray: 5 5
    style Mig_Relax stroke-dasharray: 5 5
```

```mermaid
graph LR
    subgraph "Database_Tracks"
        Table_Migrations["migrations/ (V1 Primary)"]
        Table_V2_Mig["v2_migrations/ (V2 Native)"]
        Table_Comp_Mig["v2_compatible_migrations/ (Bridge)"]
    end

    subgraph "Crate_Diesel_Models"
        Schema_V1["crates/diesel_models/src/schema.rs"]
        Schema_V2["crates/diesel_models/src/schema_v2.rs"]
    end

    subgraph "Application_Logic"
        V1_Router["router binary (feature=v1)"]
        V2_Router["router binary (feature=v2)"]
    end

    Table_Migrations --> Schema_V1
    Table_Comp_Mig -.-> Schema_V1
    Table_V2_Mig --> Schema_V2

    Schema_V1 --> V1_Router
    Schema_V2 --> V2_Router
```

---

## References and Citations

- Code ownership for migration directories: [[.github/CODEOWNERS:20-22]]()
- Migration SQL files in `v2_compatible_migrations/`:
  - Recreating IDs for V2: [[v2_compatible_migrations/2024-08-28-081747_recreate_ids_for_v2/up.sql:1-23]]()
  - Dropping NOT NULL constraints on V1 columns: [[v2_compatible_migrations/2024-08-28-081757_drop_not_null_constraints_on_v1_columns/up.sql:1-79]]()
  - Corresponding down.sql for reversibility: [[v2_compatible_migrations/2024-08-28-081757_drop_not_null_constraints_on_v1_columns/down.sql:1-59]]()
- `justfile` features and commands controlling v1 and v2 compilation and lint runs: [[justfile:20-54]](), [[justfile:75-89]]()
- Migration CI Workflow validating migrations and Diesel schema: [[.github/workflows/migration-check.yaml:22-90]]()
- Postman runner and migration setup for integration testing: [[.github/workflows/postman-collection-runner.yml:36-48]](), [[.github/workflows/postman-collection-runner.yml:123-123]]()
- OpenAPI spec validation post-migrations: [[.github/workflows/validate-openapi-spec.yml:61-84]]()

---

This completes the documentation for SQL migrations support and CI validation across V1, V2, and compatibility tracks within HyperSwitch.

---


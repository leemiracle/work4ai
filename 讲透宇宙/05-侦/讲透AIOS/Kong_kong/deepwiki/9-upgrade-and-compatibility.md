<!-- source: DeepWiki mcp.deepwiki.com · repo Kong/kong · page 9 Upgrade and Compatibility · fetched 2026-11-16 -->

# Upgrade and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.requirements](.requirements)
- [CHANGELOG.md](CHANGELOG.md)
- [COPYRIGHT](COPYRIGHT)
- [UPGRADE.md](UPGRADE.md)
- [build/openresty/wasmx/filters/variables.bzl](build/openresty/wasmx/filters/variables.bzl)
- [build/openresty/wasmx/wasmx_repositories.bzl](build/openresty/wasmx/wasmx_repositories.bzl)
- [changelog/3.8.0/kong/bump-wasmtime.yml](changelog/3.8.0/kong/bump-wasmtime.yml)
- [changelog/unreleased/kong/bump-ngx-wasm-module.yml](changelog/unreleased/kong/bump-ngx-wasm-module.yml)
- [changelog/unreleased/kong/feat-cors-skip-return-acao-when-no-origin-in-request.yml](changelog/unreleased/kong/feat-cors-skip-return-acao-when-no-origin-in-request.yml)
- [changelog/unreleased/kong/fix-cors-allow-empty-string-origin.yml](changelog/unreleased/kong/fix-cors-allow-empty-string-origin.yml)
- [changelog/unreleased/kong/remove-datakit.yml](changelog/unreleased/kong/remove-datakit.yml)
- [kong-admin-api.yml](kong-admin-api.yml)
- [kong/clustering/compat/removed_fields.lua](kong/clustering/compat/removed_fields.lua)
- [kong/clustering/config_helper.lua](kong/clustering/config_helper.lua)
- [kong/db/migrations/core/005_120_to_130.lua](kong/db/migrations/core/005_120_to_130.lua)
- [kong/db/migrations/core/007_140_to_150.lua](kong/db/migrations/core/007_140_to_150.lua)
- [kong/db/migrations/core/008_150_to_200.lua](kong/db/migrations/core/008_150_to_200.lua)
- [kong/db/migrations/core/009_200_to_210.lua](kong/db/migrations/core/009_200_to_210.lua)
- [kong/db/migrations/core/010_210_to_211.lua](kong/db/migrations/core/010_210_to_211.lua)
- [kong/db/migrations/core/016_280_to_300.lua](kong/db/migrations/core/016_280_to_300.lua)
- [kong/db/migrations/operations/200_to_210.lua](kong/db/migrations/operations/200_to_210.lua)
- [kong/db/migrations/operations/212_to_213.lua](kong/db/migrations/operations/212_to_213.lua)
- [kong/db/schema/entities/ca_certificates.lua](kong/db/schema/entities/ca_certificates.lua)
- [kong/db/schema/entities/vaults.lua](kong/db/schema/entities/vaults.lua)
- [kong/meta.lua](kong/meta.lua)
- [kong/plugins/acl/migrations/002_130_to_140.lua](kong/plugins/acl/migrations/002_130_to_140.lua)
- [kong/plugins/acl/migrations/003_200_to_210.lua](kong/plugins/acl/migrations/003_200_to_210.lua)
- [kong/plugins/acl/migrations/004_212_to_213.lua](kong/plugins/acl/migrations/004_212_to_213.lua)
- [kong/plugins/bot-detection/migrations/001_200_to_210.lua](kong/plugins/bot-detection/migrations/001_200_to_210.lua)
- [kong/plugins/cors/handler.lua](kong/plugins/cors/handler.lua)
- [kong/plugins/cors/schema.lua](kong/plugins/cors/schema.lua)
- [kong/plugins/ip-restriction/migrations/001_200_to_210.lua](kong/plugins/ip-restriction/migrations/001_200_to_210.lua)
- [kong/plugins/oauth2/migrations/004_200_to_210.lua](kong/plugins/oauth2/migrations/004_200_to_210.lua)
- [kong/plugins/oauth2/migrations/005_210_to_211.lua](kong/plugins/oauth2/migrations/005_210_to_211.lua)
- [scripts/upgrade-tests/docker-compose.yml](scripts/upgrade-tests/docker-compose.yml)
- [scripts/upgrade-tests/luarocks-system-lua](scripts/upgrade-tests/luarocks-system-lua)
- [scripts/upgrade-tests/source-versions](scripts/upgrade-tests/source-versions)
- [scripts/upgrade-tests/test-upgrade-path.sh](scripts/upgrade-tests/test-upgrade-path.sh)
- [spec/01-unit/19-hybrid/02-clustering_spec.lua](spec/01-unit/19-hybrid/02-clustering_spec.lua)
- [spec/02-integration/04-admin_api/16-ca_certificates_routes_spec.lua](spec/02-integration/04-admin_api/16-ca_certificates_routes_spec.lua)
- [spec/02-integration/09-hybrid_mode/09-config-compat_spec.lua](spec/02-integration/09-hybrid_mode/09-config-compat_spec.lua)
- [spec/03-plugins/13-cors/01-access_spec.lua](spec/03-plugins/13-cors/01-access_spec.lua)
- [spec/03-plugins/13-cors/02-schema_spec.lua](spec/03-plugins/13-cors/02-schema_spec.lua)
- [spec/05-migration/db/migrations/core/016_280_to_300_spec.lua](spec/05-migration/db/migrations/core/016_280_to_300_spec.lua)
- [spec/05-migration/plugins/http-log/migrations/001_280_to_300_spec.lua](spec/05-migration/plugins/http-log/migrations/001_280_to_300_spec.lua)
- [spec/05-migration/plugins/post-function/migrations/001_280_to_300_spec.lua](spec/05-migration/plugins/post-function/migrations/001_280_to_300_spec.lua)
- [spec/05-migration/plugins/pre-function/migrations/001_280_to_300_spec.lua](spec/05-migration/plugins/pre-function/migrations/001_280_to_300_spec.lua)
- [spec/fixtures/custom_plugins/kong/plugins/with-migrations/migrations/001_14_to_15.lua](spec/fixtures/custom_plugins/kong/plugins/with-migrations/migrations/001_14_to_15.lua)

</details>



This document covers Kong Gateway's version upgrade procedures, compatibility matrices, and migration strategies. It details the technical implementation of Kong's migration system, upgrade patterns for different deployment modes, and the processes for maintaining backward compatibility across versions.

## Upgrade Strategies and Patterns

Kong Gateway implements a migration system designed to minimize downtime and ensure data integrity. The system supports multiple upgrade strategies depending on the deployment mode and version compatibility requirements.

### Blue/Green Migration Model

Kong's primary upgrade strategy for Traditional (database-backed) mode employs a Blue/Green migration pattern. This allows two Kong clusters to run simultaneously against the same database during the transition.

```mermaid
graph TB
    subgraph "Blue Cluster (Old Version)"
        BlueNodes["Blue Kong Nodes<br/>(v2.8.x)"]
        BlueDB["Shared Database<br/>(PostgreSQL)"]
    end
    
    subgraph "Green Cluster (New Version)"
        GreenNodes["Green Kong Nodes<br/>(v3.x)"]
    end
    
    subgraph "Migration Process"
        MigrationUp["kong migrations up<br/>(Non-destructive)"]
        MigrationFinish["kong migrations finish<br/>(Destructive)"]
    end
    
    LoadBalancer["Load Balancer"] --> BlueNodes
    LoadBalancer -.->|"Gradual Shift"| GreenNodes
    
    BlueNodes --> BlueDB
    GreenNodes --> BlueDB
    
    MigrationUp --> BlueDB
    MigrationFinish --> BlueDB
    
    TrafficShift["Traffic Management"] --> LoadBalancer
```

**Blue/Green Migration Workflow**

Sources: [UPGRADE.md:7-15](), [UPGRADE.md:112-124]()

### Version Prerequisites and Compatibility

Kong enforces version prerequisites to ensure safe upgrades. For example, upgrading to 3.0.x requires the cluster to be on at least 2.8.x first [UPGRADE.md:102-104]().

| Source Version | Target Version | Migration Strategy | Prerequisites |
|---------------|----------------|-------------------|---------------|
| 1.0.x - 2.2.x | 2.8.x | Blue/Green | [UPGRADE.md:104-104]() |
| 2.7.x or lower | 3.0.x | Two-step | Must upgrade to 2.8.1 first [UPGRADE.md:104-104]() |
| 2.8.x | 3.x | Blue/Green | Check breaking changes [UPGRADE.md:44-47]() |

Sources: [UPGRADE.md:38-48](), [UPGRADE.md:102-110]()

## Migration System Architecture

Kong's migration system is managed via the CLI and the `kong.db.migrations` modules. It uses a `schema_meta` table in the database to track the current state of applied migrations.

### Migration Phases

Kong uses a two-phase migration process to maintain compatibility with older nodes still running during an upgrade:

1.  **`kong migrations up`**: Performs non-destructive changes. New columns may be added with default values, and new tables are created. Old nodes can still read from and write to the database [UPGRADE.md:21-23]().
2.  **`kong migrations finish`**: Performs destructive changes. This phase removes deprecated columns and constraints that are no longer needed by the new version. Once this runs, old nodes are typically no longer compatible [UPGRADE.md:117-117]().

```mermaid
sequenceDiagram
    participant Admin as "Administrator"
    participant CLI as "kong CLI"
    participant DB as "Database (PostgreSQL)"
    
    Admin->>CLI: kong migrations up
    CLI->>DB: Apply non-destructive SQL
    Note over DB: e.g. ALTER TABLE ADD COLUMN ws_id
    DB-->>CLI: Success
    
    Note over Admin: Start New Version Nodes
    
    Admin->>CLI: kong migrations finish
    CLI->>DB: Apply destructive SQL/Cleanup
    Note over DB: e.g. ALTER TABLE DROP COLUMN old_field
    DB-->>CLI: Success
```

Sources: [UPGRADE.md:112-124](), [kong/db/migrations/operations/200_to_210.lua:28-52]()

## Hybrid Mode Compatibility

In Hybrid mode, the Control Plane (CP) and Data Plane (DP) must be coordinated. Kong 3.x CPs include logic to maintain compatibility with older DPs by stripping configuration fields that the older DP version does not recognize.

### Field Stripping for Older DPs

The CP uses a mapping of removed fields indexed by the DP's internal version number to transform configuration before synchronization.

```mermaid
graph TD
    subgraph "Control Plane (v3.10.x)"
        Config["Full Plugin Config<br/>(e.g. CORS with allow_origin_absent)"]
        CompatLogic["kong.clustering.compat.removed_fields"]
    end

    subgraph "Data Plane (v3.4.x)"
        OldDP["DP Node"]
    end

    Config --> CompatLogic
    CompatLogic -->|"Strip allow_origin_absent"| SyncPayload["Compatible Config"]
    SyncPayload -->|"WS Config Sync"| OldDP
```

**CP/DP Compatibility Transformation**

Sources: [kong/clustering/compat/removed_fields.lua:1-10](), [kong/clustering/compat/removed_fields.lua:232-254](), [spec/02-integration/09-hybrid_mode/09-config-compat_spec.lua:123-150]()

### Removed Fields Registry Example
The file `kong/clustering/compat/removed_fields.lua` defines which fields to remove based on the DP version. For instance, for DPs older than 3.10.0, the `cors` plugin's `allow_origin_absent` field is stripped [kong/clustering/compat/removed_fields.lua:233-236]().

## Dependency and Runtime Updates

Kong's core is built on OpenResty and specific versions of OpenSSL and LuaRocks. These are tracked in the `.requirements` file.

| Component | Version | Source |
|-----------|---------|--------|
| OpenResty | 1.27.1.2 | [.requirements:3]() |
| OpenSSL | 3.4.1 | [.requirements:7]() |
| LuaRocks | 3.12.2 | [.requirements:5]() |
| Wasmtime | 26.0.0 | [.requirements:29]() |

### OpenResty and Nginx Templates
Upgrades often involve changes to the Nginx configuration templates located in `kong/templates/`. Users with custom Nginx templates must diff their versions against the new Kong templates to ensure compatibility [UPGRADE.md:62-76]().

```bash
# Example diff for template changes
git diff -w 2.8.0 3.0.0 kong/templates/nginx_kong*.lua
```

Sources: [UPGRADE.md:73-76](), [kong/meta.lua:26-29]()

## Version Metadata
The gateway version is centrally defined in `kong/meta.lua`. This metadata is used for `kong -v` commands and internal compatibility checks.

```lua
-- kong/meta.lua
local version = {
  major = 3,
  minor = 10,
  patch = 0,
}
```

Sources: [kong/meta.lua:1-13]()

## Upgrade Fixes and Changelog
The `CHANGELOG.md` tracks bug fixes and feature additions that may impact compatibility. Recent fixes include:
*   **AI Plugins**: Fixed issues with trailing URLs and streaming responses [CHANGELOG.md:90-95]().
*   **CORS**: Fixed issues with empty string origins [CHANGELOG.md:199-200]().
*   **Memory**: Optimization of memory usage in `lua-resty-events` [CHANGELOG.md:116-117]().

Sources: [CHANGELOG.md:26-100]()

---


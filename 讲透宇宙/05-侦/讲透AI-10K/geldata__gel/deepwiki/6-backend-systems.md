<!-- source: DeepWiki mcp.deepwiki.com · repo geldata/gel · page 6 Backend Systems · fetched 2026-11-19 -->

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/auth/webauthn.rst](docs/reference/auth/webauthn.rst)
- [edb/buildmeta.py](edb/buildmeta.py)
- [edb/edgeql/compiler/config.py](edb/edgeql/compiler/config.py)
- [edb/ir/staeval.py](edb/ir/staeval.py)
- [edb/ir/statypes.py](edb/ir/statypes.py)
- [edb/lib/_testmode.edgeql](edb/lib/_testmode.edgeql)
- [edb/lib/cfg.edgeql](edb/lib/cfg.edgeql)
- [edb/lib/ext/auth.edgeql](edb/lib/ext/auth.edgeql)
- [edb/lib/schema.edgeql](edb/lib/schema.edgeql)
- [edb/pgsql/common.py](edb/pgsql/common.py)
- [edb/pgsql/compiler/config.py](edb/pgsql/compiler/config.py)
- [edb/pgsql/metaschema.py](edb/pgsql/metaschema.py)
- [edb/pgsql/types.py](edb/pgsql/types.py)
- [edb/protocol/messages.py](edb/protocol/messages.py)
- [edb/protocol/protocol.pyx](edb/protocol/protocol.pyx)
- [edb/server/bootstrap.py](edb/server/bootstrap.py)
- [edb/server/compiler/sertypes.py](edb/server/compiler/sertypes.py)
- [edb/server/config/__init__.py](edb/server/config/__init__.py)
- [edb/server/config/ops.py](edb/server/config/ops.py)
- [edb/server/config/spec.py](edb/server/config/spec.py)
- [edb/server/config/types.py](edb/server/config/types.py)
- [edb/server/defines.py](edb/server/defines.py)
- [edb/server/protocol/auth_ext/apple.py](edb/server/protocol/auth_ext/apple.py)
- [edb/server/protocol/auth_ext/azure.py](edb/server/protocol/auth_ext/azure.py)
- [edb/server/protocol/auth_ext/base.py](edb/server/protocol/auth_ext/base.py)
- [edb/server/protocol/auth_ext/config.py](edb/server/protocol/auth_ext/config.py)
- [edb/server/protocol/auth_ext/data.py](edb/server/protocol/auth_ext/data.py)
- [edb/server/protocol/auth_ext/email.py](edb/server/protocol/auth_ext/email.py)
- [edb/server/protocol/auth_ext/email_password.py](edb/server/protocol/auth_ext/email_password.py)
- [edb/server/protocol/auth_ext/errors.py](edb/server/protocol/auth_ext/errors.py)
- [edb/server/protocol/auth_ext/github.py](edb/server/protocol/auth_ext/github.py)
- [edb/server/protocol/auth_ext/google.py](edb/server/protocol/auth_ext/google.py)
- [edb/server/protocol/auth_ext/http.py](edb/server/protocol/auth_ext/http.py)
- [edb/server/protocol/auth_ext/local.py](edb/server/protocol/auth_ext/local.py)
- [edb/server/protocol/auth_ext/magic_link.py](edb/server/protocol/auth_ext/magic_link.py)
- [edb/server/protocol/auth_ext/oauth.py](edb/server/protocol/auth_ext/oauth.py)
- [edb/server/protocol/auth_ext/slack.py](edb/server/protocol/auth_ext/slack.py)
- [edb/server/protocol/auth_ext/util.py](edb/server/protocol/auth_ext/util.py)
- [edb/server/protocol/auth_ext/webauthn.py](edb/server/protocol/auth_ext/webauthn.py)
- [edb/server/protocol/auth_ext/webhook.py](edb/server/protocol/auth_ext/webhook.py)
- [edb/testbase/connection.py](edb/testbase/connection.py)
- [tests/test_edgeql_datatypes.py](tests/test_edgeql_datatypes.py)
- [tests/test_edgeql_introspection.py](tests/test_edgeql_introspection.py)
- [tests/test_edgeql_sys.py](tests/test_edgeql_sys.py)
- [tests/test_http_ext_auth.py](tests/test_http_ext_auth.py)
- [tests/test_protocol.py](tests/test_protocol.py)
- [tests/test_server_config.py](tests/test_server_config.py)

</details>



This document provides an overview of EdgeDB's backend infrastructure - the core components that power EdgeDB's functionality. EdgeDB is built on top of PostgreSQL, extending it with a rich type system, a powerful query language (EdgeQL), and additional features like schema management and authentication.

For detailed information about specific backend components, refer to the following pages:
- [Metadata Schema](#6.1) - Covers how EdgeDB stores and manages metadata in PostgreSQL
- [Authentication](#6.2) - Details EdgeDB's authentication mechanisms
- [Protocol and Serialization](#6.3) - Explains EdgeDB's client-server protocol and type serialization

## Core Database Architecture

EdgeDB uses PostgreSQL as its storage engine while providing a completely different data model and query language on top. The EdgeDB server communicates with PostgreSQL through a specialized adapter layer.

```mermaid
graph TD
    subgraph "Client Layer"
        Client["Client Application"]
        EdgeQLProtocol["EdgeDB Protocol"]
    end
    
    subgraph "EdgeDB Server"
        ServerInstance["Server Instance"]
        Tenant["Tenant"]
        DBView["Database View"]
        CompilerPool["Compiler Pool"]
        
        subgraph "Backend Systems"
            MetaSchema["Metadata Schema"]
            QueryCache["QueryCacheTable"]
            AuthConfig["Authentication"]
            ConfigSystem["Configuration"]
            TypeSerializer["Type System"]
        end
    end
    
    subgraph "PostgreSQL"
        PGCluster["PostgreSQL Cluster"]
        SystemDB["EDGEDB_SYSTEM_DB"]
        TemplateDB["EDGEDB_TEMPLATE_DB"]
        UserDBs["User Databases"]
    end
    
    Client --> EdgeQLProtocol
    EdgeQLProtocol --> ServerInstance
    ServerInstance --> Tenant
    Tenant --> DBView
    DBView --> CompilerPool
    
    DBView --> MetaSchema
    DBView --> QueryCache
    DBView --> AuthConfig
    DBView --> ConfigSystem
    DBView --> TypeSerializer
    
    MetaSchema --> PGCluster
    QueryCache --> PGCluster
    AuthConfig --> PGCluster
    ConfigSystem --> PGCluster
    TypeSerializer --> PGCluster
    
    PGCluster --> SystemDB
    PGCluster --> TemplateDB
    PGCluster --> UserDBs
```

The server architecture supports multiple tenants, with each tenant having access to one or more databases. The EdgeDB server manages connections to the PostgreSQL cluster, compiles EdgeQL queries to SQL, and handles serialization and deserialization of data.

Sources:
- [edb/server/bootstrap.py](edb/server/bootstrap.py)
- [edb/server/defines.py](edb/server/defines.py)
- [edb/buildmeta.py](edb/buildmeta.py)

## Bootstrap Process

EdgeDB server initialization follows a carefully orchestrated bootstrap process. This process includes detecting the cluster mode, creating necessary roles, setting up databases, and applying schema transformations.

```mermaid
sequenceDiagram
    participant BootstrapContext
    participant PGCluster as "PostgreSQL Cluster"
    participant SuperGroup as "EDGEDB_SUPERGROUP"
    participant SuperUser as "EDGEDB_SUPERUSER"
    participant TemplateDB as "EDGEDB_TEMPLATE_DB"
    participant SystemDB as "EDGEDB_SYSTEM_DB"
    
    BootstrapContext->>PGCluster: _get_cluster_mode()
    PGCluster-->>BootstrapContext: ClusterMode (pristine/regular/single_role/single_database)
    
    BootstrapContext->>PGCluster: _ensure_edgedb_supergroup()
    PGCluster-->>BootstrapContext: SuperGroup created
    
    BootstrapContext->>PGCluster: _ensure_edgedb_role(EDGEDB_SUPERUSER)
    PGCluster-->>BootstrapContext: SuperUser created
    
    BootstrapContext->>PGCluster: _create_edgedb_template_database()
    PGCluster-->>BootstrapContext: TemplateDB created
    
    BootstrapContext->>TemplateDB: _execute_ddl(schema)
    TemplateDB-->>BootstrapContext: Schema applied
    
    BootstrapContext->>SystemDB: _store_static_bin_cache()
    SystemDB-->>BootstrapContext: Cache stored
```

The bootstrap process handles different cluster modes:
- **ClusterMode.pristine**: A new PostgreSQL cluster with no EdgeDB instances
- **ClusterMode.regular**: An existing cluster with EdgeDB instances
- **ClusterMode.single_role**: A PostgreSQL cluster with a single role for all EdgeDB instances
- **ClusterMode.single_database**: A PostgreSQL database with EdgeDB running in a single database

Sources:
- [edb/server/bootstrap.py:355-465](edb/server/bootstrap.py:355-465)
- [edb/server/bootstrap.py:468-494](edb/server/bootstrap.py:468-494)
- [edb/server/bootstrap.py:231-244](edb/server/bootstrap.py:231-244)

## Metadata Schema

EdgeDB stores its metadata in PostgreSQL tables. This metadata includes type information, schema definitions, instance data, and query cache.

Key components of the metadata schema include:

1. **InstDataTable**: Stores instance-specific binary data in the `edgedbinstdata` schema, with columns for key, binary, text, and JSON data
2. **QueryCacheTable**: Stores cached query plans in the `edgedb._query_cache` table
3. **DBConfigTable**: Stores database configuration in the `edgedb._db_config` table
4. Custom domains that extend PostgreSQL types:
   - BigintDomain: For precise integer representation
   - ConfigMemoryDomain: For representing memory configuration values
   - TimestampTzDomain: Timestamp with timezone clamped to years 0001-9999
   - DurationDomain: For interval without months or years components

These tables and domains are created during bootstrap and are essential for EdgeDB's operation.

Sources:
- [edb/pgsql/metaschema.py:137-183](edb/pgsql/metaschema.py:137-183)
- [edb/pgsql/metaschema.py:186-236](edb/pgsql/metaschema.py:186-236)
- [edb/server/bootstrap.py:496-537](edb/server/bootstrap.py:496-537)

## Type System Implementation

EdgeDB has a rich type system that is mapped to PostgreSQL types. This mapping is a crucial part of how EdgeDB extends PostgreSQL's capabilities.

```mermaid
graph TD
    subgraph "EdgeDB Type System"
        ScalarType["Scalar Types (std::str, std::int64)"]
        ObjectType["Object Types"]
        CollectionType["Collection Types (arrays, tuples)"]
        RangeType["Range Types"]
    end
    
    subgraph "Type Serialization"
        Descriptors["Type Descriptors"]
        subgraph "DescriptorTag"
            ScalarTag["SCALAR = b'\x03'"]
            ObjectTag["OBJECT = b'\x0a'"]
            ArrayTag["ARRAY = b'\x06'"]
            TupleTag["TUPLE = b'\x04'"]
            RangeTag["RANGE = b'\x09'"]
        end
        TypeRef["Type References"]
    end
    
    subgraph "PostgreSQL Types"
        PGBaseTypes["Base Types (text, int8)"]
        PGDomains["Domain Types (edgedbt.bigint_t)"]
        PGRanges["Range Types (int4range, edgedb.datetime_range_t)"]
    end
    
    ScalarType --> Descriptors
    ObjectType --> Descriptors
    CollectionType --> Descriptors
    RangeType --> Descriptors
    
    Descriptors --> ScalarTag
    Descriptors --> ObjectTag
    Descriptors --> ArrayTag
    Descriptors --> TupleTag
    Descriptors --> RangeTag
    
    Descriptors --> TypeRef
    TypeRef --> PGBaseTypes
    TypeRef --> PGDomains
    TypeRef --> PGRanges
```

EdgeDB's type system is mapped to PostgreSQL types through a series of type mappings and custom domains. The type mapping is defined in `base_type_name_map` in the `types.py` file:

| EdgeDB Type | PostgreSQL Type |
|-------------|----------------|
| std::str | text |
| std::int64 | int8 |
| std::decimal | numeric |
| std::bigint | edgedbt.bigint_t |
| std::uuid | uuid |
| std::datetime | edgedbt.timestamptz_t |
| std::duration | edgedbt.duration_t |
| cfg::memory | edgedbt.memory_t |

The type system also includes serialization and deserialization capabilities for all EdgeDB types, allowing them to be stored in and retrieved from PostgreSQL.

Sources:
- [edb/pgsql/types.py:45-97](edb/pgsql/types.py:45-97)
- [edb/server/compiler/sertypes.py:91-105](edb/server/compiler/sertypes.py:91-105)
- [edb/server/compiler/sertypes.py:298-341](edb/server/compiler/sertypes.py:298-341)

## Configuration System

EdgeDB's configuration system manages server, database, and session configurations. It supports different scopes (instance, database, session) and operations (SET, INSERT, RESET).

```mermaid
graph TD
    subgraph "Configuration System Structure"
        ConfigTypes["Config Types"]
        ConfigScopes["Config Scopes"]
        ConfigOps["Config Operations"]
    end
    
    subgraph "Config Types"
        ScalarConfig["Scalar Configs (int, str, bool)"]
        CompositeConfig["Composite Configs (Port, Auth)"]
        SetConfig["Set Configs (ports, auth_methods)"]
    end
    
    subgraph "Config Objects"
        InstanceConfig["cfg::InstanceConfig"]
        DatabaseConfig["cfg::DatabaseConfig"]
        SessionConfig["cfg::Config (session)"]
        ExtensionConfig["cfg::ExtensionConfig"]
    end
    
    subgraph "Storage and Operations"
        DBConfigTable["_db_config Table"]
        JSONSerialization["JSON Serialization (ops.to_json)"]
        ConfigLookup["Config Lookup (config.lookup)"]
        OpCode["OpCode (CONFIG_SET, CONFIG_ADD, CONFIG_REM)"]
    end
    
    ConfigTypes --> ScalarConfig
    ConfigTypes --> CompositeConfig
    ConfigTypes --> SetConfig
    
    ConfigScopes --> InstanceConfig
    ConfigScopes --> DatabaseConfig
    ConfigScopes --> SessionConfig
    
    InstanceConfig --> ExtensionConfig
    DatabaseConfig --> ExtensionConfig
    
    ConfigOps --> OpCode
    InstanceConfig --> JSONSerialization
    DatabaseConfig --> JSONSerialization
    SessionConfig --> JSONSerialization
    JSONSerialization --> DBConfigTable
    ConfigLookup --> DBConfigTable
```

The configuration system supports various types of configurations:

1. **Scalar configs**: Simple values like integers, strings, booleans
2. **Composite configs**: Complex types like ports, auth methods
3. **Set configs**: Collections of values

Configuration is stored in the database and can be queried and modified using EdgeQL. The configuration system handles validation, serialization, and deserialization of configuration data.

Sources:
- [edb/lib/cfg.edgeql:171-230](edb/lib/cfg.edgeql:171-230)
- [edb/server/config/ops.py:20-102](edb/server/config/ops.py:20-102)
- [tests/test_server_config.py:132-197](tests/test_server_config.py:132-197)

## Authentication System

EdgeDB supports multiple authentication methods through its extensible authentication framework.

```mermaid
graph TD
    subgraph "Authentication System"
        Router["HTTP Auth Router"]
        JWT["JWT Handling (SigningKey)"]
        AuthConfig["ext::auth::AuthConfig"]
    end
    
    subgraph "Authentication Methods"
        OAuth["OAuth Providers"]
        EmailPass["Email/Password"]
        WebAuthn["WebAuthn"]
        MagicLink["Magic Link"]
    end
    
    subgraph "OAuth Providers"
        GitHub["GitHubOAuthProvider"]
        Google["GoogleOAuthProvider"]
        Azure["AzureOAuthProvider"]
        Apple["AppleOAuthProvider"]
        Slack["SlackOAuthProvider"]
        Discord["DiscordOAuthProvider"]
        OIDC["OpenIDConnectProvider"]
    end
    
    subgraph "Authentication Data Types"
        Identity["ext::auth::Identity"]
        LocalIdentity["ext::auth::LocalIdentity"]
        EmailFactor["ext::auth::EmailFactor"]
        EmailPasswordFactor["ext::auth::EmailPasswordFactor"]
        WebAuthnFactor["ext::auth::WebAuthnFactor"]
        MagicLinkFactor["ext::auth::MagicLinkFactor"]
    end
    
    Router --> OAuth
    Router --> EmailPass
    Router --> WebAuthn
    Router --> MagicLink
    
    OAuth --> GitHub
    OAuth --> Google
    OAuth --> Azure
    OAuth --> Apple
    OAuth --> Slack
    OAuth --> Discord
    OAuth --> OIDC
    
    OAuth --> Identity
    EmailPass --> EmailPasswordFactor
    WebAuthn --> WebAuthnFactor
    MagicLink --> MagicLinkFactor
    
    EmailPasswordFactor --> EmailFactor
    WebAuthnFactor --> EmailFactor
    MagicLinkFactor --> EmailFactor
    EmailFactor --> LocalIdentity
    LocalIdentity --> Identity
    
    Router --> JWT
    AuthConfig --> Router
```

The authentication system uses JWT tokens for session management and integrates with various identity providers. The system is implemented as an extension package (`ext::auth`) that can be configured through EdgeQL.

Each authentication method is implemented as a handler in the HTTP Auth Router, which processes requests to specific endpoints like `/ext/auth/token`, `/ext/auth/authenticate`, and provider-specific routes like `/ext/auth/callback` for OAuth.

Sources:
- [edb/server/protocol/auth_ext/http.py:75-241](edb/server/protocol/auth_ext/http.py:75-241)
- [edb/lib/ext/auth.edgeql:26-96](edb/lib/ext/auth.edgeql:26-96)
- [tests/test_http_ext_auth.py:247-398](tests/test_http_ext_auth.py:247-398)

## Query Cache

EdgeDB implements a query cache to improve performance by reusing compiled queries. The query cache is stored in PostgreSQL and managed by the EdgeDB server.

The `QueryCacheTable` in the `edgedb` schema stores:
1. A UUID key for the query
2. The schema version (for invalidation)
3. Input (the query parameters)
4. Output (the compiled query)
5. Eviction SQL to execute when removing the entry
6. Creation timestamp

When a query is executed, EdgeDB first checks if it exists in the query cache. If it does, and the schema version matches, the cached query plan is used. Otherwise, the query is compiled and the result is stored in the cache.

The cache implementation includes functions like `EvictQueryCacheFunction` and `ClearQueryCacheFunction` that handle cache invalidation when schema changes occur.

Sources:
- [edb/pgsql/metaschema.py:186-209](edb/pgsql/metaschema.py:186-209)
- [edb/pgsql/metaschema.py:212-235](edb/pgsql/metaschema.py:212-235)
- [edb/server/defines.py:61-65](edb/server/defines.py:61-65)

## Multi-Tenant Architecture

EdgeDB supports multi-tenant deployments, where multiple EdgeDB instances can run on a single PostgreSQL cluster. Each tenant has its own set of databases and configuration.

The multi-tenant architecture uses:
1. Tenant ID prefixes for database and role names
2. Tenant-specific schema storage
3. Isolation between tenants

When running in multi-tenant mode, EdgeDB prefixes database and role names with the tenant ID to ensure uniqueness and isolation. This is implemented in functions like `get_database_backend_name` and `get_database_frontend_name`.

The system supports capabilities detection to determine whether a backend supports multi-tenant functionality, and the `MULTITENANT_TENANT_DESTROY_TIMEOUT` constant defines how long the system will wait for a tenant to be gracefully shut down when removed.

Sources:
- [edb/buildmeta.py:592-596](edb/buildmeta.py:592-596)
- [edb/pgsql/metaschema.py:1169-1239](edb/pgsql/metaschema.py:1169-1239)
- [edb/server/defines.py:102-103](edb/server/defines.py:102-103)

## Backend Data Types

EdgeDB extends PostgreSQL's type system with its own specialized data types that provide better semantics and validation. These types are implemented as PostgreSQL domains and custom serialization/deserialization logic.

Key domain types include:

| Domain Type | PostgreSQL Base | Purpose |
|-------------|-----------------|---------|
| edgedbt.bigint_t | numeric | Enforces zero digits after decimal point |
| edgedbt.memory_t | int8 | Represents memory amounts with proper validation |
| edgedbt.timestamptz_t | timestamptz | Timestamps clamped to years 0001-9999 |
| edgedbt.timestamp_t | timestamp | Local timestamps with year constraints |
| edgedbt.date_t | date | Dates clamped to years 0001-9999 |
| edgedbt.duration_t | interval | Duration without months or years |
| edgedbt.relative_duration_t | interval | Interval with arbitrary components |

These domain types ensure that EdgeDB's type constraints are enforced at the PostgreSQL level, providing an extra layer of data integrity.

The system also includes range types for each scalar type, allowing for efficient implementation of EdgeDB's range operators and functions.

Sources:
- [edb/pgsql/metaschema.py:340-489](edb/pgsql/metaschema.py:340-489)
- [edb/pgsql/types.py:45-105](edb/pgsql/types.py:45-105)
- [tests/test_edgeql_datatypes.py:52-77](tests/test_edgeql_datatypes.py:52-77)

## Configuration Backend Integration

EdgeDB's configuration system is deeply integrated with the PostgreSQL backend. Configuration values can affect both EdgeDB behavior and PostgreSQL settings.

```mermaid
graph TD
    subgraph "EdgeDB Config System"
        EdgeDBConfig["EdgeDB Configs"]
        ConfigAnnotations["Config Annotations"]
        ConfigTypes["Config Types"]
    end
    
    subgraph "PostgreSQL Integration"
        PGSettings["PostgreSQL Settings"]
        DatabaseSet["ALTER DATABASE SET"]
        FunctionsAlterDB["AlterCurrentDatabaseSet* Functions"]
    end
    
    subgraph "Config Flow"
        ConfigOps["Config Operations"]
        JSONStorage["JSON Storage"]
        ConfigApplication["Config Application"]
    end
    
    EdgeDBConfig --> ConfigAnnotations
    ConfigAnnotations --> PGIntegration["backend_setting Annotation"]
    PGIntegration --> PGSettings
    
    ConfigOps --> JSONStorage
    JSONStorage --> ConfigApplication
    ConfigApplication --> FunctionsAlterDB
    FunctionsAlterDB --> DatabaseSet
    DatabaseSet --> PGSettings
    
    ConfigTypes --> ScalarConfig["Scalar (int, str, bool)"]
    ConfigTypes --> ObjectConfig["Object (Auth, Port)"] 
    ConfigTypes --> EnumConfig["Enum (TriggerTiming, AllowBareDDL)"]
```

Key aspects of configuration backend integration:

1. **PostgreSQL Setting Mapping**: The `cfg::backend_setting` annotation marks EdgeDB settings that should be propagated to PostgreSQL.

2. **Setting Application Functions**: Functions like `AlterCurrentDatabaseSetString` and `AlterCurrentDatabaseSetArray` handle applying EdgeDB configuration to PostgreSQL settings.

3. **Config Copying**: The `CopyDatabaseConfigs` function copies PostgreSQL configuration parameters from one database to another, used during database creation.

This integration allows EdgeDB settings to control PostgreSQL behavior while providing a more user-friendly interface through EdgeQL configuration commands.

Sources:
- [edb/pgsql/metaschema.py:816-863](edb/pgsql/metaschema.py:816-863)
- [edb/lib/cfg.edgeql:194-203](edb/lib/cfg.edgeql:194-203)
- [edb/server/config/ops.py:20-102](edb/server/config/ops.py:20-102)

## Conclusion

EdgeDB's backend systems provide a solid foundation for its powerful features. Built on PostgreSQL, EdgeDB extends the database with a rich type system, schema management, authentication, and configuration capabilities. The backend systems are designed to be modular, extensible, and performant, making EdgeDB a robust database solution.

---


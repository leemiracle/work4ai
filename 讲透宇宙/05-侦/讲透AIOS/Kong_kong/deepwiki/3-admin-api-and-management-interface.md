<!-- source: DeepWiki mcp.deepwiki.com · repo Kong/kong · page 3 Admin API and Management Interface · fetched 2026-11-16 -->

# Admin API and Management Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/busted](bin/busted)
- [bin/kong](bin/kong)
- [changelog/unreleased/kong/fix-duplicate-content-type.yml](changelog/unreleased/kong/fix-duplicate-content-type.yml)
- [kong/api/api_helpers.lua](kong/api/api_helpers.lua)
- [kong/api/arguments.lua](kong/api/arguments.lua)
- [kong/api/arguments_decoder.lua](kong/api/arguments_decoder.lua)
- [kong/api/endpoints.lua](kong/api/endpoints.lua)
- [kong/api/init.lua](kong/api/init.lua)
- [kong/api/routes/certificates.lua](kong/api/routes/certificates.lua)
- [kong/api/routes/consumers.lua](kong/api/routes/consumers.lua)
- [kong/api/routes/health.lua](kong/api/routes/health.lua)
- [kong/api/routes/kong.lua](kong/api/routes/kong.lua)
- [kong/api/routes/plugins.lua](kong/api/routes/plugins.lua)
- [kong/db/dao/certificates.lua](kong/db/dao/certificates.lua)
- [kong/db/dao/snis.lua](kong/db/dao/snis.lua)
- [kong/db/schema/entities/certificates.lua](kong/db/schema/entities/certificates.lua)
- [kong/db/schema/entities/consumers.lua](kong/db/schema/entities/consumers.lua)
- [kong/db/schema/entities/plugins.lua](kong/db/schema/entities/plugins.lua)
- [kong/db/schema/entities/snis.lua](kong/db/schema/entities/snis.lua)
- [kong/globalpatches.lua](kong/globalpatches.lua)
- [kong/pdk/nginx.lua](kong/pdk/nginx.lua)
- [kong/status/init.lua](kong/status/init.lua)
- [spec/01-unit/01-db/03-arguments_spec.lua](spec/01-unit/01-db/03-arguments_spec.lua)
- [spec/02-integration/04-admin_api/02-kong_routes_spec.lua](spec/02-integration/04-admin_api/02-kong_routes_spec.lua)
- [spec/02-integration/04-admin_api/03-consumers_routes_spec.lua](spec/02-integration/04-admin_api/03-consumers_routes_spec.lua)
- [spec/02-integration/04-admin_api/04-plugins_routes_spec.lua](spec/02-integration/04-admin_api/04-plugins_routes_spec.lua)
- [spec/02-integration/04-admin_api/06-certificates_routes_spec.lua](spec/02-integration/04-admin_api/06-certificates_routes_spec.lua)
- [spec/02-integration/04-admin_api/21-truncated_arguments_spec.lua](spec/02-integration/04-admin_api/21-truncated_arguments_spec.lua)
- [spec/02-integration/08-status_api/01-core_routes_spec.lua](spec/02-integration/08-status_api/01-core_routes_spec.lua)
- [spec/02-integration/08-status_api/02-targets_routes_spec.lua](spec/02-integration/08-status_api/02-targets_routes_spec.lua)
- [spec/fixtures/prometheus/metrics.conf](spec/fixtures/prometheus/metrics.conf)
- [t/01-pdk/10-nginx/00-phase_checks.t](t/01-pdk/10-nginx/00-phase_checks.t)

</details>



Kong Gateway provides comprehensive administrative interfaces for configuration management, monitoring, and operational control. This page covers the RESTful Admin API endpoints and the Kong Manager web-based user interface that enable administrators to configure services, routes, plugins, and other Kong entities.

For detailed information about specific Admin API endpoints, see [Admin API Endpoints](#3.1). For Kong Manager UI functionality, see [Kong Manager UI](#3.2). For database-level configuration management, see [Configuration Management System](#2.4).

## Admin API Architecture

Kong's Admin API is a [Lapis](http://leafo.net/lapis/) application defined in `kong/api/init.lua`. It serves as the primary programmatic interface for managing all Kong Gateway entities. The API provides RESTful endpoints that support standard HTTP methods and multiple content types, including JSON, multipart form-data, and URL-encoded forms [kong/api/api_helpers.lua:28-38]().

```mermaid
graph TB
    subgraph "Admin API Core [kong/api/init.lua]"
        [LapisApp] --> [EndpointsLoader]
        [EndpointsLoader] --> [CoreRoutes]
        [EndpointsLoader] --> [DAORoutes]
        [EndpointsLoader] --> [PluginRoutes]
    end
    
    subgraph "Request Processing [kong/api/endpoints.lua]"
        [Request] --> [ArgumentsParser]
        [ArgumentsParser] --> [SchemaValidation]
        [SchemaValidation] --> [DAO_Operation]
    end
    
    subgraph "Data Access [kong/db/dao/]"
        [DAO_Operation] --> [ServicesDAO]
        [DAO_Operation] --> [RoutesDAO]
        [DAO_Operation] --> [PluginsDAO]
    end

    [CoreRoutes] --> [kong/api/routes/kong.lua]
    [CoreRoutes] --> [kong/api/routes/health.lua]
    [DAORoutes] --> [kong/api/endpoints.lua]
```

**Sources:** [kong/api/init.lua:16-43](), [kong/api/endpoints.lua:204-242](), [kong/api/api_helpers.lua:28-38]()

## Core Administrative Endpoints

The Admin API provides standardized CRUD operations across all Kong entities. The `kong/api/endpoints.lua` file contains the logic for auto-generating these routes based on the entity schemas [kong/api/init.lua:91-95]().

| Endpoint Pattern | HTTP Methods | Purpose | Implementation |
|-----------------|--------------|---------|----------------|
| `/` | GET | Node information and config | [kong/api/routes/kong.lua:73-149]() |
| `/endpoints` | GET | List all available Admin API paths | [kong/api/routes/kong.lua:150-184]() |
| `/{entity}` | GET, POST | List and create entities | [kong/api/endpoints.lua:227-231]() |
| `/{entity}/{id}` | GET, PATCH, DELETE | Individual entity operations | [kong/api/endpoints.lua:244-253]() |
| `/schemas/{name}` | GET | Retrieve entity schema definition | [kong/api/routes/kong.lua:185-197]() |

```mermaid
graph LR
    subgraph "Entity Route Generation"
        [DAO_Schema] --> [Endpoints.new]
        [Endpoints.new] --> [Lapis_Routes]
    end
    
    subgraph "Standard Handlers [kong/api/endpoints.lua]"
        [Lapis_Routes] -- "GET" --> [page_handler]
        [Lapis_Routes] -- "POST" --> [insert_handler]
        [Lapis_Routes] -- "PATCH" --> [update_handler]
        [Lapis_Routes] -- "DELETE" --> [delete_handler]
    end
```

**Sources:** [kong/api/init.lua:91-104](), [kong/api/endpoints.lua:227-253](), [kong/api/routes/kong.lua:73-184]()

## Kong Manager Integration

Kong Manager is the official web-based GUI. It interacts with the Admin API to provide a visual interface for managing the cluster. The Admin API facilitates this by providing CORS headers via `api_helpers.cors_filter` [kong/api/init.lua:22]() and exposing schemas so the UI can dynamically generate forms [kong/api/routes/kong.lua:185-197]().

**Sources:** [kong/api/init.lua:19-23](), [kong/api/routes/kong.lua:185-197]()

## Configuration Management Flow

The Admin API supports both traditional database-backed configuration and declarative configuration (DB-less mode). In DB-less mode, the `/config` endpoint is used to reload the entire state of the gateway [kong/api/init.lua:33-36]().

```mermaid
graph TB
    subgraph "Input Processing"
        [HTTP_Payload] --> [normalize_nested_params]
        [normalize_nested_params] --> [Arguments_decode]
    end
    
    subgraph "Validation [kong/db/schema/]"
        [Arguments_decode] --> [Schema_validate]
        [Schema_validate] --> [Auto_fields_process]
    end
    
    subgraph "Persistence"
        [Auto_fields_process] --> [DAO_insert_update]
    end
```

**Sources:** [kong/api/api_helpers.lua:90-150](), [kong/api/endpoints.lua:215-225](), [kong/api/routes/kong.lua:33-46]()

## Request and Response Handling

The Admin API implements comprehensive content type support and error handling. It uses a custom error mapping to translate internal DAO errors into HTTP status codes [kong/api/endpoints.lua:25-40]().

### Content Type Support
The API handles multiple formats through `kong/api/arguments.lua`:
- `application/json`
- `application/x-www-form-urlencoded`
- `multipart/form-data` [kong/api/api_helpers.lua:43-45]()

### Error Mapping
| Internal Error Code | HTTP Status |
|---------------------|-------------|
| `SCHEMA_VIOLATION` | 400 Bad Request |
| `UNIQUE_VIOLATION` | 409 Conflict |
| `NOT_FOUND` | 404 Not Found |
| `DATABASE_ERROR` | 500 Internal Server Error |

**Sources:** [kong/api/endpoints.lua:25-40](), [kong/api/api_helpers.lua:43-45]()

## Status and Monitoring Endpoints

Kong provides specialized endpoints for system monitoring and health checking, typically loaded via `kong.api.routes.health` [kong/api/init.lua:33-36]().

- `/status`: Returns basic information about the node's internal state (connections, database status) [spec/02-integration/04-admin_api/02-kong_routes_spec.lua:194-210]().
- `/status/ready`: Used for load balancer health checks.
- `/`: Returns version, node ID, and configuration [kong/api/routes/kong.lua:130-147]().

**Sources:** [kong/api/init.lua:33-36](), [kong/api/routes/kong.lua:130-147](), [spec/02-integration/04-admin_api/02-kong_routes_spec.lua:194-210]()

## CLI Administration

The `kong` CLI tool (located at `bin/kong`) provides an alternative interface for administrative tasks such as starting, stopping, and running migrations [bin/kong:19-35]().

```mermaid
graph LR
    [bin/kong] --> [kong/cmd/init.lua]
    [kong/cmd/init.lua] --> [CommandModules]
    
    subgraph "CommandModules [kong/cmd/]"
        [start]
        [stop]
        [migrations]
        [config]
    end
```

**Sources:** [bin/kong:19-35](), [bin/kong:135-141]()

---


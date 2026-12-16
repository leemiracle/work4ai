<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCTI-Platform/opencti · page 10 Python Client Library (pycti) · fetched 2026-11-19 -->

# Python Client Library (pycti)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/config.json](.devcontainer/config.json)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/install.dependencies.sh](.devcontainer/install.dependencies.sh)
- [client-python/docs/conf.py](client-python/docs/conf.py)
- [client-python/examples/upload_artifacts.py](client-python/examples/upload_artifacts.py)
- [client-python/pycti/api/opencti_api_client.py](client-python/pycti/api/opencti_api_client.py)
- [client-python/pycti/api/opencti_api_connector.py](client-python/pycti/api/opencti_api_connector.py)
- [client-python/pycti/entities/opencti_settings.py](client-python/pycti/entities/opencti_settings.py)
- [client-python/pycti/entities/stix_cyber_observable/opencti_stix_cyber_observable_properties.py](client-python/pycti/entities/stix_cyber_observable/opencti_stix_cyber_observable_properties.py)
- [client-python/pycti/utils/constants.py](client-python/pycti/utils/constants.py)
- [client-python/pycti/utils/opencti_stix2_utils.py](client-python/pycti/utils/opencti_stix2_utils.py)
- [client-python/requirements.txt](client-python/requirements.txt)
- [client-python/setup.cfg](client-python/setup.cfg)
- [client-python/test-requirements.txt](client-python/test-requirements.txt)
- [client-python/tests/01-unit/api/test_opencti_api_client_mime_type.py](client-python/tests/01-unit/api/test_opencti_api_client_mime_type.py)
- [client-python/tests/01-unit/entity/__init__.py](client-python/tests/01-unit/entity/__init__.py)
- [client-python/tests/01-unit/entity/test_add_file_mime_type.py](client-python/tests/01-unit/entity/test_add_file_mime_type.py)
- [client-python/tests/01-unit/utils/test_created_by_ref_omission.py](client-python/tests/01-unit/utils/test_created_by_ref_omission.py)
- [client-python/tests/02-integration/entities/test_user.py](client-python/tests/02-integration/entities/test_user.py)
- [client-python/tests/cases/entities.py](client-python/tests/cases/entities.py)
- [docs/docs/deployment/advanced/map.md](docs/docs/deployment/advanced/map.md)
- [docs/docs/reference/fips.md](docs/docs/reference/fips.md)

</details>



The `pycti` library is the official Python SDK for interacting with the OpenCTI platform. It provides a high-level abstraction over the GraphQL API, allowing developers to manage STIX 2.1 entities, automate intelligence ingestion, and build external connectors. The library is a critical dependency for the [Worker System and Message Processing](#3) and is required by both the platform's internal Python logic and external ingestion components [.devcontainer/install.dependencies.sh:1-12]().

### Library Architecture

The library is organized into primary layers defined across its modular package structure:
1.  **API Client**: Low-level communication with the GraphQL backend and job tracking via `OpenCTIApiClient` [client-python/pycti/api/opencti_api_client.py:160-167]().
2.  **Entity Classes**: High-level Python classes representing STIX Domain Objects (SDOs), STIX Cyber Observables (SCOs), and internal objects such as `Malware`, `Indicator`, `Settings`, and `StixCyberObservable` [client-python/pycti/api/opencti_api_client.py:29-86](), [client-python/pycti/entities/opencti_settings.py:4-16]().
3.  **Connector Helper**: A specialized framework in `OpenCTIConnectorHelper` for building microservices that ingest or enrich data, managing messaging, scheduling, and heartbeats [client-python/pycti/connector/opencti_connector_helper.py:1-10]().
4.  **STIX Utilities**: Support for STIX 2.1 bundle processing and related helper functions through `OpenCTIStix2` and `OpenCTIStix2Utils` [client-python/pycti/utils/opencti_stix2_utils.py:180-225]().

#### Code-to-System Mapping

The following diagram bridges natural language functional concepts to exact codebase symbols within `pycti` and connected services:

**Diagram: pycti Code Entity Mapping**
```mermaid
graph TD
    subgraph "pycti SDK Space (client-python)"
        A["OpenCTIApiClient"] -- "GraphQL mutations/queries" --> B["GraphQL API Endpoints"]
        C["OpenCTIConnectorHelper"] -- "wraps OpenCTIApiClient, manages RabbitMQ" --> A
        D["Entity Classes (Malware, Indicator, Settings, StixCyberObservable)"] -- "STIX 2.1 objects abstraction" --> E["OpenCTI STIX Model"]
        F["OpenCTIStix2"] -- "STIX 2 bundle processing helper" --> E
        G["OpenCTIStix2Utils"] -- "STIX helper functions" --> E
    end

    subgraph "Platform Backend Space (opencti-graphql)"
        B --> H["Apollo Server (GraphQL Backend)"]
        I["RabbitMQ"] -- "used by connectors" --> C
        J["MinIO/S3"] -- "file storage access via API client" --> A
    end

    subgraph "Worker Space (opencti-worker)"
        K["worker.py"] -- "imports OpenCTIStix2, OpenCTIApiClient" --> F
    end
```
Sources: [client-python/pycti/api/opencti_api_client.py:29-90](), [client-python/pycti/entities/opencti_settings.py:4-16](), [client-python/pycti/utils/opencti_stix2_utils.py:180-225]()

---

### API Client and Entity Classes

At the core is the `OpenCTIApiClient` which serves as the primary interface for scripts and applications communicating with the OpenCTI backend [client-python/pycti/api/opencti_api_client.py:160-167](). It abstracts GraphQL operations including authentication, custom headers [client-python/pycti/api/opencti_api_client.py:98-130](), and exposes rich domain object models:

- **Entity Classes**: The client provides specialized classes for all major OpenCTI entities including `AttackPattern`, `Campaign`, `Malware`, `Indicator`, `Settings` [client-python/pycti/entities/opencti_settings.py:4-16](), and `StixCyberObservable` [client-python/pycti/api/opencti_api_client.py:29-86](). These classes encapsulate CRUD operations, list queries, and platform-specific mutations.

- **STIX2 Utilities**: The `OpenCTIStix2` class manages conversions between OpenCTI data structures and STIX 2.1 bundles, including import and export processes (handling omissions like `created_by_ref` without turning them into explicit nulls) [client-python/tests/01-unit/utils/test_created_by_ref_omission.py:48-104](). The complement `OpenCTIStix2Utils` provides core STIX helper functions such as `create_stix_pattern` and `stix_observable_opencti_type` [client-python/pycti/utils/opencti_stix2_utils.py:180-225]().

- **Job and Work Tracking**: The `OpenCTIApiWork` class supports tracking long-running import or connector jobs, enabling status reporting and lifecycle management across the platform.

For full details about the API client and entity classes, see the child page **[pycti API Client](#10.1)**.

Sources: [client-python/pycti/api/opencti_api_client.py:98-167](), [client-python/pycti/entities/opencti_settings.py:4-24](), [client-python/pycti/utils/opencti_stix2_utils.py:180-225](), [client-python/tests/01-unit/utils/test_created_by_ref_omission.py:48-104]()

---

### Connector Development

The `OpenCTIConnectorHelper` encapsulates the complexity of developing connectors for the OpenCTI platform. It offers:

- **Connector Registration and Heartbeat**: Automatic registration with the platform and regular ping messages to maintain connector liveness state.

- **Message Queue Interaction**: Consumes RabbitMQ queues, listens on streams, handles rate limiting, batch processing, and message acknowledgments.

- **GraphQL API Client Wrapper**: Uses an embedded `OpenCTIApiClient` instance to manage entity operations and enables connectors to create, update, and query data efficiently.

- **Utilities**: Provides helpers like batch callback wrappers and concurrency management to optimize ingestion and enrichment workflows.

**Diagram: Connector Lifecycle and Helper Flow**
```mermaid
sequenceDiagram
    participant Connector as "Connector (User Code)"
    participant Helper as "OpenCTIConnectorHelper"
    participant RabbitMQ as "RabbitMQ"
    participant Platform as "OpenCTI Platform (GraphQL)"

    Connector->>Helper: instantiate(config)
    Helper->>Platform: register_connector()
    Helper->>RabbitMQ: listen_to_queue(push_...)
    RabbitMQ->>Helper: deliver_message(bundle)
    Helper->>Connector: call_process_message(bundle_data)
    Connector->>Helper: send_stix_bundle(bundles)
    Helper->>RabbitMQ: publish(listen_...)
    Helper->>Platform: ping_connector_alive()
```

This design supports connector development patterns for both import (ingestion) and enrichment connectors.

For a hands-on guide on building connectors, see the child page **[Connector Development with pycti](#10.2)**.

Sources: [client-python/pycti/api/opencti_api_connector.py:1-50](), [client-python/pycti/api/opencti_api_client.py:160-167]()

---

### Integration Patterns with pycti

The library supports multiple integration styles depending on project requirements:

| Pattern            | Component                   | Purpose                                                |
|--------------------|-----------------------------|--------------------------------------------------------|
| **Direct API**     | `OpenCTIApiClient`           | Scripted or programmatic direct GraphQL API access for one-off or custom workflows. |
| **Ingestion**      | `OpenCTIConnectorHelper`     | For connectors that import external feed data continuously. |
| **Enrichment**     | `OpenCTIConnectorHelper`     | For reactive connectors that enrich existing entities as they appear. |
| **Streaming**      | `OpenCTIStix2`               | For handling large STIX bundles via stream splitting and asynchronous processing. |

These patterns collectively cover scenarios ranging from initial threat intelligence ingestion to real-time enrichment and data export.

Sources: [client-python/pycti/api/opencti_api_client.py:160-167](), [client-python/pycti/utils/opencti_stix2_utils.py:180-225]()

---

## Child Pages

For detailed usage, API reference, and development instructions, please refer to the following child pages:

- **10.1 pycti API Client** — Full documentation of `OpenCTIApiClient`, entity classes, STIX utilities, mappings, job tracking, and bundle processing.

- **10.2 Connector Development with pycti** — How to use `OpenCTIConnectorHelper` for building, testing, and deploying external connectors including message handling, rate limiting, and integration testing.

---

# Summary

`pycti` is an essential toolkit enabling Python clients and connectors to interact with the OpenCTI platform, providing robust abstractions for STIX 2.1 entities, background job management, and connector development. Its layered design and utility helpers facilitate rapid, maintainable integration into threat intelligence workflows.

Sources:  
[client-python/setup.cfg:1-57](),  
[client-python/pycti/api/opencti_api_client.py:29-167](),  
[client-python/pycti/entities/opencti_settings.py:4-24](),  
[client-python/pycti/utils/opencti_stix2_utils.py:180-225](),  
[client-python/tests/01-unit/utils/test_created_by_ref_omission.py:48-104]()

---


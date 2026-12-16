<!-- source: DeepWiki mcp.deepwiki.com · repo opensearch-project/OpenSearch · page 7 Plugin Ecosystem and Extensibility · fetched 2026-11-19 -->

# Plugin Ecosystem and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution/tools/plugin-cli/src/main/java/org/opensearch/tools/cli/plugin/InstallPluginCommand.java](distribution/tools/plugin-cli/src/main/java/org/opensearch/tools/cli/plugin/InstallPluginCommand.java)
- [distribution/tools/plugin-cli/src/main/java/org/opensearch/tools/cli/plugin/PluginHelper.java](distribution/tools/plugin-cli/src/main/java/org/opensearch/tools/cli/plugin/PluginHelper.java)
- [distribution/tools/plugin-cli/src/main/java/org/opensearch/tools/cli/plugin/RemovePluginCommand.java](distribution/tools/plugin-cli/src/main/java/org/opensearch/tools/cli/plugin/RemovePluginCommand.java)
- [distribution/tools/plugin-cli/src/main/resources/public_key.sig](distribution/tools/plugin-cli/src/main/resources/public_key.sig)
- [distribution/tools/plugin-cli/src/test/java/org/opensearch/tools/cli/plugin/InstallPluginCommandTests.java](distribution/tools/plugin-cli/src/test/java/org/opensearch/tools/cli/plugin/InstallPluginCommandTests.java)
- [distribution/tools/plugin-cli/src/test/java/org/opensearch/tools/cli/plugin/RemovePluginCommandTests.java](distribution/tools/plugin-cli/src/test/java/org/opensearch/tools/cli/plugin/RemovePluginCommandTests.java)
- [libs/core/src/main/java/org/opensearch/semver/SemverRange.java](libs/core/src/main/java/org/opensearch/semver/SemverRange.java)
- [libs/core/src/main/java/org/opensearch/semver/expr/Range.java](libs/core/src/main/java/org/opensearch/semver/expr/Range.java)
- [libs/core/src/test/java/org/opensearch/semver/SemverRangeTests.java](libs/core/src/test/java/org/opensearch/semver/SemverRangeTests.java)
- [libs/core/src/test/java/org/opensearch/semver/expr/RangeTests.java](libs/core/src/test/java/org/opensearch/semver/expr/RangeTests.java)
- [qa/no-bootstrap-tests/src/test/java/org/opensearch/bootstrap/SpawnerNoBootstrapTests.java](qa/no-bootstrap-tests/src/test/java/org/opensearch/bootstrap/SpawnerNoBootstrapTests.java)
- [server/src/main/java/org/opensearch/discovery/InitializeExtensionResponse.java](server/src/main/java/org/opensearch/discovery/InitializeExtensionResponse.java)
- [server/src/main/java/org/opensearch/extensions/AcknowledgedResponse.java](server/src/main/java/org/opensearch/extensions/AcknowledgedResponse.java)
- [server/src/main/java/org/opensearch/extensions/DiscoveryExtensionNode.java](server/src/main/java/org/opensearch/extensions/DiscoveryExtensionNode.java)
- [server/src/main/java/org/opensearch/extensions/ExtensionDependency.java](server/src/main/java/org/opensearch/extensions/ExtensionDependency.java)
- [server/src/main/java/org/opensearch/extensions/ExtensionReader.java](server/src/main/java/org/opensearch/extensions/ExtensionReader.java)
- [server/src/main/java/org/opensearch/extensions/ExtensionsManager.java](server/src/main/java/org/opensearch/extensions/ExtensionsManager.java)
- [server/src/main/java/org/opensearch/extensions/ExtensionsSettings.java](server/src/main/java/org/opensearch/extensions/ExtensionsSettings.java)
- [server/src/main/java/org/opensearch/extensions/NoopExtensionsManager.java](server/src/main/java/org/opensearch/extensions/NoopExtensionsManager.java)
- [server/src/main/java/org/opensearch/extensions/OpenSearchRequest.java](server/src/main/java/org/opensearch/extensions/OpenSearchRequest.java)
- [server/src/main/java/org/opensearch/extensions/rest/RestActionsRequestHandler.java](server/src/main/java/org/opensearch/extensions/rest/RestActionsRequestHandler.java)
- [server/src/main/java/org/opensearch/extensions/rest/RestInitializeExtensionAction.java](server/src/main/java/org/opensearch/extensions/rest/RestInitializeExtensionAction.java)
- [server/src/main/java/org/opensearch/extensions/rest/RestSendToExtensionAction.java](server/src/main/java/org/opensearch/extensions/rest/RestSendToExtensionAction.java)
- [server/src/main/java/org/opensearch/identity/noop/NoopTokenManager.java](server/src/main/java/org/opensearch/identity/noop/NoopTokenManager.java)
- [server/src/main/java/org/opensearch/identity/tokens/BasicAuthToken.java](server/src/main/java/org/opensearch/identity/tokens/BasicAuthToken.java)
- [server/src/main/java/org/opensearch/identity/tokens/TokenManager.java](server/src/main/java/org/opensearch/identity/tokens/TokenManager.java)
- [server/src/main/java/org/opensearch/plugins/PluginInfo.java](server/src/main/java/org/opensearch/plugins/PluginInfo.java)
- [server/src/main/java/org/opensearch/plugins/PluginsService.java](server/src/main/java/org/opensearch/plugins/PluginsService.java)
- [server/src/main/java/org/opensearch/rest/NamedRoute.java](server/src/main/java/org/opensearch/rest/NamedRoute.java)
- [server/src/test/java/org/opensearch/action/ActionModuleTests.java](server/src/test/java/org/opensearch/action/ActionModuleTests.java)
- [server/src/test/java/org/opensearch/action/DynamicActionRegistryTests.java](server/src/test/java/org/opensearch/action/DynamicActionRegistryTests.java)
- [server/src/test/java/org/opensearch/discovery/InitializeExtensionResponseTests.java](server/src/test/java/org/opensearch/discovery/InitializeExtensionResponseTests.java)
- [server/src/test/java/org/opensearch/extensions/ExtensionsManagerTests.java](server/src/test/java/org/opensearch/extensions/ExtensionsManagerTests.java)
- [server/src/test/java/org/opensearch/extensions/rest/RestInitializeExtensionActionTests.java](server/src/test/java/org/opensearch/extensions/rest/RestInitializeExtensionActionTests.java)
- [server/src/test/java/org/opensearch/extensions/rest/RestSendToExtensionActionTests.java](server/src/test/java/org/opensearch/extensions/rest/RestSendToExtensionActionTests.java)
- [server/src/test/java/org/opensearch/plugins/PluginInfoTests.java](server/src/test/java/org/opensearch/plugins/PluginInfoTests.java)
- [server/src/test/java/org/opensearch/plugins/PluginsServiceTests.java](server/src/test/java/org/opensearch/plugins/PluginsServiceTests.java)
- [server/src/test/java/org/opensearch/rest/NamedRouteTests.java](server/src/test/java/org/opensearch/rest/NamedRouteTests.java)

</details>



## Purpose and Scope

This document describes OpenSearch's plugin system architecture, which enables extending core functionality through well-defined extension points. It covers the plugin loading mechanism, available plugin interfaces, the emerging Extensions framework for out-of-process extensibility, and major plugin categories.

For details on repository plugin implementations for cloud storage backends, see [Repository Plugins for Cloud Storage](#7.1). For comprehensive coverage of plugin extension point interfaces and their usage, see [Plugin Extension Points and Interfaces](#7.2). For details on the transport layer used for node-to-node and node-to-extension communication, see [Transport Layer and Network Protocols](#7.3). For resource management and caching extensions, see [Workload Management and Caching](#7.4). For the experimental analytics framework utilizing pluggable backends and Arrow Flight, see [Sandbox Analytics and Experimental Frameworks](#7.5).

---

## Plugin System Architecture

OpenSearch uses a service-based plugin architecture where `PluginsService` discovers, loads, and manages plugins at node startup. Plugins implement specific interfaces to extend core functionality in areas like search, storage, ingestion, and cluster discovery.

### Core Plugin Components

```mermaid
graph TB
    subgraph "Node_Initialization"
        Node["Node[org.opensearch.node.Node]"]
        PluginsService["PluginsService[org.opensearch.plugins.PluginsService]"]
    end
    
    subgraph "Core_Modules"
        SearchModule["SearchModule[org.opensearch.search.SearchModule]"]
        SettingsModule["SettingsModule[org.opensearch.common.settings.SettingsModule]"]
        ActionModule["ActionModule[org.opensearch.action.ActionModule]"]
    end
    
    subgraph "Plugin_Discovery"
        PluginDir["plugins_directory"]
        PluginDescriptor["plugin-descriptor.properties[org.opensearch.plugins.PluginInfo]"]
        PluginClassLoader["URLClassLoader"]
    end
    
    subgraph "Plugin_Interfaces"
        Plugin["Plugin[org.opensearch.plugins.Plugin]"]
        ActionPlugin["ActionPlugin[org.opensearch.plugins.ActionPlugin]"]
        SearchPlugin["SearchPlugin[org.opensearch.plugins.SearchPlugin]"]
        RepositoryPlugin["RepositoryPlugin[org.opensearch.plugins.RepositoryPlugin]"]
        IngestPlugin["IngestPlugin[org.opensearch.plugins.IngestPlugin]"]
        EnginePlugin["EnginePlugin[org.opensearch.plugins.EnginePlugin]"]
    end
    
    Node --> PluginsService
    PluginsService --> PluginDir
    PluginDir --> PluginDescriptor
    PluginDescriptor --> PluginClassLoader
    PluginClassLoader --> Plugin
    
    Plugin --> ActionPlugin
    Plugin --> SearchPlugin
    Plugin --> RepositoryPlugin
    Plugin --> IngestPlugin
    Plugin --> EnginePlugin
    
    PluginsService --> SearchModule
    PluginsService --> SettingsModule
    PluginsService --> ActionModule
```

**Sources**: [server/src/main/java/org/opensearch/plugins/PluginsService.java:91-102](), [server/src/main/java/org/opensearch/plugins/PluginInfo.java:75-81](), [server/src/main/java/org/opensearch/plugins/PluginsService.java:126-154]()

### Plugin Loading and Installation

Plugins are packaged as zip files containing a `plugin-descriptor.properties` file [distribution/tools/plugin-cli/src/main/java/org/opensearch/tools/cli/plugin/InstallPluginCommand.java:121-122](). The installation process verifies there is no `JarHell` between the plugin and the core [distribution/tools/plugin-cli/src/main/java/org/opensearch/tools/cli/plugin/InstallPluginCommand.java:127-128]().

1.  **Discovery**: `PluginsService` scans the `plugins/` directory for bundles [server/src/main/java/org/opensearch/plugins/PluginsService.java:164-170]().
2.  **Validation**: `PluginInfo` reads the properties file to validate metadata such as `name`, `version`, and the entry point `classname` [server/src/main/java/org/opensearch/plugins/PluginInfo.java:131-161]().
3.  **Isolation**: Each plugin is loaded via a dedicated classloader [server/src/main/java/org/opensearch/plugins/PluginsService.java:61-63]().
4.  **Settings contribution**: Plugins can provide `additionalSettings()` which are merged into the global configuration [server/src/test/java/org/opensearch/plugins/PluginsServiceTests.java:82-90]().

**Sources**: [server/src/main/java/org/opensearch/plugins/PluginsService.java:164-190](), [server/src/main/java/org/opensearch/plugins/PluginInfo.java:75-161](), [distribution/tools/plugin-cli/src/main/java/org/opensearch/tools/cli/plugin/InstallPluginCommand.java:121-130]()

---

## Extensions Framework (Experimental)

OpenSearch includes an "Extensions" framework to allow functionality to run in separate processes, improving isolation. This is managed by the `ExtensionsManager` [server/src/main/java/org/opensearch/extensions/ExtensionsManager.java:66-81]().

### Extension Communication Flow

```mermaid
sequenceDiagram
    participant OS as OpenSearch Node
    participant EM as ExtensionsManager[org.opensearch.extensions.ExtensionsManager]
    participant EXT as DiscoveryExtensionNode[org.opensearch.extensions.DiscoveryExtensionNode]
    
    OS->>EM: initialize()
    EM->>EXT: InitializeExtensionRequest[org.opensearch.discovery.InitializeExtensionRequest]
    EXT-->>EM: InitializeExtensionResponse[org.opensearch.discovery.InitializeExtensionResponse]
    
    Note over OS, EXT: REST Request for Extension Route
    
    OS->>EM: RestSendToExtensionAction[org.opensearch.extensions.rest.RestSendToExtensionAction]
    EM->>EXT: ExtensionActionRequest[org.opensearch.extensions.action.ExtensionActionRequest]
    EXT-->>EM: ExtensionActionResponse[org.opensearch.extensions.action.ExtensionActionResponse]
    EM-->>OS: BytesRestResponse[org.opensearch.rest.BytesRestResponse]
```

**Key Components**:
*   **ExtensionsManager**: The central orchestrator for remote extension communication [server/src/main/java/org/opensearch/extensions/ExtensionsManager.java:66-81](). It handles internal transport actions such as `internal:discovery/extensions` [server/src/main/java/org/opensearch/extensions/ExtensionsManager.java:67-80]().
*   **DiscoveryExtensionNode**: Represents a remote extension as a network-addressable entity, including its `TransportAddress` and supported `Version` [server/src/main/java/org/opensearch/extensions/DiscoveryExtensionNode.java:102-110]().
*   **RestSendToExtensionAction**: Forwards REST requests to extensions by registering dynamic routes in the `DynamicActionRegistry` [server/src/main/java/org/opensearch/extensions/rest/RestSendToExtensionAction.java:60-128]().
*   **DynamicActionRegistry**: Allows runtime registration and unregistration of transport and REST actions [server/src/main/java/org/opensearch/action/ActionModule.java:16-16]().

**Sources**: [server/src/main/java/org/opensearch/extensions/ExtensionsManager.java:66-81](), [server/src/main/java/org/opensearch/extensions/rest/RestSendToExtensionAction.java:82-128](), [server/src/test/java/org/opensearch/extensions/rest/RestSendToExtensionActionTests.java:140-167]()

---

## Plugin Extension Points

Plugins implement specific interfaces to register components with core modules.

| Interface | Purpose | Key Registration Methods |
|-----------|---------|--------------------------|
| `SearchPlugin` | Extend search functionality | `getQueries()`, `getAggregations()` |
| `RepositoryPlugin` | Add repository implementations | `getRepositories()` |
| `IngestPlugin` | Register ingest processors | `getProcessors()` |
| `ActionPlugin` | REST and transport actions | `getActions()`, `getRestHandlers()` |
| `EnginePlugin` | Custom storage engine implementations | `getEngineFactory()` |

### Versioning and Compatibility

Plugins define their compatibility using `SemverRange` in the `plugin-descriptor.properties` [server/src/main/java/org/opensearch/plugins/PluginInfo.java:85-86](). Supported operators include `=`, `~` (patch variability), and `^` (minor variability) [libs/core/src/main/java/org/opensearch/semver/SemverRange.java:34-40]().

**Sources**: [libs/core/src/main/java/org/opensearch/semver/SemverRange.java:32-40](), [server/src/main/java/org/opensearch/plugins/PluginInfo.java:131-161](), [server/src/test/java/org/opensearch/plugins/PluginInfoTests.java:88-112]()

---

## Major Plugin Categories

### Repository Plugins
Enable OpenSearch to store snapshots on various backends. They implement `RepositoryPlugin` and typically extend `BlobStoreRepository`.
*   **S3**: `org.opensearch.repositories.s3.S3RepositoryPlugin`
*   **Azure**: `org.opensearch.repositories.azure.AzureRepositoryPlugin`
*   **GCS**: `org.opensearch.repositories.gcs.GoogleCloudStoragePlugin`

### Ingest Plugins
Process documents before indexing.
*   **Ingest-Attachment**: Uses Apache Tika to extract content from PDFs and other document types.
*   **Ingestion-Kafka**: Pull-based ingestion using `IngestionEngine`.

### Transport and Networking
*   **transport-netty4**: The default Netty-based transport [server/src/main/java/org/opensearch/plugins/PluginsService.java:58-60]().
*   **transport-reactor-netty4**: Reactive network I/O implementation.
*   **gRPC/Arrow Flight**: High-performance streaming for node-to-node data transfer, used in the Sandbox Analytics Framework.

**Sources**: [server/src/main/java/org/opensearch/plugins/PluginsService.java:37-40](), [server/src/main/java/org/opensearch/plugins/PluginsService.java:58-60](), [server/src/main/java/org/opensearch/extensions/ExtensionsManager.java:93-100]()

---


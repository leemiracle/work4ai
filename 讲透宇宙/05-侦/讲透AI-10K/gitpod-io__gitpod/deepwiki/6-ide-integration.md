<!-- source: DeepWiki mcp.deepwiki.com · repo gitpod-io/gitpod · page 6 IDE Integration · fetched 2026-11-19 -->

# IDE Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE.yaml](WORKSPACE.yaml)
- [components/gitpod-protocol/java/gradle.properties](components/gitpod-protocol/java/gradle.properties)
- [components/ide/jetbrains/backend-plugin/BUILD.yaml](components/ide/jetbrains/backend-plugin/BUILD.yaml)
- [components/ide/jetbrains/backend-plugin/build.gradle-latest.kts](components/ide/jetbrains/backend-plugin/build.gradle-latest.kts)
- [components/ide/jetbrains/backend-plugin/build.gradle-stable.kts](components/ide/jetbrains/backend-plugin/build.gradle-stable.kts)
- [components/ide/jetbrains/backend-plugin/build.gradle.kts](components/ide/jetbrains/backend-plugin/build.gradle.kts)
- [components/ide/jetbrains/backend-plugin/build.sh](components/ide/jetbrains/backend-plugin/build.sh)
- [components/ide/jetbrains/backend-plugin/gradle-latest-rider.properties](components/ide/jetbrains/backend-plugin/gradle-latest-rider.properties)
- [components/ide/jetbrains/backend-plugin/gradle-latest.properties](components/ide/jetbrains/backend-plugin/gradle-latest.properties)
- [components/ide/jetbrains/backend-plugin/gradle-stable-rider.properties](components/ide/jetbrains/backend-plugin/gradle-stable-rider.properties)
- [components/ide/jetbrains/backend-plugin/gradle-stable.properties](components/ide/jetbrains/backend-plugin/gradle-stable.properties)
- [components/ide/jetbrains/backend-plugin/gradle.properties](components/ide/jetbrains/backend-plugin/gradle.properties)
- [components/ide/jetbrains/backend-plugin/launch-dev-server.sh](components/ide/jetbrains/backend-plugin/launch-dev-server.sh)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodCLIService.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodCLIService.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodClientProjectSessionTracker.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodClientProjectSessionTracker.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/icons/GitpodIcons.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/icons/GitpodIcons.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/internal/GitpodClientProjectSessionTracker.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/internal/GitpodClientProjectSessionTracker.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/services/HeartbeatService.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/services/HeartbeatService.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/kotlinx/coroutines/guava/ListenableFuture.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/kotlinx/coroutines/guava/ListenableFuture.kt)
- [components/ide/jetbrains/backend-plugin/src/main/resources-latest/META-INF/extensions.xml](components/ide/jetbrains/backend-plugin/src/main/resources-latest/META-INF/extensions.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources-rider/META-INF/plugin.xml](components/ide/jetbrains/backend-plugin/src/main/resources-rider/META-INF/plugin.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources-stable/META-INF/extensions.xml](components/ide/jetbrains/backend-plugin/src/main/resources-stable/META-INF/extensions.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml](components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources/icons/logo.svg](components/ide/jetbrains/backend-plugin/src/main/resources/icons/logo.svg)
- [components/ide/jetbrains/backend-plugin/src/test/kotlin/io/gitpod/jetbrains/remote/util/LocalHostUriTest.kt](components/ide/jetbrains/backend-plugin/src/test/kotlin/io/gitpod/jetbrains/remote/util/LocalHostUriTest.kt)
- [components/ide/jetbrains/launcher/BUILD.yaml](components/ide/jetbrains/launcher/BUILD.yaml)
- [components/ide/jetbrains/launcher/pkg/constant/version.go](components/ide/jetbrains/launcher/pkg/constant/version.go)
- [components/supervisor-api/java/gradle.properties](components/supervisor-api/java/gradle.properties)
- [dev/preview/workflow/preview/patch-ide-configmap.js](dev/preview/workflow/preview/patch-ide-configmap.js)
- [install/installer/pkg/components/ide-service/ide-configmap.json](install/installer/pkg/components/ide-service/ide-configmap.json)
- [install/installer/pkg/components/ide-service/ide_config_configmap.go](install/installer/pkg/components/ide-service/ide_config_configmap.go)
- [install/installer/pkg/components/workspace/ide/constants.go](install/installer/pkg/components/workspace/ide/constants.go)

</details>



This document describes how Gitpod integrates with different Integrated Development Environments (IDEs). It covers the architecture, configuration, and mechanisms that enable various IDEs to work within the Gitpod workspace environment.

## Architecture Overview

The IDE integration in Gitpod follows a modular design that allows for supporting multiple IDE types while maintaining a consistent infrastructure for launching, monitoring, and managing them.

```mermaid
flowchart TB
    subgraph "Workspace Pod"
        Supervisor["Supervisor"]
        WebIDE["Web IDE (VS Code)"]
        DesktopIDE["Desktop IDE (JetBrains)"]
        SSHServer["SSH Server"]
        
        Supervisor --> |"starts & monitors"| WebIDE
        Supervisor --> |"starts & monitors"| DesktopIDE
        Supervisor --> |"manages"| SSHServer
    end
    
    subgraph "External Components"
        IDEConfigMap["IDE Config ConfigMap"]
        IDEImage["IDE Images"]
        ClientIDE["JetBrains Gateway Client"]
        
        IDEConfigMap --> |"configures"| Supervisor
        IDEImage --> |"used by"| Supervisor
        ClientIDE --> |"connects via SSH"| SSHServer
    end
    
    subgraph "Gitpod Services"
        ServerAPI["Gitpod Server API"]
        
        Supervisor <--> |"communicates with"| ServerAPI
    end
```

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:161-468]()
- [components/supervisor/pkg/supervisor/ssh.go:25-60]()
- [install/installer/pkg/components/ide-service/ide_config_configmap.go:28-123]()

The architecture consists of several key components:

1. **Supervisor**: The central component responsible for starting, monitoring, and controlling the IDE processes.

2. **IDE Configuration**: Stored in ConfigMaps and used by the supervisor to determine available IDEs and their configurations.

3. **IDE Processes**: Different types of IDE processes that run in the workspace:
   - Web IDEs (VS Code in browser)
   - Desktop IDEs (JetBrains products via remote connection)

4. **SSH Server**: Facilitates remote connections to the workspace, particularly important for desktop IDEs.

## IDE Types and Configuration

Gitpod supports various IDE types, with the most prominent being VS Code (web and desktop) and JetBrains IDEs.

```mermaid
classDiagram
    class IDEConfig {
        +String Name
        +String DisplayName
        +String Version
        +String Entrypoint
        +String[] EntrypointArgs
        +int LogRateLimit
        +ReadinessProbe readinessProbe
        +Map~String,String~ Env
    }

    class ReadinessProbe {
        +ReadinessProbeType Type
        +HTTPProbe HTTPProbe
    }

    class IDEOptions {
        +Map~String,IDEOption~ options
        +String DefaultIde
        +String DefaultDesktopIde
    }

    class IDEOption {
        +String orderKey
        +String title
        +String type
        +String logo
        +String image
        +String[] imageLayers
        +boolean allowPin
        +IDEVersion[] versions
    }

    IDEOptions --* IDEOption
    IDEConfig --> ReadinessProbe
```

Sources:
- [components/supervisor/pkg/supervisor/config.go:125-210]()
- [install/installer/pkg/components/ide-service/ide-configmap.json:1-208]()
- [install/installer/pkg/components/workspace/ide/constants.go:7-26]()

### IDE Configuration

IDE configuration is stored in a ConfigMap that defines available IDEs, their versions, and required images. The configuration includes:

| Configuration Field | Description |
|---------------------|-------------|
| `Name` | Unique identifier for the IDE |
| `DisplayName` | Human-readable name |
| `Entrypoint` | Command to start the IDE |
| `EntrypointArgs` | Arguments for the IDE process |
| `LogRateLimit` | Limit for IDE log output |
| `ReadinessProbe` | Configuration for determining IDE readiness |
| `Env` | Environment variables for the IDE process |

Each IDE option in the configuration specifies:

- Available versions
- Container images to use
- IDE-specific settings
- Default IDE selection

Sources:
- [components/supervisor/pkg/supervisor/config.go:125-210]()
- [install/installer/pkg/components/ide-service/ide_config_configmap.go:28-123]()

## IDE Startup and Lifecycle Management

The supervisor is responsible for starting IDE processes and monitoring their lifecycle. This involves:

1. Reading IDE configuration from ConfigMaps
2. Preparing the environment for the IDE
3. Starting the IDE process with appropriate parameters
4. Monitoring IDE readiness
5. Handling IDE process restarts or shutdowns

```mermaid
sequenceDiagram
    participant S as Supervisor
    participant CS as ContentState
    participant IDE as IDE Process
    participant RS as ReadinessState
    
    S->>CS: Wait for content ready
    CS-->>S: Content ready
    S->>S: Prepare IDE launch
    S->>IDE: Launch IDE process
    S->>S: Monitor process
    IDE-->>S: Process started
    
    alt Web IDE
        S->>IDE: Check HTTP endpoint
        IDE-->>S: HTTP response
    else Process probe
        Note over S,IDE: Just check process is running
    end
    
    S->>RS: Set IDE ready state
    
    loop Until shutdown
        S->>IDE: Monitor status
        alt IDE Process Exits
            IDE-->>S: Process exited
            S->>IDE: Restart IDE
        else Shutdown requested
            S->>IDE: Terminate process
        end
    end
```

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:906-975]()
- [components/supervisor/pkg/supervisor/services.go:51-102]()

### IDE Readiness

Supervisor tracks IDE readiness through readiness probes. Two types are supported:

1. **Process Probe**: Simply checks if the IDE process is running
2. **HTTP Probe**: Makes HTTP requests to a specific endpoint to verify IDE readiness

The readiness state is exposed through the supervisor API and used by the system to determine when the workspace is fully ready for use.

Sources:
- [components/supervisor/pkg/supervisor/services.go:51-102]()
- [components/supervisor/pkg/supervisor/supervisor.go:434-444]()

## IDE-Specific Integrations

### VS Code Integration

VS Code integration is relatively straightforward, with support for both browser-based and desktop versions:

- **Browser VS Code**: Runs directly in the browser and communicates with the workspace
- **Code Desktop**: Desktop version that can connect to the workspace

Configuration for VS Code versions is managed through the IDE ConfigMap, specifying available versions and required container images.

Sources:
- [install/installer/pkg/components/ide-service/ide-configmap.json:4-206]()
- [install/installer/pkg/components/workspace/ide/constants.go:8-14]()

### JetBrains Integration

JetBrains integration is more complex, involving:

1. A backend plugin that runs within the JetBrains IDE in the workspace
2. Integration with the JetBrains Gateway for remote connections
3. Support for multiple JetBrains IDEs (IntelliJ, GoLand, PyCharm, etc.)

```mermaid
flowchart TB
    subgraph "Local Machine"
        Gateway["JetBrains Gateway"]
    end
    
    subgraph "Workspace Pod"
        SSHServer["SSH Server"]
        JBBackendPlugin["JetBrains Backend Plugin"]
        JBLauncher["JetBrains Launcher"]
        SupervisorAPI["Supervisor API"]
        BackendIDE["JetBrains IDE Backend"]
        
        JBBackendPlugin --> |"interfaces with"| SupervisorAPI
        JBLauncher --> |"starts"| BackendIDE
        BackendIDE --> |"loads"| JBBackendPlugin
    end
    
    Gateway --> |"connects via SSH"| SSHServer
    SSHServer --> |"launches"| JBLauncher
```

Sources:
- [components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml:7-150]()
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt:15-69]()
- [install/installer/pkg/components/ide-service/ide-configmap.json:229-361]()

The JetBrains backend plugin provides several features:

1. **Integration with Supervisor API**: Communicates with supervisor for workspace status and management
2. **Port Forwarding**: Manages port forwarding from the workspace to the local machine
3. **Terminal Integration**: Provides terminal access within the IDE
4. **UI Customizations**: Adds Gitpod-specific UI elements to the IDE
5. **Metrics and Monitoring**: Reports IDE usage and performance metrics

Sources:
- [components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml:29-61]()
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt:74-128]()

## Communication Mechanisms

### Supervisor API

The Supervisor provides a gRPC API that allows IDEs to:

1. Get workspace information
2. Report status information
3. Access workspace tokens
4. Control port exposure
5. Manage terminal sessions

```mermaid
flowchart LR
    subgraph "IDE Process"
        JBBackendPlugin["JetBrains Backend Plugin"]
        VSCodeExtension["VS Code Extension"]
    end
    
    subgraph "Supervisor"
        SupervisorAPI["Supervisor gRPC API"]
        StatusService["Status Service"]
        TokenService["Token Service"]
        PortService["Port Service"]
        ControlService["Control Service"]
        InfoService["Info Service"]
    end
    
    JBBackendPlugin --> |"calls"| SupervisorAPI
    VSCodeExtension --> |"calls"| SupervisorAPI
    
    SupervisorAPI --> StatusService
    SupervisorAPI --> TokenService
    SupervisorAPI --> PortService
    SupervisorAPI --> ControlService
    SupervisorAPI --> InfoService
```

Sources:
- [components/supervisor/pkg/supervisor/services.go:35-672]()
- [components/supervisor/pkg/serverapi/publicapi.go:31-462]()

### SSH Integration

For desktop IDEs, especially JetBrains IDEs, SSH integration is crucial:

1. Supervisor starts an SSH server in the workspace
2. Desktop clients connect to the workspace via SSH
3. SSH provides secure authentication and communication

The SSH server is configured to use Gitpod-specific authentication and permissions, allowing for secure remote access to the workspace.

Sources:
- [components/supervisor/pkg/supervisor/ssh.go:25-322]()
- [components/supervisor/pkg/supervisor/supervisor.go:459-468]()
- [components/supervisor/openssh/leeway.Dockerfile:1-70]()

## IDE Selection and Configuration

Users can specify their preferred IDE through:

1. User preferences in the Gitpod dashboard
2. `.gitpod.yml` configuration for repository-specific settings
3. Workspace startup options

The system uses a combination of these inputs to determine which IDE to start and how to configure it.

For JetBrains IDEs, additional configuration includes:

1. Specific IDE type (IntelliJ, GoLand, PyCharm, etc.)
2. IDE version selection
3. IDE-specific plugins and settings

Sources:
- [install/installer/pkg/components/ide-service/ide_config_configmap.go:28-123]()
- [components/supervisor/pkg/supervisor/supervisor.go:183-187]()

## Conclusion

The IDE integration in Gitpod provides a flexible system for supporting various development environments within workspaces. By leveraging the supervisor component and configurable IDE settings, Gitpod accommodates both web-based and desktop IDEs, with particular focus on VS Code and JetBrains products.

The architecture allows for:
- Consistent IDE startup and monitoring
- Flexible IDE selection and configuration
- Remote access via SSH for desktop IDEs
- Seamless communication between IDEs and Gitpod services

This integration enables developers to use their preferred development environments within Gitpod workspaces, enhancing the overall development experience.

---


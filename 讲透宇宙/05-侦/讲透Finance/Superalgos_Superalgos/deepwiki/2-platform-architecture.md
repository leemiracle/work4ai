<!-- source: DeepWiki mcp.deepwiki.com · repo Superalgos/Superalgos · page 2 Platform Architecture · fetched 2026-11-12 -->

# Platform Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.tests/Projects/Network/NT/Modules/SocketInterfaces.test.js](.tests/Projects/Network/NT/Modules/SocketInterfaces.test.js)
- [Environment.js](Environment.js)
- [Network/NetwokApp.js](Network/NetwokApp.js)
- [NetworkRoot.js](NetworkRoot.js)
- [Platform/Client/web3Server.js](Platform/Client/web3Server.js)
- [PlatformRoot.js](PlatformRoot.js)
- [Projects/Community-Plugins/SA/Utilities/Nodes.js](Projects/Community-Plugins/SA/Utilities/Nodes.js)
- [Projects/Foundations/SA/Utilities/Encryption.js](Projects/Foundations/SA/Utilities/Encryption.js)
- [Projects/Governance/SA/Utilities/Balances.js](Projects/Governance/SA/Utilities/Balances.js)
- [Projects/Governance/SA/Utilities/TokenPower.js](Projects/Governance/SA/Utilities/TokenPower.js)
- [Projects/Governance/UI/Spaces/Reports-Space/CommandInterface.js](Projects/Governance/UI/Spaces/Reports-Space/CommandInterface.js)
- [Projects/Network/NT/Modules/SocketInterfaces.js](Projects/Network/NT/Modules/SocketInterfaces.js)
- [Projects/Network/NT/Modules/WebRTCInterface.js](Projects/Network/NT/Modules/WebRTCInterface.js)
- [Projects/Network/NT/Modules/WebSocketsInterface.js](Projects/Network/NT/Modules/WebSocketsInterface.js)
- [Projects/Network/SA/Globals/Memory.js](Projects/Network/SA/Globals/Memory.js)
- [Projects/Network/SA/Modules/AppBootstrapingProcess.js](Projects/Network/SA/Modules/AppBootstrapingProcess.js)
- [Projects/Network/SA/Modules/P2PNetworkClient.js](Projects/Network/SA/Modules/P2PNetworkClient.js)
- [Projects/Network/SA/Modules/P2PNetworkClientIdentity.js](Projects/Network/SA/Modules/P2PNetworkClientIdentity.js)
- [Projects/Network/SA/Modules/P2PNetworkNode.js](Projects/Network/SA/Modules/P2PNetworkNode.js)
- [Projects/Network/SA/Modules/P2PNetworkNodesConnectedTo.js](Projects/Network/SA/Modules/P2PNetworkNodesConnectedTo.js)
- [Projects/Network/SA/Modules/P2PNetworkReachableNodes.js](Projects/Network/SA/Modules/P2PNetworkReachableNodes.js)
- [Projects/Network/SA/Modules/ProfileManagerAppBootstrapingProcess.js](Projects/Network/SA/Modules/ProfileManagerAppBootstrapingProcess.js)
- [Projects/Network/SA/Modules/SocketNetworkClients.js](Projects/Network/SA/Modules/SocketNetworkClients.js)
- [Projects/Network/SA/Modules/WebRTCNetworkClient.js](Projects/Network/SA/Modules/WebRTCNetworkClient.js)
- [Projects/Network/SA/Modules/WebSocketsNetworkClient.js](Projects/Network/SA/Modules/WebSocketsNetworkClient.js)
- [Projects/Open-Storage/SA/Utilities/GithubStorage.js](Projects/Open-Storage/SA/Utilities/GithubStorage.js)
- [Projects/ProjectsSchema.json](Projects/ProjectsSchema.json)
- [Projects/Social-Trading/NT/Modules/ClientInterface.js](Projects/Social-Trading/NT/Modules/ClientInterface.js)
- [Projects/Social-Trading/NT/Modules/PeerInterface.js](Projects/Social-Trading/NT/Modules/PeerInterface.js)
- [Projects/Social-Trading/NT/Modules/ServiceInterface.js](Projects/Social-Trading/NT/Modules/ServiceInterface.js)
- [Projects/Social-Trading/NT/Modules/Storage.js](Projects/Social-Trading/NT/Modules/Storage.js)
- [Projects/Social-Trading/SA/Globals/ProfileTypes.js](Projects/Social-Trading/SA/Globals/ProfileTypes.js)
- [Projects/Trading-Signals/NT/Modules/ClientInterface.js](Projects/Trading-Signals/NT/Modules/ClientInterface.js)
- [Projects/Trading-Signals/SA/Globals/Memory.js](Projects/Trading-Signals/SA/Globals/Memory.js)
- [Projects/Trading-Signals/SA/Modules/P2PNetworkInterface.js](Projects/Trading-Signals/SA/Modules/P2PNetworkInterface.js)
- [Projects/Trading-Signals/SA/Utilities/SignalSignatureValidations.js](Projects/Trading-Signals/SA/Utilities/SignalSignatureValidations.js)
- [README.md](README.md)
- [Secrets.js](Secrets.js)
- [Social-Trading/Clean-UI/UI/WebSocketsWebAppClient.js](Social-Trading/Clean-UI/UI/WebSocketsWebAppClient.js)
- [TaskServer/TaskServer.js](TaskServer/TaskServer.js)
- [TaskServerRoot.js](TaskServerRoot.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



The Superalgos Platform Architecture defines the fundamental components, initialization process, and interactions that make up the system's technical foundation. This page explains how the platform is organized, how different parts communicate, and how the system initializes and operates. For information about specific trading systems, see [Trading Systems](#4), and for networking details, see [P2P Network and Communication](#3).

## Platform Overview

Superalgos is a distributed crypto trading platform built around a Node.js core, with modular components that interact through various interfaces. The platform combines several key architectural elements:

```mermaid
graph TD
    subgraph "Core Platform"
        Init["Platform Initialization"]
        WebServer["Web Server/Client Interface"]
        TaskServer["Task Server"]
        PluginSystem["Plugin System"]
        MultiProject["Multi-Project System"]
    end
    
    subgraph "Network Layer"
        P2PNetwork["P2P Network"]
        NetworkServices["Network Services"]
        ClientInterfaces["Network Client Interfaces"]
    end
    
    subgraph "Task Layer"
        TradingBots["Trading Bots"]
        DataMining["Data Mining"]
        ML["Machine Learning"]
        Portfolio["Portfolio Management"]
    end
    
    Init --> WebServer
    Init --> PluginSystem
    Init --> TaskServer
    Init --> P2PNetwork
    
    WebServer --> ClientInterfaces
    P2PNetwork --> NetworkServices
    TaskServer --> TradingBots
    TaskServer --> DataMining
    TaskServer --> ML
    TaskServer --> Portfolio
    
    PluginSystem --> MultiProject
    MultiProject --> TradingBots
    MultiProject --> NetworkServices
```

Sources:
- [PlatformRoot.js:1-81]()
- [NetworkRoot.js:1-88]()
- [TaskServerRoot.js:1-101]()
- [Environment.js:1-159]()

## Initialization Process

The platform initialization starts with one of three main entry points: `platform`, `network`, or `taskServer`. Each follows a similar bootstrapping sequence but initializes different components based on its role.

```mermaid
graph TD
    Start[node platform] --> Environment["Environment Setup<br>(Environment.js)"]
    Environment --> LoadSchema["Load Project Schema<br>(ProjectsSchema.json)"]
    LoadSchema --> SetupModules["Setup Multi-Project Modules<br>(MultiProject.js)"]
    SetupModules --> LoadDependencies["Load Node.js Dependencies<br>(package.json)"]
    LoadDependencies --> SetupLogger["Setup Logger<br>(loggerFactory.js)"]
    SetupLogger --> LoadAppSchemas["Load App Schemas<br>(AppSchemas.js)"]
    LoadAppSchemas --> LoadSecrets["Load Secrets<br>(Secrets.js)"]
    LoadSecrets --> WebServer["Initialize Web Server<br>(httpInterface.js)"]
    WebServer --> UI["Load UI in Browser<br>(index.html)"]
    LoadSecrets --> PluginSystem["Load Plugins<br>(Community-Plugins)"]
```

The initialization process follows these key steps:

1. **Environment Setup**: Loads configuration from `Environment.js`, including paths, ports, and system parameters
2. **Project Schema Loading**: Loads the schema that defines all available projects from `ProjectsSchema.json`
3. **Multi-Project Setup**: Initializes the system that enables modular project loading
4. **Dependencies Loading**: Imports required Node.js libraries defined in `package.json`
5. **Logger Setup**: Configures the logging system for the appropriate context
6. **App Schemas Loading**: Loads additional schema information for UI and application components
7. **Secrets Loading**: Loads cryptographic keys and sensitive information
8. **Web Server/Plugin System**: Initializes interfaces and loads plugins based on the context

Sources:
- [PlatformRoot.js:1-81]()
- [NetworkRoot.js:1-88]()
- [TaskServerRoot.js:1-101]()
- [Environment.js:1-159]()
- [package.json:1-146]()

## Global Objects and Namespace Structure

The Superalgos architecture uses global objects to organize code across different contexts. These globals provide structured access to modules, utilities, and functionality:

- **SA**: Shared across all contexts, providing access to utilities, core functions, and shared modules
- **PL**: Platform-specific modules for the main application
- **NT**: Network-specific modules for P2P network nodes
- **TS**: Task Server-specific modules for running trading bots and other tasks

Each global namespace is populated with projects according to the structure defined in `ProjectsSchema.json`, following a hierarchical organization.

```mermaid
graph TD
    subgraph "Global Objects"
        SA["SA (Shared Across All)"]
        PL["PL (Platform)"]
        NT["NT (Network)"]
        TS["TS (Task Server)"]
    end
    
    subgraph "SA Structure"
        SANodeModules["nodeModules (External Dependencies)"]
        SAProjects["projects (Project Modules)"]
        SALogger["logger (Logging System)"]
        SASecrets["secrets (Secrets Manager)"]
    end
    
    subgraph "Project Organization"
        Projects["Projects (Modules by Project)"]
        Globals["globals (Global State)"]
        Modules["modules (Core Functionality)"]
        FunctionLibraries["functionLibraries (Reusable Functions)"]
        Utilities["utilities (Helper Functions)"]
    end
    
    SA --> SANodeModules
    SA --> SAProjects
    SA --> SALogger
    SA --> SASecrets
    
    SAProjects --> Projects
    Projects --> Globals
    Projects --> Modules
    Projects --> FunctionLibraries
    Projects --> Utilities
```

Sources:
- [PlatformRoot.js:14-18]()
- [NetworkRoot.js:18-23]()
- [TaskServerRoot.js:14-19]()
- [Projects/ProjectsSchema.json:1-759]()

## Core Components

### Environment Configuration

The Environment module (`Environment.js`) serves as the central configuration hub for the entire platform. It defines:

- File system paths for data storage, workspaces, and plugins
- Network ports and hostnames for various interfaces
- System requirements and version constraints
- Default settings for different components
- Database configuration and connectivity options

The Environment can be customized through environment variables, command-line arguments, or profile configurations, providing flexibility for different deployment scenarios.

### Multi-Project System

The Multi-Project system is a core architectural pattern that enables modular organization of code. It dynamically loads project modules based on the schema definition in `ProjectsSchema.json`. Key characteristics include:

- Projects are independent code units that can be developed separately
- Each project defines its own modules, utilities, and interfaces
- Projects can depend on and interact with each other
- The system supports hot-loading and dynamic updates

This modular approach allows for greater maintainability, extensibility, and separation of concerns throughout the codebase.

### Plugin System

The Plugin System extends the Multi-Project architecture by allowing community-contributed extensions. Plugins are loaded from the `Plugins` directory and can add new functionality to any aspect of the platform:

- Trading systems and strategies
- Data mining algorithms
- Machine learning models
- Social trading features
- User interface extensions
- Network services

Plugins are managed through a project-plugin map that associates plugin folders with their respective projects, enabling a cohesive integration with the core system.

Sources:
- [Environment.js:1-159]()
- [Projects/ProjectsSchema.json:1-759]()
- [Environment.js:27-30]() (Plugin mapping)

## Web Server and Client Interface

The Web Server provides both HTTP and WebSocket interfaces for client applications to connect to the Superalgos platform:

```mermaid
graph TD
    subgraph "Web Server" 
        HttpInterface["HTTP Interface"]
        WebSocketsInterface["WebSockets Interface"]
        StaticFileServer["Static File Server"]
        API["REST API"]
    end
    
    subgraph "Client Applications"
        Browser["Web Browser UI"]
        DesignSpace["Design Space"]
        ChartingSpace["Charting Space"]
        FloatingSpace["Floating Space"]
        CockpitSpace["Cockpit Space"]
    end
    
    subgraph "Backend Services"
        Storage["Data Storage"]
        Web3["Web3 Server<br>(web3Server.js)"]
        TaskManager["Task Manager"]
        EventServer["Event Server"]
    end
    
    HttpInterface --> StaticFileServer
    HttpInterface --> API
    
    Browser --> HttpInterface
    Browser --> WebSocketsInterface
    
    StaticFileServer --> Browser
    API --> Browser
    WebSocketsInterface --> Browser
    
    Browser --> DesignSpace
    Browser --> ChartingSpace
    Browser --> FloatingSpace
    Browser --> CockpitSpace
    
    API --> Storage
    API --> Web3
    API --> TaskManager
    API --> EventServer
```

The server handles:

1. **Static Content Delivery**: Serves HTML, CSS, JS, and other UI assets
2. **WebSocket Communication**: Maintains real-time connections with client browsers
3. **REST API Endpoints**: Provides interfaces for blockchain integration, data access, and task management
4. **Event Transmission**: Facilitates communication between UI and server components

The client UI is structured around different "spaces" (Design Space, Charting Space, etc.), each handling different aspects of the user experience. The Web3 Server component (`web3Server.js`) provides blockchain-related functionality like wallet creation, transaction signing, and balance checking.

Sources:
- [Platform/Client/web3Server.js:1-40]()
- [PlatformRoot.js:65-80]()
- [Projects/ProjectsSchema.json:675-739]() (UI Spaces definition)

## Task Server Architecture

The Task Server is responsible for running automated processes like trading bots, data mining operations, and machine learning algorithms:

```mermaid
graph TD
    subgraph "Task Server"
        TaskServerRoot["Task Server Root<br>(TaskServerRoot.js)"]
        EventServerClient["Event Server Client"]
        NodeJSProcess["Node.js Process Handler"]
        BootingProcess["Booting Process"]
    end
    
    subgraph "Task Structure"
        TaskNode["Task Node"]
        TaskConstants["Task Constants"]
        SessionReferences["Session References"]
        ProjectDefinition["Project Definition"]
    end
    
    subgraph "Network Integration"
        P2PNetworkClient["P2P Network Client"]
        TradingSignals["Trading Signals"]
        OpenStorage["Open Storage"]
    end
    
    subgraph "Bot Types"
        TradingBot["Trading Bot<br>(SingleMarketTradingBot.js)"]
        PortfolioBot["Portfolio Bot<br>(SingleMarketPortfolioBot.js)"]
        LearningBot["Learning Bot<br>(SingleMarketLearningBot.js)"]
    end
    
    TaskServerRoot --> EventServerClient
    TaskServerRoot --> NodeJSProcess
    TaskServerRoot --> BootingProcess
    
    BootingProcess --> TaskNode
    BootingProcess --> TaskConstants
    BootingProcess --> SessionReferences
    BootingProcess --> ProjectDefinition
    
    BootingProcess --> P2PNetworkClient
    BootingProcess --> TradingSignals
    BootingProcess --> OpenStorage
    
    TaskConstants --> TradingBot
    TaskConstants --> PortfolioBot
    TaskConstants --> LearningBot
```

The Task Server initializes with these steps:

1. Sets up event handling for communication with the platform
2. Receives task definitions from the Task Manager or debugging interface
3. Initializes the task node, network node, and managed sessions
4. Sets up trading signals and P2P network client if needed
5. Initializes the appropriate bot modules based on the task type
6. Starts the execution processes for the bot

The Task Server supports different types of bots, each with specialized modules:

- **Trading Bots**: Execute trading strategies on exchanges
- **Portfolio Bots**: Manage portfolio allocation and rebalancing
- **Learning Bots**: Run machine learning algorithms for strategy development

Each bot type follows a similar module structure with session, process, engine, and output components that work together to execute the task's logic.

Sources:
- [TaskServerRoot.js:1-101]()
- [TaskServer/TaskServer.js:1-101]()
- [Projects/ProjectsSchema.json:25-138]() (Trading Bot modules)
- [Projects/ProjectsSchema.json:242-334]() (Portfolio Bot modules)
- [Projects/ProjectsSchema.json:361-425]() (Learning Bot modules)

## Database and Storage

Superalgos uses a flexible storage system with multiple options:

1. **File-based Storage**: Default storage using JSON files in specified directories
2. **Database Storage**: Optional integration with relational databases like PostgreSQL
3. **Distributed Storage**: Network-based storage across P2P network nodes
4. **Github Storage**: Uses Github repositories for persisting certain data

The storage configuration is defined in the Environment and can be customized based on deployment needs:

```mermaid
graph TD
    subgraph "Storage Configuration"
        EnvConfig["Environment Configuration<br>(Environment.js)"]
        DBType["Database Type<br>(file or database)"]
        StoragePaths["Storage Paths"]
        Tables["Table Definitions"]
    end
    
    subgraph "Storage Types"
        FileStorage["File Storage<br>(JSON files)"]
        DatabaseStorage["Database Storage<br>(PostgreSQL/SQLite)"]
        GithubStorage["Github Storage<br>(GithubStorage.js)"]
        OpenStorage["Open Storage<br>(Network-Distributed)"]
    end
    
    subgraph "Storage Content"
        UserProfileBalances["User Profile Balances"]
        TradingHistory["Trading History"]
        WorkspaceData["Workspace Data"]
        SocialGraphData["Social Graph Data"]
    end
    
    EnvConfig --> DBType
    EnvConfig --> StoragePaths
    EnvConfig --> Tables
    
    DBType --> FileStorage
    DBType --> DatabaseStorage
    
    StoragePaths --> FileStorage
    Tables --> DatabaseStorage
    
    FileStorage --> UserProfileBalances
    FileStorage --> WorkspaceData
    DatabaseStorage --> UserProfileBalances
    DatabaseStorage --> TradingHistory
    GithubStorage --> SocialGraphData
    OpenStorage --> TradingHistory
```

The system handles data persistence through specialized modules that abstract away the underlying storage mechanism, allowing for flexible deployment options ranging from simple local setups to complex distributed systems.

Sources:
- [Environment.js:65-68]()
- [Environment.js:73-77]()
- [Environment.js:108-125]() (Database configuration)
- [Projects/Open-Storage/SA/Utilities/GithubStorage.js:1-96]()
- [Projects/Social-Trading/NT/Modules/Storage.js:1-244]()

## Conclusion

The Superalgos Platform Architecture provides a flexible, modular foundation for cryptocurrency trading, analysis, and social collaboration. Its core design principles include:

1. **Modularity**: Components are organized into projects and plugins for easy extension
2. **Distributed Computing**: P2P network enables distributed processing and collaboration
3. **Flexible Storage**: Multiple storage options support various deployment scenarios
4. **Extensibility**: Plugin system allows community contributions and custom extensions
5. **Task Automation**: Task Server supports automated trading and analysis processes

This architecture enables the platform to scale from individual traders to collaborative communities while maintaining flexibility and customization options for different use cases.

Sources:
- [README.md:35-42]()
- [Environment.js:1-159]()
- [Projects/ProjectsSchema.json:1-759]()
- [package.json:1-146]()

---


# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides an introduction to the Superalgos repository, its purpose, and a high-level explanation of its architecture and capabilities. It serves as a starting point for understanding the overall system design and functionality of Superalgos.

For detailed information about specific subsystems, please refer to the documentation sections for [Platform Architecture](#2), [P2P Network](#3), [Trading Systems](#4), or other specialized topics.

## What is Superalgos?

Superalgos is a community-owned open-source project with a decentralized and token-incentivized Social Trading Network for cryptocurrency trading. It provides a comprehensive platform for algorithmic trading, data mining, backtesting strategies, and live trading sessions.

The platform is designed to be extensible through a plugin system, allowing contributors to add new features and functionality. It's built on Node.js and uses a variety of web technologies, networking packages, and external service integrations.

Sources: [README.md:34-42](), [package.json:1-6]()

## Architecture Overview

### High-Level System Architecture

```mermaid
graph TD
    subgraph "CorePlatform"
        PlatformSetup["Platform Setup & Initialization<br>(manageApps.js, Environment.js)"] 
        WebServer["Web Server/UI<br>(httpInterface.js)"]
        PluginSystem["Plugin System<br>(setupPlugins.js)"]
    end

    subgraph "P2PNetwork"
        P2PInfrastructure["P2P Network Infrastructure<br>(Network.js)"]
        WebSocketsInterface["WebSockets Interface<br>(ws package)"]
        HTTPInterface["HTTP Interface<br>(node-static package)"]
        NetworkServices["Network Services"]
    end

    subgraph "TradingSystems"
        AlgorithmicTrading["Algorithmic Trading"]
        SocialTrading["Social Trading<br>(Vue.js Frontend)"]
        TradingSignals["Trading Signals"]
        BitcoinFactory["Bitcoin Factory ML<br>(TensorFlow integration)"]
    end

    subgraph "SupportSystems"
        Governance["Governance & Token System"]
        TaskServer["Task Server<br>(pm2 package)"]
        Documentation["Documentation System"]
        ContributionSystem["Contribution System<br>(GitHub integration)"]
        Education["Tutorials & Education"]
    end

    CorePlatform --> P2PNetwork
    CorePlatform --> TradingSystems
    CorePlatform --> SupportSystems
    P2PNetwork --> TradingSystems
    P2PNetwork --> SupportSystems
    
    PlatformSetup --> |"Initializes"| WebServer
    PlatformSetup --> |"Loads"| PluginSystem
    
    P2PInfrastructure --> |"Uses"| WebSocketsInterface
    P2PInfrastructure --> |"Uses"| HTTPInterface
    P2PInfrastructure --> |"Provides"| NetworkServices
    
    NetworkServices --> |"Supports"| AlgorithmicTrading
    NetworkServices --> |"Supports"| SocialTrading
    NetworkServices --> |"Distributes"| TradingSignals
    NetworkServices --> |"Supports"| BitcoinFactory
    
    TaskServer --> |"Runs"| AlgorithmicTrading
    TaskServer --> |"Runs"| BitcoinFactory
    
    ContributionSystem --> |"Updates"| CorePlatform
    ContributionSystem --> |"Updates"| P2PNetwork
    ContributionSystem --> |"Updates"| TradingSystems
```

Sources: [README.md:34-42](), [package.json:34-93](), [README.md:254-282]()

### Platform Initialization Flow

```mermaid
graph TD
    Start["node platform<br>(Entry Point)"] --> Environment["Environment Setup<br>(Environment.js)"]
    Environment --> LoadPackages["Load Node.js Dependencies<br>(package.json)"]
    LoadPackages --> LoadSchemas["Load Project Schemas<br>(ProjectsSchema.json)"]
    LoadSchemas --> WebServer["Initialize WebServer<br>(httpInterface.js)"]
    WebServer --> UI["Load UI in Browser<br>(index.html, App.js)"]
    UI --> Workspace["Load Workspace"]
    Workspace --> DesignSpace["Design Space"]
    Workspace --> ChartingSpace["Charting Space"]
    Environment --> PluginSystem["Plugin System<br>(setupPlugins.js)"]
    PluginSystem --> PluginAlgorithmicTrading["Algorithmic-Trading Plugin<br>(Plugins/Algorithmic-Trading)"]
    PluginSystem --> PluginDataMining["Data-Mining Plugin<br>(Plugins/Data-Mining)"]
    PluginSystem --> PluginNetwork["Network Plugin<br>(Plugins/Network)"]
    PluginSystem --> PluginTensorFlow["TensorFlow Plugin<br>(Plugins/TensorFlow)"]
    PluginSystem --> PluginSocialTrading["Social-Trading Plugin<br>(Plugins/Social-Trading)"]
    PluginSystem --> PluginGovernance["Governance Plugin<br>(Plugins/Governance)"]
```

Sources: [README.md:254-282](), [package.json:23-28](), [.gitignore:30-38]()

### P2P Network and Communication Infrastructure

```mermaid
graph TD
    subgraph "NetworkInfrastructure"
        NetworkNode["P2P Network Node<br>(NetworkRoot.js)"]
        NetworkClientID["P2P Network Client Identity"]
        SocketInterfaces["Socket Interfaces<br>(WebSockets, HTTP)"]
        P2PNetworkNodes["P2P Network Nodes Connected To"]
        UserProfiles["User Profiles Repository"]
    end
    
    subgraph "NetworkServices"
        SocialGraph["Social Graph Network Service"]
        TradingSignals["Trading Signals Network Service"]
        MachineLearning["Machine Learning Network Service"]
        OpenStorage["Open Storage Network Service"]
    end
    
    subgraph "ClientApplications"
        SocialTradingApp["Social Trading App<br>(Vue.js Frontend)"]
        TradingBot["Trading Bot"]
        BitcoinFactoryClient["Bitcoin Factory Client"]
        TaskServer["Task Server<br>(pm2 package)"]
    end
    
    NetworkNode --> |"hosts"| NetworkServices
    NetworkNode --> |"manages"| SocketInterfaces
    NetworkNode --> |"connects to"| P2PNetworkNodes
    NetworkNode --> |"loads"| UserProfiles
    NetworkNode --> |"authenticates"| NetworkClientID
    
    SocialTradingApp --> |"connects to"| NetworkNode
    TradingBot --> |"connects to"| NetworkNode
    BitcoinFactoryClient --> |"connects to"| NetworkNode
    TaskServer --> |"connects to"| NetworkNode
    
    SocialTradingApp --> |"uses"| SocialGraph
    SocialTradingApp --> |"uses"| OpenStorage
    TradingBot --> |"uses"| TradingSignals
    BitcoinFactoryClient --> |"uses"| MachineLearning
```

Sources: [package.json:61-63](), [package.json:75-93](), [README.md:294-296]()

## Core Components

### Core Platform

The Core Platform forms the foundation of Superalgos and consists of:

1. **Platform Setup & Initialization**: The process that sets up the environment, loads dependencies and schemas, and initializes the web server. The main entry point is `node platform` command which starts the application.

2. **Web Server/UI**: A built-in web server that hosts the UI and provides the interface for users to interact with the platform. It uses the `node-static` package to serve static files and integrates with various web technologies like Vue.js for the frontend.

3. **Plugin System**: An extensible architecture that allows adding new features through community-built plugins. Plugins are installed using the `node setupPlugins` command which forks and clones the necessary repositories.

Sources: [README.md:254-282](), [package.json:8-32]()

### Plugin System

The Plugin System is central to Superalgos' extensibility, allowing the platform to be enhanced with additional functionality created by the community. The system is structured around several core plugin types:

| Plugin Type | Description | Repository Path |
|-------------|-------------|----------------|
| Algorithmic-Trading | Implements automated trading strategies and algorithms | Plugins/Algorithmic-Trading |
| Data-Mining | Provides tools for collecting and analyzing market data | Plugins/Data-Mining |
| Network | Extends P2P network capabilities | Plugins/Network |
| TensorFlow | Integrates machine learning capabilities | Plugins/TensorFlow |
| Social-Trading | Enables sharing and following of trading strategies | Plugins/Social-Trading |
| Governance | Implements token distribution and community governance | Plugins/Governance |
| Portfolio-Management | Manages trading portfolios | Plugins/Portfolio-Management |
| Trading-Signals | Provides market signals generation | Plugins/Trading-Signals |

The plugin system's architecture allows for clean separation of concerns while enabling seamless integration of new capabilities. Plugins can be installed using the `node setupPlugins` command which automatically forks the relevant repositories and clones them into the local installation.

Sources: [.gitignore:30-38](), [README.md:217-235]()

### P2P Network

The P2P Network provides the communication infrastructure for Superalgos, enabling distributed operation and data sharing. Key components include:

1. **Network Infrastructure**: Implemented primarily in the Network plugin, managing peer connections, message routing, and node discovery.

2. **Socket Interfaces**: Using WebSockets (via the `ws` package) for real-time communication and HTTP (via `node-static`) for REST API endpoints.

3. **Network Services**: Providing distributed functionality like:
   - Social Graph for user profiles and relationships
   - Trading Signals distribution
   - Machine Learning model sharing
   - Open Storage for distributed data storage

The P2P network can be started independently using the `node network` command and provides the foundation for collaborative features like social trading.

Sources: [package.json:25](), [package.json:91]()

### Trading Systems

Superalgos offers several trading-focused subsystems:

1. **Algorithmic Trading**: Enables creation and execution of automated trading strategies through a visual programming interface. Strategies can be backtested against historical data before deployment.

2. **Social Trading**: Allows sharing and following of trading strategies across the P2P network, creating a collaborative trading ecosystem.

3. **Trading Signals**: Provides a framework for generating and distributing trading signals which can be consumed by both algorithmic and social trading components.

4. **Bitcoin Factory**: A specialized machine learning system focused on testing and optimizing Bitcoin trading strategies using TensorFlow integration.

Sources: [README.md:46-48](), [package.json:92-93]()

### Support Systems

Several support systems enhance the platform's capabilities:

1. **Governance & Token System**: Manages the Superalgos (SA) token distribution among contributors and implements community governance mechanisms.

2. **Task Server**: Built on the `pm2` package, provides process management for running trading bots and other automated tasks.

3. **Documentation System**: An extensive in-app documentation system with over 1,500 pages of technical documentation.

4. **Contribution System**: Facilitates community contributions through GitHub integration. The system rewards contributors with SA tokens.

5. **Tutorials & Education**: Interactive tutorials built into the platform to help users learn how to use the various features.

Sources: [README.md:38-39](), [README.md:64-65](), [package.json:52]()

## Installation Options

Superalgos offers several installation methods to accommodate different use cases:

| Installation Method | Description | Best For |
|---------------------|-------------|----------|
| Developers/Contributors | Standard installation from source code | Developers who want to contribute to the codebase |
| Docker | Containerized installation | Clean, isolated environments or production deployments |
| Raspberry Pi | Optimized for ARM devices | Economical options for running live trading sessions |
| Public Cloud | Deployment on cloud providers | Remote, always-online trading operations |

Each installation method has specific requirements and setup steps. The standard installation requires Node.js, Git, and a GitHub personal access token.

Sources: [README.md:78-96](), [README.md:106-118]()

## Running and Using Superalgos

After installation, Superalgos can be started using:

```
node platform [options] [project] [workspace]
```

Options include:
- `minMemo` - Run with minimal memory footprint (recommended for systems with 8GB RAM or less)
- `noBrowser` - Do not open the GUI (useful for headless servers)

The platform includes interactive tutorials that guide new users through setup, data mining, backtesting, and live trading operations.

Sources: [README.md:262-270](), [README.md:70-74]()

## Community and Ecosystem

Superalgos is supported by an active community with several communication channels:

1. **Discord and Telegram**: Community groups for support, development, and general discussion
2. **Blog and Twitter**: Announcements and updates about the platform
3. **Contribution System**: Framework for community members to contribute and earn tokens

The project operates under the Apache License 2.0 and welcomes contributions from developers, traders, and enthusiasts.

Sources: [README.md:301-340](), [README.md:342-347]()

## Summary

Superalgos provides a comprehensive ecosystem for cryptocurrency trading, combining algorithmic trading capabilities, social trading features, and machine learning in an extensible, open-source platform. Its modular architecture allows for continual enhancement through community-developed plugins, while its P2P network enables collaborative trading and signal sharing.

For more detailed information about specific components, refer to the following documentation sections:
- [Platform Architecture](#2)
- [P2P Network and Communication](#3)
- [Trading Systems](#4)
- [Governance and Token System](#5)
- [Task Server](#6)
- [Documentation and Education](#7)
- [Contribution System](#8)

Sources: [README.md:34-42](), [README.md:343-347]()

---

# Page: Platform Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [TaskServer/ProcessInstance.js](TaskServer/ProcessInstance.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides a technical overview of the core components that make up the Superalgos platform, focusing on the essential building blocks that enable the system to function. It covers the Node.js server, web interface, initialization process, and key dependencies. For information about the plugin system, which extends the platform's functionality, see [Plugin System](#2.2).

## System Architecture Overview

The Superalgos platform is built on a client-server architecture, with a Node.js backend and a browser-based frontend. The core components work together to provide a comprehensive environment for algorithmic trading development, testing, and execution.

```mermaid
graph TD
    subgraph "Server-Side Components"
        Node["Node.js Runtime"] --> WebServer["HTTP Web Server<br>(node-static)"]
        Node --> WSServer["WebSocket Server<br>(ws)"]
        Node --> TaskServer["Task Server<br>(Process Execution)"]
        Node --> PluginLoader["Plugin System"]
    end

    subgraph "Client-Side Components"
        Browser["Web Browser"] --> UI["Web Interface<br>(HTML/JS)"]
        UI --> Charts["Charting Engine<br>(Chart.js)"]
        UI --> Designer["Design Space"]
        UI --> DocSystem["Documentation System"]
    end

    WebServer -- "Serves HTML, JS, CSS" --> Browser
    WSServer -- "Real-time data exchange" --> Browser

    subgraph "Data Layer"
        DB["Local Storage<br>(SQLite)"] 
        Files["File System Storage"]
    end

    TaskServer --> DB
    TaskServer --> Files
    PluginLoader --> TaskServer
```

Sources: [package.json:1-146](), [README.md:1-146]()

The platform's architecture is designed to be modular and extensible, with clear separation between server-side processing and client-side visualization.

## Initialization Process

When the Superalgos platform is started, it follows a specific initialization sequence to set up all required components before making the system available to users.

```mermaid
sequenceDiagram
    participant User
    participant Platform as "node platform command"
    participant Environment as "Environment Setup"
    participant Dependencies as "Node Dependencies"
    participant WebServer as "HTTP/WebSocket Server"
    participant Browser as "Web Browser"

    User->>Platform: Execute "node platform"
    Platform->>Environment: Initialize environment
    Environment->>Dependencies: Load required packages
    Dependencies->>Environment: Packages loaded
    Environment->>WebServer: Start HTTP server
    Environment->>WebServer: Start WebSocket server
    WebServer->>Browser: Open UI in browser
    Browser->>User: Display interface
    
    Note over Browser,User: User can now interact with the platform
```

Sources: [README.md:255-283]()

### Environment Setup

The platform initialization begins with setting up the environment and loading the necessary Node.js dependencies. The environment configuration determines how the platform will operate, including memory allocation and browser launching options.

| Command | Description |
|---------|-------------|
| `node platform` | Standard execution with default settings |
| `node platform minMemo` | Run with minimal memory footprint (for systems with 8GB RAM or less) |
| `node platform noBrowser` | Run without launching a browser (for headless servers) |
| `node platform [project] [workspace]` | Load a specific project and workspace on launch |

Sources: [README.md:262-282]()

## Core Server Components

### Node.js Server

The Node.js server is the foundation of the Superalgos platform, responsible for executing trading algorithms, managing data, and serving the web interface.

Key server-side modules include:

1. **Web Server**: Handles HTTP requests for the web interface files.
2. **WebSocket Server**: Facilitates real-time communication between the server and client.
3. **Task Server**: Manages and executes trading processes and bots.

The server utilizes various Node.js modules to provide its functionality:

```mermaid
graph TD
    subgraph "Node.js Server Components"
        Core["Platform Core"] --> WebModule["Web Server Module<br>(node-static)"]
        Core --> WSModule["WebSocket Module<br>(ws)"]
        Core --> TaskModule["Task Server Module"]
        Core --> ProcessModule["Process Instance Manager"]
    end

    subgraph "External Services"
        Exchanges["Cryptocurrency Exchanges<br>(via ccxt)"]
        APIs["External APIs<br>(Twitter, Discord, Telegram)"]
    end

    TaskModule --> ProcessModule
    ProcessModule --> Exchanges
    ProcessModule --> APIs
```

Sources: [package.json:34-94](), [TaskServer/ProcessInstance.js:1-134]()

### Process Instance Manager

A key component of the platform is the Process Instance Manager, which handles the creation and execution of trading processes. Each process represents a specific bot or task that the platform executes.

The Process Instance Manager:
- Creates instances of bots based on user configuration
- Initializes the execution environment for each bot
- Monitors and manages the lifecycle of processes
- Handles error conditions and process termination

Sources: [TaskServer/ProcessInstance.js:1-134]()

## Client-Side Components

The client-side of Superalgos is a sophisticated web application that provides visualization, design, and interaction capabilities.

### Web Interface

The web interface consists of several key spaces:

1. **Design Space**: Where users create and edit trading strategies
2. **Charting Space**: For data visualization and analysis
3. **Documentation System**: Interactive tutorials and documentation

The interface is built using modern web technologies, with a focus on providing a rich, interactive experience:

```mermaid
graph TD
    subgraph "Web Interface Architecture"
        Browser["Web Browser"] --> HTML["HTML/CSS/JavaScript"]
        HTML --> Vue["Vue.js Components"]
        HTML --> Charts["Chart.js Visualizations"]
        HTML --> Router["Vue Router<br>(Navigation)"]
    end

    subgraph "User Interface Spaces"
        UI["Main UI"] --> DesignSpace["Design Space"]
        UI --> ChartSpace["Charting Space"]
        UI --> DocsSpace["Documentation Space"]
    end

    Vue --> UI
    Charts --> ChartSpace
```

Sources: [package.json:83-87](), [README.md:65-77]()

## Communication Between Components

The platform uses a combination of HTTP and WebSocket protocols to facilitate communication between server and client components:

```mermaid
graph TD
    subgraph "Server Side"
        Server["Node.js Server"]
        WebServer["HTTP Server"]
        WSServer["WebSocket Server"]
    end

    subgraph "Client Side"
        Browser["Web Browser"]
        AJAXAPI["Ajax Requests"]
        WSClient["WebSocket Client"]
    end

    Server --> WebServer
    Server --> WSServer
    
    WebServer -- "HTTP Responses<br>(Static Files)" --> Browser
    Browser -- "HTTP Requests" --> WebServer
    
    WSServer -- "Real-time Data<br>(JSON Messages)" --> WSClient
    WSClient -- "Commands & Events" --> WSServer
    
    Browser --> AJAXAPI
    Browser --> WSClient
```

Sources: [package.json:58-62](), [package.json:92]()

## Core Dependencies

The Superalgos platform relies on several key dependencies to provide its functionality:

### Server-Side Dependencies

| Dependency | Purpose |
|------------|---------|
| node-static | Serves the web interface files |
| ws | WebSocket server implementation for real-time communication |
| ccxt | Cryptocurrency exchange integration |
| winston | Logging system |
| simple-git | Git integration for updates and contributions |
| sqlite3/pg | Database storage options |

### Client-Side Dependencies

| Dependency | Purpose |
|------------|---------|
| Vue.js | Frontend framework |
| Chart.js | Data visualization |
| vue-router | Client-side routing |
| bootstrap | UI components and styling |

Sources: [package.json:35-93]()

## Plugin Architecture Integration

While the plugin system is covered in detail in [Plugin System](#2.2), it's important to understand how it integrates with the core components. The plugin system allows for extending the platform's functionality without modifying the core codebase.

```mermaid
graph TD
    subgraph "Core Platform"
        NodeCore["Node.js Core"]
        PluginLoader["Plugin System Loader"]
        Registry["Plugin Registry"]
    end

    subgraph "Plugins"
        ATPlugin["Algorithmic-Trading Plugin"]
        DMPlugin["Data-Mining Plugin"]
        NFPlugin["Network Plugin"]
        TFPlugin["TensorFlow Plugin"]
        STPlugin["Social-Trading Plugin"]
        GPlugin["Governance Plugin"]
    end

    NodeCore --> PluginLoader
    PluginLoader --> Registry
    Registry --> ATPlugin
    Registry --> DMPlugin
    Registry --> NFPlugin
    Registry --> TFPlugin
    Registry --> STPlugin
    Registry --> GPlugin
```

Sources: [.gitignore:30-38](), [README.md:217-236]()

## Platform Initialization Flow

When the platform starts, it follows a specific sequence to initialize all components:

```mermaid
flowchart TB
    Start["node platform command"] --> Environment["Environment Setup"]
    Environment --> LoadDeps["Load Dependencies"]
    LoadDeps --> LoadSchemas["Load Project Schemas"]
    LoadSchemas --> StartWebServer["Start Web Server"]
    StartWebServer --> StartWSServer["Start WebSocket Server"]
    StartWSServer --> LoadPlugins["Load Plugins"]
    LoadPlugins --> OpenBrowser["Open Browser (if enabled)"]
    OpenBrowser --> LoadUI["Load UI in Browser"]
    LoadUI --> Ready["Platform Ready"]
```

Sources: [README.md:257-282]()

The initialization process ensures that all components are properly set up before the user can interact with the platform.

## Conclusion

The core components of Superalgos form a robust foundation for the platform's capabilities. By separating concerns between server and client, using modern technologies, and designing for extensibility through plugins, the platform provides a powerful environment for developing, testing, and deploying algorithmic trading strategies.

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [Platform/Client/Http-Routes/app.js](Platform/Client/Http-Routes/app.js)
- [Platform/Client/Http-Routes/ccxt.js](Platform/Client/Http-Routes/ccxt.js)
- [Platform/Client/Http-Routes/dex.js](Platform/Client/Http-Routes/dex.js)
- [Platform/Client/Http-Routes/environment.js](Platform/Client/Http-Routes/environment.js)
- [Platform/Client/Http-Routes/schema.js](Platform/Client/Http-Routes/schema.js)
- [Platform/Client/Http-Routes/social-bots.js](Platform/Client/Http-Routes/social-bots.js)
- [Platform/Client/Http-Routes/webhook.js](Platform/Client/Http-Routes/webhook.js)
- [Platform/Client/bitcoinFactoryServer.js](Platform/Client/bitcoinFactoryServer.js)
- [Platform/Client/githubServer.js](Platform/Client/githubServer.js)
- [Platform/Client/taskManagerServer.js](Platform/Client/taskManagerServer.js)
- [Plugins/project-plugin-map.json](Plugins/project-plugin-map.json)
- [Projects/Community-Plugins/SA/Utilities/Plugins.js](Projects/Community-Plugins/SA/Utilities/Plugins.js)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



The Superalgos Plugin System provides a modular extension architecture that allows the platform to be enhanced with additional functionality through separate Git repositories. This document covers the technical implementation of the plugin system, how plugins are structured, the installation process, and the runtime integration with the core platform.

## Overview

Superalgos uses Git submodules as the foundation of its plugin architecture, enabling independent development and versioning while maintaining integration with the main codebase. The plugin system extends various platform capabilities including algorithmic trading, data mining, machine learning, and networking functionality.

```mermaid
graph TD
    subgraph "Core Platform"
        Platform["Platform Initialization"]
        PluginSystem["Plugin System"]
        GitHubServer["GitHub Integration"]
    end
    
    subgraph "Plugin Configuration"
        PluginMap["project-plugin-map.json"]
        GitModules[".gitmodules"]
    end
    
    subgraph "Community Plugins"
        Gov["Governance"]
        Found["Foundations"]
        Algo["Algorithmic-Trading"]
        TensorFlow["TensorFlow"]
        Data["Data-Mining"]
        Network["Network"]
        Portfolio["Portfolio-Management"]
        Trading["Trading-Signals"]
    end
    
    Platform --> PluginSystem
    PluginSystem --> PluginMap
    PluginSystem --> GitHubServer
    PluginSystem --> GitModules
    
    PluginMap --> Gov
    PluginMap --> Found
    PluginMap --> Algo
    PluginMap --> TensorFlow
    PluginMap --> Data
    PluginMap --> Network
    PluginMap --> Portfolio
    PluginMap --> Trading
```

Sources: [.gitmodules:1-31](), [Plugins/project-plugin-map.json:1-39]()

## Plugin Structure

Each plugin is implemented as a Git submodule, stored in the `/Plugins` directory and defined in the `.gitmodules` file. The project-to-plugin mapping is configured in the `project-plugin-map.json` file.

### Plugin Mapping

The mapping between Superalgos projects and their corresponding plugins is defined in `project-plugin-map.json`:

```mermaid
graph TD
    subgraph "project-plugin-map.json"
        Config["Plugin Configuration Map"]
    end
    
    subgraph "Plugin Details"
        dir["Directory Name"]
        repo["Repository Name"]
    end
    
    subgraph "Plugin Repositories"
        GovRepo["Governance-Plugins"]
        FoundRepo["Foundations-Plugins"]
        AlgoRepo["Algorithmic-Trading-Plugins"]
        TensorRepo["TensorFlow-Plugins"]
        DataRepo["Data-Mining-Plugins"]
        NetworkRepo["Network-Plugins"]
        PortfolioRepo["Portfolio-Management-Plugins"]
        TradingRepo["Trading-Signals-Plugins"]
    end
    
    Config --> dir
    Config --> repo
    
    repo --> GovRepo
    repo --> FoundRepo
    repo --> AlgoRepo
    repo --> TensorRepo
    repo --> DataRepo
    repo --> NetworkRepo
    repo --> PortfolioRepo
    repo --> TradingRepo
```

Sources: [Plugins/project-plugin-map.json:1-39]()

The plugin mapping configuration contains entries for each plugin:

```json
{
  "Governance": {
     "dir": "Governance",
     "repo": "Governance-Plugins"
   },
  "Foundations": {
     "dir": "Foundations",
     "repo": "Foundations-Plugins"
   },
  "Algorithmic-Trading": {
     "dir": "Algorithmic-Trading",
     "repo": "Algorithmic-Trading-Plugins"
   }
}
```

Sources: [Plugins/project-plugin-map.json:1-39]()

### Directory Structure

Plugins are organized in the following directory structure within the Superalgos repository:

```
Superalgos/
├── Plugins/
│   ├── Governance/
│   ├── Foundations/
│   ├── Algorithmic-Trading/
│   ├── TensorFlow/
│   ├── Data-Mining/
│   ├── Network/
│   ├── Portfolio-Management/
│   ├── Trading-Signals/
│   └── project-plugin-map.json
└── .gitmodules
```

Sources: [.gitignore:30-38](), [.gitmodules:1-31]()

## Plugin Installation Process

Plugins are installed during the Superalgos setup process through the `setupPlugins` script. This script forks all community plugin repositories to the user's GitHub account and then clones them locally.

### Installation Flow

```mermaid
sequenceDiagram
    participant User
    participant SetupScript as "setupPlugins script"
    participant GitHub as "GitHub API"
    participant LocalRepo as "Local Repository"
    
    User->>SetupScript: "node setupPlugins <username> <token>"
    SetupScript->>GitHub: Create forks of plugin repositories
    GitHub-->>SetupScript: Fork confirmation
    SetupScript->>GitHub: Clone repositories
    GitHub-->>LocalRepo: Clone to Plugins/ directory
    SetupScript-->>User: Installation complete message
    
    note over SetupScript: Implements idempotent installation
    note over GitHub: Uses Octokit for GitHub API access
```

Sources: [README.md:219-238](), [Platform/Client/githubServer.js:168-221]()

The installation command requires GitHub authentication:

```
node setupPlugins <Your-Github-Username> <Your-Github-Personal-Access-Token>
```

Sources: [README.md:221-223]()

The GitHub API integration is handled by the `createGithubFork` function in `githubServer.js`, which uses the Octokit library to interact with the GitHub API.

Sources: [Platform/Client/githubServer.js:168-221]()

## Plugin Runtime Integration

At runtime, the Superalgos platform interacts with plugins through utility functions that locate and load plugin files based on the project-plugin mapping.

### Plugin Access Utilities

The plugin system provides utility functions in `Projects/Community-Plugins/SA/Utilities/Plugins.js`:

1. `getPluginFileNames(project, folder)`: Lists files in a specified plugin folder
2. `getPluginFileContent(project, folder, fileName)`: Retrieves the content of a plugin file

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant PluginUtils as "Plugin Utilities"
    participant PluginMap as "project-plugin-map.json"
    participant FS as "File System"
    
    App->>PluginUtils: "getPluginFileNames(project, folder)"
    PluginUtils->>PluginMap: "Look up plugin directory"
    PluginMap-->>PluginUtils: "Return directory mapping"
    PluginUtils->>FS: "Read directory contents"
    FS-->>PluginUtils: "Return file list"
    PluginUtils-->>App: "File names array"
    
    App->>PluginUtils: "getPluginFileContent(project, folder, fileName)"
    PluginUtils->>PluginMap: "Look up plugin directory"
    PluginMap-->>PluginUtils: "Return directory mapping"
    PluginUtils->>FS: "Read file content"
    FS-->>PluginUtils: "Return file content"
    PluginUtils-->>App: "File content"
```

Sources: [Projects/Community-Plugins/SA/Utilities/Plugins.js:1-49]()

### Loading Process

When the platform needs to access plugin functionality, it follows this process:

1. Look up the plugin directory in `project-plugin-map.json`
2. Use `getPluginFileNames()` to find available resources
3. Use `getPluginFileContent()` to retrieve specific plugin files
4. Process and integrate the plugin content with the platform

## Plugin Development and Contribution

Developers can create and contribute to plugins through the GitHub workflow integrated with Superalgos.

### Plugin Contribution Workflow

```mermaid
graph TD
    Setup["Setup GitHub Authentication"]
    Fork["Fork Plugin Repository"]
    Clone["Clone Repository"]
    Modify["Modify Plugin Code"]
    Contribute["Use app.contribute"]
    PullRequest["Pull Request Created"]
    
    Setup --> Fork
    Fork --> Clone
    Clone --> Modify
    Modify --> Contribute
    Contribute --> PullRequest
```

Sources: [Platform/Client/Http-Routes/app.js:132-385](), [Platform/Client/githubServer.js:168-221]()

For contributing to plugins, Superalgos provides a built-in mechanism through the `app.contribute` HTTP route, which:

1. Creates commits with the changes
2. Pushes the changes to the user's forked repository
3. Creates a pull request to the main repository

Sources: [Platform/Client/Http-Routes/app.js:132-385]()

## Advanced Plugin Management

The plugin system includes features for managing existing installations and updating repositories.

### Plugin Updates

The platform provides a mechanism to update forked repositories from the upstream Superalgos repositories:

```
node updateGithubRepos
```

This keeps locally installed plugins in sync with the latest versions from the community.

Sources: [README.md:246-249]()

## Conclusion

The Superalgos Plugin System provides a modular, extensible architecture that allows the platform to be enhanced with specialized functionality. By leveraging Git submodules and a simple configuration approach, the system enables independent development and versioning while maintaining integration with the core platform.

The plugin system is a key element in Superalgos' community-driven development model, allowing contributors to focus on specific areas of functionality while ensuring all components work together seamlessly.

---

# Page: P2P Network and Communication

# P2P Network and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [Secrets.js](Secrets.js)
- [Social-Trading/Clean-UI/UI/WebSocketsWebAppClient.js](Social-Trading/Clean-UI/UI/WebSocketsWebAppClient.js)
- [TaskServer/TaskServer.js](TaskServer/TaskServer.js)
- [TaskServerRoot.js](TaskServerRoot.js)

</details>



The P2P Network and Communication system in Superalgos provides the infrastructure for peer-to-peer connectivity between network nodes, enabling distributed operations across the platform. This document explains the architecture, components, and protocols that make up the P2P network layer, which serves as the backbone for services like Social Trading, Trading Signals, and Machine Learning.

For information about specific network services built on top of this infrastructure, see [Network Services](#3.2). For details about task-based communication with the network, see [Task Server](#6).

## Architecture Overview

The P2P Network in Superalgos is designed as a decentralized system where nodes can act as both clients and peers. The network facilitates message exchange, event broadcasting, and service access through standardized protocols.

### High-Level P2P Network Architecture

```mermaid
graph TB
    subgraph "P2P Network Infrastructure"
        NetworkNode["P2PNetworkNode<br>Central Node Entity"]
        ClientIdentity["P2PNetworkClientIdentity<br>Network Identity"]
        ReachableNodes["P2PNetworkReachableNodes<br>Available Nodes"]
        ConnectedNodes["P2PNetworkNodesConnectedTo<br>Active Connections"]
    end

    subgraph "Network Interfaces"
        WebSockets["WebSocketsInterface<br>WS Communication"]
        Http["HTTPInterface<br>HTTP Communication"]
        WebRTC["WebRTCInterface<br>WebRTC Communication"]
        SocketInterfaces["SocketInterfaces<br>Common Interface Logic"]
    end

    subgraph "Client Components"
        NetworkClient["P2PNetworkClient<br>Client Node"]
        WebSocketClient["WebSocketsNetworkClient<br>WS Client Implementation"]
        SocketClient["SocketNetworkClients<br>Socket Client Common Logic"]
    end

    subgraph "Bootstrap & Management"
        AppBootstrap["AppBootstrapingProcess<br>Network Initialization"]
        ProfileManager["ProfileManagerAppBootstrapingProcess<br>Profile Management"]
    end

    NetworkNode --- ClientIdentity
    NetworkNode --- ReachableNodes
    NetworkNode --- ConnectedNodes
    
    WebSockets --- SocketInterfaces
    Http --- SocketInterfaces
    WebRTC --- SocketInterfaces
    
    NetworkClient --- WebSocketClient
    WebSocketClient --- SocketClient
    
    ReachableNodes --> ConnectedNodes
    AppBootstrap --> ProfileManager
    NetworkClient --> ReachableNodes
    NetworkClient --> ConnectedNodes
    WebSocketClient --> WebSockets
    SocketClient --> SocketInterfaces
```

Sources:
- [NetworkRoot.js:1-89]()
- [Network/NetwokApp.js:1-149]()
- [Projects/Network/SA/Modules/P2PNetworkNode.js:1-48]()
- [Projects/Network/SA/Modules/P2PNetworkNodesConnectedTo.js:1-161]()
- [Projects/Network/SA/Modules/P2PNetworkReachableNodes.js:1-191]()
- [Projects/Network/NT/Modules/WebSocketsInterface.js:1-159]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:1-143]()

### Network Communication Flow

```mermaid
sequenceDiagram
    participant Client as "P2P Network Client"
    participant WSClient as "WebSockets Network Client"
    participant SocketClient as "Socket Network Clients"
    participant WSInterface as "WebSockets Interface"
    participant SocketIF as "Socket Interfaces"
    participant Service as "Network Service"

    Client->>WSClient: initialize
    WSClient->>SocketClient: initialize
    SocketClient->>WSInterface: connect
    WSInterface->>SocketIF: onConnectionOpened
    Client->>SocketClient: handshakeProcedure
    SocketClient->>WSInterface: send handshake step one
    WSInterface->>SocketIF: onMessage
    SocketIF->>SocketClient: validate and respond
    SocketClient->>WSInterface: send handshake step two
    WSInterface->>SocketIF: onMessage
    SocketIF->>SocketClient: authentication complete
    Client->>SocketClient: sendMessage
    SocketClient->>WSInterface: send request
    WSInterface->>SocketIF: onMessage
    SocketIF->>Service: messageReceived
    Service->>SocketIF: response
    SocketIF->>WSInterface: send response
    WSInterface->>SocketClient: message received
    SocketClient->>Client: return response
```

Sources:
- [Projects/Network/SA/Modules/P2PNetworkClient.js:1-165]()
- [Projects/Network/SA/Modules/WebSocketsNetworkClient.js:1-161]()
- [Projects/Network/SA/Modules/SocketNetworkClients.js:1-218]()
- [Projects/Network/NT/Modules/WebSocketsInterface.js:1-159]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:1-379]()

## Network Components

### Network Nodes

The P2P Network consists of network nodes that can act as both servers and clients. Each node is represented by the `P2PNetworkNode` module, which contains the core information about the node including its configuration, blockchain identity, and user profile.

```mermaid
classDiagram
    class P2PNetworkNode {
        node
        blockchainAccount
        userProfile
        initialize(node, userProfile, blockchainAccount)
        finalize()
    }
    
    class NetworkApp {
        p2pNetworkNode
        p2pNetworkReachableNodes
        p2pNetworkNodesConnectedTo
        webSocketsInterface
        httpInterface
        socialGraphNetworkService
        machineLearningNetworkService
        tradingSignalsNetworkService
        run()
    }
    
    NetworkApp --> P2PNetworkNode : contains
```

Sources:
- [Projects/Network/SA/Modules/P2PNetworkNode.js:1-48]()
- [Network/NetwokApp.js:1-149]()

### Network Interfaces

The system supports multiple communication interfaces to facilitate interactions between nodes:

| Interface Type | Module | Purpose |
|----------------|--------|---------|
| WebSockets | `WebSocketsInterface.js` | Real-time bidirectional communication |
| HTTP | `HTTPInterface.js` | RESTful API-style communication |
| WebRTC | `WebRTCInterface.js` | Peer-to-peer direct communication |

Each interface leverages common socket interface logic implemented in `SocketInterfaces.js`, which handles message processing, connection management, and heartbeat monitoring.

```mermaid
classDiagram
    class WebSocketsInterface {
        socketInterfaces
        socketServer
        initialize()
        finalize()
        setUpWebSocketServer()
    }
    
    class SocketInterfaces {
        networkClients
        networkPeers
        callersMap
        userProfilesMap
        followerMap
        senderMap
        onMessage(message, caller, calledTimestamp)
        onConnectionClosed(socketId)
        addFollower(followerId, userProfileId)
        removeFollower(followerId)
        broadcastMessageToClients(message, broadcastList)
        broadcastSignalsToFollowers(signals, senderBotId)
        initialize()
        finalize()
    }
    
    WebSocketsInterface --> SocketInterfaces : uses
```

Sources:
- [Projects/Network/NT/Modules/WebSocketsInterface.js:1-159]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:1-143]()
- [Projects/Network/NT/Modules/WebRTCInterface.js:1-35]()

### Network Clients

Network clients connect to P2P nodes to access services and exchange messages. The client architecture involves several layers:

```mermaid
graph TD
    P2PNetworkClient["P2PNetworkClient<br>Main client module"] --> WebSocketsNetworkClient["WebSocketsNetworkClient<br>WebSockets implementation"]
    P2PNetworkClient --> WebRTCNetworkClient["WebRTCNetworkClient<br>WebRTC implementation"]
    WebSocketsNetworkClient --> SocketNetworkClients["SocketNetworkClients<br>Common socket logic"]
    WebRTCNetworkClient --> SocketNetworkClients
    
    SocketNetworkClients -- "connects to" --> Network["P2P Network Nodes"]
```

Sources:
- [Projects/Network/SA/Modules/P2PNetworkClient.js:1-165]()
- [Projects/Network/SA/Modules/WebSocketsNetworkClient.js:1-161]()
- [Projects/Network/SA/Modules/WebRTCNetworkClient.js:1-55]()
- [Projects/Network/SA/Modules/SocketNetworkClients.js:1-218]()

## Network Bootstrapping Process

The network bootstrapping process initializes the P2P network by:
1. Loading user profiles and P2P network configurations
2. Identifying network nodes
3. Establishing client identity
4. Setting up storage containers
5. Calculating profile rankings for governance

```mermaid
flowchart TD
    Start(["Bootstrap Start"]) --> LoadProfiles["Load User Profiles"]
    LoadProfiles --> LoadNetworks["Load P2P Networks"]
    LoadNetworks --> SetupIdentity["Setup Network Client Identity"]
    SetupIdentity --> CalculateRanking["Calculate Profile Rankings"]
    CalculateRanking --> IdentifyNodes["Identify P2P Network Nodes"]
    IdentifyNodes --> ReachableNodes["Setup P2P Network Reachable Nodes"]
    ReachableNodes --> ConnectNodes["Connect to P2P Nodes"]
    ConnectNodes --> SetupServices["Setup Network Services"]
    SetupServices --> End(["Bootstrap Complete"])
```

Sources:
- [Projects/Network/SA/Modules/AppBootstrapingProcess.js:1-137]()
- [Projects/Network/SA/Modules/ProfileManagerAppBootstrapingProcess.js:1-54]()
- [TaskServerRoot.js:1-102]()

### User Profile & Blockchain Integration

The system leverages blockchain accounts for identity verification and authentication. During bootstrapping, the system:

1. Loads user profiles from the Governance project
2. Extracts blockchain account information
3. Sets up signing accounts for authentication
4. Retrieves token balances for ranking

```mermaid
classDiagram
    class UserProfile {
        id
        name
        config
        blockchainAccount
        balance
        ranking
    }
    
    class SigningAccount {
        config
        signature
        blockchainAccount
    }
    
    class P2PNetworkClient {
        p2pNetworkClientIdentity
        p2pNetworkReachableNodes
        p2pNetworkNodesConnectedTo
        initialize(userAppSigningAccountCodeName, targetNetworkType, targetNetworkCodeName)
    }
    
    UserProfile --> SigningAccount : contains
    P2PNetworkClient --> UserProfile : authenticates with
```

Sources:
- [Projects/Network/SA/Modules/AppBootstrapingProcess.js:34-145]()
- [PlatformRoot.js:1-119]()
- [Projects/Governance/SA/Utilities/TokenPower.js:1-15]()

## Communication Protocol

### Handshake Procedure

The P2P network uses a two-step handshake procedure for authentication and secure connection establishment:

1. **Step One**: Client identifies itself with its role and user profile handle
2. **Step Two**: Node verifies client identity using blockchain signatures

```mermaid
sequenceDiagram
    participant Client as "Network Client"
    participant Node as "P2P Network Node"
    
    Client->>Node: Handshake Step One (role, profileHandle, timestamp)
    Node->>Node: Validate request
    Node->>Client: Sign message with node's private key
    Client->>Client: Verify node signature
    Client->>Node: Handshake Step Two (signed message)
    Node->>Node: Verify client signature
    Node->>Client: Authentication complete
```

Sources:
- [Projects/Network/SA/Modules/SocketNetworkClients.js:64-242]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:385-526]()

### Message Structure

Messages exchanged in the P2P network follow a standard format:

| Field | Description |
|-------|-------------|
| `messageType` | Type of message (Handshake, Request) |
| `payload` | JSON-formatted content of the message |
| `signature` | Cryptographic signature for authentication |
| `messageId` | Unique identifier for the message |
| `requestType` | For Request messages, indicates if it's an Event or Query |
| `networkService` | Target network service (SocialGraph, TradingSignals, MachineLearning) |

Sources:
- [Projects/Network/NT/Modules/SocketInterfaces.js:145-175]()
- [Projects/Network/SA/Modules/SocketNetworkClients.js:226-280]()

### Signal Broadcasting

The system includes mechanisms for broadcasting signals (such as trading signals) to followers:

```mermaid
graph TD
    Sender["Signal Sender"] --> SocketInterfaces["Socket Interfaces"]
    SocketInterfaces --> FollowerMap["Follower Map"]
    FollowerMap --> BroadcastSignals["Broadcast Signals to Followers"]
    BroadcastSignals --> Followers["Connected Followers"]
```

Sources:
- [Projects/Network/NT/Modules/SocketInterfaces.js:18-21]()
- [Projects/Trading-Signals/NT/Modules/ClientInterface.js:1-47]()

## Network Services

The P2P network supports several network services that provide specific functionality:

| Service | Purpose | Interfaces |
|---------|---------|------------|
| Social Graph | Manages social connections between users | Client, Peer |
| Trading Signals | Distributes trading signals between bots | Client, Peer |
| Machine Learning | Provides ML models and training | Client, Peer |
| Open Storage | Distributed data storage | Client |

Each service is initialized during the network bootstrapping process and exposes interfaces for clients and peers to interact with.

Sources:
- [Network/NetwokApp.js:75-108]()
- [Projects/Social-Trading/NT/Modules/ClientInterface.js:1-167]()
- [Projects/Social-Trading/NT/Modules/PeerInterface.js:1-62]()
- [Projects/Trading-Signals/NT/Modules/ClientInterface.js:1-47]()
- [Projects/Social-Trading/NT/Modules/Storage.js:1-47]()

## Network Storage

The P2P network includes a distributed storage system for persisting data:

```mermaid
graph TD
    NetworkNode["P2P Network Node"] --> Storage["Storage Module"]
    Storage --> LocalStorage["Local File Storage"]
    Storage --> OpenStorage["Open Storage Network Service"]
    Storage --> GithubStorage["Github Storage Repository"]
    
    LocalStorage --> Events["Events Files"]
    OpenStorage --> DistributedData["Distributed Data"]
    GithubStorage --> Backup["Backup & Synchronization"]
```

Sources:
- [Projects/Social-Trading/NT/Modules/Storage.js:1-245]()
- [Projects/Open-Storage/SA/Utilities/GithubStorage.js:1-219]()

## Integration with Task Server

The P2P network integrates with the Task Server to enable trading bots and other automated processes to communicate through the network:

```mermaid
graph TD
    TaskServer["Task Server"] --> TaskServerRoot["Task Server Root"]
    TaskServerRoot --> P2PNetworkClient["P2P Network Client"]
    P2PNetworkClient --> NetworkNode["P2P Network Node"]
    P2PNetworkClient --> TradingSignals["Trading Signals"]
    
    TaskServer --> Bot["Trading Bot"]
    Bot --> TradingSignals
```

Sources:
- [TaskServer/TaskServer.js:1-149]()
- [TaskServerRoot.js:1-102]()
- [Projects/Network/SA/Modules/P2PNetworkClient.js:141-156]()

## Security Considerations

The P2P network implements several security measures:

1. **Authentication**: Uses blockchain signatures to verify node and client identities
2. **Handshake Procedure**: Two-step verification process
3. **Token Power**: Uses token balance for ranking and access permissions
4. **Signal Validation**: Cryptographic verification of trading signals
5. **Connection Heartbeats**: Monitors connection health and prevents hidden connection drops

Sources:
- [Projects/Network/SA/Modules/SocketNetworkClients.js:64-242]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:385-526]()
- [Projects/Trading-Signals/SA/Utilities/SignalSignatureValidations.js:1-5]()
- [Projects/Network/NT/Modules/WebSocketsInterface.js:78-91]()

## Network Initialization Flow

To summarize the network initialization process:

```mermaid
flowchart TD
    Start["Start"] --> LoadEnv["Load Environment Variables"]
    LoadEnv --> LoadSchema["Load Project Schema"]
    LoadSchema --> SetupModules["Setup Network Modules"]
    SetupModules --> LoadDependencies["Load Node Dependencies"]
    LoadDependencies --> InitializeApp["Initialize Network App"]
    InitializeApp --> SetupNetwork["Setup P2P Network"]
    SetupNetwork --> SetupServices["Setup Network Services"]
    SetupServices --> SetupInterfaces["Setup Network Interfaces"]
    SetupInterfaces --> Running["Network Running"]
```

Sources:
- [NetworkRoot.js:1-89]()
- [Network/NetwokApp.js:20-147]()

The P2P Network and Communication system provides the foundation for distributed operations in the Superalgos platform. This infrastructure enables decentralized trading signals, social trading connections, and machine learning model sharing across a network of peer nodes.

---

# Page: Network Infrastructure

# Network Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.tests/Projects/Network/NT/Modules/SocketInterfaces.test.js](.tests/Projects/Network/NT/Modules/SocketInterfaces.test.js)
- [Environment.js](Environment.js)
- [Launch-Scripts/runSetupPlugins.js](Launch-Scripts/runSetupPlugins.js)
- [Launch-Scripts/runUpdateGithubRepos.js](Launch-Scripts/runUpdateGithubRepos.js)
- [Network/NetwokApp.js](Network/NetwokApp.js)
- [NetworkRoot.js](NetworkRoot.js)
- [Platform/Client/httpInterface.js](Platform/Client/httpInterface.js)
- [Platform/Client/web3Server.js](Platform/Client/web3Server.js)
- [Platform/WebServer/css/contributions.css](Platform/WebServer/css/contributions.css)
- [PlatformRoot.js](PlatformRoot.js)
- [Projects/Community-Plugins/SA/Utilities/Nodes.js](Projects/Community-Plugins/SA/Utilities/Nodes.js)
- [Projects/Contributions/Icons-SVG-Sources/contributions-project.svg](Projects/Contributions/Icons-SVG-Sources/contributions-project.svg)
- [Projects/Contributions/Icons/contributions-project.png](Projects/Contributions/Icons/contributions-project.png)
- [Projects/Contributions/Schemas/App-Schema/contributions-project.json](Projects/Contributions/Schemas/App-Schema/contributions-project.json)
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js](Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js)
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js](Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js)
- [Projects/Contributions/UI/System-Action-Functions/SystemActionSwitch.js](Projects/Contributions/UI/System-Action-Functions/SystemActionSwitch.js)
- [Projects/Data-Mining/Icons/study-bot.png](Projects/Data-Mining/Icons/study-bot.png)
- [Projects/Data-Mining/Schemas/App-Schema/Api/api-data-fetcher-bot.json](Projects/Data-Mining/Schemas/App-Schema/Api/api-data-fetcher-bot.json)
- [Projects/Data-Mining/Schemas/App-Schema/data-mine.json](Projects/Data-Mining/Schemas/App-Schema/data-mine.json)
- [Projects/Data-Mining/Schemas/App-Schema/data-mining-project.json](Projects/Data-Mining/Schemas/App-Schema/data-mining-project.json)
- [Projects/Data-Mining/Schemas/App-Schema/indicator-bot.json](Projects/Data-Mining/Schemas/App-Schema/indicator-bot.json)
- [Projects/Data-Mining/Schemas/App-Schema/sensor-bot.json](Projects/Data-Mining/Schemas/App-Schema/sensor-bot.json)
- [Projects/Data-Mining/Schemas/App-Schema/study-bot.json](Projects/Data-Mining/Schemas/App-Schema/study-bot.json)
- [Projects/Foundations/SA/Utilities/Encryption.js](Projects/Foundations/SA/Utilities/Encryption.js)
- [Projects/Governance/SA/Utilities/Balances.js](Projects/Governance/SA/Utilities/Balances.js)
- [Projects/Governance/SA/Utilities/TokenPower.js](Projects/Governance/SA/Utilities/TokenPower.js)
- [Projects/Governance/UI/Spaces/Reports-Space/CommandInterface.js](Projects/Governance/UI/Spaces/Reports-Space/CommandInterface.js)
- [Projects/Network/Icons-SVG-Sources/http-network-interface.svg](Projects/Network/Icons-SVG-Sources/http-network-interface.svg)
- [Projects/Network/Icons-SVG-Sources/network-interface.svg](Projects/Network/Icons-SVG-Sources/network-interface.svg)
- [Projects/Network/Icons-SVG-Sources/network-interfaces.svg](Projects/Network/Icons-SVG-Sources/network-interfaces.svg)
- [Projects/Network/Icons-SVG-Sources/network-services.svg](Projects/Network/Icons-SVG-Sources/network-services.svg)
- [Projects/Network/Icons-SVG-Sources/online-workspaces.svg](Projects/Network/Icons-SVG-Sources/online-workspaces.svg)
- [Projects/Network/Icons-SVG-Sources/p2p-network-node.svg](Projects/Network/Icons-SVG-Sources/p2p-network-node.svg)
- [Projects/Network/Icons-SVG-Sources/p2p-network-nodes.svg](Projects/Network/Icons-SVG-Sources/p2p-network-nodes.svg)
- [Projects/Network/Icons-SVG-Sources/p2p-network-reference.svg](Projects/Network/Icons-SVG-Sources/p2p-network-reference.svg)
- [Projects/Network/Icons-SVG-Sources/permissioned-p2p-network.svg](Projects/Network/Icons-SVG-Sources/permissioned-p2p-network.svg)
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
- [Secrets.js](Secrets.js)
- [Social-Trading/Clean-UI/UI/WebSocketsWebAppClient.js](Social-Trading/Clean-UI/UI/WebSocketsWebAppClient.js)
- [TaskServer/TaskServer.js](TaskServer/TaskServer.js)
- [TaskServerRoot.js](TaskServerRoot.js)
- [setupPlugins.js](setupPlugins.js)
- [setupWithTf.js](setupWithTf.js)

</details>



The Network Infrastructure in Superalgos provides the foundation for a decentralized peer-to-peer (P2P) network that enables communication between various components of the system. It allows different parts of Superalgos to exchange information, share trading signals, and utilize distributed computing resources across multiple nodes.

This document explains the core components and architecture of the network infrastructure, how they interact, and the protocols used for communication. For information on specific services running on this infrastructure, see [Network Services](#3.2).

## P2P Network Architecture

The Superalgos network uses a decentralized peer-to-peer architecture where nodes connect directly to each other without requiring a central server. This design provides resilience and scalability for the platform's communication needs.

### Core Components

```mermaid
graph TD
    subgraph "Network Infrastructure"
        P2PNetworkNode["P2PNetworkNode"]
        WebSocketsInterface["WebSocketsInterface"]
        HTTPInterface["HTTPInterface"]
        SocketInterfaces["SocketInterfaces"]
        P2PNetworkNodesConnectedTo["P2PNetworkNodesConnectedTo"]
    end

    subgraph "Network Services"
        SocialGraphService["SocialGraphNetworkService"]
        TradingSignalsService["TradingSignalsNetworkService"]
        MachineLearningService["MachineLearningNetworkService"]
    end

    subgraph "Network Clients"
        ClientApp["ClientApp (Task, Platform, etc.)"]
        P2PNetworkClient["P2PNetworkClient"]
        WebSocketsNetworkClient["WebSocketsNetworkClient"]
        SocketNetworkClients["SocketNetworkClients"]
    end

    P2PNetworkNode --> WebSocketsInterface
    P2PNetworkNode --> HTTPInterface
    P2PNetworkNode --> P2PNetworkNodesConnectedTo
    WebSocketsInterface --> SocketInterfaces
    
    P2PNetworkNode --> SocialGraphService
    P2PNetworkNode --> TradingSignalsService
    P2PNetworkNode --> MachineLearningService
    
    ClientApp --> P2PNetworkClient
    P2PNetworkClient --> WebSocketsNetworkClient
    WebSocketsNetworkClient --> SocketNetworkClients
    
    SocketNetworkClients -. "connects to" .-> WebSocketsInterface
    ClientApp -. "HTTP request" .-> HTTPInterface
    
    P2PNetworkNodesConnectedTo -. "connects to" .-> P2PNetworkNode
```

Sources:
- [NetworkRoot.js:7-89]()
- [Network/NetwokApp.js:1-149]()
- [Projects/Network/SA/Modules/P2PNetworkNode.js:1-34]()
- [Projects/Network/NT/Modules/WebSocketsInterface.js:1-159]()
- [Platform/Client/httpInterface.js:1-63]()

### Key Components and Their Roles

| Component | Role |
|-----------|------|
| P2P Network Node | Server instance that hosts network services and facilitates communication |
| Network Client | Application that connects to network nodes to consume their services |
| WebSockets Interface | Enables real-time, bidirectional communication between nodes and clients |
| HTTP Interface | Provides request-response communication between nodes and clients |
| Network Services | Specialized services (Social Graph, Trading Signals, Machine Learning) running on nodes |
| User Profiles | Identities with associated blockchain accounts used for authentication |

## P2P Network Nodes

A P2P Network Node is a server instance that participates in the Superalgos network. Each node in the network can act as both a server (providing services) and a client (consuming services from other nodes).

### Node Components and Structure

```mermaid
classDiagram
    class P2PNetworkNode {
        +node Object
        +blockchainAccount String
        +userProfile Object
        +initialize(node, userProfile, blockchainAccount)
        +finalize()
    }
    
    class NetworkApp {
        +p2pNetworkReachableNodes Object
        +p2pNetworkNodesConnectedTo Object
        +p2pNetworkNode P2PNetworkNode
        +webSocketsInterface Object
        +httpInterface Object
        +socialGraphNetworkService Object
        +machineLearningNetworkService Object
        +tradingSignalsNetworkService Object
        +run()
    }
    
    NetworkApp --> P2PNetworkNode: contains
```

Sources:
- [Projects/Network/SA/Modules/P2PNetworkNode.js:1-34]()
- [Network/NetwokApp.js:1-149]()

### Node Initialization Process

When a network node starts, it goes through the following initialization process:

1. The environment is set up with configuration parameters
2. The project schema is loaded
3. External dependencies are loaded
4. The network node's identity is established
5. Connections to other nodes are initialized
6. Network services are set up based on configuration
7. Communication interfaces (WebSockets, HTTP) are initialized

```javascript
async function setupNetwork() {
    /*
    We set up ourselves as a Network Node and store there
    an object representing ourselves (this instance). The properties of this object
    are going to be set afterwards at the bootstrapping process.
    */
    thisObject.p2pNetworkNode = SA.projects.network.modules.p2pNetworkNode.newNetworkModulesP2PNetworkNode()
    /*
    We will read all user profiles plugins and get from there our network identity.
    This is what we call the bootstrap process.
    */
    let appBootstrapingProcess = SA.projects.network.modules.appBootstrapingProcess.newNetworkModulesAppBootstrapingProcess()
    await appBootstrapingProcess.initialize(global.env.P2P_NETWORK_NODE_SIGNING_ACCOUNT, thisObject.p2pNetworkNode, true, true)
    // ... additional setup steps
}
```

Sources:
- [Network/NetwokApp.js:37-73]()
- [NetworkRoot.js:13-87]()

## Communication Interfaces

The network infrastructure provides two primary interfaces for communication:

1. **WebSockets Interface**: For real-time, bidirectional communication
2. **HTTP Interface**: For request-response interactions

### WebSockets Interface

The WebSockets Interface enables persistent connections between network nodes and clients. It handles:

- Client connections and authentication
- Message processing and routing
- Broadcasting messages to relevant clients
- Heartbeat mechanism to maintain connections

```mermaid
sequenceDiagram
    participant Client as NetworkClient
    participant WSInterface as WebSocketsInterface
    participant SocketInterfaces as SocketInterfaces
    participant Services as NetworkServices
    
    Client->>WSInterface: Connection Request
    WSInterface->>SocketInterfaces: onConnectionOpened()
    Client->>WSInterface: Handshake Step One
    WSInterface->>SocketInterfaces: onMessage()
    SocketInterfaces-->>Client: Handshake Response
    Client->>WSInterface: Handshake Step Two
    WSInterface->>SocketInterfaces: onMessage()
    SocketInterfaces-->>Client: Authentication Result
    
    Client->>WSInterface: Message (Request/Event)
    WSInterface->>SocketInterfaces: onMessage()
    SocketInterfaces->>Services: messageReceived()
    Services-->>SocketInterfaces: response
    SocketInterfaces-->>Client: Response
```

Sources:
- [Projects/Network/NT/Modules/WebSocketsInterface.js:1-159]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:1-379]()

### HTTP Interface

The HTTP Interface provides a request-response mechanism for communication with network nodes. It:

- Listens for HTTP requests
- Routes requests to appropriate handlers
- Returns responses to clients

```javascript
function onHttpRequest(httpRequest, httpResponse) {
    try {
        let requestPathAndParameters = httpRequest.url.split('?')
        let requestPath = requestPathAndParameters[0].split('/')
        let endpointOrFile = requestPath[1]

        if(routeMap.has(endpointOrFile)) {
            const routeFunc = routeMap.get(endpointOrFile)
            routeFunc(httpRequest, httpResponse)
        } else {
            const routeFunc = routeMap.get('default')
            routeFunc(httpRequest, httpResponse)
        }
    } catch (err) {
        // Error handling
    }
}
```

Sources:
- [Platform/Client/httpInterface.js:41-62]()

## Network Client and Connection Management

Network clients are applications that connect to network nodes to consume their services. They include Task Servers, the Platform App, and other components in the Superalgos ecosystem.

### Client Structure and Initialization

```mermaid
classDiagram
    class P2PNetworkClient {
        +appBootstrapingProcess Object
        +p2pNetworkClientIdentity Object
        +p2pNetworkReachableNodes Object
        +p2pNetworkNodesConnectedTo Object
        +socialGraphNetworkServiceClient Object
        +machineLearningNetworkServiceClient Object
        +tradingSignalsNetworkServiceClient Object
        +initialize(userAppSigningAccountCodeName, targetNetworkType, targetNetworkCodeName, maxOutgoingPeers, maxOutgoingStartPeers, eventReceivedCallbackFunction)
    }
    
    class WebSocketsNetworkClient {
        +socketNetworkClients Object
        +p2pNetworkNode Object
        +host String
        +port Number
        +initialize(callerRole, p2pNetworkClientIdentity, p2pNetworkNode, p2pNetworkClient, onConnectionClosedCallBack)
    }
    
    P2PNetworkClient --> WebSocketsNetworkClient: uses
```

Sources:
- [Projects/Network/SA/Modules/P2PNetworkClient.js:1-225]()
- [Projects/Network/SA/Modules/WebSocketsNetworkClient.js:1-161]()

### Connecting to Network Nodes

When a client initializes, it:

1. Identifies itself through the bootstrapping process
2. Determines which network nodes are reachable
3. Establishes connections to a specified number of nodes
4. Authenticates with each node through a handshake procedure
5. Initializes service clients to interact with node services

```javascript
async function initialize(
    callerRole,
    p2pNetworkClientIdentity,
    p2pNetworkNode,
    p2pNetworkClient,
    onConnectionClosedCallBack
) {
    thisObject.p2pNetworkNode = p2pNetworkNode
    thisObject.host = thisObject.p2pNetworkNode.node.config.host   
    thisObject.port = thisObject.p2pNetworkNode.node.networkInterfaces.websocketsNetworkInterface.config.webSocketsPort

    let socket = new SA.nodeModules.ws('ws://' + thisObject.host + ':' + thisObject.port)
    thisObject.socketNetworkClients = SA.projects.network.modules.socketNetworkClients.newNetworkModulesSocketNetworkClients()
    thisObject.socketNetworkClients.initialize(
        socket,
        callerRole,
        p2pNetworkClientIdentity,
        p2pNetworkNode,
        p2pNetworkClient,
        onConnectionClosedCallBack
    )

    await setUpWebSocketClient(socket)
    // ...
}
```

Sources:
- [Projects/Network/SA/Modules/WebSocketsNetworkClient.js:21-57]()
- [Projects/Network/SA/Modules/P2PNetworkNodesConnectedTo.js:47-132]()

### Heartbeat Mechanism

The network infrastructure employs a heartbeat mechanism to maintain and monitor connections. Nodes send ping messages to clients, and if a client doesn't respond with a pong within a specified time, the connection is terminated.

```javascript
interval = setInterval(function ping() {
    [...clients.keys()].forEach(socket => {
        const client = clients.get(socket);
        if(!client.isAlive) {
            SA.logger.debug('Server could not confirm client to be alive, terminating Websockets connection')
            thisObject.socketInterfaces.onConnectionClosed(client.id)
            socket.terminate()
            clients.delete(socket)
            return
        }
        client.isAlive = false
        socket.ping()
    })
}, 30000)
```

Sources:
- [Projects/Network/NT/Modules/WebSocketsInterface.js:78-91]()
- [Projects/Network/SA/Modules/WebSocketsNetworkClient.js:139-146]()

## Authentication and Security

The network infrastructure uses blockchain-based authentication to secure communications between nodes and clients.

### Handshake Procedure

The handshake is a two-step authentication process:

```mermaid
sequenceDiagram
    participant Client as NetworkClient
    participant Node as NetworkNode
    
    Client->>Node: Handshake Step One (callerRole, userProfileHandle, timestamp)
    Note over Node: Verify message
    Note over Node: Sign client's handle
    Node->>Client: Response with signature
    
    Client->>Node: Handshake Step Two (signature)
    Note over Node: Verify client's signature
    Note over Node: Check user profile balance
    Note over Node: Validate token allocation
    Node->>Client: Authentication Result (OK/Error)
```

Sources:
- [Projects/Network/SA/Modules/SocketNetworkClients.js:64-400]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:385-527]()

### Blockchain-Based Authentication

Users are authenticated through blockchain accounts:
- Each user profile has an associated blockchain account
- Messages are signed with private keys
- Signatures are verified using public blockchain addresses
- This ensures only authorized users can access the network

```javascript
function handshakeStepOne() {
    // ... validation steps ...
    
    /*
    We will sign for the caller it's handle to prove our
    Network Node identity.
    */
    let signedMessage = {
        callerProfileHandle: socketMessage.callerProfileHandle,
        calledProfileHandle: SA.secrets.signingAccountSecrets.map.get(global.env.P2P_NETWORK_NODE_SIGNING_ACCOUNT).userProfileHandle,
        callerTimestamp: socketMessage.callerTimestamp,
        calledTimestamp: calledTimestamp
    }
    let signature = web3.eth.accounts.sign(JSON.stringify(signedMessage), SA.secrets.signingAccountSecrets.map.get(global.env.P2P_NETWORK_NODE_SIGNING_ACCOUNT).privateKey)

    let response = {
        result: 'Ok',
        message: 'Handshake Step One Complete',
        signature: JSON.stringify(signature)
    }
    caller.socket.send(JSON.stringify(response))
}
```

Sources:
- [Projects/Network/NT/Modules/SocketInterfaces.js:509-526]()

## Bootstrapping Process

The Bootstrapping Process initializes the network infrastructure, setting up necessary components and connections.

### Bootstrapping Flow

```mermaid
flowchart TD
    Start["Start Bootstrapping"] --> LoadEnv["Load Environment Variables"]
    LoadEnv --> LoadSchema["Load Project Schema"]
    LoadSchema --> LoadDependencies["Load Node.js Dependencies"]
    LoadDependencies --> LoadProfiles["Load User Profiles"]
    LoadProfiles --> IdentifyNodes["Identify P2P Network Nodes"]
    IdentifyNodes --> SetupIdentity["Setup Network Identity"]
    SetupIdentity --> LoadBalances["Load User Profile Balances"]
    LoadBalances --> CalculateRankings["Calculate Profile Rankings"]
    CalculateRankings --> SetupNetwork["Setup Network Connections"]
    SetupNetwork --> SetupServices["Setup Network Services"]
    SetupServices --> SetupInterfaces["Setup Network Interfaces"]
    SetupInterfaces --> End["End Bootstrapping"]
```

Sources:
- [Projects/Network/SA/Modules/AppBootstrapingProcess.js:34-74]()
- [NetworkRoot.js:13-87]()
- [Network/NetwokApp.js:20-148]()

### User Profile and Balance Management

A critical part of the bootstrapping process is loading user profiles and their associated balances. This information is used for authentication and determining user permissions within the network.

```javascript
async function loadUserProfilesBalances() {
    let userProfiles = Array.from(SA.projects.network.globals.memory.maps.USER_PROFILES_BY_ID)
    SA.logger.info('Updating wallet balances for each relevant User Profile.')
    
    for (let i = 0; i < userProfiles.length; i++) {
        let userProfile = userProfiles[i][1]
        userProfile.balance = 0
        
        // Load balances from storage or blockchain
        // ...
        
        if (userProfile.balance > 0) {
            SA.logger.info('Accumulated Balance of Address: ' + userProfile.blockchainAccount + 
                          ', User Profile: ' + userProfile.name + ' is ' + 
                          SA.projects.governance.utilities.balances.toSABalanceString(userProfile.balance))
        }
    }
    
    // Calculate available token power per node
    userProfiles = SA.projects.governance.functionLibraries.profileTokenPower.calculateTokenPower(userProfiles)
}
```

Sources:
- [Projects/Network/SA/Modules/AppBootstrapingProcess.js:371-468]()

## Network Message Handling

The network infrastructure includes a robust message handling system to ensure reliable communication between nodes and clients.

### Message Types

The network handles several types of messages:

1. **Handshake Messages**: For authentication and connection establishment
2. **Requests**: Queries for information that don't change the state of the network
3. **Events**: Messages that cause changes to the state of the network
4. **Signals**: Special messages for trading signal distribution

### Message Routing

Messages received through WebSockets or HTTP are routed to the appropriate network service based on their content:

```javascript
async function onMessage(message, caller, calledTimestamp) {
    try {
        let socketMessage = JSON.parse(message)
        
        // Validation and routing
        switch (socketMessage.messageType) {
            case "Handshake": {
                handshakeProducedure(caller, calledTimestamp, socketMessage)
                break
            }
            case "Request": {
                // Process request based on network service
                switch (payload.networkService) {
                    case 'Social Graph': {
                        response = await NT.networkApp.socialGraphNetworkService.clientInterface.messageReceived(
                            payload,
                            caller.userProfile,
                            thisObject.networkClients,
                            thisObject.networkPeers
                        )
                        break
                    }
                    case 'Machine Learning': {
                        // Handle machine learning messages
                        break
                    }
                    case 'Trading Signals': {
                        // Handle trading signals messages
                        break
                    }
                }
                break
            }
        }
    } catch (err) {
        SA.logger.error('Socket Interfaces -> setUpWebSocketServer -> err.stack = ' + err.stack)
    }
}
```

Sources:
- [Projects/Network/NT/Modules/SocketInterfaces.js:145-378]()

## Summary

The Network Infrastructure in Superalgos provides a resilient, decentralized foundation for communication between different parts of the system. It enables:

- Secure, authenticated connections between nodes and clients
- Real-time message exchange via WebSockets
- Request-response interactions via HTTP
- P2P connectivity between network nodes
- Integration with blockchain-based authentication
- Support for specialized network services (Social Graph, Trading Signals, Machine Learning)

This infrastructure is the communication backbone that connects all the components of Superalgos into a cohesive, distributed system.

Sources:
- [NetworkRoot.js:1-89]()
- [Network/NetwokApp.js:1-149]()
- [Projects/Network/SA/Modules/P2PNetworkNode.js:1-34]()
- [Projects/Network/NT/Modules/WebSocketsInterface.js:1-159]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:1-379]()
- [Projects/Network/SA/Modules/P2PNetworkClient.js:1-225]()
- [Projects/Network/SA/Modules/AppBootstrapingProcess.js:1-493]()

---

# Page: Network Services

# Network Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.tests/Projects/Network/NT/Modules/SocketInterfaces.test.js](.tests/Projects/Network/NT/Modules/SocketInterfaces.test.js)
- [Bitcoin-Factory/ArmDockerBuild/Dockerfile](Bitcoin-Factory/ArmDockerBuild/Dockerfile)
- [Bitcoin-Factory/DockerBuild/Dockerfile](Bitcoin-Factory/DockerBuild/Dockerfile)
- [Bitcoin-Factory/DockerBuild/requirements.txt](Bitcoin-Factory/DockerBuild/requirements.txt)
- [Bitcoin-Factory/Forecast-Client/README.md](Bitcoin-Factory/Forecast-Client/README.md)
- [Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_LSTM_Forecasting.ipynb](Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_LSTM_Forecasting.ipynb)
- [Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_LSTM_Forecasting.py](Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_LSTM_Forecasting.py)
- [Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_RL.py](Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_RL.py)
- [Bitcoin-Factory/README.md](Bitcoin-Factory/README.md)
- [Bitcoin-Factory/ReadMeReinforcementLearning.md](Bitcoin-Factory/ReadMeReinforcementLearning.md)
- [Bitcoin-Factory/Test-Client/README.md](Bitcoin-Factory/Test-Client/README.md)
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_LSTM.ipynb](Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_LSTM.ipynb)
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_LSTM.py](Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_LSTM.py)
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_RL.ipynb](Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_RL.ipynb)
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_RL.py](Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_RL.py)
- [Bitcoin-Factory/docs/BTC_test.png](Bitcoin-Factory/docs/BTC_test.png)
- [Bitcoin-Factory/docs/BTC_train.png](Bitcoin-Factory/docs/BTC_train.png)
- [Bitcoin-Factory/docs/BTC_validate.png](Bitcoin-Factory/docs/BTC_validate.png)
- [Environment.js](Environment.js)
- [Network/NetwokApp.js](Network/NetwokApp.js)
- [NetworkRoot.js](NetworkRoot.js)
- [Platform/Client/web3Server.js](Platform/Client/web3Server.js)
- [PlatformRoot.js](PlatformRoot.js)
- [Projects/Bitcoin-Factory/NT/Modules/ClientInterface.js](Projects/Bitcoin-Factory/NT/Modules/ClientInterface.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Forecast-Client/ForecastClient.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Forecast-Client/ForecastClient.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Client/TestClient.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Client/TestClient.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/DataBridge.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/DataBridge.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/ForecastCasesManager.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/ForecastCasesManager.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/ForecastClientsManager.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/ForecastClientsManager.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestCasesManager.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestCasesManager.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestClientsManager.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestClientsManager.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestServer.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestServer.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/logForecastCases.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/logForecastCases.js)
- [Projects/Bitcoin-Factory/TS/Utilities/Miscellaneous.js](Projects/Bitcoin-Factory/TS/Utilities/Miscellaneous.js)
- [Projects/Community-Plugins/SA/Utilities/Nodes.js](Projects/Community-Plugins/SA/Utilities/Nodes.js)
- [Projects/Foundations/SA/Globals/TimeConstants.js](Projects/Foundations/SA/Globals/TimeConstants.js)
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
- [Secrets.js](Secrets.js)
- [Social-Trading/Clean-UI/UI/WebSocketsWebAppClient.js](Social-Trading/Clean-UI/UI/WebSocketsWebAppClient.js)
- [TaskServer/TaskServer.js](TaskServer/TaskServer.js)
- [TaskServerRoot.js](TaskServerRoot.js)

</details>



Network Services in Superalgos provide specialized functionality over the Peer-to-Peer (P2P) network infrastructure. These services enable critical platform capabilities including social interactions, distributed machine learning, trading signal distribution, and decentralized storage. This page documents the architecture and implementation of network services within the Superalgos platform.

For information about the underlying network infrastructure that supports these services, see [Network Infrastructure](#3.1).

## Network Services Overview

Network Services operate as specialized modules running on P2P Network Nodes. They handle specific types of network operations, providing interfaces for clients to make requests and receive data. The services process these requests, execute associated business logic, and return responses to clients or broadcast information to other nodes.

```mermaid
graph TD
    subgraph "P2P Network Node"
        WebSocketsInterface["WebSocketsInterface<br>Receives client connections"]
        SocketInterfaces["SocketInterfaces<br>Routes messages"]
        
        subgraph "Network Services"
            SocialGraph["Social Graph Network Service<br>User profiles & connections"]
            MachineLearning["Machine Learning Network Service<br>Bitcoin Factory service"]
            TradingSignals["Trading Signals Network Service<br>Signal distribution"]
            OpenStorage["Open Storage Network Service<br>Decentralized storage"]
        end
    end
    
    subgraph "Clients"
        SocialTradingApp["Social Trading App"]
        TradingBot["Trading Bot"]
        TestClient["Test Client (ML)"]
        ForecastClient["Forecast Client (ML)"]
    end
    
    WebSocketsInterface --> SocketInterfaces
    SocketInterfaces --> SocialGraph
    SocketInterfaces --> MachineLearning
    SocketInterfaces --> TradingSignals
    SocketInterfaces --> OpenStorage
    
    SocialTradingApp --> WebSocketsInterface
    TradingBot --> WebSocketsInterface
    TestClient --> WebSocketsInterface
    ForecastClient --> WebSocketsInterface
```

Sources:
- [Projects/Network/NT/Modules/WebSocketsInterface.js:1-159]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:1-378]()
- [Network/NetwokApp.js:1-65]()

## Network Service Architecture

Each Network Service follows a similar architectural pattern with specialized interfaces for different types of interactions:

```mermaid
classDiagram
    class NetworkService {
        +initialize()
        +finalize()
    }
    
    class ClientInterface {
        +messageReceived(messageHeader, userProfile)
        +initialize()
        +finalize()
    }
    
    class PeerInterface {
        +messageReceived(messageHeader)
        +initialize()
        +finalize()
    }
    
    class SocketInterfaces {
        +onMessage(message, caller, timestamp)
        +onConnectionClosed(socketId)
        +broadcastMessageToClients()
        +initialize()
        +finalize()
    }
    
    NetworkService --> ClientInterface: "handles client messages"
    NetworkService --> PeerInterface: "handles peer messages"
    SocketInterfaces --> ClientInterface: "routes client messages"
    SocketInterfaces --> PeerInterface: "routes peer messages"
```

Sources:
- [Projects/Network/NT/Modules/SocketInterfaces.js:1-378]()
- [Projects/Bitcoin-Factory/NT/Modules/ClientInterface.js:1-386]()
- [Projects/Social-Trading/NT/Modules/ClientInterface.js:1-67]()
- [Projects/Social-Trading/NT/Modules/PeerInterface.js:1-13]()

### Message Handling Flow

When a client connects to a network node and sends a message, it passes through several layers before reaching the appropriate service:

```mermaid
sequenceDiagram
    participant Client as "Network Client"
    participant WSI as "WebSocketsInterface"
    participant SI as "SocketInterfaces"
    participant NS as "Network Service"
    
    Client->>WSI: Connect and send message
    WSI->>SI: onMessage(message, caller, timestamp)
    Note over SI: Parse message and validate
    SI->>NS: messageReceived(messageHeader, userProfile)
    Note over NS: Process request
    NS-->>SI: Return response + broadcast instructions
    SI-->>WSI: Send response to client
    WSI-->>Client: Deliver response
    opt If broadcast needed
        SI->>SI: broadcastMessageToClients()
    end
```

Sources:
- [Projects/Network/NT/Modules/WebSocketsInterface.js:12-159]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:144-378]()
- [Projects/Bitcoin-Factory/NT/Modules/ClientInterface.js:38-327]()

## Core Network Services

Superalgos implements four primary network services, each handling specific functionality in the platform.

### Social Graph Network Service

The Social Graph Network Service manages user social interactions, profiles, and relationships. It forms the foundation for social trading functionality.

Key features:
- Profile management and validation
- Social connections between users
- Post and content distribution
- Social event processing

This service processes both query requests (information lookup) and events (state changes in the social graph).

Sources:
- [Projects/Social-Trading/NT/Modules/ClientInterface.js:1-67]()
- [Projects/Social-Trading/NT/Modules/PeerInterface.js:1-13]()
- [Projects/Social-Trading/NT/Modules/Storage.js:1-344]()

### Machine Learning Network Service (Bitcoin Factory)

The Machine Learning Network Service coordinates distributed machine learning operations for the Bitcoin Factory. It distributes testing workloads across client machines and collects results to improve forecasting models.

Key features:
- Test case distribution to client machines
- Collection and analysis of test results
- Management of forecasting models
- Distribution of trading predictions

The service uses a client-server model where:
- Test Clients request tasks and submit results
- Test Servers manage test cases and coordinate testing
- Forecast Clients generate predictions using selected models

```mermaid
graph TD
    subgraph "Machine Learning Network Service"
        CI["ClientInterface<br>messageReceived()"]
        
        subgraph "Test Server Components"
            TCM["TestCasesManager<br>Manages test parameters"]
            TCM_["TestClientsManager<br>Tracks client status"]
            DB["DataBridge<br>Prepares datasets"]
            FCM["ForecastCasesManager<br>Manages prediction models"]
            FCM_["ForecastClientsManager<br>Coordinates forecasters"]
        end
    end
    
    subgraph "Client Applications"
        TC["Test Client<br>Runs ML tests"]
        FC["Forecast Client<br>Generates predictions"]
    end
    
    TC -->|"Request test case"| CI
    CI -->|"getNextTestCase()"| TCM
    TCM -->|"Return test parameters"| CI
    CI -->|"Deliver test case"| TC
    
    TC -->|"Submit test results"| CI
    CI -->|"setTestCaseResults()"| TCM
    TCM -->|"If superior model"| FCM
    
    FC -->|"Request forecast case"| CI
    CI -->|"getNextForecastCase()"| FCM
    FCM -->|"Return forecast parameters"| CI
    CI -->|"Deliver forecast case"| FC
    
    FC -->|"Submit predictions"| CI
    CI -->|"setForecastCaseResults()"| FCM
```

Sources:
- [Projects/Bitcoin-Factory/NT/Modules/ClientInterface.js:1-386]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Client/TestClient.js:1-117]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestCasesManager.js:1-375]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/ForecastCasesManager.js:1-50]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/DataBridge.js:1-54]()
- [Bitcoin-Factory/README.md:1-119]()

### Trading Signals Network Service

The Trading Signals Network Service facilitates the distribution of trading signals across the network. It allows signal providers to broadcast trading decisions to followers based on their social connections and token allocations.

Key features:
- Signal distribution from providers to followers
- Signal reception and processing
- Permission management based on token power
- Ranking of followers by allocated token power

Sources:
- [Projects/Trading-Signals/NT/Modules/ClientInterface.js:1-20]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:270-291]()

### Open Storage Network Service

The Open Storage Network Service provides decentralized file storage capabilities for the other network services. It allows data to be stored, synchronized, and retrieved across network nodes.

Key features:
- Distributed event storage
- Data synchronization between nodes
- Integration with external storage providers (GitHub)
- Backup and recovery mechanisms

Sources:
- [Projects/Social-Trading/NT/Modules/Storage.js:1-344]()
- [Projects/Open-Storage/SA/Utilities/GithubStorage.js:1-12]()

## Network Service Implementation Details

### Service Initialization

Network services are initialized when a P2P Network Node starts up. The process involves:

1. Creating service instances
2. Setting up client and peer interfaces
3. Connecting to socket interfaces for message routing
4. Initializing any required data structures

```javascript
// From NetworkApp.js
async function setupNetworkServices() {
    // Initialize Social Graph Network Service
    thisObject.socialGraphNetworkService = SA.projects.socialTrading.modules.socialGraphNetworkService.newSocialTradingModulesSocialGraphNetworkService()
    await thisObject.socialGraphNetworkService.initialize(
        thisObject.p2pNetworkNode,
        thisObject.p2pNetworkReachableNodes
    )

    // Initialize Machine Learning Network Service (Bitcoin Factory)
    thisObject.machineLearningNetworkService = SA.projects.bitcoinFactory.modules.machineLearningNetworkService.newBitcoinFactoryModulesMachineLearningNetworkService()
    await thisObject.machineLearningNetworkService.initialize()

    // Initialize Trading Signals Network Service
    thisObject.tradingSignalsNetworkService = SA.projects.tradingSignals.modules.networkService.newTradingSignalsModulesNetworkService()
    await thisObject.tradingSignalsNetworkService.initialize()
}
```

Sources:
- [Network/NetwokApp.js:22-78]()

### Client Interface Message Processing

Network service client interfaces receive and process messages from clients. The general flow is:

1. Validate the incoming message
2. Process based on message type (Query, Event, etc.)
3. Execute service-specific logic
4. Generate response and broadcast instructions
5. Return response to the caller

```javascript
// From Bitcoin-Factory ClientInterface
async function messageReceived(
    messageHeader,
    userProfile,
    connectedUserProfiles
) {
    // Validate request
    if (messageHeader.requestType === undefined) {
        return { result: 'Error', message: 'Client Interface requestType Not Provided.' }
    }

    // Process based on request type
    switch (messageHeader.requestType) {
        case 'Query': {
            return await queryReceived(
                messageHeader.queryMessage,
                userProfile
            )
        }
    }
    
    // Process query message
    async function queryReceived(queryMessage, userProfile) {
        // Parse message
        let queryReceived = JSON.parse(queryMessage)
        
        // Route to appropriate handler based on sender
        switch (queryReceived.sender) {
            case 'Test-Client': {
                return await testClientMessage(queryReceived, userProfile.name)
            }
            case 'Forecast-Client': {
                return await forecastClientMessage(queryReceived, userProfile.name)
            }
            case 'Test-Server': {
                return await testServerMessage(queryReceived, userProfile.name)
            }
        }
    }
}
```

Sources:
- [Projects/Bitcoin-Factory/NT/Modules/ClientInterface.js:38-68]()
- [Projects/Social-Trading/NT/Modules/ClientInterface.js:27-66]()

### Connection Management

Network services rely on the underlying P2P network infrastructure to manage connections with clients and peers. The WebSocketsInterface handles:

1. Initial connections from clients
2. Connection heartbeats and monitoring
3. Connection closure
4. Message routing to SocketInterfaces

```javascript
// From WebSocketsInterface.js
function onConnectionOpened(socket, req) {
    socket.id = SA.projects.foundations.utilities.miscellaneousFunctions.genereteUniqueId()

    let caller = {
        id: socket.id,
        isAlive: true,
        socket,
        userProfile: undefined,
        userAppBlockchainAccount: undefined,
        role: undefined
    }
    clients.set(socket, caller);

    caller.socket.on('close', onConnectionClosed)
    caller.socket.isAlive = true
    caller.socket.on('pong', heartbeat)

    let calledTimestamp = (new Date()).valueOf()

    caller.socket.on('message', onMessage)

    function onMessage(message) {
        thisObject.socketInterfaces.onMessage(message, caller, calledTimestamp)
    }
}
```

Sources:
- [Projects/Network/NT/Modules/WebSocketsInterface.js:98-136]()
- [Projects/Network/SA/Modules/WebSocketsNetworkClient.js:1-161]()

## Network Client Perspective

For client applications interacting with network services, the process involves:

1. Establishing connection to a P2P Network Node
2. Completing handshake procedure for authentication
3. Sending messages to specific network services
4. Processing responses and handling broadcasts

```javascript
// From WebSocketsNetworkClient.js
async function initialize(
    callerRole,
    p2pNetworkClientIdentity,
    p2pNetworkNode,
    p2pNetworkClient,
    onConnectionClosedCallBack
) {
    thisObject.p2pNetworkNode = p2pNetworkNode
    thisObject.host = thisObject.p2pNetworkNode.node.config.host   
    thisObject.port = thisObject.p2pNetworkNode.node.networkInterfaces.websocketsNetworkInterface.config.webSocketsPort

    let socket = new SA.nodeModules.ws('ws://' + thisObject.host + ':' + thisObject.port)
    thisObject.socketNetworkClients = SA.projects.network.modules.socketNetworkClients.newNetworkModulesSocketNetworkClients()
    thisObject.socketNetworkClients.initialize(
        socket,
        callerRole,
        p2pNetworkClientIdentity,
        p2pNetworkNode,
        p2pNetworkClient,
        onConnectionClosedCallBack
    )

    await setUpWebSocketClient(socket)
    thisObject.socketNetworkClients.isConnected = true
}
```

Sources:
- [Projects/Network/SA/Modules/WebSocketsNetworkClient.js:21-57]()
- [Projects/Network/SA/Modules/SocketNetworkClients.js:1-24]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Client/TestClient.js:118-227]()

## Conclusion

Network Services are a critical component of the Superalgos platform, providing specialized functionality over the P2P network infrastructure. Each service implements interfaces for client and peer communication, handling specific types of operations required by the platform's various applications. The modular architecture allows for extensibility and separation of concerns across the network.

Sources:
- [Projects/ProjectsSchema.json:1-163]()
- [Environment.js:1-159]()
- [NetworkRoot.js:1-39]()

---

# Page: Trading Systems

# Trading Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Platform/Client/eventServer.js](Platform/Client/eventServer.js)
- [Platform/Client/webSocketsInterface.js](Platform/Client/webSocketsInterface.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingExecution.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingExecution.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js)
- [Projects/Community-Plugins/SA/Utilities/PluginsAtGithub.js](Projects/Community-Plugins/SA/Utilities/PluginsAtGithub.js)
- [Projects/Decentralized-Exchanges/Icons/DeFi/install-pair.png](Projects/Decentralized-Exchanges/Icons/DeFi/install-pair.png)
- [Projects/Decentralized-Exchanges/Icons/DeFi/uninstall-pair.png](Projects/Decentralized-Exchanges/Icons/DeFi/uninstall-pair.png)
- [Projects/Decentralized-Exchanges/UI/Node-Action-Functions/DecentralizedExchangesFunctions.js](Projects/Decentralized-Exchanges/UI/Node-Action-Functions/DecentralizedExchangesFunctions.js)
- [Projects/Decentralized-Exchanges/UI/Node-Action-Functions/NodeActionSwitch.js](Projects/Decentralized-Exchanges/UI/Node-Action-Functions/NodeActionSwitch.js)
- [Projects/Foundations/SA/Utilities/WebAccess.js](Projects/Foundations/SA/Utilities/WebAccess.js)
- [Projects/Foundations/TS/Function-Libraries/TaskFunctions.js](Projects/Foundations/TS/Function-Libraries/TaskFunctions.js)
- [Projects/Foundations/TS/Task-Modules/DebugLog.js](Projects/Foundations/TS/Task-Modules/DebugLog.js)
- [Projects/Foundations/TS/Task-Modules/EventServerClient.js](Projects/Foundations/TS/Task-Modules/EventServerClient.js)
- [Projects/Governance/SA/Utilities/SigningAccounts.js](Projects/Governance/SA/Utilities/SigningAccounts.js)
- [Projects/Network/NT/Modules/HttpInterface.js](Projects/Network/NT/Modules/HttpInterface.js)
- [Projects/Network/SA/Modules/HttpNetworkClient.js](Projects/Network/SA/Modules/HttpNetworkClient.js)
- [Projects/Network/SA/Modules/P2PNetworkStart.js](Projects/Network/SA/Modules/P2PNetworkStart.js)
- [Projects/Open-Storage/SA/Modules/OpenStorageNetworkClient.js](Projects/Open-Storage/SA/Modules/OpenStorageNetworkClient.js)
- [Projects/Open-Storage/SA/Modules/OpenStorageTaskServerClient.js](Projects/Open-Storage/SA/Modules/OpenStorageTaskServerClient.js)
- [Projects/Social-Trading/SA/Function-Libraries/PostsStorage.js](Projects/Social-Trading/SA/Function-Libraries/PostsStorage.js)
- [Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js](Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js)
- [Projects/Social-Trading/SA/Function-Libraries/UserProfile.js](Projects/Social-Trading/SA/Function-Libraries/UserProfile.js)
- [Projects/Social-Trading/SA/Globals/PostTypes.js](Projects/Social-Trading/SA/Globals/PostTypes.js)
- [Projects/Social-Trading/SA/Globals/ReactionTypes.js](Projects/Social-Trading/SA/Globals/ReactionTypes.js)
- [Projects/Social-Trading/SA/Modules/P2PNetworkInterface.js](Projects/Social-Trading/SA/Modules/P2PNetworkInterface.js)
- [Projects/Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js](Projects/Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js)
- [Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js](Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js)
- [Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js](Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js)
- [Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js](Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js)
- [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js](Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js)
- [Projects/User-Apps/Schemas/App-Schema/desktop-apps.json](Projects/User-Apps/Schemas/App-Schema/desktop-apps.json)
- [Projects/User-Apps/Schemas/App-Schema/mobile-apps.json](Projects/User-Apps/Schemas/App-Schema/mobile-apps.json)
- [Projects/User-Apps/Schemas/App-Schema/server-apps.json](Projects/User-Apps/Schemas/App-Schema/server-apps.json)
- [Projects/User-Apps/Schemas/App-Schema/user-apps.json](Projects/User-Apps/Schemas/App-Schema/user-apps.json)
- [Social-Trading/Client/cleanHttpInterface.js](Social-Trading/Client/cleanHttpInterface.js)
- [Social-Trading/Client/expressHttpInterface/controllers/posts.controller.js](Social-Trading/Client/expressHttpInterface/controllers/posts.controller.js)
- [Social-Trading/Client/expressHttpInterface/controllers/social.controller.js](Social-Trading/Client/expressHttpInterface/controllers/social.controller.js)
- [Social-Trading/Client/expressHttpInterface/controllers/users.controller.js](Social-Trading/Client/expressHttpInterface/controllers/users.controller.js)
- [Social-Trading/Client/expressHttpInterface/expressServer.js](Social-Trading/Client/expressHttpInterface/expressServer.js)
- [Social-Trading/Client/expressHttpInterface/routes/index.js](Social-Trading/Client/expressHttpInterface/routes/index.js)
- [Social-Trading/Client/expressHttpInterface/routes/post.routes.js](Social-Trading/Client/expressHttpInterface/routes/post.routes.js)
- [Social-Trading/Client/expressHttpInterface/routes/social.routes.js](Social-Trading/Client/expressHttpInterface/routes/social.routes.js)
- [Social-Trading/Client/expressHttpInterface/routes/user.routes.js](Social-Trading/Client/expressHttpInterface/routes/user.routes.js)
- [Social-Trading/Client/expressHttpInterface/services/index.js](Social-Trading/Client/expressHttpInterface/services/index.js)
- [Social-Trading/Client/expressHttpInterface/services/post.service.js](Social-Trading/Client/expressHttpInterface/services/post.service.js)
- [Social-Trading/Client/expressHttpInterface/services/social.service.js](Social-Trading/Client/expressHttpInterface/services/social.service.js)
- [Social-Trading/Client/expressHttpInterface/services/user.service.js](Social-Trading/Client/expressHttpInterface/services/user.service.js)
- [Social-Trading/Vue-UI/src/assets/superalgos.png](Social-Trading/Vue-UI/src/assets/superalgos.png)
- [Social-Trading/Vue-UI/src/components/CommentComponents/Comment.vue](Social-Trading/Vue-UI/src/components/CommentComponents/Comment.vue)
- [Social-Trading/Vue-UI/src/components/CommentComponents/CommentInput.vue](Social-Trading/Vue-UI/src/components/CommentComponents/CommentInput.vue)
- [Social-Trading/Vue-UI/src/components/CommentComponents/CommentList.vue](Social-Trading/Vue-UI/src/components/CommentComponents/CommentList.vue)
- [Social-Trading/Vue-UI/src/components/EmojiComponents/EmojiPicker.vue](Social-Trading/Vue-UI/src/components/EmojiComponents/EmojiPicker.vue)
- [Social-Trading/Vue-UI/src/components/EmojiComponents/ReactionPicker.vue](Social-Trading/Vue-UI/src/components/EmojiComponents/ReactionPicker.vue)
- [Social-Trading/Vue-UI/src/components/FollowComponents/FollowPanel.vue](Social-Trading/Vue-UI/src/components/FollowComponents/FollowPanel.vue)
- [Social-Trading/Vue-UI/src/components/LogoutComponent.vue](Social-Trading/Vue-UI/src/components/LogoutComponent.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostButtonBar.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostButtonBar.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostComments.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostComments.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostComponent.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostComponent.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostList.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostList.vue)
- [Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/ProfilePanel.vue](Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/ProfilePanel.vue)
- [Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/UpdateProfileComponent.vue](Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/UpdateProfileComponent.vue)
- [Social-Trading/Vue-UI/src/components/ProfileComponents/UsersProfileComponents/UsersProfilePanel.vue](Social-Trading/Vue-UI/src/components/ProfileComponents/UsersProfileComponents/UsersProfilePanel.vue)
- [Social-Trading/Vue-UI/src/components/SettingsComponents/SettingsPanel.vue](Social-Trading/Vue-UI/src/components/SettingsComponents/SettingsPanel.vue)
- [Social-Trading/Vue-UI/src/components/UploaderComponents/UploadImagePanel.vue](Social-Trading/Vue-UI/src/components/UploaderComponents/UploadImagePanel.vue)
- [Social-Trading/Vue-UI/src/components/WalletComponents/WalletPanel.vue](Social-Trading/Vue-UI/src/components/WalletComponents/WalletPanel.vue)
- [Social-Trading/Vue-UI/src/services/PostService.js](Social-Trading/Vue-UI/src/services/PostService.js)
- [Social-Trading/Vue-UI/src/services/ProfileService.js](Social-Trading/Vue-UI/src/services/ProfileService.js)
- [Social-Trading/Vue-UI/src/services/SocialService.js](Social-Trading/Vue-UI/src/services/SocialService.js)
- [Social-Trading/Vue-UI/src/store/index.js](Social-Trading/Vue-UI/src/store/index.js)
- [Social-Trading/Vue-UI/src/views/SocialTradingView.vue](Social-Trading/Vue-UI/src/views/SocialTradingView.vue)
- [Social-Trading/Vue-UI/utils/EmojiList.js](Social-Trading/Vue-UI/utils/EmojiList.js)
- [Social-Trading/Vue-UI/utils/EmojiReactions.js](Social-Trading/Vue-UI/utils/EmojiReactions.js)

</details>



Trading Systems in Superalgos provide a structured framework for defining, executing, and sharing automated trading strategies. This document explains how trading systems work, their components, and how they integrate with other parts of the platform. For information about social trading, see [Social Trading](#4.2).

## Overview

A Trading System is a user-defined set of rules that controls how a trading bot operates. It defines the logic for:

1. When to consider entering a trade
2. How to open positions
3. How to manage open positions
4. When and how to close positions
5. Broadcasting trading signals to the network

Trading systems operate through a well-defined protocol with specific stages, making strategy development systematic and repeatable.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:1-5]()

## Architecture

Trading Systems form a central part of the algorithmic trading functionality in Superalgos, connecting multiple components together.

### Trading Systems Architecture

```mermaid
graph TD
    subgraph "Trading System"
        TS["tradingSystem"]
        Conditions["conditions Map"]
        Formulas["formulas Map"]
        Highlights["highlights Array"]
        Values["values Array"]
        DynamicInd["dynamicIndicators"]
    end

    subgraph "Trading Engine"
        TE["tradingEngine"]
        CurrentState["tradingCurrent State"]
        LastState["tradingLast State"]
        Episode["tradingEpisode"]
        Statistics["Statistics"]
    end

    subgraph "Trading Stages"
        TriggerStage["Trigger Stage"]
        OpenStage["Open Stage"]
        ManageStage["Manage Stage"]
        CloseStage["Close Stage"]
    end

    subgraph "Market Data"
        Chart["chart"]
        Exchange["exchange"]
        Market["market"]
    end

    subgraph "External Systems"
        SignalSystem["Trading Signals"]
        ExchangeAPI["Exchange API"]
        P2PNetwork["P2P Network"]
        SocialTrading["Social Trading"]
        Portfolio["Portfolio Manager"]
    end

    TS --- Conditions
    TS --- Formulas
    TS --- Highlights
    TS --- Values
    TS --- DynamicInd

    TS --- TriggerStage
    TS --- OpenStage
    TS --- ManageStage
    TS --- CloseStage

    TS --- Market
    TS --- Chart
    TS --- Exchange

    TS --- TE

    TriggerStage --> SignalSystem
    OpenStage --> ExchangeAPI
    OpenStage --> SignalSystem
    CloseStage --> ExchangeAPI
    CloseStage --> SignalSystem
    ManageStage --> SignalSystem

    SignalSystem --- P2PNetwork
    P2PNetwork --- SocialTrading
    TS --- Portfolio
```

The Trading System interacts with market data, maintains internal state, and connects to the broader ecosystem including exchanges, signal networks, and social trading capabilities.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:23-38](), [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:19-37]()

### Key Components

1. **Trading System**: Contains conditions, formulas, stages, and user-defined code that define trading logic
2. **Trading Engine**: Maintains state, including current positions, orders, and trading statistics
3. **Trading Stages**: Manages the sequence of operations in a trading strategy
4. **Data Structures**: Provides access to chart, exchange, and market data
5. **External Systems**: Connects to exchanges, broadcast signals, and integrates with social trading

### Data Flow

```mermaid
sequenceDiagram
    participant Market as Market Data
    participant TS as Trading System
    participant TE as Trading Engine
    participant Exchange as Exchange API
    participant Signals as Trading Signals
    participant Social as Social Trading

    Market->>TS: Provide candle/market data
    TS->>TE: Update state
    TS->>TS: Run Trigger Stage
    
    alt Strategy Triggered
        TS->>Signals: Broadcast Trigger Signal
        TS->>TS: Run Open Stage
        TS->>Exchange: Place Orders
        Exchange->>TE: Update Order Status
        TS->>Signals: Broadcast Position Signal
        Signals->>Social: Share with Followers
        
        loop While Position Open
            Market->>TS: New candle data
            TS->>TS: Run Manage Stage
            
            alt Exit Condition Met
                TS->>TS: Run Close Stage
                TS->>Exchange: Close Position
                TS->>Signals: Broadcast Close Signal
                Signals->>Social: Share with Followers
            end
        end
    end
```

This diagram illustrates how data flows through the Trading System, showing the interaction between market data, trading logic, exchange operations, and signal broadcasting.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:242-266]()

## Trading Stages

Trading Systems operate through four sequential stages, each with specific responsibilities and conditions.

### Stage Overview

```mermaid
stateDiagram-v2
    [*] --> "Trigger Stage"
    "Trigger Stage" --> "Open Stage": Take Position
    "Trigger Stage" --> [*]: Trigger Off
    "Open Stage" --> "Manage Stage": Position Opened
    "Manage Stage" --> "Close Stage": Exit Condition Met
    "Close Stage" --> [*]: Position Closed
    
    state "Trigger Stage" {
        [*] --> "Not Open"
        "Not Open" --> "Open": Trigger On Event
        "Open" --> "Closed": Trigger Off Event/Position Taken
    }
    
    state "Open Stage" {
        [*] --> "Not Open"
        "Not Open" --> "Opening": From Trigger Stage
        "Opening" --> "Open": Initial Targets Set
        "Open" --> "Closing": Close Stage Opening
        "Closing" --> "Closed": Orders Processed
    }
    
    state "Manage Stage" {
        [*] --> "Not Open"
        "Not Open" --> "Opening": From Open Stage
        "Opening" --> "Open": Stage Initialized
        "Open" --> "Closed": Position Closed
    }
    
    state "Close Stage" {
        [*] --> "Not Open"
        "Not Open" --> "Opening": From Manage Stage
        "Opening" --> "Open": Stage Initialized
        "Open" --> "Closing": Close Orders Placed
        "Closing" --> "Closed": Position Closed
    }
```

This diagram shows how a trading strategy progresses through the four main stages, including the substates within each stage.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:115-302](), [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:304-451]()

### Trigger Stage

The Trigger Stage determines when to activate a trading strategy:

- **Trigger On**: Identifies potential trading opportunities based on user-defined conditions
- **Trigger Off**: Cancels a triggered strategy before taking a position
- **Take Position**: Initiates position opening when conditions are right

When a strategy is triggered, it selects one of the available trading strategies defined in the system.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:115-302]()

### Open Stage

The Open Stage handles position entry:

- Sets position size and target rates
- Places orders according to execution algorithms (market or limit orders)
- Monitors order status and updates statistics
- Transitions to Manage Stage when position is opened

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:304-451]()

### Manage Stage

The Manage Stage handles ongoing position management:

- Implements stop loss strategies, which can have multiple phases
- Implements take profit strategies, which can also have multiple phases
- Monitors position risk and profit
- Makes decisions about exiting positions

This stage can dynamically adjust stop loss and take profit levels based on market conditions.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:452-610]()

### Close Stage

The Close Stage handles position exit:

- Places exit orders (market or limit)
- Monitors order execution
- Updates position statistics
- Finalizes the trading episode

The Close Stage can be triggered by stop loss, take profit, or user-defined exit conditions.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:611-730]()

## Order Execution

Trading Systems interact with exchanges through a dedicated order execution system.

### Order Types and Workflow

```mermaid
graph TD
    subgraph "Order Creation"
        PlaceOrder["Place Order"]
        CreateEvent["Create Order Event"]
    end
    
    subgraph "Order Types"
        MarketBuy["Market Buy Order"]
        MarketSell["Market Sell Order"]
        LimitBuy["Limit Buy Order"]
        LimitSell["Limit Sell Order"]
    end
    
    subgraph "Order Lifecycle"
        NotOpen["Status: Not Open"]
        Open["Status: Open"]
        Closing["Status: Closing"]
        Closed["Status: Closed"]
    end
    
    subgraph "Exchange Operations"
        SubmitOrder["Submit to Exchange"]
        CheckStatus["Check Order Status"]
        CancelOrder["Cancel Order"]
    end
    
    subgraph "Order Statistics"
        SizePlaced["Size Placed"]
        SizeFilled["Size Filled"]
        FeesPaid["Fees Paid"]
        RateExecuted["Rate Executed"]
    end
    
    CreateEvent --> PlaceOrder
    
    PlaceOrder --> MarketBuy
    PlaceOrder --> MarketSell
    PlaceOrder --> LimitBuy
    PlaceOrder --> LimitSell
    
    MarketBuy --> SubmitOrder
    MarketSell --> SubmitOrder
    LimitBuy --> SubmitOrder
    LimitSell --> SubmitOrder
    
    SubmitOrder --> Open
    NotOpen --> Open
    Open --> CheckStatus
    CheckStatus --> Closing
    Closing --> CancelOrder
    CancelOrder --> Closed
    CheckStatus --> Closed
    
    Open --> SizePlaced
    CheckStatus --> SizeFilled
    CheckStatus --> FeesPaid
    CheckStatus --> RateExecuted
```

This diagram shows the lifecycle of orders in the Trading System, from creation to submission, status monitoring, and completion.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js:122-226]()

### Order Management

The Trading System manages orders through the following process:

1. Create orders based on trading stage logic
2. Submit orders to exchanges through the Exchange API
3. Monitor order status to track fills and cancellations
4. Update trading statistics based on order execution
5. Maintain a history of orders for analysis and reporting

Orders can be cancelled due to:
- User-defined cancel conditions
- Stage transitions (e.g., when Close Stage is initiated)
- Explicit cancellation from the Trading System

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js:228-253]()

## Trading Signals

Trading Systems can both generate and consume trading signals, enabling communication between traders.

### Signal Flow Architecture

```mermaid
graph TD
    subgraph "Trading System"
        TradingSystem["Trading System"]
        Stages["Trading Stages"]
        Events["Trading Events"]
    end
    
    subgraph "Signal Generation"
        OutgoingSignals["outgoingTradingSignalsModule"]
        SignalBroadcast["broadcastSignal()"]
        CandleSignals["outgoingCandleSignals"]
    end
    
    subgraph "P2P Network"
        P2PClient["P2P Network Client"]
        HTTPInterface["HTTP Network Interface"]
        NetworkNode["P2P Network Node"]
    end
    
    subgraph "Signal Reception"
        IncomingSignals["incomingTradingSignalsModule"]
        GetSignals["getAllSignals()"]
        CandleSignalReceive["incomingCandleSignals"]
    end
    
    subgraph "Social Trading"
        SocialEntity["Social Entity"]
        SocialGraph["Social Graph"]
        Followers["Followers"]
    end
    
    Events --> OutgoingSignals
    OutgoingSignals --> SignalBroadcast
    SignalBroadcast --> CandleSignals
    CandleSignals --> P2PClient
    
    P2PClient --> HTTPInterface
    HTTPInterface --> NetworkNode
    NetworkNode --> SocialGraph
    
    SocialGraph --> Followers
    Followers --> IncomingSignals
    IncomingSignals --> GetSignals
    GetSignals --> CandleSignalReceive
    CandleSignalReceive --> TradingSystem
    
    SocialEntity --> SocialGraph
```

This diagram illustrates how trading signals flow from a Trading System through the P2P network to followers, and how incoming signals are received and processed.

Sources: [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js:21-97](), [Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js:20-63](), [Projects/Network/SA/Modules/HttpNetworkClient.js:45-78]()

### Signal Components

Trading signals contain the following information:

| Component | Description |
|-----------|-------------|
| uniqueId | Unique identifier for the signal |
| timestamp | Time when the signal was generated |
| source.tradingSystem.node.type | Type of node that generated the signal |
| source.tradingSystem.node.formula.value | Value of the formula that triggered the signal |
| source.tradingSystem.node.context | Context information for the signal |
| source.tradingSystem.node.candle | Candle data at the time of signal generation |
| signalDefinition.id | ID of the signal definition |
| signalDefinition.type | Type of signal being broadcast |

Sources: [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js:56-83]()

### Signal Broadcasting

Trading signals are broadcast through the following process:

1. A trading event occurs in a Trading Stage (trigger, open, close, etc.)
2. The `broadcastSignal` function is called with the event node
3. The signal is created with a unique ID, timestamp, and event data
4. The signal is sent to the P2P network through the Trading Signals network service
5. The signal is stored in the Open Storage for retrieval by followers

Sources: [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js:21-97](), [Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js:21-44]()

### Signal Reception

Trading signals are received through the following process:

1. The P2P network delivers signals to nodes with relevant subscriptions
2. Incoming signals are stored in the `incomingCandleSignals` module
3. Trading Systems request signals with `getAllSignals` during condition evaluation
4. Signals are filtered by candle time and signal definition ID
5. Signals are used in trading decisions according to user-defined conditions

Sources: [Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js:20-63](), [Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js:28-57]()

## Integration with Social Trading

Trading Systems integrate with Superalgos' Social Trading functionality, allowing traders to share and follow strategies.

### Social Trading Integration Architecture

```mermaid
graph TD
    subgraph "Trading System Components"
        TradingSystem["Trading System"]
        TradingSignals["Trading Signals"]
    end
    
    subgraph "Network Components"
        P2PNetwork["P2P Network"]
        HTTPNetworkClient["HttpNetworkClient"]
        SocialGraphService["socialGraphNetworkServiceClient"]
    end
    
    subgraph "Social Components"
        SocialPersona["Social Persona"]
        SocialTradingBot["Social Trading Bot"]
        AvailableStorage["Available Storage"]
        SigningAccount["Signing Account"]
    end
    
    subgraph "User Interface"
        VueUI["Social Trading Vue UI"]
        PostList["PostList Component"]
        FollowPanel["Follow Panel"]
        PostButtonBar["Post Button Bar"]
    end
    
    subgraph "Storage Components"
        OpenStorage["Open Storage"]
        Github["Github Storage"]
    end
    
    TradingSystem --> TradingSignals
    TradingSignals --> P2PNetwork
    P2PNetwork --> HTTPNetworkClient
    HTTPNetworkClient --> SocialGraphService
    
    SocialGraphService --> SocialPersona
    SocialGraphService --> SocialTradingBot
    
    SocialPersona --> AvailableStorage
    SocialTradingBot --> AvailableStorage
    SocialPersona --> SigningAccount
    SocialTradingBot --> SigningAccount
    
    AvailableStorage --> OpenStorage
    OpenStorage --> Github
    
    SocialGraphService --> VueUI
    VueUI --> PostList
    VueUI --> FollowPanel
    PostList --> PostButtonBar
```

This diagram shows how Trading Systems integrate with Social Trading through the P2P network, social entities, and user interface components.

Sources: [Projects/Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js:40-105](), [Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js:11-132]()

### Social Entities

Trading Systems interact with social trading through two types of social entities:

1. **Social Personas**: Represent individual traders who can share signals and follow others
2. **Social Trading Bots**: Represent automated trading bots that can generate and share signals

Each social entity has:
- A unique identifier
- A user-friendly handle
- Storage containers for signals and posts
- Signing accounts for authentication

Sources: [Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js:11-132](), [Projects/Social-Trading/SA/Function-Libraries/UserProfile.js:139-217]()

### Social Trading UI

The Social Trading interface provides a social media-like experience for trading signals:

- Trading signals appear as posts in a feed
- Users can follow other traders to see their signals
- Interactions include comments, likes, reposts, and emoji reactions
- Profiles show trader information and performance

Sources: [Social-Trading/Vue-UI/src/views/SocialTradingView.vue:1-109](), [Social-Trading/Vue-UI/src/components/PostComponents/PostList.vue:1-54](), [Social-Trading/Vue-UI/src/components/PostComponents/PostButtonBar.vue:1-45]()

### Signal Sharing Process

When a Trading System shares signals with followers:

1. The Trading System generates signals during trading operations
2. Signals are broadcast to the P2P network through the Trading Signals network service
3. The P2P network delivers signals to nodes with subscriptions to the trader
4. Signals are stored in the social entity's storage container
5. Followers receive the signals and can view them in their social trading interface
6. Signals can be used in followers' own Trading Systems as input for decisions

Sources: [Projects/Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js:129-200](), [Projects/Social-Trading/SA/Function-Libraries/PostsStorage.js:11-32]()

## Configuration and Usage

Trading Systems are configured through a hierarchical structure of nodes in the Superalgos platform.

### Basic Structure

A Trading System typically includes:

1. A root Trading System node
2. Multiple Trading Strategies
3. Trading Stages for each strategy (Trigger, Open, Manage, Close)
4. Conditions for each stage
5. Formulas for calculations
6. Signal definitions for broadcasting and receiving

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:59-118]()

### Conditions and Formulas

Trading decisions are based on:

- **Conditions**: Boolean expressions that evaluate to true or false
- **Formulas**: Calculations that produce values used in trading decisions

Both can access:
- Chart data (candles, indicators, etc.)
- Exchange data (accounts, balances, etc.)
- Market data (order books, tickers, etc.)
- Trading signals from other traders

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:285-394]()

### Example Trading System Structure

```mermaid
graph TD
    TS["Trading System"] --> TS1["Trading Strategy 1"]
    TS --> TS2["Trading Strategy 2"]
    
    TS1 --> TriggerStage1["Trigger Stage"]
    TS1 --> OpenStage1["Open Stage"]
    TS1 --> ManageStage1["Manage Stage"]
    TS1 --> CloseStage1["Close Stage"]
    
    TriggerStage1 --> TriggerOn["Trigger On Event"]
    TriggerStage1 --> TriggerOff["Trigger Off Event"]
    TriggerStage1 --> TakePosition["Take Position Event"]
    
    TriggerOn --> Situation1["Situation 1"]
    TriggerOn --> Situation2["Situation 2"]
    
    Situation1 --> Condition1["Condition 1"]
    Situation1 --> Condition2["Condition 2"]
    
    OpenStage1 --> OpenExecution["Open Execution"]
    OpenExecution --> Algorithm1["Execution Algorithm"]
    
    Algorithm1 --> MarketBuy["Market Buy Orders"]
    Algorithm1 --> LimitBuy["Limit Buy Orders"]
    
    ManageStage1 --> ManagedStopLoss["Managed Stop Loss"]
    ManageStage1 --> ManagedTakeProfit["Managed Take Profit"]
    
    ManagedStopLoss --> Phase1["Phase 1"]
    ManagedStopLoss --> Phase2["Phase 2"]
    
    CloseStage1 --> CloseExecution["Close Execution"]
```

This diagram illustrates the structure of a typical Trading System, showing the hierarchy of nodes from the root Trading System down to individual conditions and orders.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:134-190](), [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:124-135]()

## Conclusion

Trading Systems in Superalgos provide a comprehensive framework for automated trading, from strategy definition to execution and social sharing. Through the structured approach of Trading Stages, the flexible order execution system, and the integration with Social Trading, users can create sophisticated trading strategies and share them with the community.

The modular design allows for:
- Systematic strategy development
- Precise order execution
- Real-time signal sharing
- Social interaction among traders
- Community-driven strategy improvement

Trading Systems form a core part of the Superalgos platform, connecting algorithmic trading capabilities with social features to create a collaborative trading ecosystem.

---

# Page: Algorithmic Trading

# Algorithmic Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Platform/Client/eventServer.js](Platform/Client/eventServer.js)
- [Platform/Client/webSocketsInterface.js](Platform/Client/webSocketsInterface.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingExecution.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingExecution.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js)
- [Projects/Decentralized-Exchanges/Icons/DeFi/install-pair.png](Projects/Decentralized-Exchanges/Icons/DeFi/install-pair.png)
- [Projects/Decentralized-Exchanges/Icons/DeFi/uninstall-pair.png](Projects/Decentralized-Exchanges/Icons/DeFi/uninstall-pair.png)
- [Projects/Decentralized-Exchanges/UI/Node-Action-Functions/DecentralizedExchangesFunctions.js](Projects/Decentralized-Exchanges/UI/Node-Action-Functions/DecentralizedExchangesFunctions.js)
- [Projects/Decentralized-Exchanges/UI/Node-Action-Functions/NodeActionSwitch.js](Projects/Decentralized-Exchanges/UI/Node-Action-Functions/NodeActionSwitch.js)
- [Projects/Foundations/TS/Function-Libraries/TaskFunctions.js](Projects/Foundations/TS/Function-Libraries/TaskFunctions.js)
- [Projects/Foundations/TS/Task-Modules/DebugLog.js](Projects/Foundations/TS/Task-Modules/DebugLog.js)
- [Projects/Foundations/TS/Task-Modules/EventServerClient.js](Projects/Foundations/TS/Task-Modules/EventServerClient.js)
- [Projects/Network/NT/Modules/HttpInterface.js](Projects/Network/NT/Modules/HttpInterface.js)
- [Projects/Network/SA/Modules/HttpNetworkClient.js](Projects/Network/SA/Modules/HttpNetworkClient.js)
- [Projects/Network/SA/Modules/P2PNetworkStart.js](Projects/Network/SA/Modules/P2PNetworkStart.js)
- [Projects/Open-Storage/SA/Modules/OpenStorageNetworkClient.js](Projects/Open-Storage/SA/Modules/OpenStorageNetworkClient.js)
- [Projects/Open-Storage/SA/Modules/OpenStorageTaskServerClient.js](Projects/Open-Storage/SA/Modules/OpenStorageTaskServerClient.js)
- [Projects/Social-Trading/SA/Modules/P2PNetworkInterface.js](Projects/Social-Trading/SA/Modules/P2PNetworkInterface.js)
- [Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js](Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js)
- [Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js](Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js)
- [Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js](Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js)
- [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js](Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js)

</details>



Algorithmic Trading in Superalgos provides a comprehensive framework for defining, testing, and executing automated trading strategies. This document details the architecture, components, and workflow of the algorithmic trading system, focusing on how trading strategies are defined, executed through multiple stages, and how orders are managed and transmitted to exchanges.

For information about Social Trading features, see [Social Trading](#4.2), and for Trading Signals, see [Trading Signals](#4.3).

## Architectural Overview

The Algorithmic Trading system in Superalgos is organized around a multi-stage trading process that handles the complete lifecycle of a trade, from identifying opportunities to closing positions. The system is designed to be modular, with distinct components managing different aspects of the trading process.

### Core Components

```mermaid
graph TD
    subgraph "Trading System Framework"
        TS["TradingSystem.js"] -- "defines trading rules" --> TS_Logic["User-defined Trading Logic"]
        TS_Logic --> Conditions["Trading Conditions"]
        TS_Logic --> Formulas["Trading Formulas"]
        TS_Logic --> Strategies["Trading Strategies"]
    end

    subgraph "Trading Stages"
        Trigger["Trigger Stage"] -- "identifies opportunity" --> Open["Open Stage"]
        Open -- "manages positions" --> Manage["Manage Stage"]
        Manage -- "closes positions" --> Close["Close Stage"]
        Close -- "back to" --> Trigger
    end

    subgraph "Order Management"
        TO["TradingOrders.js"] -- "creates/manages" --> Orders["Exchange Orders"]
        TE["TradingExecution.js"] -- "executes" --> Algorithms["Execution Algorithms"]
        Algorithms -- "generates" --> Orders
    end

    subgraph "Network & Signals"
        TS_Logic -.-> |"emits"| OutSignals["Outgoing Trading Signals"]
        InSignals["Incoming Trading Signals"] -.-> |"informs"| TS_Logic
        OutSignals --> Network["P2P Network"]
        Network --> InSignals
    end

    TS -- "controls" --> Trigger
    Orders -- "placed at" --> Exchange["Exchange API"]
    Open -- "places orders via" --> TO
    Manage -- "monitors orders via" --> TO
    Close -- "cancels orders via" --> TO
    TO -- "uses" --> TE
```

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:1-582]()
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:1-120]()
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js:1-122]()
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingExecution.js:1-122]()
- [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js:1-98]()
- [Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js:1-64]()

## Trading System Framework

The Trading System is the central component that defines the trading logic and rules to be applied during each cycle of simulation or live trading. It encapsulates the user-defined logic that determines when to enter trades, how to manage them, and when to exit.

### Components and Data Structures

```mermaid
classDiagram
    class TradingSystem {
        +conditions: Map
        +formulas: Map
        +highlights: Array
        +errors: Array
        +warnings: Array
        +infos: Array
        +values: Array
        +status: Array
        +progress: Array
        +running: Array
        +checkConditions(situation, passed)
        +evalConditions(startingNode, descendentOfNodeType, signals)
        +evalFormulas(startingNode, descendentOfNodeType, parentNode)
        +evalUserCode(startingNode, descendentOfNodeType)
        +addError(errorDataArray)
        +addWarning(warningDataArray)
        +addInfo(infoDataArray)
    }

    class TradingStrategies {
        +triggerStage
        +openStage
        +manageStage
        +closeStage
    }

    class TradingEngine {
        +tradingCurrent
        +tradingLast
        +tradingEpisode
        +exchangeOrders
    }

    TradingSystem "1" -- "*" TradingStrategies: contains
    TradingSystem -- TradingEngine: monitors/updates
```

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:4-219]()

The trading system evaluates conditions and formulas defined by the user to make trading decisions. The primary method `run()` orchestrates the execution through different trading stages:

```javascript
async function run() {
    /* Dynamic Indicators */
    buildDynamicIndicators()

    /* Run the Trigger Stage */
    await tradingStagesModuleObject.runTriggerStage()

    /* Run the Open Stage */
    await tradingStagesModuleObject.runOpenStage()

    /* Run the Manage Stage */
    await tradingStagesModuleObject.runManageStage()

    /* Run the Close Stage */
    await tradingStagesModuleObject.runCloseStage()

    /* Validation if we need to exit the position */
    tradingStagesModuleObject.exitPositionValidation()

    tradingStagesModuleObject.cycleBasedStatistics()
}
```

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:248-269]()

## Trading Stages Flow

The trading process flows through four sequential stages, each with specific responsibilities in the trading lifecycle.

```mermaid
stateDiagram-v2
    [*] --> "Trigger Stage"
    state "Trigger Stage" as Trigger {
        [*] --> "Not Open"
        "Not Open" --> "Open": triggerOn condition met
        "Open" --> "Closed": triggerOff condition met
        "Open" --> "Closed": takePosition condition met
    }
    
    Trigger --> "Open Stage": Position Taken
    
    state "Open Stage" as Open {
        [*] --> "Opening"
        "Opening" --> "Open": Initialization complete
        "Open" --> "Closing": Close stage initiated
        "Open" --> "Closed": Orders filled
        "Closing" --> "Closed": Orders filled/canceled
    }
    
    Open --> "Manage Stage": Opening
    
    state "Manage Stage" as Manage {
        [*] --> "Opening"
        "Opening" --> "Open": Initialization complete
        "Open" --> "Closed": Position closed
    }
    
    Open --> "Close Stage": Opening
    
    state "Close Stage" as Close {
        [*] --> "Opening"
        "Opening" --> "Open": Initialization complete
        "Open" --> "Closing": Closing criteria met
        "Open" --> "Closed": Orders filled
        "Closing" --> "Closed": Orders filled/canceled
    }
    
    Close --> "Trigger Stage": Position Closed
```

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:115-303]()
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:304-450]()
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:452-587]()
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:588-800]()

### Trigger Stage

The Trigger Stage is responsible for identifying trading opportunities based on user-defined conditions. It involves three main processes:

1. **Trigger On**: Checks for conditions to enter a specific trading strategy.
2. **Trigger Off**: Checks if conditions to exit the strategy are met before a position is taken.
3. **Take Position**: Determines if it's time to take a position based on the strategy.

```javascript
async function runTriggerStage() {
    /*
    We check if we will be triggering on, off or taking position.
    */
    await checkTriggerOn()
    await checkTriggerOff()
    await checkTakePosition()
}
```

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:115-302]()

### Open Stage

The Open Stage is responsible for opening a trading position by placing orders at the exchange. It handles:

1. **Initialization**: Setting up target sizes and rates for the position.
2. **Order Placement**: Creating and managing buy/sell orders.
3. **Monitoring**: Checking order status and handling filled or canceled orders.

```javascript
async function runOpenStage() {
    checkIfWeNeedToAbortTheStage()
    await runWhenStatusIsOpening()
    await runWhenStatusIsOpen()
    await runWhenStatusIsClosing()
}
```

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:304-431]()

### Manage Stage

The Manage Stage handles the management of an open position, including:

1. **Stop Loss Management**: Calculating and updating stop loss levels.
2. **Take Profit Management**: Calculating and updating take profit levels.
3. **Phase Management**: Handling different phases of the position management.

```javascript
async function runManageStage() {
    if (tradingEngine.tradingCurrent.tradingEpisode.cycle.value !== 'First') { return }

    runWhenStatusIsOpening()
    await runWhenStatusIsOpen()
}
```

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:452-702]()

### Close Stage

The Close Stage is responsible for closing positions and finalizing trades. It handles:

1. **Condition Checking**: Determining when to close positions.
2. **Order Placement**: Creating orders to close positions.
3. **Order Management**: Handling the execution of close orders.

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:703-1200]() (Note: I'm referencing a portion of the file here as the code was truncated in the provided files)

## Order Management System

The Order Management System is responsible for creating, tracking, and managing orders sent to exchanges. It works closely with the Trading Execution module to implement the trading strategy's decisions.

### Order Types and Execution

```mermaid
graph TD
    subgraph "Order Management"
        direction LR
        OrdersModule["TradingOrders.js"] -- "creates/manages" --> Orders["Exchange Orders"]
        Orders --> MarketBuy["Market Buy Orders"]
        Orders --> MarketSell["Market Sell Orders"]
        Orders --> LimitBuy["Limit Buy Orders"]
        Orders --> LimitSell["Limit Sell Orders"]
    end

    subgraph "Order Lifecycle"
        OrderCreation["Order Creation"] --> OrderValidation["Order Validation"]
        OrderValidation --> OrderSizing["Order Sizing"]
        OrderSizing --> OrderPlacement["Order Placement"]
        OrderPlacement --> OrderMonitoring["Order Monitoring"]
        OrderMonitoring --> OrderCancellation["Order Cancellation"]
    end

    subgraph "Trading Execution"
        ExecModule["TradingExecution.js"] -- "executes" --> ExecAlgorithms["Execution Algorithms"]
        ExecAlgorithms -- "generates" --> Orders
    end

    OrdersModule -- "uses" --> ExecModule
    OrdersModule -- "implements" --> OrderLifecycle
```

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js:1-122]()
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingExecution.js:1-122]()

### Order Creation and Management Process

The order management process involves several steps:

1. **Order Creation**: Based on trading strategy conditions.
2. **Order Validation**: Checking if an order meets requirements.
3. **Order Sizing**: Calculating the size of the order based on the strategy configuration.
4. **Order Placement**: Sending the order to the exchange.
5. **Order Monitoring**: Checking the status of placed orders.
6. **Order Cancellation**: Canceling unfilled orders when needed.

```javascript
async function tryToOpenOrder(tradingEngineStage, executionAlgorithm, tradingSystemOrder, tradingEngineOrder, situationName) {
    await calculateOrderRate()
    await calculateOrderSize()

    /* Check Size: We are not going to create Orders which size is equal or less to zero.  */
    if (tradingEngineOrder.orderBaseAsset.size.value <= 0) {
        // Error handling...
        return
    }

    /* Place Order at the Exchange, if needed. */
    let result = await createOrderAtExchange(tradingSystemOrder, tradingEngineOrder)
    if (result !== true) {
        // Error handling...
        return
    }

    /* Update Stage Placed Size */
    tradingEngineStage.stageBaseAsset.sizePlaced.value = tradingEngineStage.stageBaseAsset.sizePlaced.value + tradingEngineOrder.orderBaseAsset.size.value
    // More updating...

    /* Create Order Procedure */
    tradingEngineOrder.status.value = 'Open'
    tradingEngineOrder.identifier.value = SA.projects.foundations.utilities.miscellaneousFunctions.genereteUniqueId()
    // More setup...
}
```

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js:296-385]()

## Trading Signals Integration

The Algorithmic Trading system integrates with a Trading Signals network to share and receive trading signals across the platform. This enables strategy coordination and social trading capabilities.

### Trading Signals Flow

```mermaid
graph TD
    subgraph "Trading System"
        TradingLogic["Trading Logic"] --> OutgoingSignals["OutgoingTradingSignals.js"]
        IncomingSignals["IncomingTradingSignals.js"] --> TradingLogic
    end

    subgraph "Network Infrastructure"
        OutgoingSignals --> NetworkClient["HttpNetworkClient.js"]
        NetworkClient --> P2PNetwork["P2P Network"]
        P2PNetwork --> HttpInterface["HttpInterface.js"]
        HttpInterface --> TradingSignalsService["Trading Signals Network Service"]
        TradingSignalsService --> OpenStorage["Open Storage"]
        OpenStorage -- "stores signals" --> SignalFiles["Signal Files"]
        SignalFiles -- "retrieved by" --> IncomingSignals
    end

    subgraph "Event Management"
        EventServer["eventServer.js"] -- "manages" --> Events["Trading Events"]
        EventServer -- "communicates with" --> WebSocketInterface["webSocketsInterface.js"]
        Events -- "triggers" --> TradingLogic
    end
```

Sources:
- [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js:1-98]()
- [Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js:1-64]()
- [Projects/Network/SA/Modules/HttpNetworkClient.js:1-118]()
- [Projects/Network/NT/Modules/HttpInterface.js:1-231]()
- [Platform/Client/webSocketsInterface.js:1-134]()
- [Platform/Client/eventServer.js:1-241]()

### Outgoing Trading Signals

The outgoing signals process allows a trading bot to broadcast signals to the network:

1. The trading system evaluates conditions and formulas.
2. If configured, it generates a trading signal.
3. The signal is passed to the `OutgoingTradingSignals` module.
4. The module broadcasts the signal to the P2P network.
5. The signal is stored in the Open Storage system.

```javascript
async function broadcastSignal(node, formulaValue) {
    if (node === undefined) {
        return
    }
    if (node.outgoingSignals === undefined) {
        return
    }
    if (node.outgoingSignals.outgoingSignalReferences === undefined) {
        return
    }
    /*
    A single event might trigger multiple signals. That's fine. 
    */
    for (let i = 0; i < node.outgoingSignals.outgoingSignalReferences.length; i++) {
        /* Signal creation and broadcasting logic... */
        TS.projects.foundations.globals.taskConstants.TRADING_SIGNALS.outgoingCandleSignals.broadcastSignal(tradingSignalMessage, socialTradingBot)
    }
}
```

Sources:
- [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js:21-97]()

### Incoming Trading Signals

The incoming signals process allows a trading bot to receive and process signals from the network:

1. Signals are retrieved from the Open Storage system.
2. The `IncomingTradingSignals` module processes these signals.
3. Trading logic can access these signals through the `getAllSignals` method.
4. The signals can influence trading decisions based on user-defined conditions.

```javascript
async function getAllSignals(node) {
    if (node === undefined) {
        return
    }
    if (node.incomingSignals === undefined) {
        return
    }
    if (node.incomingSignals.incomingSignalReferences === undefined) {
        return
    }

    let allSignals = []

    for (let i = 0; i < node.incomingSignals.incomingSignalReferences.length; i++) {
        /* Signal retrieval logic... */
        let signals = TS.projects.foundations.globals.taskConstants.TRADING_SIGNALS.incomingCandleSignals.getSignals(candle, signalDefinition.id)
        if (signals !== undefined) {
            allSignals = allSignals.concat(signals)
        }
    }
    return allSignals
}
```

Sources:
- [Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js:20-63]()

## Execution Process and Runtime Flow

The execution process ties all components together to execute trading strategies. It follows a well-defined flow through each trading cycle.

### Trading Execution Flow

```mermaid
sequenceDiagram
    participant TS as TradingSystem
    participant TSt as TradingStages
    participant TO as TradingOrders
    participant TE as TradingExecution
    participant API as Exchange API
    participant Net as Network Services

    TS->>TS: Build Dynamic Indicators
    TS->>TSt: Run Trigger Stage
    TSt->>TS: Check Trading Conditions
    TS-->>Net: Evaluate Incoming Signals
    TS-->>Net: Broadcast Outgoing Signals
    
    alt Trading Opportunity Found
        TSt->>TSt: Take Position
        TSt->>TO: Run Open Stage
        TO->>TE: Run Execution Algorithms
        TE->>TO: Create Orders
        TO->>API: Place Orders at Exchange
        API-->>TO: Order Status Updates
        
        TSt->>TO: Run Manage Stage
        TO->>TO: Manage Stop Loss/Take Profit
        
        alt Position Closing Criteria Met
            TSt->>TO: Run Close Stage
            TO->>TE: Run Execution Algorithms
            TE->>TO: Create Close Orders
            TO->>API: Place Close Orders
            API-->>TO: Order Status Updates
        end
    end
    
    TSt->>TSt: Update Statistics
    TS->>TS: Prepare for Next Cycle
```

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:248-269]()
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:1-1200]()
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js:122-294]()
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingExecution.js:48-100]()

### Runtime Components and Communication

The execution of trading strategies involves multiple components working together:

1. **Trading System**: Coordinates the overall execution process.
2. **Trading Stages**: Manages the different stages of trading.
3. **Trading Orders**: Creates and manages orders.
4. **Trading Execution**: Executes algorithms to generate orders.
5. **Exchange API**: Interfaces with cryptocurrency exchanges.
6. **Network Services**: Facilitates communication between components.
7. **Event Management**: Handles events and callbacks.

Each component has specific responsibilities and communicates with other components through well-defined interfaces.

## Error Handling and Logging

The Algorithmic Trading system includes comprehensive error handling and logging mechanisms to track issues and provide debugging information.

### Error Categories and Handling

| Error Category | Description | Handling Approach |
|----------------|-------------|-------------------|
| Definition Errors | Missing or improperly defined nodes or properties | Immediate error with message, halts execution |
| Validation Errors | Invalid values or conditions | Warning with detailed context, continues execution |
| Execution Errors | Errors during order execution | Logs error, adjusts strategy, continues execution |
| Network Errors | Communication issues with exchanges or network | Retries, fallbacks, logs error, continues execution |
| Formula Errors | Errors in user-defined formulas | Logs error, uses default values, continues execution |

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:396-543]()
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingExecution.js:77-122]()

### Logging System

The system uses a hierarchical logging approach:

1. **Debug Log**: Detailed information for debugging purposes.
2. **Task Heartbeat**: Regular status updates for monitoring.
3. **Error Logging**: Specific error information with context.
4. **Event Notification**: System events for UI updates.

```javascript
function taskHearBeat(status, outputToConsole) {
    let key = TS.projects.foundations.globals.taskConstants.TASK_NODE.name + '-' + TS.projects.foundations.globals.taskConstants.TASK_NODE.type + '-' + TS.projects.foundations.globals.taskConstants.TASK_NODE.id

    /* The heartbeat event is raised at the event handler of the instance of this task, created at the TS. */
    let event = {
        seconds: (new Date()).getSeconds(),
        status: status
    }
    TS.projects.foundations.globals.taskConstants.EVENT_SERVER_CLIENT_MODULE_OBJECT.raiseEvent(key, 'Heartbeat', event)
    if (outputToConsole === undefined || outputToConsole === true) {
        SA.logger.info('taskHearBeat -> status = ' + status)
    }
}
```

Sources:
- [Projects/Foundations/TS/Function-Libraries/TaskFunctions.js:12-26]()
- [Projects/Foundations/TS/Task-Modules/DebugLog.js:14-63]()

## Conclusion

The Algorithmic Trading system in Superalgos provides a comprehensive framework for defining, testing, and executing automated trading strategies. It follows a structured approach with well-defined stages for the trading process, robust order management, and integration with trading signals and network services.

Key strengths of the system include:

1. **Modular Architecture**: Clear separation of concerns between different components.
2. **Flexible Trading Logic**: Support for user-defined conditions and formulas.
3. **Comprehensive Order Management**: Handling of various order types and execution scenarios.
4. **Signal Integration**: Communication with other trading systems through trading signals.
5. **Robust Error Handling**: Comprehensive error handling and logging mechanisms.

By understanding the components and workflow of the Algorithmic Trading system, users can effectively create, test, and deploy automated trading strategies within the Superalgos platform.

---

# Page: Social Trading

# Social Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.tests/Projects/Network/NT/Modules/SocketInterfaces.test.js](.tests/Projects/Network/NT/Modules/SocketInterfaces.test.js)
- [Environment.js](Environment.js)
- [Network/NetwokApp.js](Network/NetwokApp.js)
- [NetworkRoot.js](NetworkRoot.js)
- [Platform/Client/web3Server.js](Platform/Client/web3Server.js)
- [PlatformRoot.js](PlatformRoot.js)
- [Projects/Community-Plugins/SA/Utilities/Nodes.js](Projects/Community-Plugins/SA/Utilities/Nodes.js)
- [Projects/Community-Plugins/SA/Utilities/PluginsAtGithub.js](Projects/Community-Plugins/SA/Utilities/PluginsAtGithub.js)
- [Projects/Foundations/SA/Utilities/Encryption.js](Projects/Foundations/SA/Utilities/Encryption.js)
- [Projects/Foundations/SA/Utilities/WebAccess.js](Projects/Foundations/SA/Utilities/WebAccess.js)
- [Projects/Governance/SA/Utilities/Balances.js](Projects/Governance/SA/Utilities/Balances.js)
- [Projects/Governance/SA/Utilities/SigningAccounts.js](Projects/Governance/SA/Utilities/SigningAccounts.js)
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
- [Projects/Social-Trading/SA/Function-Libraries/PostsStorage.js](Projects/Social-Trading/SA/Function-Libraries/PostsStorage.js)
- [Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js](Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js)
- [Projects/Social-Trading/SA/Function-Libraries/UserProfile.js](Projects/Social-Trading/SA/Function-Libraries/UserProfile.js)
- [Projects/Social-Trading/SA/Globals/PostTypes.js](Projects/Social-Trading/SA/Globals/PostTypes.js)
- [Projects/Social-Trading/SA/Globals/ProfileTypes.js](Projects/Social-Trading/SA/Globals/ProfileTypes.js)
- [Projects/Social-Trading/SA/Globals/ReactionTypes.js](Projects/Social-Trading/SA/Globals/ReactionTypes.js)
- [Projects/Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js](Projects/Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js)
- [Projects/Trading-Signals/NT/Modules/ClientInterface.js](Projects/Trading-Signals/NT/Modules/ClientInterface.js)
- [Projects/Trading-Signals/SA/Globals/Memory.js](Projects/Trading-Signals/SA/Globals/Memory.js)
- [Projects/Trading-Signals/SA/Modules/P2PNetworkInterface.js](Projects/Trading-Signals/SA/Modules/P2PNetworkInterface.js)
- [Projects/Trading-Signals/SA/Utilities/SignalSignatureValidations.js](Projects/Trading-Signals/SA/Utilities/SignalSignatureValidations.js)
- [Projects/User-Apps/Schemas/App-Schema/desktop-apps.json](Projects/User-Apps/Schemas/App-Schema/desktop-apps.json)
- [Projects/User-Apps/Schemas/App-Schema/mobile-apps.json](Projects/User-Apps/Schemas/App-Schema/mobile-apps.json)
- [Projects/User-Apps/Schemas/App-Schema/server-apps.json](Projects/User-Apps/Schemas/App-Schema/server-apps.json)
- [Projects/User-Apps/Schemas/App-Schema/user-apps.json](Projects/User-Apps/Schemas/App-Schema/user-apps.json)
- [Secrets.js](Secrets.js)
- [Social-Trading/Clean-UI/UI/WebSocketsWebAppClient.js](Social-Trading/Clean-UI/UI/WebSocketsWebAppClient.js)
- [Social-Trading/Client/cleanHttpInterface.js](Social-Trading/Client/cleanHttpInterface.js)
- [Social-Trading/Client/expressHttpInterface/controllers/posts.controller.js](Social-Trading/Client/expressHttpInterface/controllers/posts.controller.js)
- [Social-Trading/Client/expressHttpInterface/controllers/social.controller.js](Social-Trading/Client/expressHttpInterface/controllers/social.controller.js)
- [Social-Trading/Client/expressHttpInterface/controllers/users.controller.js](Social-Trading/Client/expressHttpInterface/controllers/users.controller.js)
- [Social-Trading/Client/expressHttpInterface/expressServer.js](Social-Trading/Client/expressHttpInterface/expressServer.js)
- [Social-Trading/Client/expressHttpInterface/routes/index.js](Social-Trading/Client/expressHttpInterface/routes/index.js)
- [Social-Trading/Client/expressHttpInterface/routes/post.routes.js](Social-Trading/Client/expressHttpInterface/routes/post.routes.js)
- [Social-Trading/Client/expressHttpInterface/routes/social.routes.js](Social-Trading/Client/expressHttpInterface/routes/social.routes.js)
- [Social-Trading/Client/expressHttpInterface/routes/user.routes.js](Social-Trading/Client/expressHttpInterface/routes/user.routes.js)
- [Social-Trading/Client/expressHttpInterface/services/index.js](Social-Trading/Client/expressHttpInterface/services/index.js)
- [Social-Trading/Client/expressHttpInterface/services/post.service.js](Social-Trading/Client/expressHttpInterface/services/post.service.js)
- [Social-Trading/Client/expressHttpInterface/services/social.service.js](Social-Trading/Client/expressHttpInterface/services/social.service.js)
- [Social-Trading/Client/expressHttpInterface/services/user.service.js](Social-Trading/Client/expressHttpInterface/services/user.service.js)
- [Social-Trading/Vue-UI/src/assets/superalgos.png](Social-Trading/Vue-UI/src/assets/superalgos.png)
- [Social-Trading/Vue-UI/src/components/CommentComponents/Comment.vue](Social-Trading/Vue-UI/src/components/CommentComponents/Comment.vue)
- [Social-Trading/Vue-UI/src/components/CommentComponents/CommentInput.vue](Social-Trading/Vue-UI/src/components/CommentComponents/CommentInput.vue)
- [Social-Trading/Vue-UI/src/components/CommentComponents/CommentList.vue](Social-Trading/Vue-UI/src/components/CommentComponents/CommentList.vue)
- [Social-Trading/Vue-UI/src/components/EmojiComponents/EmojiPicker.vue](Social-Trading/Vue-UI/src/components/EmojiComponents/EmojiPicker.vue)
- [Social-Trading/Vue-UI/src/components/EmojiComponents/ReactionPicker.vue](Social-Trading/Vue-UI/src/components/EmojiComponents/ReactionPicker.vue)
- [Social-Trading/Vue-UI/src/components/FollowComponents/FollowPanel.vue](Social-Trading/Vue-UI/src/components/FollowComponents/FollowPanel.vue)
- [Social-Trading/Vue-UI/src/components/LogoutComponent.vue](Social-Trading/Vue-UI/src/components/LogoutComponent.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostButtonBar.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostButtonBar.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostComments.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostComments.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostComponent.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostComponent.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostList.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostList.vue)
- [Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/ProfilePanel.vue](Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/ProfilePanel.vue)
- [Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/UpdateProfileComponent.vue](Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/UpdateProfileComponent.vue)
- [Social-Trading/Vue-UI/src/components/ProfileComponents/UsersProfileComponents/UsersProfilePanel.vue](Social-Trading/Vue-UI/src/components/ProfileComponents/UsersProfileComponents/UsersProfilePanel.vue)
- [Social-Trading/Vue-UI/src/components/SettingsComponents/SettingsPanel.vue](Social-Trading/Vue-UI/src/components/SettingsComponents/SettingsPanel.vue)
- [Social-Trading/Vue-UI/src/components/UploaderComponents/UploadImagePanel.vue](Social-Trading/Vue-UI/src/components/UploaderComponents/UploadImagePanel.vue)
- [Social-Trading/Vue-UI/src/components/WalletComponents/WalletPanel.vue](Social-Trading/Vue-UI/src/components/WalletComponents/WalletPanel.vue)
- [Social-Trading/Vue-UI/src/services/PostService.js](Social-Trading/Vue-UI/src/services/PostService.js)
- [Social-Trading/Vue-UI/src/services/ProfileService.js](Social-Trading/Vue-UI/src/services/ProfileService.js)
- [Social-Trading/Vue-UI/src/services/SocialService.js](Social-Trading/Vue-UI/src/services/SocialService.js)
- [Social-Trading/Vue-UI/src/store/index.js](Social-Trading/Vue-UI/src/store/index.js)
- [Social-Trading/Vue-UI/src/views/SocialTradingView.vue](Social-Trading/Vue-UI/src/views/SocialTradingView.vue)
- [Social-Trading/Vue-UI/utils/EmojiList.js](Social-Trading/Vue-UI/utils/EmojiList.js)
- [Social-Trading/Vue-UI/utils/EmojiReactions.js](Social-Trading/Vue-UI/utils/EmojiReactions.js)
- [TaskServer/TaskServer.js](TaskServer/TaskServer.js)
- [TaskServerRoot.js](TaskServerRoot.js)

</details>



## Purpose and Scope

The Social Trading system in Superalgos enables users to share trading strategies, follow other traders, broadcast and receive trading signals, and interact in a social network-like environment dedicated to trading. This page documents the architecture and components of the Social Trading system, focusing on how it integrates with the P2P network infrastructure of Superalgos to facilitate decentralized social trading.

For information about algorithmic trading implementation, see [Algorithmic Trading](#4.1). For details about trading signals themselves, see [Trading Signals](#4.3).

## System Architecture Overview

The Social Trading system is built on top of Superalgos' P2P network infrastructure. It consists of several key components that work together to enable social interactions between traders and the sharing of trading signals.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Client Applications"
        STUI["Social Trading UI (Vue.js)"]
        PlatformClient["Platform Client"]
        TradingBot["Trading Bot"]
    end

    subgraph "P2P Network Infrastructure"
        P2PClient["P2P Network Client"]
        P2PNetwork["P2P Network Nodes"]
        WebSocketsInterface["WebSockets Interface"]
    end

    subgraph "Network Services"
        SocialGraph["Social Graph Network Service"]
        TradingSignals["Trading Signals Network Service"]
    end

    subgraph "Data Management"
        SocialEntities["Social Entities (Personas & Bots)"]
        UserProfiles["User Profiles"]
        Storage["Storage System"]
    end

    STUI --> P2PClient
    PlatformClient --> P2PClient
    TradingBot --> P2PClient
    
    P2PClient --> P2PNetwork
    P2PNetwork --> WebSocketsInterface
    
    P2PNetwork --> SocialGraph
    P2PNetwork --> TradingSignals
    
    SocialGraph --> SocialEntities
    SocialGraph --> Storage
    TradingSignals --> SocialEntities
    
    SocialEntities --> UserProfiles
```

Sources:
- [Projects/Network/SA/Modules/P2PNetworkClient.js:1-193]()
- [Projects/Social-Trading/NT/Modules/SocialGraphNetworkService.js]()
- [Projects/Trading-Signals/NT/Modules/ClientInterface.js:1-35]()
- [Environment.js:23-47]()
- [Social-Trading/Vue-UI/src/views/SocialTradingView.vue:1-45]()

### Key Components

1. **Social Trading UI**: A Vue.js-based interface allowing users to interact with the social trading system.
2. **P2P Network Infrastructure**: Enables communication between different nodes and clients.
3. **Social Graph Network Service**: Maintains the social graph including relationships, posts, and interactions.
4. **Trading Signals Network Service**: Handles the distribution of trading signals to followers.
5. **Social Entities**: Represents users (Social Personas) and their trading bots (Social Trading Bots).
6. **Storage System**: Persists social data across the P2P network.

## Social Entities and Data Model

The Social Trading system revolves around two primary types of social entities:

```mermaid
classDiagram
    class UserProfile {
        id: string
        name: string
        userProfileHandle: string
        blockchainAccount: string
        balance: number
        config: Object
    }
    
    class SocialPersona {
        id: string
        name: string
        handle: string
        availableStorage: Object
        signingAccount: Object
    }
    
    class SocialTradingBot {
        id: string
        name: string
        handle: string
        availableStorage: Object
        signingAccount: Object
        botAsset: string
        botExchange: string
        botEnabled: boolean
    }
    
    class Post {
        eventId: string
        originSocialPersonaId: string
        postText: string
        postImage: string
        timestamp: number
    }
    
    class TradingSignal {
        eventId: string
        originSocialTradingBotId: string
        targetSocialTradingBotId: string
        signalData: Object
        timestamp: number
    }
    
    UserProfile "1" --o "many" SocialPersona
    UserProfile "1" --o "many" SocialTradingBot
    SocialPersona "1" --o "many" Post
    SocialTradingBot "1" --o "many" TradingSignal
```

Sources:
- [Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js:11-45]()
- [Projects/Social-Trading/SA/Function-Libraries/UserProfile.js:11-57]()
- [Projects/Network/SA/Modules/AppBootstrapingProcess.js:246-310]()
- [Network/NetwokApp.js:76-98]()

### Social Personas

Social Personas represent users in the social trading environment. They can:
- Create and share posts
- Follow other social personas
- Comment on and react to posts
- Follow trading bots

Social Personas are created through the Social Trading UI and stored as part of the user's profile.

### Social Trading Bots

Social Trading Bots represent trading strategies that can broadcast trading signals. They can:
- Broadcast trading signals (entries, exits, etc.)
- Be followed by Social Personas
- Receive signals from other bots (if they are set up as signal followers)

When a Social Trading Bot is linked to an Algorithmic Trading Bot, it can automatically broadcast trading signals based on that bot's actions.

## Network Communication

The Social Trading system uses the P2P network infrastructure for all communication. This includes user posts, trading signals, and synchronization of social data.

```mermaid
sequenceDiagram
    participant User as "User (Social Persona)"
    participant STUI as "Social Trading UI"
    participant P2PC as "P2P Network Client"
    participant P2PN as "P2P Network Node"
    participant SGS as "Social Graph Service"
    participant TS as "Trading Signals Service"
    participant Storage as "Storage System"

    User->>STUI: Creates post or follows bot
    STUI->>P2PC: Sends event message
    P2PC->>P2PN: Connects via WebSockets
    P2PC->>P2PN: Handshake procedure
    P2PC->>P2PN: Forwards event message
    P2PN->>SGS: Processes social event
    SGS->>Storage: Stores event data
    
    Note over P2PN,TS: For trading signals
    P2PN->>TS: Processes signal
    TS->>P2PN: Identifies followers
    P2PN->>P2PC: Broadcasts to followers
```

Sources:
- [Projects/Network/NT/Modules/WebSocketsInterface.js:13-105]()
- [Projects/Network/SA/Modules/WebSocketsNetworkClient.js:1-60]()
- [Projects/Network/SA/Modules/SocketNetworkClients.js:63-120]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:145-373]()

### WebSockets Communication

The primary communication channel for Social Trading is WebSockets. The system uses a two-step handshake procedure to authenticate and establish connections:

1. **Step One**: The client identifies itself to the network node, providing its user profile handle.
2. **Step Two**: The client signs a message proving its identity, and establishes the connection.

Once connected, clients can send two types of messages:
- **Event Messages**: For social actions (posts, follows, etc.)
- **Query Messages**: To request information from the social graph

### Trading Signal Distribution

When a Social Trading Bot broadcasts a signal, it's sent to the P2P network, which then:

1. Identifies all Social Personas following the bot
2. Distributes the signal to each follower
3. Followers can act on the signal manually or automatically through linked trading bots

The ranking system based on token power determines the priority of signal delivery, ensuring users with higher allocations receive signals first.

## Social Graph Network Service

The Social Graph Network Service is the core component that maintains the social graph, which includes:

- User profiles and social entities
- Relationships (follows, etc.)
- Posts, comments, and reactions
- Bot signal subscription relationships

```mermaid
graph TD
    subgraph "Social Graph Network Service"
        CI["Client Interface"]
        PI["Peer Interface"]
        Event["Event Processor"]
        Query["Query Processor"]
    end
    
    subgraph "Memory Maps"
        Events["EVENTS Map"]
        Posts["POSTS Map"]
        Users["USER_PROFILES Map"]
        SE["SOCIAL_ENTITIES Map"]
    end
    
    subgraph "Storage"
        OS["Open Storage"]
        GitStorage["Github Storage"]
    end
    
    CI --> Event
    CI --> Query
    PI --> Event
    
    Event --> Events
    Event --> Posts
    Query --> Events
    Query --> Posts
    Query --> Users
    Query --> SE
    
    Events --> OS
    Events --> GitStorage
```

Sources:
- [Projects/Social-Trading/NT/Modules/ClientInterface.js:1-166]()
- [Projects/Social-Trading/NT/Modules/PeerInterface.js:1-22]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:223-279]()
- [Projects/Social-Trading/NT/Modules/Storage.js:1-47]()

### Event Handling

When an event (post, follow, reaction, etc.) is received:

1. The event is validated for authenticity
2. It's added to the in-memory social graph
3. The event is persisted to storage
4. The event may be broadcast to other network nodes

### Query Processing

Queries allow clients to retrieve information from the social graph:

- User posts and profiles
- Following relationships
- Comments and reactions
- Trading bot details and signals

## Storage and Synchronization

The Social Trading system uses multiple storage mechanisms to ensure data persistence and availability:

```mermaid
graph TD
    subgraph "Social Trading Network Node"
        Storage["Storage Module"]
        SG["Social Graph"]
        EM["Event Manager"]
    end
    
    subgraph "Storage Providers"
        GH["Github Storage"]
        OS["Open Storage Network Service"]
    end
    
    subgraph "Sync Mechanisms"
        PNSA["P2P Node Sync Algorithm"]
        EventFiles["Event Files (.json)"]
        DataRange["Data.Range.json"]
    end
    
    EM --> Storage
    Storage --> GH
    Storage --> OS
    
    Storage --> PNSA
    PNSA --> EventFiles
    PNSA --> DataRange
    
    GH --> EventFiles
    OS --> EventFiles
    EventFiles --> SG
```

Sources:
- [Projects/Social-Trading/NT/Modules/Storage.js:1-316]()
- [Projects/Open-Storage/SA/Utilities/GithubStorage.js:1-97]()
- [Projects/Network/SA/Modules/P2PNetworkNodesConnectedTo.js:48-100]()

### Storage Mechanism

Events in the social graph are stored in JSON files, organized by timestamp. Each network node maintains its own copy of these events.

The synchronization process includes:

1. **Initial Sync**: When a node starts, it identifies the most up-to-date node and downloads its events
2. **Regular Sync**: Periodically (every 5 minutes), the node re-synchronizes with the network
3. **Saving Events**: Every minute, new events are saved to storage and pushed to the designated repositories

### Data Range Tracking

The `Data.Range.json` file is used to track the time range of events stored by each node, helping to identify the most up-to-date node for synchronization.

## User Interface

The Social Trading UI provides a user-friendly interface for interacting with the Social Trading system:

```mermaid
graph TD
    subgraph "Social Trading UI Components"
        MV["Main View"]
        PP["Profile Panel"]
        PL["Post List"]
        PC["Post Comments"]
        FP["Follow Panel"]
        WP["Wallet Panel"]
        MM["Main Menu"]
    end
    
    subgraph "Vuex Store"
        State["Application State"]
        Mutations["Store Mutations"]
        Actions["Store Actions"]
    end
    
    subgraph "API Services"
        PS["Profile Service"]
        POST["Post Service"]
        FS["Follow Service"]
    end
    
    MV --> MM
    MV --> PL
    MV --> PP
    MV --> PC
    MV --> FP
    MV --> WP
    
    PL --> State
    PC --> State
    FP --> State
    PP --> State
    
    PS --> Mutations
    POST --> Mutations
    FS --> Mutations
    
    Mutations --> State
    Actions --> Mutations
```

Sources:
- [Social-Trading/Vue-UI/src/views/SocialTradingView.vue:1-267]()
- [Social-Trading/Vue-UI/src/store/index.js:1-94]()
- [Social-Trading/Vue-UI/src/services/PostService.js:1-14]()
- [Social-Trading/Vue-UI/src/services/ProfileService.js:1-6]()

### Key Features

1. **Post Creation**: Users can create posts with text and images
2. **Profile Management**: Users can manage their social personas and trading bots
3. **Following Interface**: Users can follow other social personas and trading bots
4. **Signal Viewing**: Users can view trading signals from bots they follow
5. **Comments and Reactions**: Users can interact with posts through comments and emoji reactions

## Integration with Trading Bots

Social Trading integrates with the Algorithmic Trading system through Trading Signals:

```mermaid
graph TD
    subgraph "Social Trading"
        STB["Social Trading Bot"]
        STS["Social Trading System"]
        SNS["Social Network Service"]
    end
    
    subgraph "Algorithmic Trading"
        TB["Trading Bot"]
        TS["Trading System"]
        TE["Trading Engine"]
        TSS["Trading Session"]
    end
    
    subgraph "Trading Signals"
        TSM["Trading Signals Module"]
        ICM["Incoming Candle Signals"]
        OCM["Outgoing Candle Signals"]
    end
    
    TB --> TE
    TE --> OCM
    OCM --> TSM
    TSM --> SNS
    SNS --> STB
    
    STB --> SNS
    SNS --> TSM
    TSM --> ICM
    ICM --> TE
    TE --> TB
```

Sources:
- [TaskServer/TaskServer.js:116-135]()
- [Projects/Trading-Signals/NT/Modules/ClientInterface.js:20-70]()
- [Projects/Network/SA/Modules/P2PNetworkClient.js:187-206]()

### Signal Flow Process

1. A Trading Bot executes a trade based on its strategy
2. The Trading Bot's actions are converted to signals by the Outgoing Candle Signals module
3. The signals are sent to the P2P Network through the Trading Signals Network Service
4. Followers receive the signals through the P2P Network
5. The Incoming Candle Signals module processes signals for the follower's Trading Bot
6. Follower's Trading Bot can automatically execute the same strategy (optional)

## Setup and Configuration

The Social Trading system is configured through environment variables and network settings:

```mermaid
graph TD
    subgraph "Environment Configuration"
        ENV["Environment.js"]
        PORTS["WebSocket/HTTP Ports"]
        PATHS["Storage Paths"]
        ACCOUNTS["Default Accounts"]
    end
    
    subgraph "Network Configuration"
        NN["Network Node"]
        NC["Network Client"]
        ST["Social Trading"]
    end
    
    ENV --> PORTS
    ENV --> PATHS
    ENV --> ACCOUNTS
    
    PORTS --> NN
    PORTS --> ST
    ACCOUNTS --> ST
    PATHS --> ST
    
    ST --> NC
```

Sources:
- [Environment.js:21-58]()
- [Projects/Network/SA/Modules/AppBootstrapingProcess.js:34-47]()
- [NetworkRoot.js:1-88]()
- [Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js:133-180]()

### Key Configuration Parameters

- **SOCIALTRADING_WEB_SOCKETS_INTERFACE_PORT**: Port for Social Trading WebSocket connections (default: 16041)
- **SOCIALTRADING_HTTP_INTERFACE_PORT**: Port for Social Trading HTTP interface (default: 33248)
- **SOCIALTRADING_APP_UI_TYPE**: UI type ('vueDev' or 'vueProd')
- **SOCIALTRADING_DEFAULT_SOCIAL_PERSONA**: Default social persona to use
- **SOCIALTRADING_DEFAULT_SOCIAL_TRADING_BOT**: Default social trading bot to use

## Conclusion

The Social Trading system in Superalgos provides a decentralized platform for traders to share strategies, follow successful traders, and distribute trading signals. Built on the P2P Network infrastructure, it enables secure and authenticated communication between users while maintaining a social graph of relationships and interactions.

The system integrates closely with the Algorithmic Trading system, allowing automatic distribution of trading signals to followers who can execute them manually or automatically through their own trading bots.

---

# Page: Trading Signals

# Trading Signals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Platform/Client/eventServer.js](Platform/Client/eventServer.js)
- [Platform/Client/webSocketsInterface.js](Platform/Client/webSocketsInterface.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingExecution.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingExecution.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js)
- [Projects/Community-Plugins/SA/Utilities/PluginsAtGithub.js](Projects/Community-Plugins/SA/Utilities/PluginsAtGithub.js)
- [Projects/Decentralized-Exchanges/Icons/DeFi/install-pair.png](Projects/Decentralized-Exchanges/Icons/DeFi/install-pair.png)
- [Projects/Decentralized-Exchanges/Icons/DeFi/uninstall-pair.png](Projects/Decentralized-Exchanges/Icons/DeFi/uninstall-pair.png)
- [Projects/Decentralized-Exchanges/UI/Node-Action-Functions/DecentralizedExchangesFunctions.js](Projects/Decentralized-Exchanges/UI/Node-Action-Functions/DecentralizedExchangesFunctions.js)
- [Projects/Decentralized-Exchanges/UI/Node-Action-Functions/NodeActionSwitch.js](Projects/Decentralized-Exchanges/UI/Node-Action-Functions/NodeActionSwitch.js)
- [Projects/Foundations/SA/Utilities/WebAccess.js](Projects/Foundations/SA/Utilities/WebAccess.js)
- [Projects/Foundations/TS/Function-Libraries/TaskFunctions.js](Projects/Foundations/TS/Function-Libraries/TaskFunctions.js)
- [Projects/Foundations/TS/Task-Modules/DebugLog.js](Projects/Foundations/TS/Task-Modules/DebugLog.js)
- [Projects/Foundations/TS/Task-Modules/EventServerClient.js](Projects/Foundations/TS/Task-Modules/EventServerClient.js)
- [Projects/Governance/SA/Utilities/SigningAccounts.js](Projects/Governance/SA/Utilities/SigningAccounts.js)
- [Projects/Network/NT/Modules/HttpInterface.js](Projects/Network/NT/Modules/HttpInterface.js)
- [Projects/Network/SA/Modules/HttpNetworkClient.js](Projects/Network/SA/Modules/HttpNetworkClient.js)
- [Projects/Network/SA/Modules/P2PNetworkStart.js](Projects/Network/SA/Modules/P2PNetworkStart.js)
- [Projects/Open-Storage/SA/Modules/OpenStorageNetworkClient.js](Projects/Open-Storage/SA/Modules/OpenStorageNetworkClient.js)
- [Projects/Open-Storage/SA/Modules/OpenStorageTaskServerClient.js](Projects/Open-Storage/SA/Modules/OpenStorageTaskServerClient.js)
- [Projects/Social-Trading/SA/Function-Libraries/PostsStorage.js](Projects/Social-Trading/SA/Function-Libraries/PostsStorage.js)
- [Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js](Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js)
- [Projects/Social-Trading/SA/Function-Libraries/UserProfile.js](Projects/Social-Trading/SA/Function-Libraries/UserProfile.js)
- [Projects/Social-Trading/SA/Globals/PostTypes.js](Projects/Social-Trading/SA/Globals/PostTypes.js)
- [Projects/Social-Trading/SA/Globals/ReactionTypes.js](Projects/Social-Trading/SA/Globals/ReactionTypes.js)
- [Projects/Social-Trading/SA/Modules/P2PNetworkInterface.js](Projects/Social-Trading/SA/Modules/P2PNetworkInterface.js)
- [Projects/Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js](Projects/Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js)
- [Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js](Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js)
- [Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js](Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js)
- [Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js](Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js)
- [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js](Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js)
- [Projects/User-Apps/Schemas/App-Schema/desktop-apps.json](Projects/User-Apps/Schemas/App-Schema/desktop-apps.json)
- [Projects/User-Apps/Schemas/App-Schema/mobile-apps.json](Projects/User-Apps/Schemas/App-Schema/mobile-apps.json)
- [Projects/User-Apps/Schemas/App-Schema/server-apps.json](Projects/User-Apps/Schemas/App-Schema/server-apps.json)
- [Projects/User-Apps/Schemas/App-Schema/user-apps.json](Projects/User-Apps/Schemas/App-Schema/user-apps.json)
- [Social-Trading/Client/cleanHttpInterface.js](Social-Trading/Client/cleanHttpInterface.js)
- [Social-Trading/Client/expressHttpInterface/controllers/posts.controller.js](Social-Trading/Client/expressHttpInterface/controllers/posts.controller.js)
- [Social-Trading/Client/expressHttpInterface/controllers/social.controller.js](Social-Trading/Client/expressHttpInterface/controllers/social.controller.js)
- [Social-Trading/Client/expressHttpInterface/controllers/users.controller.js](Social-Trading/Client/expressHttpInterface/controllers/users.controller.js)
- [Social-Trading/Client/expressHttpInterface/expressServer.js](Social-Trading/Client/expressHttpInterface/expressServer.js)
- [Social-Trading/Client/expressHttpInterface/routes/index.js](Social-Trading/Client/expressHttpInterface/routes/index.js)
- [Social-Trading/Client/expressHttpInterface/routes/post.routes.js](Social-Trading/Client/expressHttpInterface/routes/post.routes.js)
- [Social-Trading/Client/expressHttpInterface/routes/social.routes.js](Social-Trading/Client/expressHttpInterface/routes/social.routes.js)
- [Social-Trading/Client/expressHttpInterface/routes/user.routes.js](Social-Trading/Client/expressHttpInterface/routes/user.routes.js)
- [Social-Trading/Client/expressHttpInterface/services/index.js](Social-Trading/Client/expressHttpInterface/services/index.js)
- [Social-Trading/Client/expressHttpInterface/services/post.service.js](Social-Trading/Client/expressHttpInterface/services/post.service.js)
- [Social-Trading/Client/expressHttpInterface/services/social.service.js](Social-Trading/Client/expressHttpInterface/services/social.service.js)
- [Social-Trading/Client/expressHttpInterface/services/user.service.js](Social-Trading/Client/expressHttpInterface/services/user.service.js)
- [Social-Trading/Vue-UI/src/assets/superalgos.png](Social-Trading/Vue-UI/src/assets/superalgos.png)
- [Social-Trading/Vue-UI/src/components/CommentComponents/Comment.vue](Social-Trading/Vue-UI/src/components/CommentComponents/Comment.vue)
- [Social-Trading/Vue-UI/src/components/CommentComponents/CommentInput.vue](Social-Trading/Vue-UI/src/components/CommentComponents/CommentInput.vue)
- [Social-Trading/Vue-UI/src/components/CommentComponents/CommentList.vue](Social-Trading/Vue-UI/src/components/CommentComponents/CommentList.vue)
- [Social-Trading/Vue-UI/src/components/EmojiComponents/EmojiPicker.vue](Social-Trading/Vue-UI/src/components/EmojiComponents/EmojiPicker.vue)
- [Social-Trading/Vue-UI/src/components/EmojiComponents/ReactionPicker.vue](Social-Trading/Vue-UI/src/components/EmojiComponents/ReactionPicker.vue)
- [Social-Trading/Vue-UI/src/components/FollowComponents/FollowPanel.vue](Social-Trading/Vue-UI/src/components/FollowComponents/FollowPanel.vue)
- [Social-Trading/Vue-UI/src/components/LogoutComponent.vue](Social-Trading/Vue-UI/src/components/LogoutComponent.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostButtonBar.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostButtonBar.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostComments.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostComments.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostComponent.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostComponent.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostList.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostList.vue)
- [Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/ProfilePanel.vue](Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/ProfilePanel.vue)
- [Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/UpdateProfileComponent.vue](Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/UpdateProfileComponent.vue)
- [Social-Trading/Vue-UI/src/components/ProfileComponents/UsersProfileComponents/UsersProfilePanel.vue](Social-Trading/Vue-UI/src/components/ProfileComponents/UsersProfileComponents/UsersProfilePanel.vue)
- [Social-Trading/Vue-UI/src/components/SettingsComponents/SettingsPanel.vue](Social-Trading/Vue-UI/src/components/SettingsComponents/SettingsPanel.vue)
- [Social-Trading/Vue-UI/src/components/UploaderComponents/UploadImagePanel.vue](Social-Trading/Vue-UI/src/components/UploaderComponents/UploadImagePanel.vue)
- [Social-Trading/Vue-UI/src/components/WalletComponents/WalletPanel.vue](Social-Trading/Vue-UI/src/components/WalletComponents/WalletPanel.vue)
- [Social-Trading/Vue-UI/src/services/PostService.js](Social-Trading/Vue-UI/src/services/PostService.js)
- [Social-Trading/Vue-UI/src/services/ProfileService.js](Social-Trading/Vue-UI/src/services/ProfileService.js)
- [Social-Trading/Vue-UI/src/services/SocialService.js](Social-Trading/Vue-UI/src/services/SocialService.js)
- [Social-Trading/Vue-UI/src/store/index.js](Social-Trading/Vue-UI/src/store/index.js)
- [Social-Trading/Vue-UI/src/views/SocialTradingView.vue](Social-Trading/Vue-UI/src/views/SocialTradingView.vue)
- [Social-Trading/Vue-UI/utils/EmojiList.js](Social-Trading/Vue-UI/utils/EmojiList.js)
- [Social-Trading/Vue-UI/utils/EmojiReactions.js](Social-Trading/Vue-UI/utils/EmojiReactions.js)

</details>



Trading Signals in Superalgos provide a mechanism for transmitting trading-related information across the platform's peer-to-peer network. They enable algorithmic trading bots to broadcast market insights, trading decisions, and strategy triggers, which can then be consumed by other bots or displayed in the Social Trading interface. This system forms the foundation for social trading capabilities, allowing participants to share and follow trading strategies across the network.

For information about how trading signals are incorporated into the broader Social Trading functionality, see [Social Trading](#4.2).

## System Architecture

The Trading Signals system operates as a bridge between trading bots, the P2P network, and social trading functionality. Let's examine its architecture:

### High-Level Trading Signals Architecture

```mermaid
graph TB
    subgraph "Trading Bot"
        TS["TradingSystem"]
        TSt["TradingStages"]
        OTS["OutgoingTradingSignals"]
        OCS["OutgoingCandleSignals"]
    end
    
    subgraph "P2P Network"
        P2PS["P2PNetworkStart"]
        HNC["HttpNetworkClient"]
        HI["HttpInterface"]
    end
    
    subgraph "Network Services"
        TSNS["TradingSignalsNetworkService"]
        SGNS["SocialGraphNetworkService"]
    end
    
    subgraph "Signal Reception"
        ITS["IncomingTradingSignals"]
        ICS["IncomingCandleSignals"]
        OS["OpenStorage"]
    end
    
    subgraph "Social Trading"
        SG["SocialGraph"]
        UI["VueUI Components"]
    end
    
    TS -- "1. Evaluates conditions" --> TSt
    TSt -- "2. Triggers events" --> OTS
    OTS -- "3. Creates signals" --> OCS
    OCS -- "4. Persists signals" --> OS
    OCS -- "5. Broadcasts file key" --> P2PS
    
    P2PS -- "6. Sends via" --> HNC
    HNC -- "7. Transmits to" --> HI
    HI -- "8. Routes to" --> TSNS
    
    TSNS -- "9. Distributes to" --> ICS
    TSNS -- "10. Notifies" --> SGNS
    
    ICS -- "11. Retrieves from" --> OS
    ICS -- "12. Provides to" --> ITS
    ITS -- "13. Used by" --> TS
    
    SGNS -- "14. Updates" --> SG
    SG -- "15. Displayed in" --> UI
```

Sources:
- [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js](Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js)
- [Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js](Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js)
- [Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js](Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js)
- [Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js](Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js)
- [Projects/Network/SA/Modules/P2PNetworkStart.js](Projects/Network/SA/Modules/P2PNetworkStart.js)

### Core Components and Responsibilities

| Component | Responsibility |
|-----------|----------------|
| OutgoingTradingSignals | Creates and formats trading signals with relevant information about trading events |
| OutgoingCandleSignals | Accumulates signals until a candle is processed, then saves them to storage |
| IncomingTradingSignals | Retrieves signals for specified nodes and provides them to the trading system |
| IncomingCandleSignals | Processes received signal file keys and organizes signals by candle |
| P2PNetworkStart | Manages connections to peer nodes and distributes messages |
| HttpNetworkClient | Sends HTTP requests to network nodes |
| HttpInterface | Processes incoming HTTP requests at network nodes |

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:28-29](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:28-29)
- [Projects/Network/SA/Modules/HttpNetworkClient.js](Projects/Network/SA/Modules/HttpNetworkClient.js)
- [Projects/Network/NT/Modules/HttpInterface.js](Projects/Network/NT/Modules/HttpInterface.js)

## Signal Generation and Broadcasting

### Signal Creation Process

Trading signals are generated during the execution of trading strategies. The process begins within the `TradingStages` module, which handles the different stages of a trading operation:

1. Trigger Stage: When conditions for entering a strategy are met
2. Open Stage: When a position is being opened
3. Manage Stage: During position management (e.g., stop-loss or take-profit adjustments)
4. Close Stage: When a position is being closed

When significant events occur in any of these stages, the system can broadcast trading signals to inform other participants or bots.

```mermaid
sequenceDiagram
    participant TS as TradingSystem
    participant TSt as TradingStages
    participant OTS as OutgoingTradingSignals
    participant OCS as OutgoingCandleSignals
    participant OS as OpenStorage
    participant P2P as P2PNetwork

    TS->>TSt: Evaluate trading conditions
    
    alt Trigger Stage Event
        TSt->>OTS: broadcastSignal(triggerStage.triggerOn)
    else Open Stage Event
        TSt->>OTS: broadcastSignal(executionNode)
    else Manage Stage Event
        TSt->>OTS: broadcastSignal(phase)
    else Close Stage Event
        TSt->>OTS: broadcastSignal(executionNode)
    end
    
    OTS->>OCS: Send signal to OutgoingCandleSignals
    
    Note over OCS: Accumulate signals
    
    alt Is Candle Signal
        OCS->>OS: persistSignal(candleSignals)
        OS-->>OCS: Return fileKey
        OCS->>P2P: broadcastFileKey(fileKey)
    end
```

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:175-236](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:175-236)
- [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js:21-97](Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js:21-97)
- [Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js:21-44](Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js:21-44)

### Signal Structure

Trading signals have a structured format that includes essential information about the source, context, and content of the signal:

```
{
    tradingSignal: {
        uniqueId: <generated-uuid>,
        timestamp: <current-time>,
        source: {
            tradingSystem: {
                node: {
                    type: <node-type>,
                    formula: {
                        value: <formula-value>
                    },
                    context: <context-data>,
                    candle: {
                        begin: <candle-begin-time>,
                        end: <candle-end-time>,
                        open: <opening-price>,
                        close: <closing-price>,
                        min: <lowest-price>,
                        max: <highest-price>
                    }
                }
            }
        },
        signalDefinition: {
            id: <definition-id>,
            type: <definition-type>
        }
    }
}
```

Sources:
- [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js:55-84](Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js:55-84)

## P2P Network Transport

Trading signals are distributed across the platform through a peer-to-peer network. This architecture ensures that signals can reach all interested participants without relying on a central server.

### Signal Transmission Flow

```mermaid
graph LR
    subgraph "Signal Sender"
        OTS["OutgoingTradingSignals"]
        OCS["OutgoingCandleSignals"]
        OS1["OpenStorageClient"]
    end
    
    subgraph "P2P Network"
        P2PS["P2PNetworkStart"]
        HNC["HttpNetworkClient"]
        HI["HttpInterface"]
        TSNS["TradingSignalsNetworkService"]
    end
    
    subgraph "Signal Receiver"
        ICS["IncomingCandleSignals"]
        ITS["IncomingTradingSignals"]
        OS2["OpenStorageClient"]
    end
    
    OTS -- "1. Send signal" --> OCS
    OCS -- "2. Persist signals" --> OS1
    OS1 -- "3. Return fileKey" --> OCS
    
    OCS -- "4. Send fileKey" --> P2PS
    P2PS -- "5. Route via" --> HNC
    HNC -- "6. HTTP POST" --> HI
    HI -- "7. Forward to" --> TSNS
    
    TSNS -- "8. Notify" --> ICS
    ICS -- "9. Request signals" --> OS2
    OS2 -- "10. Return signals" --> ICS
    ICS -- "11. Provide signals" --> ITS
```

Sources:
- [Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js:46-70](Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js:46-70)
- [Projects/Network/SA/Modules/P2PNetworkStart.js:167-248](Projects/Network/SA/Modules/P2PNetworkStart.js:167-248)
- [Projects/Network/SA/Modules/HttpNetworkClient.js:45-78](Projects/Network/SA/Modules/HttpNetworkClient.js:45-78)
- [Projects/Network/NT/Modules/HttpInterface.js:118-133](Projects/Network/NT/Modules/HttpInterface.js:118-133)

### Network Protocol Details

When a trading signal is ready to be distributed:

1. The signal data is persisted to Open Storage (a distributed file system)
2. A message containing the file key is sent to the P2P network
3. The message is routed to the appropriate network service
4. Receivers are notified about the new signal
5. Receivers retrieve the signal data using the file key

The network communication uses HTTP as the transport protocol, with messages structured as JSON payloads.

Example message format for broadcasting a file key:

```javascript
{
    signalId: <generated-uuid>,
    originSocialTradingBotId: <bot-id>,
    fileKey: <storage-file-key>
}
```

Sources:
- [Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js:52-56](Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js:52-56)
- [Projects/Network/NT/Modules/HttpInterface.js:118-133](Projects/Network/NT/Modules/HttpInterface.js:118-133)

## Signal Reception and Processing

When trading signals are received, they must be processed and made available to the trading system. This is handled by the IncomingCandleSignals and IncomingTradingSignals modules.

### Signal Reception Flow

```mermaid
sequenceDiagram
    participant P2P as P2P Network
    participant ICS as IncomingCandleSignals
    participant OS as OpenStorage
    participant ITS as IncomingTradingSignals
    participant TS as TradingSystem

    P2P->>ICS: signalReceived(signalMessage)
    ICS->>OS: loadSignalFile(signalMessage.fileKey)
    OS-->>ICS: Return fileContent
    
    loop For each signal
        ICS->>ICS: Process and organize by candle and definition
    end
    
    TS->>ITS: getAllSignals(node)
    ITS->>ICS: getSignals(candle, signalDefinitionId)
    ICS-->>ITS: Return signals
    ITS-->>TS: Return all signals
    
    TS->>TS: Evaluate conditions using signals
```

Sources:
- [Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js:28-56](Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js:28-56)
- [Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js:20-63](Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js:20-63)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:250-265](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:250-265)

### Signal Organization

Received signals are organized in the following manner:

1. By candle time period (begin and end timestamps)
2. By signal definition ID
3. By originator (social persona or trading bot)

This organization allows trading bots to efficiently retrieve and use relevant signals based on their current trading context.

Sources:
- [Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js:62-70](Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js:62-70)
- [Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js:116-128](Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js:116-128)

## Integration with Trading Stages

Trading signals are tightly integrated with the various stages of the trading process. They can be used to trigger strategy entry, manage positions, and coordinate exit strategies.

### Trading Stage Signal Integration

```mermaid
graph TD
    subgraph "Trading System"
        TS["TradingSystem"]
        Cond["Conditions"]
        Form["Formulas"]
    end
    
    subgraph "Trading Stages"
        TS1["Trigger Stage"]
        TS2["Open Stage"]
        TS3["Manage Stage"]
        TS4["Close Stage"]
    end
    
    subgraph "Signal Handling"
        OTS["OutgoingTradingSignals"]
        ITS["IncomingTradingSignals"]
        SigDef["Signal Definitions"]
        SigRef["Signal References"]
    end
    
    TS --> TS1
    TS --> TS2
    TS --> TS3
    TS --> TS4
    
    TS1 -- "Evaluates" --> Cond
    TS2 -- "Evaluates" --> Cond
    TS3 -- "Evaluates" --> Cond
    TS4 -- "Evaluates" --> Cond
    
    Cond -- "May use" --> Form
    ITS -- "Provides data to" --> Cond
    
    TS1 -- "Broadcasts via" --> OTS
    TS2 -- "Broadcasts via" --> OTS
    TS3 -- "Broadcasts via" --> OTS
    TS4 -- "Broadcasts via" --> OTS
    
    SigDef -- "Referenced by" --> SigRef
    SigRef -- "Used for sending" --> OTS
    SigRef -- "Used for receiving" --> ITS
```

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:115-302](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:115-302)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:60-90](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:60-90)

### Example Scenarios

1. **Trigger Stage Signals**:
   - A trading bot broadcasts a signal when market conditions meet entry criteria
   - Other bots receive this signal and may use it to enter similar positions

2. **Manage Stage Signals**:
   - When a stop-loss or take-profit level is adjusted, a signal is broadcast
   - Followers can automatically adjust their risk management settings

3. **Close Stage Signals**:
   - When a position is closed, a signal is broadcast with results
   - This information can be used by other bots or displayed to users

Sources:
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:175-176](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:175-176)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:231-232](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:231-232)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:279-280](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:279-280)

## Social Trading Integration

Trading signals form the foundation for social trading features in Superalgos. They allow trading strategies and decisions to be shared across users in the platform.

### Social Trading Signal Flow

```mermaid
graph TD
    subgraph "Trading Bot"
        TB["Trading Bot"]
        OTS["OutgoingTradingSignals"]
    end
    
    subgraph "P2P Network"
        P2P["P2P Network"]
        TSNS["Trading Signals Network Service"]
        SGNS["Social Graph Network Service"]
    end
    
    subgraph "Social Trading App"
        SGSC["SocialGraphNetworkServiceClient"]
        P2PNI["P2PNetworkInterface"]
        UI["Vue UI Components"]
    end
    
    TB -- "1. Generates signals" --> OTS
    OTS -- "2. Sends to" --> P2P
    P2P -- "3. Routes to" --> TSNS
    TSNS -- "4. Notifies" --> SGNS
    
    SGNS -- "5. Distributes events" --> P2PNI
    P2PNI -- "6. Processes events" --> SGSC
    SGSC -- "7. Updates UI data" --> UI
    
    UI -- "8. Displays to user" --> User((User))
    User -- "9. Interacts with" --> UI
    UI -- "10. Creates events" --> SGSC
    SGSC -- "11. Sends events" --> P2P
```

Sources:
- [Social-Trading/Vue-UI/src/views/SocialTradingView.vue](Social-Trading/Vue-UI/src/views/SocialTradingView.vue)
- [Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js:62-130](Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js:62-130)
- [Social-Trading/SA/Modules/P2PNetworkInterface.js](Social-Trading/SA/Modules/P2PNetworkInterface.js)

### UI Components Displaying Trading Signals

In the Social Trading Vue UI, several components interact with trading signals:

1. **PostList and PostComponent**: Display posts which may include trading signals
2. **PostButtonBar**: Provides interaction options for reacting to signals
3. **FollowPanel**: Allows users to follow traders who broadcast signals
4. **PostComments**: Enables discussions about trading signals

These components enable users to view, react to, and interact with trading signals in a social media-like interface.

Sources:
- [Social-Trading/Vue-UI/src/components/PostComponents/PostList.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostList.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostButtonBar.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostButtonBar.vue)
- [Social-Trading/Vue-UI/src/components/FollowComponents/FollowPanel.vue](Social-Trading/Vue-UI/src/components/FollowComponents/FollowPanel.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostComments.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostComments.vue)

## Conclusion

The Trading Signals system in Superalgos provides a powerful mechanism for distributing trading information across the platform. By leveraging a P2P network architecture and integrating with the trading system, it enables:

1. Broadcasting trading decisions and insights
2. Coordination between multiple trading bots
3. Social trading functionality
4. Community-based trading strategies

This system forms a core pillar of Superalgos' collaborative trading ecosystem, allowing traders to share knowledge and automate strategy-following in a decentralized manner.

---

# Page: Bitcoin Factory

# Bitcoin Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Bitcoin-Factory/ArmDockerBuild/Dockerfile](Bitcoin-Factory/ArmDockerBuild/Dockerfile)
- [Bitcoin-Factory/DockerBuild/Dockerfile](Bitcoin-Factory/DockerBuild/Dockerfile)
- [Bitcoin-Factory/DockerBuild/requirements.txt](Bitcoin-Factory/DockerBuild/requirements.txt)
- [Bitcoin-Factory/Forecast-Client/README.md](Bitcoin-Factory/Forecast-Client/README.md)
- [Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_LSTM_Forecasting.ipynb](Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_LSTM_Forecasting.ipynb)
- [Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_LSTM_Forecasting.py](Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_LSTM_Forecasting.py)
- [Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_RL.py](Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_RL.py)
- [Bitcoin-Factory/README.md](Bitcoin-Factory/README.md)
- [Bitcoin-Factory/ReadMeReinforcementLearning.md](Bitcoin-Factory/ReadMeReinforcementLearning.md)
- [Bitcoin-Factory/Test-Client/README.md](Bitcoin-Factory/Test-Client/README.md)
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_LSTM.ipynb](Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_LSTM.ipynb)
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_LSTM.py](Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_LSTM.py)
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_RL.ipynb](Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_RL.ipynb)
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_RL.py](Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_RL.py)
- [Bitcoin-Factory/docs/BTC_test.png](Bitcoin-Factory/docs/BTC_test.png)
- [Bitcoin-Factory/docs/BTC_train.png](Bitcoin-Factory/docs/BTC_train.png)
- [Bitcoin-Factory/docs/BTC_validate.png](Bitcoin-Factory/docs/BTC_validate.png)
- [Projects/Bitcoin-Factory/NT/Modules/ClientInterface.js](Projects/Bitcoin-Factory/NT/Modules/ClientInterface.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Forecast-Client/ForecastClient.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Forecast-Client/ForecastClient.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Client/TestClient.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Client/TestClient.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/DataBridge.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/DataBridge.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/ForecastCasesManager.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/ForecastCasesManager.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/ForecastClientsManager.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/ForecastClientsManager.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestCasesManager.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestCasesManager.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestClientsManager.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestClientsManager.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestServer.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestServer.js)
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/logForecastCases.js](Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/logForecastCases.js)
- [Projects/Bitcoin-Factory/TS/Utilities/Miscellaneous.js](Projects/Bitcoin-Factory/TS/Utilities/Miscellaneous.js)
- [Projects/Foundations/SA/Globals/TimeConstants.js](Projects/Foundations/SA/Globals/TimeConstants.js)

</details>



## Purpose and Scope

Bitcoin Factory is a distributed machine learning system within the Superalgos ecosystem designed to crowd-source the testing and optimization of machine learning models for cryptocurrency price prediction. It coordinates test servers, test clients, and forecast clients through a P2P network to discover the most effective models for predicting future cryptocurrency prices. This document details the architecture, components, and workflows of the Bitcoin Factory system.

For information about using the Bitcoin Factory components, see the README files in the respective directories. For information about the broader Superalgos platform that Bitcoin Factory integrates with, see the Platform Architecture section [Platform Architecture](#2).

## System Overview

Bitcoin Factory employs a distributed architecture where multiple clients contribute computing power to test machine learning models with different parameters. The best-performing models are used to generate price forecasts which can be incorporated into trading strategies.

```mermaid
flowchart TD
    subgraph "Network Infrastructure"
        NNode["Network Node"]
        ML["Machine Learning Network Service"]
    end

    subgraph "Test Server"
        TestServer["Test Server"]
        TCM["Test Cases Manager"]
        FCM["Forecast Cases Manager"]
        DB["Data Bridge"]
    end

    subgraph "Clients"
        TClient["Test Client"]
        FClient["Forecast Client"]
    end

    subgraph "Machine Learning"
        Docker["TensorFlow Docker Container"]
        LSTM["LSTM Models"]
        RL["Reinforcement Learning Models"]
    end

    NNode --> ML
    ML <--> TestServer
    
    TestServer --> TCM
    TestServer --> FCM
    TestServer --> DB
    
    TClient <--> ML
    FClient <--> ML
    
    TClient --> Docker
    FClient --> Docker
    
    Docker --> LSTM
    Docker --> RL
```

Sources: 
- [Bitcoin-Factory/README.md]()
- [Projects/Bitcoin-Factory/NT/Modules/ClientInterface.js]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestServer.js]()

## Core Components

### Machine Learning Network Service

The Machine Learning Network Service handles communication between various components of the Bitcoin Factory system using a P2P network.

```mermaid
sequenceDiagram
    participant TestClient as "Test Client"
    participant NetworkNode as "P2P Network Node"
    participant TestServer as "Test Server"
    participant ForecastClient as "Forecast Client"
    
    TestClient->>NetworkNode: Request Test Case
    NetworkNode->>TestServer: Forward Request
    TestServer->>NetworkNode: Assign Test Case
    NetworkNode->>TestClient: Deliver Test Case
    
    TestClient->>TestClient: Execute ML Model
    
    TestClient->>NetworkNode: Submit Test Results
    NetworkNode->>TestServer: Process Results
    
    TestServer->>TestServer: Identify Best Models
    
    ForecastClient->>NetworkNode: Request Forecast Case
    NetworkNode->>TestServer: Forward Request
    TestServer->>NetworkNode: Provide Forecast Case
    NetworkNode->>ForecastClient: Deliver Forecast Case
    
    ForecastClient->>ForecastClient: Generate Forecast
    
    ForecastClient->>NetworkNode: Submit Forecast
    NetworkNode->>TestServer: Distribute Forecast
    TestServer->>NetworkNode: Send Best Forecasts
    NetworkNode->>TestClient: Deliver Forecasts
```

Sources:
- [Projects/Bitcoin-Factory/NT/Modules/ClientInterface.js]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestServer.js:61-193]()

### Test Server

The Test Server is the central coordinator of the Bitcoin Factory system. It manages test cases, distributes them to clients, collects and evaluates results, and maintains the best performing models for each cryptocurrency and timeframe.

Key components of the Test Server include:

1. **TestCasesManager**: Generates and manages test cases with different parameter combinations
2. **ForecastCasesManager**: Keeps track of the best models for forecasting
3. **DataBridge**: Interfaces with Superalgos to retrieve indicator data for model training

```mermaid
classDiagram
    class TestServer {
        +initialize()
        +start()
        +finalize()
    }
    
    class TestCasesManager {
        +testCasesArray[]
        +testCasesMap
        +getNextTestCase()
        +setTestCaseResults()
    }
    
    class ForecastCasesManager {
        +forecastCasesArray[]
        +forecastCasesMap
        +getNextForecastCase()
        +setForecastCaseResults()
        +addToforecastCases()
    }
    
    class DataBridge {
        +updateDatasetFiles()
        +getFiles()
    }
    
    TestServer --> TestCasesManager
    TestServer --> ForecastCasesManager
    TestServer --> DataBridge
```

Sources:
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestServer.js]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestCasesManager.js]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/ForecastCasesManager.js]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/DataBridge.js]()

### Test Client

The Test Client requests test cases from the Test Server, processes them using Docker containers with TensorFlow, and reports the results back to the server. It receives back the best crowd-sourced forecasts.

```mermaid
flowchart LR
    subgraph TestClient["Test Client"]
        GetCase["Get Next Test Case"]
        WriteFiles["Write Parameter & Time-Series Files"]
        RunDocker["Run Docker Container"]
        GetResults["Get Test Results"]
        SendResults["Send Results to Server"]
        ReceiveForecasts["Receive Best Forecasts"]
    end
    
    subgraph DockerContainer["Docker Container"]
        LoadFiles["Load CSV Files"]
        BuildModel["Build ML Model"]
        TrainModel["Train Model"]
        EvaluateModel["Evaluate Model"]
        ReturnMetrics["Return Error Metrics"]
    end
    
    GetCase --> WriteFiles
    WriteFiles --> RunDocker
    RunDocker --> DockerContainer
    
    LoadFiles --> BuildModel
    BuildModel --> TrainModel
    TrainModel --> EvaluateModel
    EvaluateModel --> ReturnMetrics
    
    DockerContainer --> GetResults
    GetResults --> SendResults
    SendResults --> ReceiveForecasts
```

Sources:
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Client/TestClient.js]()
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_LSTM.py]()
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_RL.py]()

### Forecast Client

The Forecast Client obtains the best performing model parameters from the Test Server, generates forecasts for future price movements, and distributes these forecasts through the network.

```mermaid
flowchart TD
    GetCase["Get Forecast Case"] --> LoadParams["Load Model Parameters"]
    LoadParams --> BuildModel["Build or Load Model"]
    BuildModel --> GenerateForecast["Generate Forecast"]
    GenerateForecast --> PublishResult["Publish Result to Server"]
```

Sources:
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Forecast-Client/ForecastClient.js]()
- [Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_LSTM_Forecasting.py]()
- [Bitcoin-Factory/Forecast-Client/notebooks/Bitcoin_Factory_RL.py]()

## Test Case Processing Flow

The following diagram illustrates the complete flow of test cases from creation to result evaluation:

```mermaid
flowchart TD
    subgraph TestServer["Test Server"]
        Create["Create Test Cases"]
        Store["Store Test Cases"]
        Assign["Assign Test Case"]
        Process["Process Test Results"]
        Evaluate["Evaluate For Best Model"]
        UpdateBest["Update Best Models List"]
    end
    
    subgraph TestClient["Test Client"]
        Request["Request Test Case"]
        Receive["Receive Test Case"]
        Process["Process Test Case"]
        Execute["Execute ML Model"]
        Report["Report Results"]
    end
    
    subgraph DockerML["Docker ML Environment"]
        LoadData["Load Data"]
        TrainModel["Train Model"]
        Test["Test Model"]
        CalcError["Calculate Error Metrics"]
    end
    
    Create --> Store
    
    Request --> Assign
    Assign --> Receive
    Receive --> Process
    Process --> Execute
    
    Execute --> DockerML
    
    LoadData --> TrainModel
    TrainModel --> Test
    Test --> CalcError
    
    DockerML --> Report
    Report --> Process
    Process --> Evaluate
    Evaluate --> UpdateBest
```

Sources:
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Client/TestClient.js:118-146]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestCasesManager.js:288-367]()
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_LSTM.py]()

## Machine Learning Models

Bitcoin Factory implements two primary types of machine learning models:

### LSTM Model for Price Prediction

The LSTM (Long Short-Term Memory) models are used to predict future candle values (max, min, close) based on historical data. 

```mermaid
flowchart TD
    TimeSeriesData["Time Series Data"] --> Preprocess["Preprocess Data"]
    Preprocess --> CreateSupervised["Create Supervised Learning Format"]
    CreateSupervised --> Split["Split Train/Test"]
    Split --> BuildLSTM["Build LSTM Model"]
    BuildLSTM --> Train["Train Model"]
    Train --> Evaluate["Evaluate Model"]
    Evaluate --> CalculateRMSE["Calculate RMSE"]
```

Sources:
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_LSTM.py:44-100]()
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_LSTM.py:315-346]()

### Reinforcement Learning Model for Trading Strategies

The Reinforcement Learning models are used to develop trading strategies by training agents to make optimal buy/sell decisions.

```mermaid
flowchart TD
    MarketData["Market Data"] --> Env["Create Trading Environment"]
    Env --> Agent["Create RL Agent"]
    Agent --> Train["Train Agent"]
    Train --> Evaluate["Evaluate Performance"]
    Evaluate --> ActionGen["Generate Trading Actions"]
```

Sources:
- [Bitcoin-Factory/Test-Client/notebooks/Bitcoin_Factory_RL.py:308-330]()
- [Bitcoin-Factory/ReadMeReinforcementLearning.md]()

## Data Structures

### Test Case Structure

Each test case contains parameters for the machine learning model, input data, and tracking information:

| Field | Description |
|-------|-------------|
| id | Unique identifier for the test case |
| mainAsset | Primary cryptocurrency being tested (e.g., BTC) |
| mainTimeFrame | Timeframe for analysis (e.g., 01-hs, 24-hs) |
| parameters | Configuration parameters for the ML model |
| parametersHash | Hash of parameters for quick lookup |
| status | Current status (Never Tested, Being Tested, Tested) |
| assignedTo | Client instance currently processing the case |
| assignedTimestamp | When the case was assigned |
| timeSeriesFileName | Filename for the time series data |
| parametersFileName | Filename for the parameters data |

Sources:
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestCasesManager.js:164-171]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestCasesManager.js:341-356]()

### Forecast Case Structure

Forecast cases represent the best models for prediction:

| Field | Description |
|-------|-------------|
| id | Unique identifier (same as test case ID) |
| caseIndex | Index in the forecast cases array |
| testServer | Server that processed the original test case |
| mainAsset | Primary cryptocurrency |
| mainTimeFrame | Timeframe for analysis |
| percentageErrorRMSE | Error percentage for LSTM models |
| ratio_validate | Performance ratio for RL models |
| parameters | Model parameters |
| predictions | Generated predictions |
| status | Current status |

Sources:
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/ForecastCasesManager.js:136-158]()

## Network Communication Protocol

The Bitcoin Factory network communication uses a message-based protocol:

```mermaid
sequenceDiagram
    participant Client
    participant P2PNetwork
    participant Server
    
    Client->>P2PNetwork: Send Message Header
    Note over Client,P2PNetwork: {requestType, networkService, queryMessage}
    
    P2PNetwork->>Server: Forward Query Message
    Note over P2PNetwork,Server: {messageId, sender, instance, message}
    
    Server->>Server: Process Request
    
    Server->>P2PNetwork: Send Response
    P2PNetwork->>Client: Deliver Response
```

Message types include:
- Get Next Test Case
- Set Test Case Results
- Get Next Forecast Case
- Get This Forecast Case
- Set Forecast Case Results
- Get All Forecast Cases

Sources:
- [Projects/Bitcoin-Factory/NT/Modules/ClientInterface.js:38-181]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Client/TestClient.js:118-226]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Forecast-Client/ForecastClient.js:226-293]()

## Integration with Superalgos

Bitcoin Factory integrates with the Superalgos platform to provide forecasting data for trading algorithms:

```mermaid
flowchart LR
    BF["Bitcoin Factory"] --> |"Send Forecasts"| Superalgos
    Superalgos --> |"Trading Execution"| Exchange
    Superalgos --> |"Indicator Data"| BF
```

Sources:
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Client/TestClient.js:95-116]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/ForecastCasesManager.js:313-334]()

## Configuration and Setup

To operate Bitcoin Factory, users need to set up:

1. **Test Server**: Configured with parameters for test case generation
2. **Test Client**: Connects to Test Server and runs Docker for ML execution
3. **Forecast Client**: Connects to Test Server and generates forecasts
4. **Docker Environment**: Contains TensorFlow and other ML dependencies

Each component has specific configuration requirements detailed in their respective README files.

Sources:
- [Bitcoin-Factory/Test-Client/README.md]()
- [Bitcoin-Factory/Forecast-Client/README.md]()
- [Bitcoin-Factory/DockerBuild/Dockerfile]()
- [Bitcoin-Factory/DockerBuild/requirements.txt]()

## Error Handling and Maintenance

The system includes several mechanisms for error handling and maintenance:

1. **Request Timeout**: Requests that don't receive responses are retried
2. **Expired Test Cases**: Test cases not completed within a timeframe are reassigned
3. **Memory Management**: Regular cleanup of cached data
4. **Message Validation**: Validation of incoming and outgoing messages

```mermaid
flowchart TD
    Error["Error Detection"] --> Retry["Retry Logic"]
    Retry -->|"Success"| Continue["Continue Processing"]
    Retry -->|"Failure"| Backoff["Exponential Backoff"]
    
    Maintenance["Maintenance Cycle"] --> CleanMemory["Clean Memory"]
    Maintenance --> ReassignCases["Reassign Stalled Cases"]
    Maintenance --> UpdateStats["Update Statistics"]
```

Sources:
- [Projects/Bitcoin-Factory/NT/Modules/ClientInterface.js:25-60]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestCasesManager.js:318-325]()

## Performance Metrics

Bitcoin Factory evaluates models based on different metrics:

1. **LSTM Models**: RMSE (Root Mean Square Error) percentage
2. **RL Models**: Ratio of ending net worth to beginning net worth

Lower RMSE percentages and higher ratios indicate better performance.

Sources:
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/TestCasesManager.js:401-414]()
- [Projects/Bitcoin-Factory/TS/Bot-Modules/Test-Server/ForecastCasesManager.js:309-310]()

## Conclusion

Bitcoin Factory represents a distributed approach to developing and optimizing machine learning models for cryptocurrency price prediction and trading strategy development. By leveraging crowd-sourced computing power, it continuously tests and improves models, providing increasingly accurate forecasts over time.

The system's modular architecture allows for flexibility in deployment and scaling, while its integration with the broader Superalgos platform enables direct application of forecasts to automated trading strategies.

Sources:
- [Bitcoin-Factory/README.md:1-67]()

---

# Page: Governance and Token System

# Governance and Token System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Projects/Foundations/Schemas/Docs-Topics/H/How/How-to-Automate-Actions-at-The-Design-Space/how-to-automate-actions-at-the-design-space-006-automating-actions-using-function-libraries.json](Projects/Foundations/Schemas/Docs-Topics/H/How/How-to-Automate-Actions-at-The-Design-Space/how-to-automate-actions-at-the-design-space-006-automating-actions-using-function-libraries.json)
- [Projects/Foundations/UI/Utilities/Folders.js](Projects/Foundations/UI/Utilities/Folders.js)
- [Projects/Governance/Schemas/App-Schema/liquidity-program.json](Projects/Governance/Schemas/App-Schema/liquidity-program.json)
- [Projects/Governance/UI/Function-Libraries/AirdropProgram.js](Projects/Governance/UI/Function-Libraries/AirdropProgram.js)
- [Projects/Governance/UI/Function-Libraries/ClaimsProgram.js](Projects/Governance/UI/Function-Libraries/ClaimsProgram.js)
- [Projects/Governance/UI/Function-Libraries/ComputingProgram.js](Projects/Governance/UI/Function-Libraries/ComputingProgram.js)
- [Projects/Governance/UI/Function-Libraries/DelegationProgram.js](Projects/Governance/UI/Function-Libraries/DelegationProgram.js)
- [Projects/Governance/UI/Function-Libraries/DistributionProcess.js](Projects/Governance/UI/Function-Libraries/DistributionProcess.js)
- [Projects/Governance/UI/Function-Libraries/GithubProgram.js](Projects/Governance/UI/Function-Libraries/GithubProgram.js)
- [Projects/Governance/UI/Function-Libraries/LiquidityProgram.js](Projects/Governance/UI/Function-Libraries/LiquidityProgram.js)
- [Projects/Governance/UI/Function-Libraries/StakingProgram.js](Projects/Governance/UI/Function-Libraries/StakingProgram.js)
- [Projects/Governance/UI/Function-Libraries/TokenMining.js](Projects/Governance/UI/Function-Libraries/TokenMining.js)
- [Projects/Governance/UI/Function-Libraries/TokenPower.js](Projects/Governance/UI/Function-Libraries/TokenPower.js)
- [Projects/Governance/UI/Function-Libraries/Tokens.js](Projects/Governance/UI/Function-Libraries/Tokens.js)
- [Projects/Governance/UI/Function-Libraries/VotingProgram.js](Projects/Governance/UI/Function-Libraries/VotingProgram.js)
- [Projects/Governance/UI/Spaces/Reports-Space/Liquidity.js](Projects/Governance/UI/Spaces/Reports-Space/Liquidity.js)
- [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js](Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js)
- [Projects/Governance/UI/Utilities/BonusProgram.js](Projects/Governance/UI/Utilities/BonusProgram.js)
- [Projects/Governance/UI/Utilities/Chains.js](Projects/Governance/UI/Utilities/Chains.js)
- [Projects/Governance/UI/Utilities/DecendentProgram.js](Projects/Governance/UI/Utilities/DecendentProgram.js)
- [Projects/Governance/UI/Utilities/Validations.js](Projects/Governance/UI/Utilities/Validations.js)
- [Projects/Visual-Scripting/UI/Utilities/NodeChildren.js](Projects/Visual-Scripting/UI/Utilities/NodeChildren.js)

</details>



The Governance and Token System manages user profiles, token distribution, voting mechanisms, and claim processes within the Superalgos platform. It enables community-driven decision making and rewards contributors through various incentive programs. This document explains how tokens are tracked, calculated, distributed, and used for governance purposes.

This page focuses specifically on the internal workings of the governance mechanism and token distribution system. For information about specific programs like Staking or Voting, see their respective wiki pages.

## System Architecture

The Governance and Token System operates through a coordinated series of components that work together to manage the tokenomic ecosystem within Superalgos.

```mermaid
graph TD
    subgraph "User Management"
        UserProfileSpace["User Profile Space"]
        BlockchainBalances["Blockchain Balances"]
        ReputationSystem["Reputation System"]
    end
    
    subgraph "Token Distribution"
        DistributionProcess["Distribution Process"]
        TokenPower["Token Power Calculation"]
        TokenMining["Token Mining"]
        BonusPrograms["Bonus Programs"]
    end
    
    subgraph "Governance Programs"
        VotingProgram["Voting Program"]
        ClaimsProgram["Claims Program"]
        DelegationProgram["Delegation Program"]
        StakingProgram["Staking Program"]
        GithubProgram["Github Program"]
        ComputingProgram["Computing Program"]
        LiquidityProgram["Liquidity Program"]
        AirdropProgram["Airdrop Program"]
    end

    UserProfileSpace --> BlockchainBalances
    UserProfileSpace --> ReputationSystem
    UserProfileSpace --> DistributionProcess

    DistributionProcess --> TokenPower
    DistributionProcess --> TokenMining
    DistributionProcess --> VotingProgram
    DistributionProcess --> ClaimsProgram
    DistributionProcess --> DelegationProgram
    DistributionProcess --> StakingProgram
    DistributionProcess --> GithubProgram
    DistributionProcess --> ComputingProgram
    DistributionProcess --> LiquidityProgram
    DistributionProcess --> AirdropProgram
    DistributionProcess --> BonusPrograms
    
    TokenPower --> VotingProgram
    TokenPower --> ClaimsProgram
    TokenPower --> DelegationProgram
    TokenPower --> StakingProgram
```

Sources:
- Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js
- Projects/Governance/UI/Function-Libraries/DistributionProcess.js

### User Profile Space

The User Profile Space serves as the foundation of the governance system. It manages user profiles, their blockchain accounts, token balances, and reputation. This component is responsible for:

1. Loading blockchain account balances from multiple chains
2. Retrieving reputation data from transaction history
3. Tracking Github engagement (stars, watches, forks)
4. Retrieving Bitcoin Factory execution data
5. Arranging user profiles in the workspace

```mermaid
flowchart TD
    subgraph "User Profile Space"
        initialize["initialize()"]
        getRewardedTimeRange["getRewardedTimeRange()"]
        physics["physics()"]
        
        subgraph "Blockchain Data"
            getBlockchainAccount["getBlockchainAccount()"]
            getBlockchainTokens["getBlockchainTokens()"]
            getLiquidityTokenBalance["getLiquidityTokenBalance()"]
        end
        
        subgraph "GitHub Data"
            requestStars["requestStars()"]
            requestWatchers["requestWatchers()"] 
            requestForks["requestForks()"]
        end
        
        subgraph "Reputation Data"
            getTreasuryAccountTransactions["getTreasuryAccountTransactions()"]
            getExecutedTestCases["getExecutedTestCases()"]
        end
    end
    
    initialize --> getRewardedTimeRange
    initialize --> getTreasuryAccountTransactions
    initialize --> getExecutedTestCases
    initialize --> requestStars
    requestStars --> requestWatchers
    requestWatchers --> requestForks
    
    physics --> getBlockchainAccount
    getBlockchainAccount --> getBlockchainTokens
    getBlockchainAccount --> getLiquidityTokenBalance
```

Sources:
- Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:26-458
- Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:459-470

### Distribution Process

The Distribution Process orchestrates the token distribution across all systems. It serves as the central coordinator for all governance programs and functions. The process follows this sequence:

```mermaid
sequenceDiagram
    participant DP as DistributionProcess
    participant TP as TokenPower
    participant DGP as DelegationProgram
    participant VP as VotingProgram
    participant W as Weights
    participant TK as Tokens
    participant CP as ClaimsProgram
    participant TM as TokenMining
    
    DP->>TP: calculateTokenPower(userProfiles)
    DP->>DGP: calculate(pools, userProfiles)
    DP->>TP: calculateDelegatedPower(userProfiles)
    DP->>VP: calculate(pools, features, assets, positions, userProfiles)
    DP->>W: calculate(pools, features, assets, positions)
    DP->>TK: calculate(pools)
    DP->>CP: calculate(features, assets, positions, userProfiles)
    Note over DP: Run other programs (referral, support, influencer, mentorship, staking, etc.)
    DP->>TM: calculate(userProfiles)
```

The distribution process runs repeatedly with a delay interval, continuously updating token calculations to reflect changes in the system.

Sources:
- Projects/Governance/UI/Function-Libraries/DistributionProcess.js:1-163

## Token Power Calculation

Token Power is the fundamental unit that drives the entire governance system. It represents a user's voting weight and influence across all governance programs.

### Token Power Sources

Token Power is primarily derived from:

1. **Blockchain Tokens**: The actual tokens owned by a user on supported blockchains
2. **Delegated Power**: Token power delegated from other users
3. **Reputation**: Earned through various contributions to the ecosystem

```mermaid
graph TD
    subgraph "Token Power Sources"
        BlockchainTokens["Blockchain Tokens"]
        DelegatedTokens["Delegated Tokens"]
        Reputation["Reputation"]
    end
    
    subgraph "Token Power Calculation"
        calculateTokenPower["calculateTokenPower()"]
        calculateDelegatedPower["calculateDelegatedPower()"]
        resetPower["resetPower()"]
        distributeTokenPower["distributeTokenPower()"]
        distributeProfileTokenPower["distributeProfileTokenPower()"]
        distributeProfileDelegatedPower["distributeProfileDelegatedPower()"]
    end
    
    subgraph "Program Power"
        VotingPower["Voting Power"]
        ClaimsPower["Claims Power"]
        DelegationPower["Delegation Power"]
        StakingPower["Staking Power"]
        OtherPower["Other Program Power..."]
    end
    
    BlockchainTokens --> calculateTokenPower
    DelegatedTokens --> calculateDelegatedPower
    Reputation --> VotingPower
    
    calculateTokenPower --> resetPower
    calculateTokenPower --> distributeProfileTokenPower
    distributeProfileTokenPower --> distributeTokenPower
    
    calculateDelegatedPower --> distributeProfileDelegatedPower
    distributeProfileDelegatedPower --> distributeTokenPower
    
    distributeTokenPower --> VotingPower
    distributeTokenPower --> ClaimsPower
    distributeTokenPower --> DelegationPower
    distributeTokenPower --> StakingPower
    distributeTokenPower --> OtherPower
```

The token power calculation system uses a weighted distribution mechanism that allows users to allocate their token power across various programs using either percentage allocations or fixed amounts.

Sources:
- Projects/Governance/UI/Function-Libraries/TokenPower.js:1-368

### Token Power Distribution

Token power distribution follows these steps:

1. Reset all token power values across the system
2. Calculate token power from blockchain balances for each user
3. Run the delegation program to transfer delegated power
4. Recalculate token power including delegated amounts
5. Distribute token power to various programs based on user configuration

The distribution process supports two configuration methods:
- **Percentage-based**: Allocate a percentage of available power to each program
- **Fixed-amount**: Allocate a specific amount of power to each program

| Program Type | Power Calculation | Primary Use |
|--------------|-------------------|-------------|
| Voting Program | Token Power + Reputation | Vote on pools, features, assets, and positions |
| Claims Program | Token Power | Claim rewards from pools and features |
| Delegation Program | Token Power | Delegate power to other users |
| Staking Program | Token Power | Earn rewards for holding tokens |
| Github Program | Fixed + Engagement Multiplier | Reward Github participation |
| Computing Program | Based on test cases executed | Reward computing contributions |
| Liquidity Program | Based on LP tokens | Reward liquidity provision |

Sources:
- Projects/Governance/UI/Function-Libraries/TokenPower.js:10-368
- Projects/Governance/UI/Function-Libraries/DistributionProcess.js:34-50

## Governance Programs

The Governance and Token System includes several specialized programs that handle different aspects of governance and token distribution.

### Voting Program

The Voting Program enables users to influence the direction of the project by allocating votes to various entities. Votes are calculated based on token power plus reputation and can be distributed to:

- Pools
- Features
- Assets
- Positions
- Contribution claims

```mermaid
flowchart TD
    subgraph "Voting Program"
        calculate["calculate()"]
        resetVotes["resetVotes()"]
        distributeProgram["distributeProgram()"]
        distributeProgramPower["distributeProgramPower()"]
        drawVotes["drawVotes()"]
    end
    
    subgraph "Vote Distribution"
        Pools["Pools"]
        Features["Features"]
        Assets["Assets"]
        Positions["Positions"]
        Claims["Contribution Claims"]
    end
    
    calculate --> resetVotes
    calculate --> distributeProgram
    distributeProgram --> distributeProgramPower
    distributeProgramPower --> drawVotes
    
    distributeProgramPower --> Pools
    distributeProgramPower --> Features
    distributeProgramPower --> Assets
    distributeProgramPower --> Positions
    distributeProgramPower --> Claims
```

Voting power can be transferred to other user profiles through the User Profile Vote mechanism, which transfers 10% of the voting power from the voter to the voted user.

Sources:
- Projects/Governance/UI/Function-Libraries/VotingProgram.js:1-560

### Claims Program

The Claims Program allows users to claim rewards from pools, features, assets, and positions. Claims are processed in two stages:

1. **Counting Mode**: Count all claims made on each entity
2. **Distribution Mode**: Calculate each claim's share based on votes and claim power

The claim power is the minimum of:
- The user's assigned token power
- The votes received from other users
- The maximum share of tokens the user wants to claim (if defined)

```mermaid
flowchart TD
    subgraph "Claims Program"
        calculate["calculate()"]
        resetClaims["resetClaims()"]
        resetProgram["resetProgram()"]
        distributeProgram["distributeProgram()"]
        distributeProgramPower["distributeProgramPower()"]
        calculateProgram["calculateProgram()"]
        drawClaims["drawClaims()"]
    end
    
    subgraph "Claim Process"
        ClaimPower["Claim Power"]
        ClaimVotes["Claim Votes"]
        ClaimCount["Number of Claims"]
        SharePercentage["Share Percentage"]
        TokensAwarded["Tokens Awarded"]
    end
    
    calculate --> resetClaims
    calculate --> resetProgram
    calculate --> distributeProgram
    distributeProgram --> distributeProgramPower
    distributeProgramPower --> calculateProgram
    calculateProgram --> drawClaims
    
    ClaimPower --> SharePercentage
    ClaimVotes --> SharePercentage
    ClaimCount --> SharePercentage
    SharePercentage --> TokensAwarded
```

Sources:
- Projects/Governance/UI/Function-Libraries/ClaimsProgram.js:1-540

### Delegation Program

The Delegation Program allows users to delegate their token power to other users. When delegation occurs, 10% of the delegated power is transferred to the recipient.

```mermaid
flowchart TD
    subgraph "Delegation Program"
        calculate["calculate()"]
        resetProgram["resetProgram()"]
        distributeProgram["distributeProgram()"]
        distributeProgramPower["distributeProgramPower()"]
        drawPower["drawPower()"]
    end
    
    subgraph "Delegation Process"
        UserDelegate["User Delegate"]
        DelegatedUser["Delegated User"]
        DelegatedPower["Delegated Power (10%)"]
    end
    
    calculate --> resetProgram
    calculate --> distributeProgram
    distributeProgram --> distributeProgramPower
    distributeProgramPower --> drawPower
    
    UserDelegate --> DelegatedUser
    DelegatedUser --> DelegatedPower
```

The system prevents users from delegating to themselves through validation checks.

Sources:
- Projects/Governance/UI/Function-Libraries/DelegationProgram.js:1-379

### Other Programs

The system includes several other specialized programs:

1. **Staking Program**: Rewards users for holding tokens
2. **Github Program**: Rewards users for Github engagement (stars, watches, forks)
3. **Computing Program**: Rewards users for contributing computing resources to Bitcoin Factory
4. **Liquidity Program**: Rewards users for providing liquidity in supported markets
5. **Airdrop Program**: Rewards users for participating in airdrops

Each program has its own power calculation method and reward distribution mechanism.

Sources:
- Projects/Governance/UI/Function-Libraries/StakingProgram.js
- Projects/Governance/UI/Function-Libraries/GithubProgram.js
- Projects/Governance/UI/Function-Libraries/ComputingProgram.js
- Projects/Governance/UI/Function-Libraries/LiquidityProgram.js
- Projects/Governance/UI/Function-Libraries/AirdropProgram.js

## Token Distribution and Mining

Token distribution flows from pools to various program participants based on calculated weights and power. The system uses a token mining approach to calculate total rewards.

### Token Flow

Tokens flow from predefined pools through the system based on weights and power:

```mermaid
flowchart TD
    subgraph "Token Flow"
        Pools["Pools"] --> TokenFlow["Token Flow"]
        TokenFlow --> Programs["Programs"]
        TokenFlow --> Assets["Assets"]
        TokenFlow --> Features["Features"]
        TokenFlow --> Positions["Positions"]
        
        Weights["Weights"] --> RewardAllocation["Reward Allocation"]
        Programs --> TokenMining["Token Mining"]
        Assets --> TokenMining
        Features --> TokenMining
        Positions --> TokenMining
    end
    
    subgraph "Functions"
        calculate["calculate()"]
        poolsReset["poolsReset()"]
        poolsDistribute["poolsDistribute()"]
        resetTokenFlow["resetTokenFlow()"]
        distributeTokens["distributeTokens()"]
    end
    
    calculate --> poolsReset
    calculate --> poolsDistribute
    poolsReset --> resetTokenFlow
    poolsDistribute --> distributeTokens
    distributeTokens --> RewardAllocation
```

Sources:
- Projects/Governance/UI/Function-Libraries/Tokens.js:1-195

### Token Mining

Token Mining is the process of calculating the total tokens awarded to each user across all programs. The `TokenMining` function aggregates:

1. Tokens awarded from program participation
2. Bonus tokens from active program use

```mermaid
flowchart TD
    subgraph "Token Mining"
        calculate["calculate()"]
        resetTokensMined["resetTokensMined()"]
        calculateProgram["calculateProgram()"]
        drawTokensMined["drawTokensMined()"]
    end
    
    subgraph "Token Sources"
        VotingRewards["Voting Rewards"]
        ClaimsRewards["Claims Rewards"]
        DelegationRewards["Delegation Rewards"]
        StakingRewards["Staking Rewards"]
        OtherRewards["Other Program Rewards"]
        BonusRewards["Bonus Rewards"]
    end
    
    subgraph "Token Results"
        TokensAwarded["Tokens Awarded"]
        TokensBonus["Tokens Bonus"]
        TokensTotal["Total Tokens Mined"]
    end
    
    calculate --> resetTokensMined
    
    calculate --> VotingRewards
    calculate --> ClaimsRewards
    calculate --> DelegationRewards
    calculate --> StakingRewards
    calculate --> OtherRewards
    calculate --> BonusRewards
    
    VotingRewards --> calculateProgram
    ClaimsRewards --> calculateProgram
    DelegationRewards --> calculateProgram
    StakingRewards --> calculateProgram
    OtherRewards --> calculateProgram
    BonusRewards --> calculateProgram
    
    calculateProgram --> TokensAwarded
    calculateProgram --> TokensBonus
    TokensAwarded --> TokensTotal
    TokensBonus --> TokensTotal
    
    TokensTotal --> drawTokensMined
```

Sources:
- Projects/Governance/UI/Function-Libraries/TokenMining.js:1-224

## Utility Components

The Governance and Token System relies on several utility components:

### Bonus Program

The Bonus Program rewards users for active participation in other programs. It uses the "used power" from each program to calculate bonuses.

```mermaid
flowchart TD
    subgraph "Bonus Program"
        run["run()"]
        resetProgram["resetProgram()"]
        validateProgram["validateProgram()"]
        distributeProgram["distributeProgram()"]
        calculateProgram["calculateProgram()"]
        drawProgram["drawProgram()"]
    end
    
    subgraph "Program Used Power"
        VotingUsedPower["Voting Used Power"]
        DelegationUsedPower["Delegation Used Power"]
        OtherUsedPower["Other Used Power"]
    end
    
    run --> resetProgram
    run --> validateProgram
    run --> distributeProgram
    run --> calculateProgram
    
    VotingUsedPower --> distributeProgram
    DelegationUsedPower --> distributeProgram
    OtherUsedPower --> distributeProgram
    
    calculateProgram --> drawProgram
```

Sources:
- Projects/Governance/UI/Utilities/BonusProgram.js:1-169

### Descendent Program

The Descendent Program utility provides common functionality for programs that involve descendents (such as referral, mentorship, etc.). It handles:

1. Reset of program data
2. Validation of program eligibility
3. Distribution of program power to descendents
4. Calculation of rewards based on descendent structure

Sources:
- Projects/Governance/UI/Utilities/DecendentProgram.js:1-467

### Chain and Validation Utilities

The system includes utilities for:

- Chain interactions: Access token addresses and details across different blockchains
- Validations: Ensure users have only one instance of each program and verify program configurations

Sources:
- Projects/Governance/UI/Utilities/Chains.js
- Projects/Governance/UI/Utilities/Validations.js

## System Integration

The Governance and Token System integrates with the broader Superalgos platform through the User Interface and Workspace. Users interact with the system through:

1. User Profiles in the workspace
2. Program configurations through node properties
3. Visual representation of token power, votes, and rewards
4. Transaction history from supported blockchains

The system automatically arranges user profiles in the workspace and provides visual feedback on token power, votes, claims, and rewards.

Sources:
- Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:94-103
- Projects/Governance/UI/Spaces/Reports-Space/Liquidity.js

## Summary

The Governance and Token System provides a comprehensive mechanism for community governance and token distribution in the Superalgos platform. Through a well-structured system of programs and calculations, it enables users to:

1. Participate in governance decisions through voting
2. Claim rewards for contributions to the ecosystem
3. Delegate token power to other users
4. Earn rewards through various participation programs
5. Track token balances and distributions visually

The system's modular architecture allows for easy extension with new programs and features, while its distributed nature ensures fair and transparent governance.

---

# Page: User Profiles

# User Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Projects/Foundations/Schemas/Docs-Topics/H/How/How-to-Automate-Actions-at-The-Design-Space/how-to-automate-actions-at-the-design-space-006-automating-actions-using-function-libraries.json](Projects/Foundations/Schemas/Docs-Topics/H/How/How-to-Automate-Actions-at-The-Design-Space/how-to-automate-actions-at-the-design-space-006-automating-actions-using-function-libraries.json)
- [Projects/Foundations/UI/Utilities/Folders.js](Projects/Foundations/UI/Utilities/Folders.js)
- [Projects/Governance/Schemas/App-Schema/liquidity-program.json](Projects/Governance/Schemas/App-Schema/liquidity-program.json)
- [Projects/Governance/UI/Function-Libraries/AirdropProgram.js](Projects/Governance/UI/Function-Libraries/AirdropProgram.js)
- [Projects/Governance/UI/Function-Libraries/ClaimsProgram.js](Projects/Governance/UI/Function-Libraries/ClaimsProgram.js)
- [Projects/Governance/UI/Function-Libraries/ComputingProgram.js](Projects/Governance/UI/Function-Libraries/ComputingProgram.js)
- [Projects/Governance/UI/Function-Libraries/DelegationProgram.js](Projects/Governance/UI/Function-Libraries/DelegationProgram.js)
- [Projects/Governance/UI/Function-Libraries/DistributionProcess.js](Projects/Governance/UI/Function-Libraries/DistributionProcess.js)
- [Projects/Governance/UI/Function-Libraries/GithubProgram.js](Projects/Governance/UI/Function-Libraries/GithubProgram.js)
- [Projects/Governance/UI/Function-Libraries/LiquidityProgram.js](Projects/Governance/UI/Function-Libraries/LiquidityProgram.js)
- [Projects/Governance/UI/Function-Libraries/StakingProgram.js](Projects/Governance/UI/Function-Libraries/StakingProgram.js)
- [Projects/Governance/UI/Function-Libraries/TokenMining.js](Projects/Governance/UI/Function-Libraries/TokenMining.js)
- [Projects/Governance/UI/Function-Libraries/TokenPower.js](Projects/Governance/UI/Function-Libraries/TokenPower.js)
- [Projects/Governance/UI/Function-Libraries/Tokens.js](Projects/Governance/UI/Function-Libraries/Tokens.js)
- [Projects/Governance/UI/Function-Libraries/VotingProgram.js](Projects/Governance/UI/Function-Libraries/VotingProgram.js)
- [Projects/Governance/UI/Spaces/Reports-Space/Liquidity.js](Projects/Governance/UI/Spaces/Reports-Space/Liquidity.js)
- [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js](Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js)
- [Projects/Governance/UI/Utilities/BonusProgram.js](Projects/Governance/UI/Utilities/BonusProgram.js)
- [Projects/Governance/UI/Utilities/Chains.js](Projects/Governance/UI/Utilities/Chains.js)
- [Projects/Governance/UI/Utilities/DecendentProgram.js](Projects/Governance/UI/Utilities/DecendentProgram.js)
- [Projects/Governance/UI/Utilities/Validations.js](Projects/Governance/UI/Utilities/Validations.js)
- [Projects/Visual-Scripting/UI/Utilities/NodeChildren.js](Projects/Visual-Scripting/UI/Utilities/NodeChildren.js)

</details>



User Profiles in Superalgos represent individual identities within the platform's governance system. They serve as containers for user-specific information, reputation, blockchain accounts, and participation in various governance programs. This document details how User Profiles function technically within the codebase, their structure, and their interactions with other system components.

For information about Governance and Token System as a whole, see page [5](#5).

## Structure and Initialization

User Profiles are hierarchical node structures that can be created within a workspace. The `UserProfile.js` file handles their initialization, configuration, and management in the UI.

```mermaid
classDiagram
    class UserProfile {
        +string name
        +payload Object
        +tokenPowerSwitch TokenPowerSwitch
        +tokensMined TokensMined
        +programs Program[]
        +initialize()
        +blockchainAccount string
        +blockchainTokens number
        +reputation number
        +liquidityTokens Object
    }
    
    class TokenPowerSwitch {
        +distributePower()
    }
    
    class TokensMined {
        +awarded number
        +bonus number
        +total number
    }
    
    class Program {
        +tokenPower number
        +tokensAwarded TokensAwarded
        +tokensBonus TokensBonus
    }
    
    UserProfile --> TokenPowerSwitch
    UserProfile --> TokensMined
    UserProfile --> Program
    Program --> "0..1" TokensAwarded
    Program --> "0..1" TokensBonus
    
    note for UserProfile "Core entity for user identity\nand governance participation"
```

Sources: [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:1-108](). [Projects/Governance/UI/Function-Libraries/TokenPower.js:1-41](). [Projects/Governance/UI/Function-Libraries/TokenMining.js:1-38]().

During initialization, User Profiles are arranged in the design space using the `initialize()` function, which:

1. Sets up global data structures for GitHub integration
2. Arranges profiles visually in rows and columns
3. Collapses all root nodes to save UI resources
4. Sorts User Profiles alphabetically for easier navigation
5. Initializes loading state flags

```mermaid
sequenceDiagram
    participant UI as UI Interface
    participant UP as UserProfile.js
    participant BC as Blockchain APIs
    participant GH as GitHub API
    participant BF as Bitcoin Factory

    UI->>UP: initialize()
    UP->>UP: Set up container
    UP->>UP: Sort user profiles
    UP->>UP: Arrange nodes visually
    UP->>BC: getTreasuryAccountTransactions()
    BC-->>UP: Transaction history
    UP->>UP: Calculate reputation
    UP->>BF: getExecutedTestCases()
    BF-->>UP: Test cases data
    UP->>GH: requestStars()
    GH-->>UP: GitHub stars
    UP->>GH: requestWatchers()
    GH-->>UP: GitHub watchers
    UP->>GH: requestForks()
    GH-->>UP: GitHub forks
```

Sources: [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:26-153](). [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:297-456]().

## Blockchain Integration

User Profiles connect to various blockchains to retrieve token balances and reputation information. The system supports multiple chains including BSC, ETH, and ZKSync.

### Account Linking and Balance Retrieval

User Profiles are linked to blockchain accounts through cryptographic signatures. The system:

1. Recovers blockchain addresses from user signatures
2. Queries token balances across multiple blockchains
3. Aggregates tokens from different chains into a single balance
4. Limits reputation to be no more than the blockchain balance

```mermaid
flowchart TD
    subgraph "Blockchain Integration"
        UserProfile["User Profile"]
        Signature["Cryptographic Signature"]
        WEB3API["WEB3 API Interface"]
        Blockchains["Multiple Blockchains\n(BSC, ETH, ZKSync)"]
        Balance["Aggregated Token Balance"]
        Reputation["Reputation Score"]
        
        UserProfile -->|"contains"| Signature
        UserProfile -->|"getBlockchainAccount()"| WEB3API
        WEB3API -->|"recoverAddress()"| Blockchains
        WEB3API -->|"getUserWalletBalance()"| Blockchains
        Blockchains -->|"return balances"| Balance
        Blockchains -->|"fetch treasury transactions"| Reputation
        Balance -->|"sets"| UserProfile
        Reputation -->|"min(reputation, blockchainTokens)"| UserProfile
    end
```

Sources: [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:158-258](). [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:551-670]().

The reputation system is based on treasury account transactions, where tokens received from treasury accounts on various blockchains contribute to a user's reputation score:

```javascript
// Reputation calculation
userProfile.payload.reputation = Math.min(thisObject.reputationByAddress.get(blockchainAccount.toLowerCase()) | 0, userProfile.payload.blockchainTokens)
```

Sources: [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:658-659]().

## Token Power and Programs

User Profiles distribute their token power to various governance programs through a Token Power Switch. This mechanism enables participation in governance activities like voting, staking, and claims.

### Token Power Distribution

```mermaid
flowchart TD
    subgraph "Token Power Distribution"
        UserProfile["User Profile"]
        TokenPowerSwitch["Token Power Switch"]
        BlockchainTokens["Blockchain Tokens"]
        
        VotingProgram["Voting Program"]
        ClaimsProgram["Claims Program"]
        DelegationProgram["Delegation Program"]
        StakingProgram["Staking Program"]
        GithubProgram["GitHub Program"]
        AirdropProgram["Airdrop Program"]
        LiquidityProgram["Liquidity Program"]
        ComputingProgram["Computing Program"]
        
        UserProfile -->|"contains"| TokenPowerSwitch
        UserProfile -->|"provides"| BlockchainTokens
        
        TokenPowerSwitch -->|"distributes\ntoken power"| VotingProgram
        TokenPowerSwitch -->|"distributes\ntoken power"| ClaimsProgram
        TokenPowerSwitch -->|"distributes\ntoken power"| DelegationProgram
        TokenPowerSwitch -->|"distributes\ntoken power"| StakingProgram
        TokenPowerSwitch -->|"distributes\ntoken power"| GithubProgram
        TokenPowerSwitch -->|"distributes\ntoken power"| AirdropProgram
        TokenPowerSwitch -->|"distributes\ntoken power"| LiquidityProgram
        TokenPowerSwitch -->|"distributes\ntoken power"| ComputingProgram
    end
```

Sources: [Projects/Governance/UI/Function-Libraries/TokenPower.js:10-37](). [Projects/Governance/UI/Function-Libraries/DistributionProcess.js:1-163]().

The token power distribution process has multiple phases:

1. Initial distribution of blockchain tokens to programs
2. Delegation process to transfer token power between user profiles
3. Distribution of delegated power
4. Program-specific calculations (voting, claims, staking, etc.)
5. Mining calculation for final rewards

Each program receives a portion of the user's token power according to configured percentages or fixed amounts:

```javascript
// Token power distribution
if (config?.type === "percentage" && config?.value >= 0) {
    distributionAmount = percentagePower * config.value / 100
    percentage = config.value
} else if (config?.type === "amount" && config?.value >= 0) {
    distributionAmount = config.value * amountShare
    percentage = "fixed"
} else {
    distributionAmount = percentagePower * defaultPercentage / 100
    percentage = defaultPercentage
}
```

Sources: [Projects/Governance/UI/Function-Libraries/TokenPower.js:275-289](). 

## Voting and Governance Participation

User Profiles participate in governance through various programs, with voting being a key mechanism. The Voting Program allows users to apply their token power to influence decisions about pools, features, assets, and positions.

```mermaid
flowchart TD
    subgraph "Voting and Governance Structure"
        UserProfile["User Profile"]
        VotingProgram["Voting Program"]
        UserProfileVote["User Profile Vote"]
        
        Pools["Pools"]
        Features["Features"]
        Assets["Assets"]
        Positions["Positions"]
        
        UserProfile -->|"contains"| VotingProgram
        VotingProgram -->|"has"| UserProfileVote
        
        UserProfileVote -->|"votes for"| Pools
        UserProfileVote -->|"votes for"| Features
        UserProfileVote -->|"votes for"| Assets
        UserProfileVote -->|"votes for"| Positions

        Pools -->|"have weights"| Weights["Weights"]
        Features -->|"have weights"| Weights
        Assets -->|"have weights"| Weights
        Positions -->|"have weights"| Weights
        
        Weights -->|"determine"| TokenDistribution["Token Distribution"]
    end
```

Sources: [Projects/Governance/UI/Function-Libraries/VotingProgram.js:9-125](). [Projects/Governance/UI/Function-Libraries/TokenPower.js:143-186]().

Voting power includes both token power from blockchain balances and reputation:

```javascript
// Transform Token Power into Votes
let votes = programNode.payload.tokenPower + userProfile.payload.reputation
```

Sources: [Projects/Governance/UI/Function-Libraries/VotingProgram.js:188-189]().

## Reputation System

The reputation system is a core component of User Profiles, providing additional governance power based on contributions to the ecosystem. Reputation is calculated from:

1. Treasury account transactions on multiple blockchains
2. Capped at the user's blockchain token balance

```mermaid
flowchart TD
    subgraph "Reputation System"
        UserProfile["User Profile"]
        TreasuryAccounts["Treasury Accounts\n(across chains)"]
        TransactionHistory["Transaction History"]
        ReputationScore["Reputation Score"]
        BlockchainBalance["Blockchain Balance"]
        
        UserProfile -->|"is identified by"| BlockchainAccount["Blockchain Account"]
        TreasuryAccounts -->|"send tokens to"| BlockchainAccount
        BlockchainAccount -->|"has"| TransactionHistory
        TransactionHistory -->|"analyzed by"| ReputationCalculation["Reputation Calculation"]
        ReputationCalculation -->|"produces"| ReputationScore
        BlockchainBalance -->|"caps"| ReputationScore
        ReputationScore -->|"enhances"| GovernancePower["Governance Power"]
    end
```

Sources: [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:158-258](). [Projects/Governance/UI/Function-Libraries/VotingProgram.js:188-189]().

The system processes treasury transactions from multiple chains:

```javascript
// Process token transfers for reputation
let transfer = tokenTransfers[i]
if (transfer.contractAddress !== token["contractAddress"]) { continue }
if (transfer.from !== token["treasuryAccountAddress"]) { continue }

let currentReputation = Number(transfer.value) / token["decimalFactor"]
addToReputation(transfer.to, currentReputation)
```

Sources: [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:196-204]().

## GitHub Integration

User Profiles can connect to GitHub accounts, which enables participation in the GitHub Program and provides additional governance benefits.

```mermaid
flowchart TD
    subgraph "GitHub Integration"
        UserProfile["User Profile"]
        GithubAPI["GitHub API"]
        Signature["Profile Signature"]
        GithubUsername["GitHub Username"]
        
        GithubStars["GitHub Stars"]
        GithubWatchers["GitHub Watchers"]
        GithubForks["GitHub Forks"]
        
        GithubProgram["GitHub Program"]
        Engagement["Engagement Score"]
        
        UserProfile -->|"contains"| Signature
        Signature -->|"contains"| GithubUsername
        GithubAPI -->|"queries"| GithubUsername
        GithubUsername -->|"has"| GithubStars
        GithubUsername -->|"has"| GithubWatchers
        GithubUsername -->|"has"| GithubForks
        
        GithubStars -->|"contributes to"| Engagement
        GithubWatchers -->|"contributes to"| Engagement
        GithubForks -->|"contributes to"| Engagement
        
        Engagement -->|"determines rewards in"| GithubProgram
        GithubProgram -->|"awards tokens to"| UserProfile
    end
```

Sources: [Projects/Governance/UI/Function-Libraries/GithubProgram.js:1-231](). [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:297-454]().

The GitHub integration involves:

1. Authenticating with GitHub API using credentials from an APIs node
2. Retrieving stars, watchers, and forks for the Superalgos repository
3. Mapping GitHub usernames to User Profiles through cryptographic signatures
4. Calculating engagement scores for GitHub Program rewards

## Distribution Process

The overall distribution process coordinates token distribution across all governance programs. It runs periodically to update token allocations based on current blockchain balances, votes, claims, and other factors.

```mermaid
sequenceDiagram
    participant DP as DistributionProcess
    participant TP as TokenPower
    participant Del as DelegationProgram
    participant VP as VotingProgram
    participant W as Weights
    participant T as Tokens
    participant CP as ClaimsProgram
    participant GP as GithubProgram
    participant SP as StakingProgram
    participant TM as TokenMining

    DP->>TP: calculateTokenPower(userProfiles)
    DP->>Del: calculate(pools, userProfiles)
    DP->>TP: calculateDelegatedPower(userProfiles)
    DP->>VP: calculate(pools, features, assets, positions, userProfiles)
    DP->>W: calculate(pools, features, assets, positions)
    DP->>T: calculate(pools)
    DP->>CP: calculate(features, assets, positions, userProfiles)
    DP->>GP: calculate(pools, userProfiles)
    DP->>SP: calculate(pools, userProfiles)
    DP->>TM: calculate(userProfiles)
```

Sources: [Projects/Governance/UI/Function-Libraries/DistributionProcess.js:22-159]().

The distribution process is triggered automatically and recalculates at regular intervals:

```javascript
// Recalculation scheduling
if (loop === true) {
    setTimeout(calculate, DISTRIBUTION_PROCESS_RECALCULATION_DELAY)
}
```

Sources: [Projects/Governance/UI/Function-Libraries/DistributionProcess.js:157-159]().

## Technical Implementation Details

### User Profile Data Loading

User Profiles use asynchronous processes to load data from blockchains and external APIs:

1. Blockchain balances are loaded using Web3 interfaces
2. Reputation data comes from treasury transaction history
3. GitHub data is fetched via API calls
4. Bitcoin Factory data provides information about executed test cases

The loading state is tracked to prevent UI operations during data retrieval:

```javascript
// Handle loading state
if (userProfile.payload.bloackchainBalancesLoading === true) {
    userProfile.payload.isLoading = true
    return
}
```

Sources: [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:536-539]().

### User Profile Validation

Programs associated with User Profiles undergo validation to ensure they meet requirements:

```javascript
// Program validation example
if (userProfile.payload.blockchainTokens === undefined) {
    node.payload.stakingProgram.isActive = false
    userProfile.payload.uiObject.setErrorMessage(
        "Waiting for blockchain balance...",
        UI.projects.governance.globals.designer.SET_ERROR_COUNTER_FACTOR
    )
    return
}
```

Sources: [Projects/Governance/UI/Function-Libraries/StakingProgram.js:105-113](). [Projects/Governance/UI/Utilities/DecendentProgram.js:162-176]().

## Summary

User Profiles in Superalgos function as the fundamental identity units within the governance system. They bridge blockchain accounts with platform-specific governance mechanisms, enabling participation in various programs like voting, staking, and claims. Each profile aggregates token balances from multiple chains, maintains reputation scores, and distributes token power across programs according to user-defined allocations.

The User Profile system offers a flexible framework for governance participation, with clear visualizations of token power, reputation, and rewards. Through integration with blockchains and external services like GitHub, User Profiles provide a comprehensive representation of a user's status and contributions within the Superalgos ecosystem.

---

# Page: Token Distribution

# Token Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Projects/Foundations/Schemas/Docs-Topics/H/How/How-to-Automate-Actions-at-The-Design-Space/how-to-automate-actions-at-the-design-space-006-automating-actions-using-function-libraries.json](Projects/Foundations/Schemas/Docs-Topics/H/How/How-to-Automate-Actions-at-The-Design-Space/how-to-automate-actions-at-the-design-space-006-automating-actions-using-function-libraries.json)
- [Projects/Foundations/UI/Utilities/Folders.js](Projects/Foundations/UI/Utilities/Folders.js)
- [Projects/Governance/Schemas/App-Schema/liquidity-program.json](Projects/Governance/Schemas/App-Schema/liquidity-program.json)
- [Projects/Governance/UI/Function-Libraries/AirdropProgram.js](Projects/Governance/UI/Function-Libraries/AirdropProgram.js)
- [Projects/Governance/UI/Function-Libraries/ClaimsProgram.js](Projects/Governance/UI/Function-Libraries/ClaimsProgram.js)
- [Projects/Governance/UI/Function-Libraries/ComputingProgram.js](Projects/Governance/UI/Function-Libraries/ComputingProgram.js)
- [Projects/Governance/UI/Function-Libraries/DelegationProgram.js](Projects/Governance/UI/Function-Libraries/DelegationProgram.js)
- [Projects/Governance/UI/Function-Libraries/DistributionProcess.js](Projects/Governance/UI/Function-Libraries/DistributionProcess.js)
- [Projects/Governance/UI/Function-Libraries/GithubProgram.js](Projects/Governance/UI/Function-Libraries/GithubProgram.js)
- [Projects/Governance/UI/Function-Libraries/LiquidityProgram.js](Projects/Governance/UI/Function-Libraries/LiquidityProgram.js)
- [Projects/Governance/UI/Function-Libraries/StakingProgram.js](Projects/Governance/UI/Function-Libraries/StakingProgram.js)
- [Projects/Governance/UI/Function-Libraries/TokenMining.js](Projects/Governance/UI/Function-Libraries/TokenMining.js)
- [Projects/Governance/UI/Function-Libraries/TokenPower.js](Projects/Governance/UI/Function-Libraries/TokenPower.js)
- [Projects/Governance/UI/Function-Libraries/Tokens.js](Projects/Governance/UI/Function-Libraries/Tokens.js)
- [Projects/Governance/UI/Function-Libraries/VotingProgram.js](Projects/Governance/UI/Function-Libraries/VotingProgram.js)
- [Projects/Governance/UI/Spaces/Reports-Space/Liquidity.js](Projects/Governance/UI/Spaces/Reports-Space/Liquidity.js)
- [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js](Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js)
- [Projects/Governance/UI/Utilities/BonusProgram.js](Projects/Governance/UI/Utilities/BonusProgram.js)
- [Projects/Governance/UI/Utilities/Chains.js](Projects/Governance/UI/Utilities/Chains.js)
- [Projects/Governance/UI/Utilities/DecendentProgram.js](Projects/Governance/UI/Utilities/DecendentProgram.js)
- [Projects/Governance/UI/Utilities/Validations.js](Projects/Governance/UI/Utilities/Validations.js)
- [Projects/Visual-Scripting/UI/Utilities/NodeChildren.js](Projects/Visual-Scripting/UI/Utilities/NodeChildren.js)

</details>



The Token Distribution system in Superalgos manages how SA tokens are calculated, distributed, and awarded to users across various governance programs. This page documents the technical implementation of token distribution mechanisms, from blockchain balance retrieval to program-specific token awards.

For information about User Profiles that hold tokens, see [User Profiles](#5.1).

## Overview of Token Distribution Architecture

The token distribution system consists of a collection of interconnected programs that use blockchain token balances and reputation to distribute rewards to users based on different types of contributions and activities.

### Token Distribution System Architecture

```mermaid
graph TD
    subgraph "Token Sources"
        BlockchainTokens["Blockchain Tokens\n(BSC/ETH/ZKS)"]
        Reputation["Reputation\n(Treasury Transactions)"]
    end

    subgraph "Distribution Process"
        TokenPower["TokenPower Calculation"]
        DelegationProcess["Delegation Process"]
        ProgramDistribution["Program Distribution"]
        TokenMining["Token Mining Calculation"]
    end

    subgraph "Programs"
        VotingProgram["votingProgram"]
        ClaimsProgram["claimsProgram"]
        DelegationProgram["delegationProgram"]
        StakingProgram["stakingProgram"]
        GithubProgram["githubProgram"]
        LiquidityProgram["liquidityProgram"]
        AirdropProgram["airdropProgram"]
        ComputingProgram["computingProgram"]
    end

    subgraph "Rewards"
        TokensAwarded["tokensAwarded"]
        TokensBonus["tokensBonus"]
        TokensMined["tokensMined"]
    end

    BlockchainTokens -->|"retrieveBalances()"| TokenPower
    Reputation -->|"calculateReputation()"| TokenPower
    TokenPower -->|"calculateTokenPower()"| ProgramDistribution
    TokenPower --> DelegationProcess
    DelegationProcess -->|"calculateDelegatedPower()"| ProgramDistribution
    ProgramDistribution --> Programs
    Programs --> Rewards
    Rewards --> TokenMining
```

Sources:
- [Projects/Governance/UI/Function-Libraries/DistributionProcess.js:24-155]()
- [Projects/Governance/UI/Function-Libraries/TokenPower.js:10-366]()

## Token Power Calculation and Distribution

Token Power is the fundamental unit used throughout the distribution system. It begins with blockchain tokens retrieved from various chains and converts them to a standardized Token Power value that can be distributed to programs.

### Token Power Flow Diagram

```mermaid
graph TD
    UserProfile["UserProfile"] --> TokenPowerSwitch["tokenPowerSwitch"]
    BlockchainTokens["blockchainTokens"] -->|"calculateTokenPower()"| TokenPower["tokenPower"]
    Reputation["reputation"] -->|"Added to voting power"| VotingPower
    TokenPower -->|"distributeTokenPower()"| Programs
    
    subgraph "Programs"
        VotingProgram["votingProgram"]
        ClaimsProgram["claimsProgram"]
        DelegationProgram["delegationProgram"]
        StakingProgram["stakingProgram"]
        GithubProgram["githubProgram"]
        LiquidityProgram["liquidityProgram"]
        AirdropProgram["airdropProgram"]
        ComputingProgram["computingProgram"]
    end
    
    TokenPowerSwitch -->|"configure distribution"| Programs
    Programs -->|"calculateProgram()"| TokensAwarded["tokensAwarded"]
```

Sources:
- [Projects/Governance/UI/Function-Libraries/TokenPower.js:10-35]()
- [Projects/Governance/UI/Function-Libraries/TokenPower.js:142-320]()

### Program Token Power Configuration

The Token Power Switch node manages how token power is distributed to programs using either percentage-based or fixed amounts:

```javascript
// Example config property values in a program node
{
  "percentage": 25,  // 25% of available token power
  // or
  "amount": 1000     // Fixed 1000 token power units
}
```

The system supports two distribution methods:
1. **Percentage-based**: Programs receive a percentage of available token power
2. **Fixed amount**: Programs receive a specific amount of token power (reduced proportionally if total exceeds available)

Sources:
- [Projects/Governance/UI/Function-Libraries/TokenPower.js:192-260]()

## Distribution Process

The Distribution Process orchestrates the entire token distribution system. It initializes on workspace load and runs periodically to update values.

### Distribution Process Sequence

```mermaid
sequenceDiagram
    participant DP as distributionProcess
    participant TP as tokenPower
    participant DelegP as delegationProgram
    participant VP as votingProgram
    participant W as weights
    participant T as tokens
    participant OP as otherPrograms
    participant TM as tokenMining

    DP->>TP: calculateTokenPower()
    TP->>DelegP: calculate()
    DelegP->>TP: calculateDelegatedPower()
    TP->>VP: calculate()
    VP->>W: calculate()
    W->>T: calculate()
    DP->>OP: calculate() for each program
    OP->>TM: calculate()
```

The distribution process executes the following steps in sequence:

1. Calculate Token Power from blockchain tokens
2. Run Delegation Program to transfer power between users
3. Distribute Delegated Power
4. Run Voting Program to establish weights
5. Calculate Tokens flow based on weights
6. Run all other programs (Referral, Support, Mentorship, etc.)
7. Calculate Token Mining (final award calculation)

Sources:
- [Projects/Governance/UI/Function-Libraries/DistributionProcess.js:24-159]()

## Blockchain Token and Reputation Sources

### Token Sources

The system retrieves token balances from multiple blockchains:

| Chain | API Method | Contract Type | Treasury Account |
|-------|------------|--------------|------------------|
| BSC   | getUserWalletBalance | BEP-20 | Configurable |
| ETH   | getUserWalletBalance | ERC-20 | Configurable |
| ZKS   | getUserWalletBalance | zkSync Era | Configurable |

Token balances are retrieved using the WEB3 service endpoint and stored in each user profile's `blockchainTokens` property.

Sources:
- [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:623-669]()

### Reputation Calculation

Reputation is calculated from treasury account transactions across supported chains:

```mermaid
graph TD
    TreasuryAccounts["Treasury Accounts"] -->|"getTransactions()"| TransactionHistory["Transaction History"]
    TransactionHistory -->|"Parse transfers"| OutgoingTransfers["Outgoing Transfers"]
    OutgoingTransfers -->|"addToReputation()"| ReputationByAddress["reputationByAddress Map"]
    ReputationByAddress -->|"Min(reputation, blockchainTokens)"| EffectiveReputation["Effective Reputation"]
```

A user's reputation is capped by their blockchain token balance - they cannot have more reputation than tokens they hold.

Sources:
- [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:158-258]()
- [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:658-659]()

## Program Types and Token Award Mechanisms

Each program has its own logic for calculating and awarding tokens:

| Program | Power Source | Award Mechanism | Key Property |
|---------|-------------|-----------------|-------------|
| Voting | tokenPower + reputation | Votes applied to targets | votingProgram.votes |
| Claims | tokenPower | Share of claimed nodes | claimsProgram.awarded.tokens |
| Delegation | tokenPower | Power delegated to other users | delegationProgram.incomingPower |
| Staking | tokenPower | Proportional to staked amount | stakingProgram.ownPower |
| Github | Fixed value (3000) * engagement | Based on stars, watches, forks | githubProgram.engagement |
| Liquidity | LP tokens | Proportional to liquidity provided | liquidityProgram.ownPower |
| Airdrop | Fixed value (1000) | Equal distribution | airdropProgram.ownPower |
| Computing | Test cases executed | Proportional to executed cases | computingProgram.ownPower |

Sources:
- [Projects/Governance/UI/Function-Libraries/VotingProgram.js:188-216]()
- [Projects/Governance/UI/Function-Libraries/ClaimsProgram.js:280-292]()
- [Projects/Governance/UI/Function-Libraries/DelegationProgram.js:134-137]()
- [Projects/Governance/UI/Function-Libraries/StakingProgram.js:127-129]()
- [Projects/Governance/UI/Function-Libraries/GithubProgram.js:142-143]()
- [Projects/Governance/UI/Function-Libraries/AirdropProgram.js:141-142]()

## Voting Program

The Voting Program distributes token power as votes to assets, features, pools, positions, and claims.

### Voting Power Distribution

```mermaid
graph TD
    VotingProgram["votingProgram"] -->|"distributeProgram()"| VotingPower["Voting Power"]
    TokenPower["tokenPower"] -->|"converted to"| VotingPower
    Reputation["reputation"] -->|"added to"| VotingPower
    
    VotingPower -->|"votes"| VotingTargets
    
    subgraph "VotingTargets"
        Assets["Asset"]
        Features["Feature"]
        Pools["Pool"]
        Positions["Position"]
        Claims["Contribution Claim"]
    end
    
    VotingTargets -->|"votes"| WeightCalculation["Weight Calculation"]
    WeightCalculation -->|"weight"| TokenRewards["Token Rewards"]
```

The Voting Program tracks:
- `ownPower`: Power from user's tokens and reputation
- `incomingPower`: Power from other users' votes to this profile
- `usedPower`: Power that this user has used to vote for others

Sources:
- [Projects/Governance/UI/Function-Libraries/VotingProgram.js:188-216]()
- [Projects/Governance/UI/Function-Libraries/VotingProgram.js:456-557]()

## Claims Program

The Claims Program distributes token power to claim rewards from assets, features, and positions.

### Claims Process

```mermaid
graph TD
    ClaimsProgram["claimsProgram"] -->|"distributeProgram()"| ClaimPower["Claim Power"]
    TokenPower["tokenPower"] -->|"converted to"| ClaimPower
    
    ClaimPower -->|"distribute to"| Claims
    
    subgraph "Claims"
        AssetClaims["Asset Claim"]
        FeatureClaims["Feature Claim"]
        PositionClaims["Position Claim"]
    end
    
    Claims -->|"awarded.tokens"| TokenRewards["Token Rewards"]
    
    subgraph "Calculation"
        ShareCount["share.count"]
        SharePercentage["share.percentage"]
        AwardedTokens["awarded.tokens"]
        AwardedPercentage["awarded.percentage"]
    end
```

The Claims Program operates in two phases:
1. **Counting mode**: Count all claims for each target node
2. **Distribution mode**: Calculate each claim's share based on claim power and total claims

Sources:
- [Projects/Governance/UI/Function-Libraries/ClaimsProgram.js:186-317]()
- [Projects/Governance/UI/Function-Libraries/ClaimsProgram.js:280-292]()

## Delegation Program

The Delegation Program allows users to delegate token power to other user profiles.

### Delegation Flow

```mermaid
graph TD
    DelegationProgram["delegationProgram"] -->|"distributeProgram()"| DelegationPower["Delegation Power"]
    TokenPower["tokenPower"] -->|"converted to"| DelegationPower
    
    DelegationPower -->|"UserDelegate"| OtherUserProfiles["Other User Profiles"]
    OtherUserProfiles -->|"delegationProgram.incomingPower"| ReceivedPower["Received Power"]
    
    subgraph "Constraints"
        NoSelfDelegation["Prevent self-delegation"]
        PowerReduction["1/10 power transfer"]
    end
```

Key delegation features:
- Power is transferred to other users through User Delegate nodes
- Self-delegation is prevented
- Delegated power is reduced to 1/10th when transferred
- The delegated power is used in the recipient's programs

Sources:
- [Projects/Governance/UI/Function-Libraries/DelegationProgram.js:120-137]()
- [Projects/Governance/UI/Function-Libraries/DelegationProgram.js:150-172]()

## Token Mining Calculation

The final step aggregates token awards from all programs into the tokensMined property.

### Token Mining Flow

```mermaid
graph TD
    Programs["All Programs"] -->|"awarded.tokens"| TokensMined["tokensMined.awarded"]
    Programs -->|"bonus.tokens"| TokensBonus["tokensMined.bonus"]
    TokensMined -->|"sum"| TotalTokens["tokensMined.total"]
    TokensBonus -->|"sum"| TotalTokens
```

The Token Mining process:
1. Resets all token mining counters
2. Loops through all programs to collect awarded tokens
3. Loops through all programs to collect bonus tokens
4. Sums up the total tokens mined
5. Updates the UI display

Sources:
- [Projects/Governance/UI/Function-Libraries/TokenMining.js:8-220]()

## User Profile Token Calculation

The User Profile is the central entity for token management, with its token calculation process:

```mermaid
graph TD
    BlockchainScans["Blockchain API Calls"] -->|"getUserWalletBalance()"| BlockchainTokens["blockchainTokens"]
    TreasuryTransactions["Treasury Transactions"] -->|"addToReputation()"| Reputation["reputation"]
    
    BlockchainTokens --> UserProfile["User Profile"]
    Reputation --> UserProfile
    
    UserProfile -->|"tokenPower"| TokenPowerSwitch["tokenPowerSwitch"]
    TokenPowerSwitch -->|"distributeTokenPower()"| Programs["Programs"]
    Programs -->|"award()"| TokensMined["tokensMined"]
```

The User Profile Space handles:
- Blockchain balance retrieval (BSC, ETH, ZKS)
- Reputation calculation from treasury transactions
- Github information for Github Program
- Program power distribution via Token Power Switch

Sources:
- [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:526-705]()

## Automated Distribution Process

The token distribution process runs on initialization and then continues on a timer:

```mermaid
sequenceDiagram
    participant UPS as userProfileSpace
    participant DP as distributionProcess
    participant UP as userProfiles

    UPS->>DP: initialize()
    activate DP
    
    loop Every DISTRIBUTION_PROCESS_RECALCULATION_DELAY (5000ms)
        DP->>UP: calculateTokenPower()
        DP->>UP: delegationProgram.calculate()
        DP->>UP: calculateDelegatedPower()
        DP->>UP: Run all programs
        DP->>UP: tokenMining.calculate()
    end
    
    Note over DP: Process continues until finalize() is called
```

The recalculation happens every 5 seconds (5000ms) as defined by `DISTRIBUTION_PROCESS_RECALCULATION_DELAY`.

Sources:
- [Projects/Governance/UI/Function-Libraries/DistributionProcess.js:8-9]()
- [Projects/Governance/UI/Function-Libraries/DistributionProcess.js:157-159]()

## Github Program

The Github Program rewards users for Github engagement with the Superalgos repository.

### Github Engagement Calculation

```mermaid
graph TD
    GithubProgram["githubProgram"] -->|"Fixed Power (3000)"| BasePower["Base Power"]
    GithubStars["githubStars Map"] -->|"check username"| Engagement["engagement counter"]
    GithubWatchers["githubWatchers Map"] -->|"check username"| Engagement
    GithubForks["githubForks Map"] -->|"check username"| Engagement
    
    BasePower -->|"*"| RewardBase["Reward Base"]
    Engagement -->|"/ MAX_ENGAGEMENT (3)"| EngagementRatio["Engagement Ratio"]
    
    RewardBase -->|"*"| FinalReward["Final Reward"]
    EngagementRatio -->|"*"| FinalReward
```

The Github Program:
- Assigns a fixed 3000 power units as base
- Checks if the user has starred, watched, or forked the repository
- Counts engagement (1 point each for star, watch, fork)
- Multiplies base power by engagement ratio (engagement/MAX_ENGAGEMENT)
- Awards tokens from the Github-Rewards pool

Sources:
- [Projects/Governance/UI/Function-Libraries/GithubProgram.js:132-143]()
- [Projects/Governance/UI/Function-Libraries/GithubProgram.js:171-186]()
- [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:300-456]()

## Liquidity Program

The Liquidity Program rewards users for providing liquidity to SA token pools across multiple exchanges and paired assets.

### Liquidity Calculation

```mermaid
graph TD
    LiquidityProgram["liquidityProgram"] -->|"validateProgram()"| IsActive["isActive check"]
    LPTokens["liquidityTokens Map"] -->|"get asset-exchange pair"| ProgramPower["programPower"]
    
    IsActive -->|"if true"| DistributeProgram["distributeProgram()"]
    ProgramPower -->|"converted to"| SATokenValue["SA Token Value"]
    
    SATokenValue -->|"proportion of total"| PoolShare["Pool Share"]
    PoolShare -->|"* programPoolTokenReward"| TokensAwarded["awarded.tokens"]
```

The Liquidity Program:
- Supports multiple asset-exchange combinations (e.g., BTCB-PANCAKE)
- Retrieves LP token balances from blockchain
- Converts LP tokens to equivalent SA token value
- Awards proportional share of the Liquidity-Rewards pool

Sources:
- [Projects/Governance/UI/Function-Libraries/LiquidityProgram.js:9-307]()
- [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:602-704]()
- [Projects/Governance/Schemas/App-Schema/liquidity-program.json:1-55]()

## Token Distribution Code Structure

The token distribution system is implemented across multiple files:

| File | Primary Purpose |
|------|-----------------|
| DistributionProcess.js | Orchestrates the entire distribution sequence |
| TokenPower.js | Calculates and distributes token power to programs |
| VotingProgram.js | Manages voting power distribution and vote application |
| ClaimsProgram.js | Handles claim creation and token award calculation |
| DelegationProgram.js | Manages token power delegation between users |
| StakingProgram.js | Calculates rewards for token staking |
| GithubProgram.js | Rewards Github engagement (stars, forks, watches) |
| LiquidityProgram.js | Rewards liquidity provision across exchanges |
| TokenMining.js | Aggregates final token award calculations |
| UserProfile.js | Manages user profiles and token balance retrieval |

Sources:
- [Projects/Governance/UI/Function-Libraries/DistributionProcess.js:1-163]()
- [Projects/Governance/UI/Function-Libraries/TokenPower.js:1-368]()
- [Projects/Governance/UI/Spaces/User-Profile-Space/UserProfile.js:1-712]()

---

# Page: Task Server

# Task Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TaskServer/ProcessInstance.js](TaskServer/ProcessInstance.js)

</details>



The Task Server is a core system component in the Superalgos platform responsible for executing and managing automated processes, particularly trading bots, data mining operations, and machine learning modules.

## Purpose and Scope

The Task Server provides the execution environment for running automated processes within the Superalgos ecosystem. It handles process initialization, lifecycle management, and ensures proper execution of bots that perform algorithmic trading, data mining, and other automated tasks. It coordinates multiple concurrent processes and manages their controlled termination.

For information about the specific trading systems that run on the Task Server, see [Trading Systems](#4).

## Architecture Overview

The Task Server follows a process-based architecture where tasks run as separate process instances, providing isolation between different bot executions.

```mermaid
graph TD
    subgraph "Task Server"
        TaskServer["Task Server Controller"]
        ProcessInstance["Process Instance Manager"]
        ProcessVariables["Process Variables Map"]
        ProcessConstants["Process Constants Map"]
        LoggerVariables["Logger Variables Map"]
    end
    
    subgraph "Bot Modules"
        AlgoTradingBot["Algorithmic Trading Bot"]
        DataMiningBot["Data Mining Bot"]
        MLBot["Machine Learning Bot"]
        OtherBots["Other Bot Types"]
    end
    
    subgraph "External Systems"
        P2PNetwork["P2P Network"]
        ProjectSchemas["Project Schemas"]
    end
    
    TaskServer --> |"creates"| ProcessInstance
    ProcessInstance --> |"initializes"| ProcessVariables
    ProcessInstance --> |"configures"| ProcessConstants
    ProcessInstance --> |"configures"| LoggerVariables
    
    ProcessInstance --> |"locates & executes"| AlgoTradingBot
    ProcessInstance --> |"locates & executes"| DataMiningBot
    ProcessInstance --> |"locates & executes"| MLBot
    ProcessInstance --> |"locates & executes"| OtherBots
    
    TaskServer --> |"connects to"| P2PNetwork
    ProcessInstance --> |"scans"| ProjectSchemas
```

Sources: [TaskServer/ProcessInstance.js:1-129]()

## Process Instance Lifecycle

The ProcessInstance is the core component of the Task Server that manages the complete lifecycle of a single bot execution from initialization to termination.

```mermaid
sequenceDiagram
    participant TS as "Task Server"
    participant PI as "ProcessInstance"
    participant Logger as "Process Logger"
    participant BM as "Bot Module"
    
    TS->>PI: start(processIndex)
    PI->>Logger: initialize logger
    PI->>PI: set up process variables
    PI->>PI: set up process constants
    PI->>PI: scan project schema
    PI->>BM: create bot module instance
    PI->>BM: initialize()
    BM-->>PI: onInitializeReady(err)
    
    alt Initialization Successful
        PI->>BM: run()
        BM-->>PI: whenRunFinishes(err)
        
        alt Run Successful
            PI->>Logger: log success
            PI->>Logger: persist logs
        else Run Failed
            PI->>Logger: log error
            PI->>Logger: persist logs
        end
        
    else Initialization Failed
        PI->>Logger: log error
        PI->>Logger: persist logs
    end
    
    PI->>PI: exitProcessInstance()
    
    note over PI: Increment ENDED_PROCESSES_COUNTER
    
    alt All Processes Ended
        PI->>TS: exitProcess()
    end
```

Sources: [TaskServer/ProcessInstance.js:13-128]()

## Key Components

### Process Instance

The `ProcessInstance` module handles the initialization and execution of a single bot process, providing an isolated environment for each bot to run in:

```javascript
exports.newProcessInstance = function newProcessInstance() {
    // Instance definition
    let thisObject = {
        start: start
    }
    return thisObject;
}
```

Key responsibilities:
- Initialize process-specific variables and loggers
- Locate and instantiate the appropriate bot module
- Manage the bot's execution lifecycle
- Handle completion (success or failure)
- Track process completion for coordinated shutdown

Sources: [TaskServer/ProcessInstance.js:1-12]()

### Process Variables and Constants

Each process instance maintains isolated state through a set of maps that store process-specific data:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Process Variables | Runtime information for the process | `VARIABLES_BY_PROCESS_INDEX_MAP` |
| Process Constants | Configuration constants | `CONSTANTS_BY_PROCESS_INDEX_MAP` |
| Module Objects | References to module objects | `MODULE_OBJECTS_BY_PROCESS_INDEX_MAP` |
| Logger Variables | Process-specific logging | `VARIABLES_BY_PROCESS_INDEX_MAP` (for loggers) |

Sources: [TaskServer/ProcessInstance.js:20-51]()

### Bot Module Resolution

A critical function of the Task Server is dynamically locating and instantiating the correct bot module for each process based on configuration:

```mermaid
graph TD
    Start["Process Start"] --> ScanProjects["Scan Project Definitions"]
    ScanProjects --> FindProject["Find Project by codeName"]
    FindProject --> ScanBotModules["Scan Bot Modules"]
    ScanBotModules --> MatchBotType["Match Bot Type with Task Configuration"]
    MatchBotType --> CreateInstance["Create Bot Module Instance"]
    CreateInstance --> Initialize["Initialize Bot"]
    Initialize --> Run["Run Bot"]
```

The module resolution process scans the project schema to find the appropriate bot module that matches the bot type specified in the task configuration. This allows for a plugin-like architecture where different bot types can be dynamically loaded and executed.

Sources: [TaskServer/ProcessInstance.js:52-78]()

## Process Execution Flow

The execution flow of a process instance follows these steps:

1. **Initialization**: Set up process-specific loggers, variables, and constants
2. **Bot Module Resolution**: Find appropriate bot module by scanning project schema
3. **Bot Initialization**: Initialize the bot module through its `initialize` method
4. **Bot Execution**: If initialization succeeds, execute the bot via its `run` method
5. **Completion Handling**: Process completion (successful or failed), log results
6. **Process Termination**: Exit the process instance, increment completion counter
7. **Task Server Termination**: When all processes complete, shut down Task Server

Sources: [TaskServer/ProcessInstance.js:13-128]()

## Error Handling and Logging

The Task Server implements a robust logging and error handling system:

- Each process has a dedicated logger instance for tracking execution
- Initialization failures prevent bot execution and are properly logged
- Runtime errors during bot execution are captured and logged
- All logs are persisted before process termination
- Error information includes stack traces for debugging

The `WAIT_TIME_FOR_ALL_PROCESS_INSTANCES_TO_START` constant (set to 10000ms) prevents race conditions by ensuring all processes have time to initialize before any begin terminating.

Sources: [TaskServer/ProcessInstance.js:4-4](), [TaskServer/ProcessInstance.js:92-115]()

## Process Coordination and Shutdown

The Task Server implements a coordinated shutdown mechanism:

```javascript
function exitProcessInstance() {
    TS.projects.foundations.globals.processVariables.ENDED_PROCESSES_COUNTER++

    if (TS.projects.foundations.globals.processVariables.ENDED_PROCESSES_COUNTER === 
        TS.projects.foundations.globals.processVariables.TOTAL_PROCESS_INSTANCES_CREATED) {
        TS.projects.foundations.functionLibraries.nodeJSFunctions.exitProcess()
    }
}
```

This system:
- Tracks each completed process via the `ENDED_PROCESSES_COUNTER`
- Compares against `TOTAL_PROCESS_INSTANCES_CREATED` to determine when all are done
- Calls `exitProcess()` only when all processes have terminated
- Uses a timeout to prevent race conditions during startup/shutdown

Sources: [TaskServer/ProcessInstance.js:118-124]()

## Task Server Integration with Superalgos Ecosystem

The Task Server integrates with several other Superalgos components:

```mermaid
graph TD
    subgraph "Superalgos Platform"
        TS["Task Server"]
        PN["P2P Network"]
        AT["Algorithmic Trading"]
        BF["Bitcoin Factory ML"]
        DM["Data Mining"]
        PS["Plugin System"]
    end
    
    TS --> |"runs"| AT
    TS --> |"runs"| BF
    TS --> |"runs"| DM
    TS <--> |"connects via"| PN
    PS --> |"provides modules to"| TS
    
    class TS highlight
```

The Task Server serves as the execution engine for various automated processes within the Superalgos ecosystem, particularly focusing on running trading bots, data mining operations, and machine learning tasks.

Sources: [TaskServer/ProcessInstance.js:1-129]()

## Summary

The Task Server is a critical component of the Superalgos platform that provides an execution environment for automated processes. Through its process-based architecture, it ensures proper initialization, execution, error handling, and coordinated shutdown of all bot processes. This design allows for isolation between different bot executions, robust error handling, and efficient resource management.

---

# Page: Documentation and Education

# Documentation and Education

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/Exports.code-workspace](.vscode/Exports.code-workspace)
- [Exports/Docs/ExportDocumentationApp.js](Exports/Docs/ExportDocumentationApp.js)
- [Exports/Docs/Scripts/DocumentationDesignSpace.js](Exports/Docs/Scripts/DocumentationDesignSpace.js)
- [Exports/Docs/Scripts/DocumentationExporter.js](Exports/Docs/Scripts/DocumentationExporter.js)
- [Exports/Docs/Scripts/DocumentationGenerationUtilities.js](Exports/Docs/Scripts/DocumentationGenerationUtilities.js)
- [Exports/Docs/Scripts/DocumentationPageGlobals.js](Exports/Docs/Scripts/DocumentationPageGlobals.js)
- [Exports/Docs/Scripts/Logger.js](Exports/Docs/Scripts/Logger.js)
- [Exports/Docs/Scripts/SchemaGeneration.js](Exports/Docs/Scripts/SchemaGeneration.js)
- [Exports/Docs/Scripts/SearchEngine.js](Exports/Docs/Scripts/SearchEngine.js)
- [Exports/Docs/css/docs-static.css](Exports/Docs/css/docs-static.css)
- [Exports/Docs/index_base.html](Exports/Docs/index_base.html)
- [Exports/Docs/js/action-scripts.js](Exports/Docs/js/action-scripts.js)
- [Exports/Docs/js/search.js](Exports/Docs/js/search.js)
- [Exports/Docs/site-index.json](Exports/Docs/site-index.json)
- [Platform/WebServer/css/docs.css](Platform/WebServer/css/docs.css)
- [Platform/WebServer/locales/en/translation.json](Platform/WebServer/locales/en/translation.json)
- [Projects/Education/UI/Spaces/Docs-Space/MainSearchPage.js](Projects/Education/UI/Spaces/Docs-Space/MainSearchPage.js)
- [Projects/Education/UI/Spaces/Docs-Space/NavigationElements.js](Projects/Education/UI/Spaces/Docs-Space/NavigationElements.js)
- [Projects/Education/UI/Spaces/Docs-Space/SearchEngine.js](Projects/Education/UI/Spaces/Docs-Space/SearchEngine.js)
- [Projects/Education/UI/Spaces/Docs-Space/SearchResultsPage.js](Projects/Education/UI/Spaces/Docs-Space/SearchResultsPage.js)
- [Projects/Foundations/Icons/Arrow/arrow-orange-down.png](Projects/Foundations/Icons/Arrow/arrow-orange-down.png)
- [Projects/Foundations/Schemas/App-Schema/scripts-library.json](Projects/Foundations/Schemas/App-Schema/scripts-library.json)
- [Projects/Foundations/Schemas/App-Schema/sensor-bot-instance.json](Projects/Foundations/Schemas/App-Schema/sensor-bot-instance.json)
- [Projects/Foundations/Schemas/App-Schema/shapes.json](Projects/Foundations/Schemas/App-Schema/shapes.json)
- [Projects/Foundations/Schemas/App-Schema/signals-provider.json](Projects/Foundations/Schemas/App-Schema/signals-provider.json)
- [Projects/Foundations/Schemas/App-Schema/signals-providers.json](Projects/Foundations/Schemas/App-Schema/signals-providers.json)
- [Projects/Foundations/Schemas/App-Schema/situation.json](Projects/Foundations/Schemas/App-Schema/situation.json)
- [Projects/Foundations/Schemas/App-Schema/target-size-in-base-asset.json](Projects/Foundations/Schemas/App-Schema/target-size-in-base-asset.json)
- [Projects/Foundations/Schemas/App-Schema/task-manager.json](Projects/Foundations/Schemas/App-Schema/task-manager.json)
- [Projects/Foundations/Schemas/App-Schema/task.json](Projects/Foundations/Schemas/App-Schema/task.json)
- [Projects/Foundations/Schemas/App-Schema/template-script.json](Projects/Foundations/Schemas/App-Schema/template-script.json)
- [Projects/Foundations/Schemas/App-Schema/testing-trading-tasks.json](Projects/Foundations/Schemas/App-Schema/testing-trading-tasks.json)
- [Projects/Foundations/Schemas/App-Schema/text.json](Projects/Foundations/Schemas/App-Schema/text.json)
- [Projects/Foundations/Schemas/App-Schema/time-frame.json](Projects/Foundations/Schemas/App-Schema/time-frame.json)
- [Projects/Foundations/Schemas/App-Schema/time-machine.json](Projects/Foundations/Schemas/App-Schema/time-machine.json)
- [Projects/Foundations/Schemas/App-Schema/time-range.json](Projects/Foundations/Schemas/App-Schema/time-range.json)
- [Projects/Foundations/Schemas/App-Schema/timeline-chart.json](Projects/Foundations/Schemas/App-Schema/timeline-chart.json)
- [Projects/Foundations/Schemas/App-Schema/trading-bot-instance.json](Projects/Foundations/Schemas/App-Schema/trading-bot-instance.json)
- [Projects/Foundations/Schemas/App-Schema/trading-mine-products.json](Projects/Foundations/Schemas/App-Schema/trading-mine-products.json)
- [Projects/Foundations/Schemas/App-Schema/trading-mine-tasks.json](Projects/Foundations/Schemas/App-Schema/trading-mine-tasks.json)
- [Projects/Foundations/Schemas/App-Schema/trading-mines-data.json](Projects/Foundations/Schemas/App-Schema/trading-mines-data.json)
- [Projects/Foundations/Schemas/App-Schema/trading-process-instance.json](Projects/Foundations/Schemas/App-Schema/trading-process-instance.json)
- [Projects/Foundations/Schemas/App-Schema/trading-session-reference.json](Projects/Foundations/Schemas/App-Schema/trading-session-reference.json)
- [Projects/Foundations/Schemas/App-Schema/trading.json](Projects/Foundations/Schemas/App-Schema/trading.json)
- [Projects/Foundations/Schemas/App-Schema/twitter-bot.json](Projects/Foundations/Schemas/App-Schema/twitter-bot.json)
- [Projects/Foundations/Schemas/App-Schema/user-account.json](Projects/Foundations/Schemas/App-Schema/user-account.json)
- [Projects/Foundations/Schemas/App-Schema/user-defined-parameters.json](Projects/Foundations/Schemas/App-Schema/user-defined-parameters.json)
- [Projects/Social-Trading/Icons/social-trading-bot-reference.png](Projects/Social-Trading/Icons/social-trading-bot-reference.png)
- [Projects/Social-Trading/Schemas/App-Schema/social-trading-bot-reference.json](Projects/Social-Trading/Schemas/App-Schema/social-trading-bot-reference.json)
- [export-docs.js](export-docs.js)

</details>



The Documentation and Education system in Superalgos provides robust infrastructure for generating, managing, and delivering technical documentation as well as educational materials. This system transforms schema definitions into structured, searchable, and stylized HTML documentation while supporting multi-language content, interactive tutorials, and educational resources.

For information about the tutorial system specifically, see [Tutorial and Workspace System](#7.2).

## Documentation System Architecture

The Documentation and Education system follows a well-defined architecture that processes schema definitions from various projects and transforms them into consumable documentation.

```mermaid
flowchart TD
    subgraph "Schema Definitions"
        AppSchema["App Schema"]
        DocsNodeSchema["Docs Node Schema"]
        DocsConceptSchema["Docs Concept Schema"]
        DocsTopicSchema["Docs Topic Schema"]
        DocsTutorialSchema["Docs Tutorial Schema"]
        DocsReviewSchema["Docs Review Schema"]
        DocsBookSchema["Docs Book Schema"]
    end

    subgraph "Generation Process"
        SchemaLoading["Schema Loading\nconvertProjectsToSchemas()"]
        DocExporter["Documentation Exporter\ndocumentationExporter"]
        HTMLRenderer["HTML Rendering\nrender()"]
        AssetHandling["Asset Handling\ncopyProjectAssets()"]
        SearchIndexing["Search Indexing\nsetUpSearchEngine()"]
    end

    subgraph "Output"
        HTMLDocs["HTML Documentation"]
        SearchIndex["Search Index Files"]
        Assets["Images & Icons"]
        CSS["Styling"]
        JS["JavaScript"]
    end

    SchemaDefinitions --> SchemaLoading
    SchemaLoading --> DocExporter
    DocExporter --> HTMLRenderer
    HTMLRenderer --> HTMLDocs
    DocExporter --> AssetHandling
    AssetHandling --> Assets
    SchemaLoading --> SearchIndexing
    SearchIndexing --> SearchIndex
    
    CSSFiles["CSS Files\ndocs.css, docs-static.css"] --> CSS
    JSFiles["JS Files\nsearch.js, action-scripts.js"] --> JS
    
    CSS --> HTMLDocs
    JS --> HTMLDocs
```

Sources:
- [export-docs.js:29-278]()
- [Exports/Docs/Scripts/DocumentationExporter.js:1-639]()
- [Exports/Docs/ExportDocumentationApp.js:1-87]()
- [Exports/Docs/Scripts/SchemaGeneration.js:1-54]()

## Schema to Document Transformation

The system utilizes various schema types to transform structured definitions into comprehensive documentation.

```mermaid
flowchart LR
    subgraph "SchemasByProject" 
        ProjectSchemas["Project Schemas Map"]
    end

    subgraph "SchemaTypes" 
        A["App-Schema"]
        N["Node"]
        C["Concept"]
        T["Topic"]
        TU["Tutorial"]
        R["Review"]
        B["Book"]
    end

    subgraph "DocumentationExporter"
        Initialize["initialize()"]
        Render["render()"]
        BuildHTML["buildHtmlPage()"]
        Write["write()"]
        Finalize["finalize()"]
    end

    ProjectSchemas --> Initialize
    SchemaTypes --> Initialize
    Initialize --> Render
    Render --> BuildHTML
    BuildHTML --> Write
    Write --> Finalize

    subgraph "Output Files" 
        HTML["HTML Pages"]
        Assets["Images & Icons"]
        IndexPages["Index Pages"]
    end

    Write --> HTML
    Write --> IndexPages
```

Sources:
- [Exports/Docs/Scripts/DocumentationExporter.js:46-648]()
- [Exports/Docs/ExportDocumentationApp.js:10-52]()
- [Exports/Docs/Scripts/SchemaGeneration.js:6-49]()

## Documentation Rendering Process

The system processes schema documents through a series of steps to generate HTML documentation with proper styling, navigation, and interactive elements.

### Rendering Components and Flow

```mermaid
sequenceDiagram
    participant ED as ExportDocumentation
    participant Schema as SchemaLoader
    participant Exporter as DocExporter
    participant DesignSpace as DesignSpace
    participant Utilities as DocUtilities
    participant Search as SearchEngine
    
    ED->>Schema: convertProjectsToSchemas()
    Schema-->>ED: Schema objects
    ED->>DesignSpace: initialize()
    DesignSpace-->>ED: Loaded icons
    
    loop For each project and category
        ED->>Exporter: initialize()
        ED->>Exporter: render()
        Exporter->>Schema: Get schema document
        Schema-->>Exporter: Schema document
        Exporter->>Exporter: buildHtmlPage()
        Exporter->>Utilities: addToolTips(), parseTable(), etc.
        Utilities-->>Exporter: Processed HTML content
        Exporter->>Exporter: add navigation & TOC
        Exporter-->>ED: Rendered document
        ED->>Exporter: write()
        Exporter-->>ED: File path
        ED->>Exporter: finalize()
    end
    
    ED->>DesignSpace: copyWebServerData()
    ED->>DesignSpace: copyCustomJsScripts()
    ED->>DesignSpace: copyCustomCssScripts()
    ED->>Search: setUpSearchEngine()
```

Sources:
- [Exports/Docs/Scripts/DocumentationExporter.js:46-190]()
- [export-docs.js:29-174]()
- [Exports/Docs/ExportDocumentationApp.js:10-44]()

### Page Structure Generation

When rendering documentation, each document is processed through multiple stages to create a complete HTML page with proper structure:

1. Initialization - Setting up the document object
2. Schema document retrieval - Getting the appropriate schema for the current document
3. HTML page building - Converting schema to HTML
4. Definition table addition - Adding definition and associated icons
5. Content generation - Processing paragraphs based on their style
6. Navigation elements - Adding topic/tutorial navigation if appropriate
7. Search functionality - Including search capability
8. Final HTML assembly and output

Sources:
- [Exports/Docs/Scripts/DocumentationExporter.js:67-102]()
- [Exports/Docs/Scripts/DocumentationExporter.js:190-577]()
- [Exports/Docs/Scripts/DocumentationPageGlobals.js:1-189]()

## Design Elements and Assets Management

The documentation system handles icons, images, and other visual assets for inclusion in documentation pages. The `DocumentationDesignSpace` module manages these elements.

```mermaid
flowchart TD
    subgraph "Asset Management"
        Init["initialize()"]
        LoadIcons["retrieveIcons()"]
        BuildMap["buildIconByProjectAndTypeMap()"]
        CopyAssets["copyProjectAssets()"]
        CopyWebServer["copyWebServerData()"]
        CopyJS["copyCustomJsScripts()"]
        CopyCSS["copyCustomCssScripts()"]
        CopyFavicon["copyFavicon()"]
    end

    subgraph "Icon Retrieval"
        GetByName["getIconByProjectAndName()"]
        GetByType["getIconByProjectAndType()"]
        GetByExternal["getIconByExternalSource()"]
    end

    subgraph "Asset Storage"
        ProjectIcons["PROJECT_ICONS Map"]
        ByName["byName Map"]
        ByType["byType Map"]
    end

    Init --> LoadIcons
    LoadIcons --> BuildMap
    Init --> ProjectIcons
    ProjectIcons --> ByName
    ProjectIcons --> ByType
    
    GetByName --> ByName
    GetByType --> ByType
    GetByExternal --> ByName
    
    CopyAssets --> FileCopy["copyFile(), copyDir()"]
    CopyWebServer --> FileCopy
    CopyJS --> FileCopy
    CopyCSS --> FileCopy
    CopyFavicon --> FileCopy
```

Sources:
- [Exports/Docs/Scripts/DocumentationDesignSpace.js:11-298]()
- [export-docs.js:151-154]()

## Search Functionality

The Documentation and Education system includes a powerful search engine that indexes content and provides search capabilities across all documentation.

### Search Indexing and Query Process

```mermaid
flowchart TD
    subgraph "Search Engine Setup"
        InitSearch["setUpSearchEngine()"]
        ProcessSchemas["Process Schema Types"]
        ExtractText["extractTextContentFromSchemaDocs()"]
        WriteIndex["Write search.json files"]
        UpdateJS["updateSearchJsWithProjectFiles()"]
    end

    subgraph "Client-Side Search"
        FlexSearch["FlexSearch Document Index"]
        DocumentSearch["documentIndex.search()"]
        RenderResults["renderSearchResults()"]
        BuildHTML["buildHTML()"]
    end

    InitSearch --> ProcessSchemas
    ProcessSchemas --> ExtractText
    ExtractText --> WriteIndex
    WriteIndex --> UpdateJS
    
    FlexSearch --> DocumentSearch
    DocumentSearch --> RenderResults
    RenderResults --> BuildHTML
```

Sources:
- [Exports/Docs/Scripts/SearchEngine.js:1-123]()
- [Exports/Docs/js/search.js:1-313]()
- [Projects/Education/UI/Spaces/Docs-Space/SearchEngine.js:1-310]()
- [Projects/Education/UI/Spaces/Docs-Space/SearchResultsPage.js:1-182]()

## Multi-Language Support

The Documentation and Education system includes robust support for translations, allowing documentation to be presented in multiple languages.

```mermaid
flowchart TD
    subgraph "Translation Structure"
        Definition["Definition Object\n{text, translations[]}"]
        Paragraph["Paragraph Object\n{style, text, translations[]}"]
        Translation["Translation Object\n{language, text, updated}"]
    end

    subgraph "Language Processing"
        GetText["getTextBasedOnLanguage()"]
        SetText["setTextBasedOnLanguage()"]
        AddWarning["addWarningIfTranslationIsOutdated()"]
        ToggleLang["toggleTranlationGroups()"]
    end

    subgraph "UI Components"
        TransGroup["Translation Group <div>"]
        LangSelector["Language Selector"]
        TransOptions["Translation Options"]
    end

    Definition --> Translation
    Paragraph --> Translation
    
    GetText --> Definition
    GetText --> Paragraph
    SetText --> Definition
    SetText --> Paragraph
    AddWarning --> Translation
    
    TransGroup --> GetText
    LangSelector --> ToggleLang
    ToggleLang --> TransGroup
    TransOptions --> ToggleLang
```

Sources:
- [Exports/Docs/Scripts/DocumentationGenerationUtilities.js:127-198]()
- [Exports/Docs/Scripts/DocumentationPageGlobals.js:10-24]()
- [Exports/Docs/Scripts/DocumentationPageGlobals.js:141-170]()
- [Exports/Docs/js/action-scripts.js:15-68]()

## Command-Line Export Tool

The Documentation and Education system includes a command-line tool for exporting documentation, which is essential for generating static documentation websites.

The main export tool processes all projects and schema types to create a complete documentation website with search capability and styling.

```mermaid
flowchart TD
    EntryPoint["export-docs.js"]
    SetupEnv["Set up environment"]
    LoadProjects["Load project schemas"]
    InitDependencies["Initialize dependencies"]
    InitDesignSpace["Initialize design space"]
    ProcessProject["Process each project"]
    ProcessCategory["Process each category"]
    BuildIndex["Build index page"]
    SetupSearch["Set up search engine"]
    
    EntryPoint --> SetupEnv
    SetupEnv --> LoadProjects
    LoadProjects --> InitDependencies
    InitDependencies --> InitDesignSpace
    InitDesignSpace --> ProcessProject
    ProcessProject --> ProcessCategory
    ProcessCategory --> BuildIndex
    BuildIndex --> SetupSearch
    
    subgraph "Command Line Options"
        LocalDir["--local-directory (-l)"]
        RemoteDir["--remote-directory (-r)"]
        Bots["--bots (-b)"]
        SHTML["--sthml"]
    end
    
    LocalDir --> SetupEnv
    RemoteDir --> SetupEnv
    Bots --> SetupSearch
    SHTML --> ProcessCategory
```

Sources:
- [export-docs.js:1-278]()
- [Exports/Docs/ExportDocumentationApp.js:1-87]()

## HTML Structure and Styling

Documentation pages use a consistent HTML structure with CSS styling to provide a clean, readable interface for documentation content.

### HTML Structure

Each documentation page follows a consistent structure:

1. Document head with title and meta information
2. Navigation bar with search functionality
3. Content area with documentation content
4. Footer with links to community resources

The styling is primarily handled through several CSS files:

- `docs.css` - Main documentation styling
- `docs-static.css` - Static elements styling
- `main.css` - Base site styling
- `font-awasome.css` - Icon styling

Sources:
- [Platform/WebServer/css/docs.css:1-1100]()
- [Exports/Docs/css/docs-static.css:1-209]()
- [Exports/Docs/index_base.html:1-44]()
- [Exports/Docs/Scripts/DocumentationPageGlobals.js:55-134]()

## Documentation Integration with Platform

The Documentation and Education system is integrated with the broader Superalgos platform, providing context-specific documentation and educational resources.

```mermaid
flowchart TD
    subgraph "Platform Components"
        Node["Platform Nodes"]
        Workspace["Workspace"]
        DesignSpace["Design Space"]
        ChartingSpace["Charting Space"]
        DocsSpace["Docs Space"]
    end
    
    subgraph "Documentation System"
        SchemaDoc["Schema Documents"]
        HTMLDoc["HTML Documentation"]
        Search["Search Functionality"]
        Navigation["Navigation System"]
    end
    
    Node --> SchemaDoc
    SchemaDoc --> HTMLDoc
    HTMLDoc --> DocsSpace
    Search --> DocsSpace
    Navigation --> DocsSpace
    
    DocsSpace --> DesignSpace
    DocsSpace --> ChartingSpace
    DocsSpace --> Workspace
```

Sources:
- [Platform/WebServer/locales/en/translation.json:59-65]()
- [.vscode/Exports.code-workspace:1-36]()
- [Projects/Education/UI/Spaces/Docs-Space/NavigationElements.js:1-30]()

## Schema Document Structure

The Documentation and Education system relies on a well-structured schema system for organizing and presenting documentation content. Here's a breakdown of the schema types and their structure:

| Schema Type | Key | Purpose |
|-------------|-----|---------|
| App-Schema | appSchema | Defines platform nodes and UI components |
| Node | docsNodeSchema | Documentation for platform nodes |
| Concept | docsConceptSchema | Conceptual documentation |
| Topic | docsTopicSchema | Topic-based documentation collections |
| Tutorial | docsTutorialSchema | Step-by-step educational content |
| Review | docsReviewSchema | Documentation reviews |
| Book | docsBookSchema | Book-format documentation |

Each schema document contains:
- Type information
- Definition text
- Translation entries
- Paragraphs with styles for formatting
- Additional metadata (topic, tutorial, page numbers, etc.)

Sources:
- [Exports/Docs/Scripts/SchemaGeneration.js:6-49]()
- [Exports/Docs/Scripts/DocumentationExporter.js:1-43]()
- [Exports/Docs/Scripts/DocumentationGenerationUtilities.js:1-33]()

## Conclusion

The Documentation and Education system in Superalgos provides a comprehensive solution for creating, managing, and delivering technical documentation and educational content. Through its schema-based approach, multi-language support, and integration with the platform, it enables effective knowledge sharing and learning for users of all levels.

The modular architecture allows for extensibility and customization, while the command-line export tool enables static documentation generation for web deployment.

Sources:
- [export-docs.js:1-278]()
- [Exports/Docs/Scripts/DocumentationExporter.js:1-648]()
- [Exports/Docs/ExportDocumentationApp.js:1-87]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/Exports.code-workspace](.vscode/Exports.code-workspace)
- [Exports/Docs/ExportDocumentationApp.js](Exports/Docs/ExportDocumentationApp.js)
- [Exports/Docs/Scripts/DocumentationDesignSpace.js](Exports/Docs/Scripts/DocumentationDesignSpace.js)
- [Exports/Docs/Scripts/DocumentationExporter.js](Exports/Docs/Scripts/DocumentationExporter.js)
- [Exports/Docs/Scripts/DocumentationGenerationUtilities.js](Exports/Docs/Scripts/DocumentationGenerationUtilities.js)
- [Exports/Docs/Scripts/DocumentationPageGlobals.js](Exports/Docs/Scripts/DocumentationPageGlobals.js)
- [Exports/Docs/Scripts/Logger.js](Exports/Docs/Scripts/Logger.js)
- [Exports/Docs/Scripts/SchemaGeneration.js](Exports/Docs/Scripts/SchemaGeneration.js)
- [Exports/Docs/Scripts/SearchEngine.js](Exports/Docs/Scripts/SearchEngine.js)
- [Exports/Docs/css/docs-static.css](Exports/Docs/css/docs-static.css)
- [Exports/Docs/index_base.html](Exports/Docs/index_base.html)
- [Exports/Docs/js/action-scripts.js](Exports/Docs/js/action-scripts.js)
- [Exports/Docs/js/search.js](Exports/Docs/js/search.js)
- [Exports/Docs/site-index.json](Exports/Docs/site-index.json)
- [Platform/WebServer/css/docs.css](Platform/WebServer/css/docs.css)
- [Platform/WebServer/locales/en/translation.json](Platform/WebServer/locales/en/translation.json)
- [Projects/Education/UI/Spaces/Docs-Space/MainSearchPage.js](Projects/Education/UI/Spaces/Docs-Space/MainSearchPage.js)
- [Projects/Education/UI/Spaces/Docs-Space/NavigationElements.js](Projects/Education/UI/Spaces/Docs-Space/NavigationElements.js)
- [Projects/Education/UI/Spaces/Docs-Space/SearchEngine.js](Projects/Education/UI/Spaces/Docs-Space/SearchEngine.js)
- [Projects/Education/UI/Spaces/Docs-Space/SearchResultsPage.js](Projects/Education/UI/Spaces/Docs-Space/SearchResultsPage.js)
- [Projects/Foundations/Icons/Arrow/arrow-orange-down.png](Projects/Foundations/Icons/Arrow/arrow-orange-down.png)
- [Projects/Foundations/Schemas/App-Schema/scripts-library.json](Projects/Foundations/Schemas/App-Schema/scripts-library.json)
- [Projects/Foundations/Schemas/App-Schema/sensor-bot-instance.json](Projects/Foundations/Schemas/App-Schema/sensor-bot-instance.json)
- [Projects/Foundations/Schemas/App-Schema/shapes.json](Projects/Foundations/Schemas/App-Schema/shapes.json)
- [Projects/Foundations/Schemas/App-Schema/signals-provider.json](Projects/Foundations/Schemas/App-Schema/signals-provider.json)
- [Projects/Foundations/Schemas/App-Schema/signals-providers.json](Projects/Foundations/Schemas/App-Schema/signals-providers.json)
- [Projects/Foundations/Schemas/App-Schema/situation.json](Projects/Foundations/Schemas/App-Schema/situation.json)
- [Projects/Foundations/Schemas/App-Schema/target-size-in-base-asset.json](Projects/Foundations/Schemas/App-Schema/target-size-in-base-asset.json)
- [Projects/Foundations/Schemas/App-Schema/task-manager.json](Projects/Foundations/Schemas/App-Schema/task-manager.json)
- [Projects/Foundations/Schemas/App-Schema/task.json](Projects/Foundations/Schemas/App-Schema/task.json)
- [Projects/Foundations/Schemas/App-Schema/template-script.json](Projects/Foundations/Schemas/App-Schema/template-script.json)
- [Projects/Foundations/Schemas/App-Schema/testing-trading-tasks.json](Projects/Foundations/Schemas/App-Schema/testing-trading-tasks.json)
- [Projects/Foundations/Schemas/App-Schema/text.json](Projects/Foundations/Schemas/App-Schema/text.json)
- [Projects/Foundations/Schemas/App-Schema/time-frame.json](Projects/Foundations/Schemas/App-Schema/time-frame.json)
- [Projects/Foundations/Schemas/App-Schema/time-machine.json](Projects/Foundations/Schemas/App-Schema/time-machine.json)
- [Projects/Foundations/Schemas/App-Schema/time-range.json](Projects/Foundations/Schemas/App-Schema/time-range.json)
- [Projects/Foundations/Schemas/App-Schema/timeline-chart.json](Projects/Foundations/Schemas/App-Schema/timeline-chart.json)
- [Projects/Foundations/Schemas/App-Schema/trading-bot-instance.json](Projects/Foundations/Schemas/App-Schema/trading-bot-instance.json)
- [Projects/Foundations/Schemas/App-Schema/trading-mine-products.json](Projects/Foundations/Schemas/App-Schema/trading-mine-products.json)
- [Projects/Foundations/Schemas/App-Schema/trading-mine-tasks.json](Projects/Foundations/Schemas/App-Schema/trading-mine-tasks.json)
- [Projects/Foundations/Schemas/App-Schema/trading-mines-data.json](Projects/Foundations/Schemas/App-Schema/trading-mines-data.json)
- [Projects/Foundations/Schemas/App-Schema/trading-process-instance.json](Projects/Foundations/Schemas/App-Schema/trading-process-instance.json)
- [Projects/Foundations/Schemas/App-Schema/trading-session-reference.json](Projects/Foundations/Schemas/App-Schema/trading-session-reference.json)
- [Projects/Foundations/Schemas/App-Schema/trading.json](Projects/Foundations/Schemas/App-Schema/trading.json)
- [Projects/Foundations/Schemas/App-Schema/twitter-bot.json](Projects/Foundations/Schemas/App-Schema/twitter-bot.json)
- [Projects/Foundations/Schemas/App-Schema/user-account.json](Projects/Foundations/Schemas/App-Schema/user-account.json)
- [Projects/Foundations/Schemas/App-Schema/user-defined-parameters.json](Projects/Foundations/Schemas/App-Schema/user-defined-parameters.json)
- [Projects/Social-Trading/Icons/social-trading-bot-reference.png](Projects/Social-Trading/Icons/social-trading-bot-reference.png)
- [Projects/Social-Trading/Schemas/App-Schema/social-trading-bot-reference.json](Projects/Social-Trading/Schemas/App-Schema/social-trading-bot-reference.json)
- [export-docs.js](export-docs.js)

</details>



The Documentation System in Superalgos is responsible for generating, organizing, and presenting documentation content across the platform. This system enables the transformation of schema-based documentation definitions into static HTML pages with advanced features like multi-language support, search capabilities, and interactive navigation.

## Overview of Documentation System

The Documentation System provides a structured approach to generating comprehensive documentation for different components within Superalgos. It processes various documentation schema types and renders them as navigable HTML pages with consistent styling and functionality.

```mermaid
flowchart TD
    subgraph "Documentation System Components"
        ExportDocs["Export Process (export-docs.js)"]
        SchemaGen["Schema Generation"]
        DocExporter["Documentation Exporter"]
        DesignSpace["Design Space"]
        SearchEngine["Search Engine"]
        PageGlobals["Page Globals"]
    end

    ExportDocs --> SchemaGen
    ExportDocs --> DocExporter
    ExportDocs --> DesignSpace
    ExportDocs --> SearchEngine
    
    SchemaGen --> DocExporter
    DesignSpace --> DocExporter
    DocExporter --> SearchEngine
    PageGlobals --> DocExporter
```

Sources:
- [export-docs.js:29-278]()
- [Exports/Docs/ExportDocumentationApp.js:1-87]()
- [Exports/Docs/Scripts/DocumentationExporter.js:1-641]()
- [Exports/Docs/Scripts/DocumentationDesignSpace.js:1-298]()
- [Exports/Docs/Scripts/SearchEngine.js:1-123]()

## Documentation Schema Types

The system supports multiple types of documentation, each with their own schema structure and purpose:

| Schema Type | Description | Purpose |
|-------------|-------------|---------|
| App-Schema | Application component definitions | Defines UI objects and functionality |
| Node | Node documentation | Explains individual nodes in the system |
| Concept | Concept documentation | Describes conceptual elements |
| Topic | Topic documentation | Multi-page explanations of broader topics |
| Tutorial | Tutorial documentation | Step-by-step guides |
| Review | Review documentation | Review collections |
| Book | Book documentation | Comprehensive documentation in book format |
| Workspace | Workspace documentation | Explains workspaces |

Documentation schemas are stored in JSON format and follow a consistent structure that enables the exporter to process them into HTML content.

Sources:
- [Exports/Docs/Scripts/SchemaGeneration.js:1-54]()
- [export-docs.js:107-121]()

## Documentation Generation Process

The documentation generation process transforms schema definitions into HTML pages through a series of coordinated steps:

```mermaid
flowchart TD
    subgraph "Documentation Generation Flow"
        Start(["Start Process"])
        LoadSchema["Load Project Schemas"]
        InitDesign["Initialize Design Space"]
        ProcessProject["Process Projects"]
        ProcessCategory["Process Categories"]
        RenderDoc["Render Document"]
        BuildIndex["Build Index Pages"]
        SetupSearch["Setup Search Engine"]
        End(["End Process"])
    end
    
    Start --> LoadSchema
    LoadSchema --> InitDesign
    InitDesign --> ProcessProject
    ProcessProject --> ProcessCategory
    ProcessCategory --> RenderDoc
    RenderDoc --> BuildIndex
    BuildIndex --> SetupSearch
    SetupSearch --> End
```

Sources:
- [export-docs.js:31-167]()
- [Exports/Docs/ExportDocumentationApp.js:10-86]()

### Document Rendering Process

Each document is rendered through the following detailed process:

```mermaid
flowchart TD
    subgraph "Document Rendering Process"
        GetSchema["Get Schema Document"]
        BuildHTML["Build HTML Content"]
        AddDefinition["Add Definition Table"]
        AddContent["Add Content Paragraphs"]
        AddNavigation["Add Navigation Elements"]
        AddImages["Add Images"]
        WriteFile["Write HTML File"]
    end
    
    GetSchema --> BuildHTML
    BuildHTML --> AddDefinition
    AddDefinition --> AddContent
    AddContent --> AddNavigation
    AddNavigation --> AddImages
    AddImages --> WriteFile
```

Sources:
- [Exports/Docs/Scripts/DocumentationExporter.js:111-576]()

## Schema Document Structure

Documentation schemas follow a consistent structure that determines how content is displayed:

```mermaid
classDiagram
    class SchemaDocument {
        type: string
        definition: Definition
        paragraphs: Paragraph[]
        nodeId: string (optional)
        topic: string (optional)
        tutorial: string (optional)
        review: string (optional)
        pageNumber: number (optional)
    }
    
    class Definition {
        text: string
        translations: Translation[]
        icon: Icon (optional)
    }
    
    class Paragraph {
        style: string
        text: string
        translations: Translation[]
    }
    
    class Translation {
        language: string
        text: string
        updated: number
    }
    
    SchemaDocument --> Definition: contains
    SchemaDocument --> Paragraph: contains[0..*]
    Definition --> Translation: contains[0..*]
    Paragraph --> Translation: contains[0..*]
```

The paragraphs array contains the main content of the document, with each paragraph having a style that determines how it's rendered. Common paragraph styles include:

- **Text**: Standard paragraph
- **Title**: Section title
- **Note**: Important notes
- **Error**: Error messages
- **Success**: Success messages
- **Warning**: Warning messages
- **Include**: Includes content from another document
- **Placeholder**: Placeholder for dynamic content
- **Chapter**: Chapter reference for books

Sources:
- [Exports/Docs/Scripts/DocumentationExporter.js:4-43]()
- [Exports/Docs/Scripts/DocumentationGenerationUtilities.js:1-33]()

## Multi-language Support

The Documentation System provides built-in support for multiple languages through translation entries in schema documents:

```mermaid
flowchart TD
    subgraph "Language Processing"
        CheckTranslations["Check for Translations"]
        GetLanguage["Get Current Language"]
        GetText["Get Text Based on Language"]
        AddTranslations["Add Translation Group"]
        ToggleVisibility["Toggle Visibility Based on Language"]
    end
    
    CheckTranslations --> GetLanguage
    GetLanguage --> GetText
    GetText --> AddTranslations
    AddTranslations --> ToggleVisibility
```

The system supports the following languages:
- English (default)
- Spanish
- Russian
- Italian
- German
- French
- Chinese (Simplified)
- Bahasa
- Turkish
- Dutch
- Arabic
- Greek

Sources:
- [Exports/Docs/Scripts/DocumentationGenerationUtilities.js:127-198]()
- [Exports/Docs/Scripts/DocumentationPageGlobals.js:11-24]()
- [Exports/Docs/js/action-scripts.js:15-66]()

## Search Functionality

The Documentation System includes a robust search engine that indexes all documentation content for quick access:

```mermaid
flowchart TD
    subgraph "Search System"
        IndexDocs["Index Documents"]
        BuildIndex["Build Search Index"]
        GenerateJSON["Generate Search JSON Files"]
        PrepareUI["Prepare Search UI"]
        SearchInput["Process Search Input"]
        DisplayResults["Display Search Results"]
    end
    
    IndexDocs --> BuildIndex
    BuildIndex --> GenerateJSON
    GenerateJSON --> PrepareUI
    PrepareUI --> SearchInput
    SearchInput --> DisplayResults
```

The search engine indexes document content at build time and generates JSON files for each project, which are loaded by the client-side search implementation.

Sources:
- [Exports/Docs/Scripts/SearchEngine.js:1-123]()
- [Projects/Education/UI/Spaces/Docs-Space/SearchEngine.js:1-284]()
- [Projects/Education/UI/Spaces/Docs-Space/SearchResultsPage.js:1-182]()
- [Exports/Docs/js/search.js:1-329]()

## Documentation Exporter

The Documentation Exporter is the core component responsible for transforming schema documents into HTML content:

```mermaid
classDiagram
    class DocumentationExporter {
        docsSchemaDocument
        currentDocumentBeingRendered
        currentBookBeingRendered
        currentLanguageCode
        render()
        initialize()
        finalize()
        write()
    }
    
    class DocumentationGenerationUtilities {
        buildOrderedPageIndex()
        addWarningIfTranslationIsOutdated()
        getTextBasedOnLanguage()
        setTextBasedOnLanguage()
        parseGIF()
        parsePNG()
        parseTable()
        parseLink()
        parseYoutube()
        addToolTips()
    }
    
    class DocumentationDesignSpace {
        getIconByProjectAndName()
        getIconByProjectAndType()
        initialize()
        copyProjectAssets()
        copyWebServerData()
        copyCustomJsScripts()
        copyCustomCssScripts()
        copyFavicon()
    }
    
    DocumentationExporter --> DocumentationGenerationUtilities: uses
    DocumentationExporter --> DocumentationDesignSpace: uses
```

The exporter processes each schema document, applies formatting and styling, and generates the final HTML output.

Sources:
- [Exports/Docs/Scripts/DocumentationExporter.js:46-641]()
- [Exports/Docs/Scripts/DocumentationGenerationUtilities.js:35-62]()
- [Exports/Docs/Scripts/DocumentationDesignSpace.js:12-27]()

## Page Structure and Styling

Documentation pages follow a consistent structure and styling to ensure readability and navigation:

```mermaid
flowchart TD
    subgraph "Page Structure"
        HTML["HTML Document"]
        Head["Head Section"]
        Body["Body Section"]
        Navigation["Navigation Elements"]
        Content["Content Container"]
        SearchBox["Search Box"]
        MainContent["Main Content"]
        Footer["Footer"]
    end
    
    HTML --> Head
    HTML --> Body
    Body --> Navigation
    Body --> Content
    Content --> SearchBox
    Content --> MainContent
    Body --> Footer
```

The styling is provided through several CSS files that define the appearance of documentation elements:
- main.css: Core styling
- docs.css: Documentation-specific styling
- docs-static.css: Static overrides for the documentation
- font-awasome.css: Icon font

Sources:
- [Platform/WebServer/css/docs.css:1-250]()
- [Exports/Docs/css/docs-static.css:1-208]()
- [Exports/Docs/index_base.html:1-44]()
- [Exports/Docs/Scripts/DocumentationPageGlobals.js:55-134]()

## Command-Line Interface

The documentation export process can be controlled through a command-line interface with various options:

| Option | Description | Default |
|--------|-------------|---------|
| --local-directory, -l | The local directory where files will be written | My-Data-Storage/_site |
| --remote-directory, -r | The remote directory where files will be served from | My-Data-Storage/_site |
| --bots | Flag to prevent creation of robots.txt file | false |
| --shtml | Output in .shtml format instead of .html | false |

Sources:
- [export-docs.js:5-27]()

## Integration with the Platform

The Documentation System integrates with the larger Superalgos platform through schema references and component interactions:

```mermaid
flowchart TD
    subgraph "Platform Integration"
        DocSystem["Documentation System"]
        ProjectSchemas["Project Schemas"]
        DesignSpace["Design Space"]
        UIComponents["UI Components"]
        UserApps["User Apps"]
    end
    
    DocSystem --> ProjectSchemas: "Reads"
    DocSystem --> DesignSpace: "Uses assets from"
    DocSystem --> UIComponents: "Documents"
    DocSystem --> UserApps: "Documents"
    
    ProjectSchemas --> UIComponents: "Defines"
```

The documentation system reads schema definitions from the same sources that define the platform's UI components, ensuring documentation stays aligned with the actual implementation.

Sources:
- [export-docs.js:98-100]()
- [Projects/Foundations/Schemas/App-Schema/task.json:1-252]()
- [Projects/Foundations/Schemas/App-Schema/trading-bot-instance.json:1-72]()

## Conclusion

The Documentation System provides a comprehensive solution for generating, organizing, and presenting documentation within the Superalgos platform. Its schema-based approach ensures consistency across documentation types while supporting features like multi-language content, search functionality, and interactive navigation. The system's modular design allows for extension and customization while maintaining a unified documentation experience.

---

# Page: Tutorial and Workspace System

# Tutorial and Workspace System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Platform/Client/Http-Routes/list-workspaces.js](Platform/Client/Http-Routes/list-workspaces.js)
- [Platform/Client/Http-Routes/load-my-workspace.js](Platform/Client/Http-Routes/load-my-workspace.js)
- [Platform/Client/Http-Routes/save-workspace.js](Platform/Client/Http-Routes/save-workspace.js)
- [Platform/UI/AppPostLoader.js](Platform/UI/AppPostLoader.js)
- [Platform/UI/Globals.js](Platform/UI/Globals.js)
- [Platform/WebServer/css/menu.css](Platform/WebServer/css/menu.css)
- [Platform/WebServer/css/tutorial.css](Platform/WebServer/css/tutorial.css)
- [Platform/WebServer/index.html](Platform/WebServer/index.html)
- [Projects/Education/Schemas/App-Schema/docs-space-settings.json](Projects/Education/Schemas/App-Schema/docs-space-settings.json)
- [Projects/Education/Schemas/App-Schema/docs-space-style.json](Projects/Education/Schemas/App-Schema/docs-space-style.json)
- [Projects/Education/Schemas/App-Schema/docs-space.json](Projects/Education/Schemas/App-Schema/docs-space.json)
- [Projects/Education/Schemas/App-Schema/education-project.json](Projects/Education/Schemas/App-Schema/education-project.json)
- [Projects/Education/Schemas/App-Schema/tutorial-step.json](Projects/Education/Schemas/App-Schema/tutorial-step.json)
- [Projects/Education/Schemas/App-Schema/tutorial-topic.json](Projects/Education/Schemas/App-Schema/tutorial-topic.json)
- [Projects/Education/Schemas/App-Schema/tutorial.json](Projects/Education/Schemas/App-Schema/tutorial.json)
- [Projects/Education/UI/Spaces/Docs-Space/DocumentPage.js](Projects/Education/UI/Spaces/Docs-Space/DocumentPage.js)
- [Projects/Education/UI/Spaces/Tutorial-Space/TutorialSpace.js](Projects/Education/UI/Spaces/Tutorial-Space/TutorialSpace.js)
- [Projects/Education/UI/Utilities/Tutorial.js](Projects/Education/UI/Utilities/Tutorial.js)
- [Projects/ProjectsMenu.json](Projects/ProjectsMenu.json)
- [Projects/Visual-Scripting/UI/Node-Action-Functions/UiObjectsFromNodes.js](Projects/Visual-Scripting/UI/Node-Action-Functions/UiObjectsFromNodes.js)
- [Projects/Workspaces/UI/Spaces/Design-Space/Workspace.js](Projects/Workspaces/UI/Spaces/Design-Space/Workspace.js)
- [Projects/Workspaces/UI/Spaces/Workspace-Space/WorkspaceSpace.js](Projects/Workspaces/UI/Spaces/Workspace-Space/WorkspaceSpace.js)
- [Projects/Workspaces/UI/System-Action-Functions/SystemActionSwitch.js](Projects/Workspaces/UI/System-Action-Functions/SystemActionSwitch.js)
- [Projects/Workspaces/UI/System-Action-Functions/WorkspaceFunctions.js](Projects/Workspaces/UI/System-Action-Functions/WorkspaceFunctions.js)

</details>



The Tutorial and Workspace System provides the interactive learning environment and customizable working areas within Superalgos. This document explains how tutorials guide users through the platform and how workspaces store and manage trading configurations. For information about the overall documentation system, see the Documentation System page [7.1](#7.1).

## 1. System Overview

```mermaid
graph TD
    subgraph "UI Components"
        TutorialSpace["Tutorial Space"]
        WorkspaceSystem["Workspace System"]
        DesignSpace["Design Space"]
        DocsSpace["Docs Space"]
    end
    
    subgraph "Storage"
        UserWorkspaces[("User Workspaces<br/>(.json files)")]
        NativeWorkspaces[("Native Workspaces<br/>(plugin-based)")]
    end
    
    subgraph "Navigation"
        SystemMenu["System Menu"]
        TutorialNav["Tutorial Navigation<br/>(Next/Previous/Stop)"]
    end
    
    TutorialSpace -- "references nodes in" --> WorkspaceSystem
    TutorialSpace -- "controls" --> DocsSpace
    TutorialSpace -- "navigated via" --> TutorialNav
    
    WorkspaceSystem -- "visualized in" --> DesignSpace
    WorkspaceSystem -- "saves to" --> UserWorkspaces
    WorkspaceSystem -- "loads from" --> UserWorkspaces
    WorkspaceSystem -- "loads from" --> NativeWorkspaces
    
    SystemMenu -- "provides actions for" --> WorkspaceSystem
```

Sources:
- [Projects/Education/UI/Spaces/Tutorial-Space/TutorialSpace.js:1-183]()
- [Projects/Workspaces/UI/Spaces/Design-Space/Workspace.js:1-65]()
- [Platform/Client/Http-Routes/list-workspaces.js:1-31]()

## 2. Tutorial System

The Tutorial System provides interactive guided learning experiences through the platform. Tutorials are hierarchically structured and can demonstrate features by manipulating the workspace, highlighting elements, and showing documentation.

### 2.1 Tutorial Structure

```mermaid
graph TD
    Tutorial["Tutorial (Level 0)"] -- "contains" --> TutorialTopic["Tutorial Topic (Level 1)"]
    TutorialTopic -- "contains" --> TutorialStep["Tutorial Step (Level 2)"]
    TutorialTopic -- "can contain" --> MoreTopics["More Tutorial Topics"]
    Tutorial -- "can contain" --> DirectSteps["Tutorial Steps (direct children)"]
    
    TutorialStep -- "has config" --> StepConfig["Step Configuration<br/>position, slider, docs,<br/>referenceParent actions"]
    
    Tutorial -- "attached to" --> EducationProject["Education Project"]
```

Sources:
- [Projects/Education/Schemas/App-Schema/tutorial.json:1-97]()
- [Projects/Education/Schemas/App-Schema/tutorial-topic.json:1-91]()
- [Projects/Education/Schemas/App-Schema/tutorial-step.json:1-60]()
- [Projects/Education/Schemas/App-Schema/education-project.json:1-51]()

### 2.2 Tutorial Space

The Tutorial Space manages the execution and display of tutorials. It's responsible for rendering tutorial content, navigating through tutorial steps, and controlling interactions with other parts of the system.

Key components:

1. **Navigation Methods**:
   - `playTutorial`: Start a tutorial from the beginning
   - `resumeTutorial`: Continue from where you left off
   - `next`/`previous`: Navigate between steps
   - `skip`: Skip current step
   - `stop`: End tutorial session
   - `resetTutorialProgress`: Reset tutorial to initial state

2. **UI Elements**:
   - Tutorial container with play controls
   - GIF/image display areas
   - Text content area

3. **Tutorial Execution**:
   - Tracking current state in `navigationStack`
   - Status management (Playing, Stopped, etc.)
   - Controlling workspace elements via references

Sources:
- [Projects/Education/UI/Spaces/Tutorial-Space/TutorialSpace.js:1-49]()
- [Projects/Education/UI/Spaces/Tutorial-Space/TutorialSpace.js:140-180]()
- [Projects/Education/UI/Spaces/Tutorial-Space/TutorialSpace.js:232-266]()
- [Platform/WebServer/index.html:232-266]()

### 2.3 Tutorial Display and Interaction

The Tutorial display is defined in the platform's HTML and styled with CSS. Key features include:

- Draggable tutorial dialog
- Control buttons (Stop, Skip, Previous, Next)
- Content display area with support for:
  - Images and GIFs
  - Formatted text
  - Tooltips
  - Step instructions

The tutorial UI also allows for positioning control (left, center, right) and slider management for the charting space.

```mermaid
graph TD
    subgraph "Tutorial UI Elements"
        TutorialDiv["tutorialDiv<br/>(Main Container)"]
        TutorialFormDiv["tutorialFormDiv<br/>(Controls Container)"]
        ButtonsTable["tutorial-buttonsTable<br/>(Navigation Buttons)"]
        ContentArea["tutorial-content-div<br/>(Step Instructions)"]
        MediaAreas["GIF/Image Display Areas"]
    end
    
    subgraph "Interactive Features"
        ReferenceHighlight["Node Highlighting<br/>(highlightReferenceParent)"]
        ViewportControl["Viewport Control<br/>(zoom, positioning)"]
        DocsIntegration["Documentation Panel<br/>(controlDocs)"]
    end
    
    TutorialSpace["TutorialSpace.js<br/>Physics Function"] -- "updates" --> TutorialDiv
    TutorialDiv -- "contains" --> TutorialFormDiv
    TutorialFormDiv -- "contains" --> ButtonsTable
    TutorialDiv -- "contains" --> ContentArea
    TutorialDiv -- "contains" --> MediaAreas
    
    TutorialSpace -- "controls" --> ReferenceHighlight
    TutorialSpace -- "controls" --> ViewportControl
    TutorialSpace -- "controls" --> DocsIntegration
```

Sources:
- [Platform/WebServer/index.html:232-266]()
- [Platform/WebServer/css/tutorial.css:1-46]()
- [Projects/Education/UI/Spaces/Tutorial-Space/TutorialSpace.js:251-329]()
- [Projects/Education/UI/Spaces/Tutorial-Space/TutorialSpace.js:458-733]()

## 3. Workspace System

The Workspace System is responsible for creating, managing, and persisting the configuration environments where users build their trading strategies and other platform configurations.

### 3.1 Workspace Architecture

```mermaid
graph TD
    subgraph "Workspace Structure"
        WorkspaceNode["Workspace Node"] -- "contains" --> RootNodes["Root Nodes Array"]
        RootNodes -- "includes" --> PluginNodes["Plugin Nodes"]
        RootNodes -- "includes" --> UserDefinedNodes["User-Defined Nodes"]
    end
    
    subgraph "Workspace Management"
        Initialize["initialize()"] -- "loads workspace" --> RecreateWorkspace["recreateWorkspace()"]
        SaveWorkspace["saveWorkspace()"] -- "persists" --> UserWorkspaces["User Workspaces (.json)"]
        ReplaceWorkspace["replaceWorkspaceByLoadingOne()"] -- "switches" --> CurrentWorkspace["Current Workspace"]
    end
    
    subgraph "Workspace UI"
        SystemMenu["System Menu<br/>(workspace actions)"]
        WorkspaceTitle["Workspace Title<br/>(displays current)"]
    end
    
    WorkspaceNode -- "visualized in" --> DesignSpace["Design Space"]
    SystemMenu -- "operates on" --> WorkspaceNode
    WorkspaceTitle -- "displays" --> WorkspaceNode
```

Sources:
- [Projects/Workspaces/UI/Spaces/Design-Space/Workspace.js:1-75]()
- [Projects/Workspaces/UI/Spaces/Design-Space/Workspace.js:140-167]()
- [Projects/Workspaces/UI/Spaces/Design-Space/Workspace.js:206-229]()
- [Platform/WebServer/css/menu.css:1-20]()

### 3.2 Workspace Storage and Loading

Workspaces are stored as JSON files in two primary locations:

1. **User Workspaces**: Personal workspaces saved by users
   - Located in the `PATH_TO_MY_WORKSPACES` directory
   - Can be organized in folders/subfolders

2. **Native Workspaces**: Plugin-based workspaces provided by the system
   - Located in plugin directories: `PATH_TO_PLUGINS/[PluginName]/Workspaces`
   - Organized by project

Key HTTP routes handle workspace operations:
- `SaveWorkspace/[path]`: Persists workspace to disk
- `LoadMyWorkspace/[name]`: Retrieves a user workspace
- `LoadPlugin/[project]/Workspaces/[name]`: Loads a native workspace
- `ListWorkspaces`: Provides a list of all available workspaces

Sources:
- [Platform/Client/Http-Routes/save-workspace.js:1-64]()
- [Platform/Client/Http-Routes/load-my-workspace.js:1-40]()
- [Platform/Client/Http-Routes/list-workspaces.js:1-94]()
- [Projects/Workspaces/UI/Spaces/Design-Space/Workspace.js:295-369]()

### 3.3 Workspace Menu and Navigation

Workspaces are accessed through the system menu, which dynamically builds a hierarchy based on available workspaces:

```mermaid
graph TD
    subgraph "System Menu"
        Workspaces["Workspaces Menu"]
        UserWorkspacesMenu["User Workspaces Menu"]
        NativeWorkspacesMenu["Native Workspaces Menu"]
        OtherActions["Other Actions<br/>(Save, Collapse Nodes)"]
    end
    
    subgraph "Dynamic Generation"
        WorkspacesSubmenu["workspacesSubmenu()"]
        BuildSystemMenu["buildSystemMenu()"]
        UndoRedoSubmenu["undoRedoSubmenu()"]
    end
    
    subgraph "Actions"
        SwitchWorkspace["switchWorkspace()"]
        SaveWorkspace["saveWorkspace()"]
        CollapseAllRootNodes["collapseAllRootNodes()"]
    end
    
    Workspaces -- "contains" --> UserWorkspacesMenu
    Workspaces -- "contains" --> NativeWorkspacesMenu
    Workspaces -- "contains" --> OtherActions
    
    WorkspacesSubmenu -- "generates" --> UserWorkspacesMenu
    WorkspacesSubmenu -- "generates" --> NativeWorkspacesMenu
    BuildSystemMenu -- "constructs" --> Workspaces
    
    UserWorkspacesMenu -- "triggers" --> SwitchWorkspace
    NativeWorkspacesMenu -- "triggers" --> SwitchWorkspace
    OtherActions -- "may trigger" --> SaveWorkspace
    OtherActions -- "may trigger" --> CollapseAllRootNodes
    OtherActions -- "may contain" --> UndoRedoSubmenu
```

Sources:
- [Projects/Workspaces/UI/System-Action-Functions/WorkspaceFunctions.js:1-71]()
- [Projects/Workspaces/UI/System-Action-Functions/SystemActionSwitch.js:1-71]()
- [Projects/ProjectsMenu.json:84-131]()
- [Projects/Workspaces/UI/Spaces/Design-Space/Workspace.js:206-229]()

## 4. Integration Between Tutorials and Workspaces

The tutorials interact directly with workspaces to provide guided learning experiences:

1. **Node References**: Tutorial steps can reference specific nodes in the workspace to highlight or manipulate them.

2. **Workspace Manipulation**:
   - Tutorials can modify node configurations
   - Change node properties and values
   - Trigger node menu actions
   - Control the viewport and zooming

3. **Workspace Loading for Tutorials**:
   - Tutorials can load specific workspaces to demonstrate concepts
   - The system loads Visual-Scripting tutorials on initialization

4. **Documentation Integration**:
   - Tutorials can open documentation pages related to concepts
   - Control the documentation panel visibility

```mermaid
graph TD
    subgraph "Tutorial Step Configuration"
        StepConfig["Tutorial Step Config"]
        RefParent["referenceParent"]
        NodeActions["menuActionReferenceParent<br/>changeNodeConfigReferenceParent"]
        ViewportCtrl["viewportZoom<br/>viewportCenterReferenceParent"]
        DocsConfig["controlDocs"]
    end
    
    subgraph "Workspace Interaction"
        Highlight["Highlight Nodes"]
        Focus["Force Focus on Nodes"]
        ConfigChange["Change Node Configuration"]
        MenuClick["Trigger Menu Actions"]
        Position["Position at Node"]
    end
    
    RefParent -- "identifies" --> WorkspaceNode["Workspace Node"]
    NodeActions -- "performs" --> ConfigChange
    NodeActions -- "triggers" --> MenuClick
    ViewportCtrl -- "controls" --> Position
    DocsConfig -- "controls" --> DocsPanel["Documentation Panel"]
    
    StepConfig -- "contains" --> RefParent
    StepConfig -- "contains" --> NodeActions
    StepConfig -- "contains" --> ViewportCtrl
    StepConfig -- "contains" --> DocsConfig
    
    RefParent -- "enables" --> Highlight
    RefParent -- "enables" --> Focus
```

Sources:
- [Projects/Education/UI/Spaces/Tutorial-Space/TutorialSpace.js:458-733]()
- [Projects/Visual-Scripting/UI/Node-Action-Functions/UiObjectsFromNodes.js:299-337]()
- [Projects/Education/UI/Spaces/Docs-Space/DocumentPage.js:114-133]()

## 5. Technical Implementation Details

### 5.1 Tutorial Persistence

Tutorials maintain state between sessions using a payload object that stores:
- Current status (completed steps, position)
- Progress through topics and steps

```javascript
// Tutorial state persistence
function saveTutorial(payload, tutorial) {
    payload.tutorial = {
        status: tutorial.status
    }
}

function loadTutorial(payload, tutorial) {
    if (payload.tutorial !== undefined) {
        tutorial.status = payload.tutorial.status
        return
    }
    // Fallback to saved payload if needed
    if (payload.node.savedPayload !== undefined) {
        if (payload.node.savedPayload.tutorial !== undefined) {
            tutorial.status = payload.node.savedPayload.tutorial.status
            payload.node.savedPayload.tutorial = undefined
        }
    }
}
```

Sources:
- [Projects/Education/UI/Utilities/Tutorial.js:1-27]()

### 5.2 Workspace Loading and Initialization Flow

The workspace loading process follows this sequence:

1. Application startup loads last workspace or specified workspace
2. Workspace initialization connects all nodes
3. Plugin nodes are loaded
4. User-defined nodes are processed
5. Reference relationships are established
6. Tasks and sessions are synchronized
7. System menu is built based on workspace content

Key methods in this process:
- `initialize()`: Entry point for workspace setup
- `recreateWorkspace()`: Rebuilds workspace from saved data
- `tryToConnectChildrenWithReferenceParents()`: Reestablishes node references
- `runTasksAndSessions()`: Synchronizes with backend systems

Sources:
- [Projects/Workspaces/UI/Spaces/Design-Space/Workspace.js:74-187]()
- [Projects/Visual-Scripting/UI/Node-Action-Functions/UiObjectsFromNodes.js:41-296]()
- [Projects/Visual-Scripting/UI/Node-Action-Functions/UiObjectsFromNodes.js:339-381]()

### 5.3 Tutorial UI HTML Structure

The tutorial UI is defined in the main HTML file with this structure:

```
<div id="tutorialDiv">                <!-- Main container -->
  <div id="tutorialFormDiv">          <!-- Controls container -->
    <div class="tutorial-buttonsTable">
      <div class="tTableRow">
        <div class="tTableCell">      <!-- Navigation buttons -->
          <div class="tutorial-button tutorial-stop-button">Stop</div>
          <div class="tutorial-button tutorial-skip-button">Skip</div>
          <div class="tutorial-button tutorial-previous-button">Previous</div>
          <div class="tutorial-button tutorial-next-button">Next</div>
        </div>
      </div>
    </div>
  </div>
</div>
```

Each tutorial step is displayed in this container with text, images, and interactive elements generated dynamically by the Tutorial Space.

Sources:
- [Platform/WebServer/index.html:232-266]()
- [Platform/WebServer/css/tutorial.css:1-346]()

## 6. Common Operations

### 6.1 Switching Workspaces

When users switch workspaces, the system:
1. Saves current workspace (optional)
2. Unloads current workspace and removes nodes
3. Stops events server clients
4. Loads the new workspace JSON
5. Recreates workspace with nodes and references
6. Rebuilds system menu
7. Resets spaces (charting, reports, etc.)

Sources:
- [Projects/Workspaces/UI/Spaces/Design-Space/Workspace.js:457-608]()

### 6.2 Playing Tutorials

When starting a tutorial:
1. The system loads the tutorial structure
2. Initial step is displayed in the tutorial UI
3. Tutorial Space begins monitoring the physics loop
4. Steps can control workspace elements through references
5. User navigates with Next/Previous/Skip/Stop buttons
6. Tutorial can reset progress if needed

Sources:
- [Projects/Education/UI/Spaces/Tutorial-Space/TutorialSpace.js:157-194]()
- [Projects/Visual-Scripting/UI/Node-Action-Functions/UiObjectsFromNodes.js:331-337]()

This documentation provides a comprehensive overview of Superalgos' Tutorial and Workspace System, showing how these components work together to create an interactive learning and development environment for trading strategies and other platform configurations.

---

# Page: Contribution System

# Contribution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [Launch-Scripts/runSetupPlugins.js](Launch-Scripts/runSetupPlugins.js)
- [Launch-Scripts/runUpdateGithubRepos.js](Launch-Scripts/runUpdateGithubRepos.js)
- [Platform/Client/httpInterface.js](Platform/Client/httpInterface.js)
- [Platform/WebServer/css/contributions.css](Platform/WebServer/css/contributions.css)
- [Projects/Contributions/Icons-SVG-Sources/contributions-project.svg](Projects/Contributions/Icons-SVG-Sources/contributions-project.svg)
- [Projects/Contributions/Icons/contributions-project.png](Projects/Contributions/Icons/contributions-project.png)
- [Projects/Contributions/Schemas/App-Schema/contributions-project.json](Projects/Contributions/Schemas/App-Schema/contributions-project.json)
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js](Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js)
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js](Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js)
- [Projects/Contributions/UI/System-Action-Functions/SystemActionSwitch.js](Projects/Contributions/UI/System-Action-Functions/SystemActionSwitch.js)
- [Projects/Data-Mining/Icons/study-bot.png](Projects/Data-Mining/Icons/study-bot.png)
- [Projects/Data-Mining/Schemas/App-Schema/Api/api-data-fetcher-bot.json](Projects/Data-Mining/Schemas/App-Schema/Api/api-data-fetcher-bot.json)
- [Projects/Data-Mining/Schemas/App-Schema/data-mine.json](Projects/Data-Mining/Schemas/App-Schema/data-mine.json)
- [Projects/Data-Mining/Schemas/App-Schema/data-mining-project.json](Projects/Data-Mining/Schemas/App-Schema/data-mining-project.json)
- [Projects/Data-Mining/Schemas/App-Schema/indicator-bot.json](Projects/Data-Mining/Schemas/App-Schema/indicator-bot.json)
- [Projects/Data-Mining/Schemas/App-Schema/sensor-bot.json](Projects/Data-Mining/Schemas/App-Schema/sensor-bot.json)
- [Projects/Data-Mining/Schemas/App-Schema/study-bot.json](Projects/Data-Mining/Schemas/App-Schema/study-bot.json)
- [Projects/Network/Icons-SVG-Sources/http-network-interface.svg](Projects/Network/Icons-SVG-Sources/http-network-interface.svg)
- [Projects/Network/Icons-SVG-Sources/network-interface.svg](Projects/Network/Icons-SVG-Sources/network-interface.svg)
- [Projects/Network/Icons-SVG-Sources/network-interfaces.svg](Projects/Network/Icons-SVG-Sources/network-interfaces.svg)
- [Projects/Network/Icons-SVG-Sources/network-services.svg](Projects/Network/Icons-SVG-Sources/network-services.svg)
- [Projects/Network/Icons-SVG-Sources/online-workspaces.svg](Projects/Network/Icons-SVG-Sources/online-workspaces.svg)
- [Projects/Network/Icons-SVG-Sources/p2p-network-node.svg](Projects/Network/Icons-SVG-Sources/p2p-network-node.svg)
- [Projects/Network/Icons-SVG-Sources/p2p-network-nodes.svg](Projects/Network/Icons-SVG-Sources/p2p-network-nodes.svg)
- [Projects/Network/Icons-SVG-Sources/p2p-network-reference.svg](Projects/Network/Icons-SVG-Sources/p2p-network-reference.svg)
- [Projects/Network/Icons-SVG-Sources/permissioned-p2p-network.svg](Projects/Network/Icons-SVG-Sources/permissioned-p2p-network.svg)
- [setupPlugins.js](setupPlugins.js)
- [setupWithTf.js](setupWithTf.js)

</details>



The Contribution System is a built-in subsystem within Superalgos that facilitates code contributions to the project. It provides developers with an integrated interface for forking repositories, managing code changes, and submitting contributions back to the main Superalgos project through GitHub. This page documents the technical architecture and implementation of the Contribution System.

For information about the contribution process from a user perspective, see [Contribution Process](#8.1). For GitHub integration details, see [GitHub Integration](#8.2).

## System Architecture

The Contribution System architecture consists of UI components, server-side scripts, and GitHub integration points:

```mermaid
graph TD
    subgraph "UI Layer"
        ContribSpace["newContributionsContributionsSpace()"]
        ContribPage["newContributionsContributionsPage()"]
    end
    
    subgraph "Server Communication"
        HttpInterface["newHttpInterface()"]
        ApiEndpoints["HTTP API Endpoints"]
    end
    
    subgraph "Repository Management"
        SetupPlugins["setupPlugins.js"]
        RunSetupPlugins["runSetupPlugins.js"]
        UpdateGithubRepos["runUpdateGithubRepos.js"]
    end
    
    ContribSpace -->|"initializes"| ContribPage
    ContribPage -->|"makes HTTP requests to"| HttpInterface
    HttpInterface -->|"routes to"| ApiEndpoints
    ApiEndpoints -->|"executes"| SetupPlugins
    ApiEndpoints -->|"executes"| RunSetupPlugins
    ApiEndpoints -->|"executes"| UpdateGithubRepos
    
    RunSetupPlugins -->|"executes"| ForkPluginRepos["forkPluginRepos()"]
    RunSetupPlugins -->|"executes"| ClonePluginRepos["clonePluginRepos()"]
    UpdateGithubRepos -->|"executes"| UpdateFromUpstream["updateFromUpstreamPromise()"]
```

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js]()
- [Platform/Client/httpInterface.js]()
- [setupPlugins.js]()
- [Launch-Scripts/runSetupPlugins.js]()
- [Launch-Scripts/runUpdateGithubRepos.js]()

## UI Components

The Contribution System UI consists of two main classes that work together to provide the contribution interface:

```mermaid
classDiagram
    class ContributionsContributionsSpace {
        +sidePanelTab
        +container
        +editorPage
        +isVisible
        +config
        +initialize()
        +finalize()
        +reset()
        +physics()
        +draw()
        +getContainer()
    }
    
    class ContributionsContributionsPage {
        +repoStatus
        +githubUsername
        +githubToken
        +commandStatus
        +initialize()
        +finalize()
        +reset()
        +buildEditorHTML()
        +setCommandStatus()
        +getStatus()
        +getCreds()
        +saveCreds()
        +discardChange()
        +update()
        +resetRepo()
        +contributeAll()
        +contributeSingleRepo()
    }
    
    ContributionsContributionsSpace "1" --> "1" ContributionsContributionsPage: editorPage
```

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js]()

### ContributionsContributionsSpace

`ContributionsContributionsSpace` is the container for the contributions interface. It creates a right-side panel in the UI and hosts the contributions page component.

Key methods:
- `initialize()`: Sets up the container and initializes the `ContributionsContributionsPage`
- `finalize()`: Cleans up resources when the space is closed
- `reset()`: Reinitializes the space
- `physics()`: Handles UI positioning and scrolling
- `draw()`: Renders the UI container

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js:1-244]()

### ContributionsContributionsPage

`ContributionsContributionsPage` is the main interface component that displays repository status and provides controls for contribution actions.

Key methods:
- `initialize()`: Sets up the page and loads initial data
- `buildEditorHTML()`: Constructs the HTML for the contributions interface
- `getStatus()`: Retrieves repository status information
- `getCreds()`: Gets stored GitHub credentials
- `saveCreds()`: Stores GitHub credentials
- `discardChange()`: Discards changes to a specific file
- `update()`: Updates repositories from upstream
- `resetRepo()`: Resets repositories to match upstream
- `contributeAll()`: Contributes all changes across repositories
- `contributeSingleRepo()`: Contributes changes to a single repository

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:1-401]()

## HTTP API Interface

The Contribution System communicates with the server through HTTP endpoints defined in the `httpInterface.js`:

```mermaid
graph LR
    HttpInterface["httpInterface.js"]
    RouteMap["routeMap"]
    
    HttpInterface -->|"initializes"| RouteMap
    RouteMap -->|"routes"| StatusEndpoint["/App/Status"]
    RouteMap -->|"routes"| GetCredsEndpoint["/App/GetCreds"]
    RouteMap -->|"routes"| SaveCredsEndpoint["/App/SaveCreds/:username/:token"]
    RouteMap -->|"routes"| DiscardEndpoint["/App/Discard/:repo/:filePath"]
    RouteMap -->|"routes"| UpdateEndpoint["/App/Update/:branch"]
    RouteMap -->|"routes"| ResetEndpoint["/App/Reset/:branch"]
    RouteMap -->|"routes"| ContributeEndpoint["/App/Contribute/:messages/:username/:token/:branch/:contributionBranch"]
    RouteMap -->|"routes"| ContributeSingleRepoEndpoint["/App/ContributeSingleRepo/:message/:username/:token/:branch/:contributionBranch/:repo"]
```

The API endpoints handle different contribution-related actions:

| Endpoint | Description | Parameters |
|----------|-------------|------------|
| `/App/Status` | Retrieves repository status | None |
| `/App/GetCreds` | Gets GitHub credentials | None |
| `/App/SaveCreds/:username/:token` | Saves GitHub credentials | username, token |
| `/App/Discard/:repo/:filePath` | Discards changes to a file | repo, filePath |
| `/App/Update/:branch` | Updates repositories from upstream | branch |
| `/App/Reset/:branch` | Resets repositories to match upstream | branch |
| `/App/Contribute/:messages/:username/:token/:branch/:contributionBranch` | Contributes all changes | messages, username, token, branch, contributionBranch |
| `/App/ContributeSingleRepo/:message/:username/:token/:branch/:contributionBranch/:repo` | Contributes changes to a single repository | message, username, token, branch, contributionBranch, repo |

Sources:
- [Platform/Client/httpInterface.js:1-63]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:192-399]()

## Repository Management

The Contribution System includes scripts for setting up and managing repositories:

### Plugin Setup Process

The `setupPlugins.js` script handles the initial setup of plugin repositories:

```mermaid
sequenceDiagram
    participant User
    participant SetupPlugins as "setupPlugins.js"
    participant RunSetupPlugins as "runSetupPlugins.js"
    participant Octokit as "Octokit API"
    participant GitHub as "GitHub"
    participant LocalFS as "Local Filesystem"

    User->>SetupPlugins: Execute with username and token
    SetupPlugins->>RunSetupPlugins: Call run()
    RunSetupPlugins->>Octokit: forkPluginRepos(username, token)
    
    alt Repository already exists
        Octokit->>GitHub: Check if fork exists
        GitHub-->>Octokit: Fork exists
        Octokit-->>RunSetupPlugins: Skip forking
    else Repository needs to be forked
        Octokit->>GitHub: Create fork of repository
        GitHub-->>Octokit: Fork created
        Octokit-->>RunSetupPlugins: Fork complete
    end
    
    RunSetupPlugins->>GitHub: Clone repositories
    GitHub-->>LocalFS: Clone to local filesystem
    RunSetupPlugins->>LocalFS: Set upstream remote to Superalgos
    RunSetupPlugins->>LocalFS: Save credentials to My-Secrets/githubCredentials.json
    RunSetupPlugins-->>User: Setup complete
```

The script performs the following operations:
1. Forks plugin repositories to the user's GitHub account if they don't already exist
2. Clones the forked repositories locally
3. Sets up the upstream remote to point to the Superalgos repositories
4. Saves the GitHub credentials for later use

Sources:
- [setupPlugins.js]()
- [Launch-Scripts/runSetupPlugins.js:1-184]()

### Repository Updates

The `runUpdateGithubRepos.js` script handles updating repositories from upstream:

```mermaid
graph TD
    UpdateScript["runUpdateGithubRepos.js"]
    UpdateFunction["updateFromUpstreamPromise()"]
    Repositories["PROJECT_PLUGIN_MAP repositories"]
    UpdateRepo["updateRepo()"]
    CheckRepo["checkRepository()"]
    
    UpdateScript -->|"calls"| UpdateFunction
    UpdateFunction -->|"iterates through"| Repositories
    Repositories -->|"for each repository"| UpdateRepo
    UpdateRepo -->|"validates"| CheckRepo
    
    CheckRepo -->|"checks"| RemoteOrigin["Origin remote"]
    CheckRepo -->|"checks/adds"| RemoteUpstream["Upstream remote"]
    
    UpdateRepo -->|"fetches upstream"| FetchUpstream["git.fetch('upstream', branch)"]
    UpdateRepo -->|"updates fork on GitHub"| UpdateFork["octokit.git.updateRef()"]
    UpdateRepo -->|"pulls changes to local"| PullOrigin["git.pull('origin', branch)"]
```

The update process:
1. Verifies repository remotes (origin and upstream)
2. Fetches the latest code from the upstream Superalgos repository
3. Updates the user's fork on GitHub
4. Pulls the changes to the local repository

Sources:
- [Launch-Scripts/runUpdateGithubRepos.js:1-166]()

## Contribution UI Workflow

The contribution UI provides a comprehensive interface for managing and submitting contributions:

```mermaid
graph TD
    ContribPage["ContributionsContributionsPage"]
    CredSection["GitHub Credentials Section"]
    RepoSection["Repository Status Section"]
    FileSection["File Changes Section"]
    ButtonSection["Control Buttons Section"]
    
    ContribPage -->|"renders"| CredSection
    ContribPage -->|"renders"| RepoSection
    ContribPage -->|"renders"| FileSection
    ContribPage -->|"renders"| ButtonSection
    
    CredSection -->|"contains"| UsernameInput["Username Input"]
    CredSection -->|"contains"| TokenInput["Token Input"]
    CredSection -->|"contains"| SaveButton["Save Credentials Button"]
    
    ButtonSection -->|"contains"| ContributeAllBtn["Contribute All Button"]
    ButtonSection -->|"contains"| UpdateBtn["Update Button"]
    ButtonSection -->|"contains"| ResetBtn["Reset Button"]
    
    RepoSection -->|"displays for each repo"| RepoInfo["Repository Information"]
    RepoInfo -->|"shows"| ChangedFiles["Files Changed Count"]
    RepoInfo -->|"shows"| Insertions["Insertions Count"]
    RepoInfo -->|"shows"| Deletions["Deletions Count"]
    RepoInfo -->|"shows"| BranchStatus["Branch Status"]
    RepoInfo -->|"contains"| CommitInput["Commit Message Input"]
    RepoInfo -->|"contains"| ContributeRepoBtn["Contribute Repository Button"]
    
    FileSection -->|"displays for each file"| FileInfo["File Information"]
    FileInfo -->|"shows"| FileName["File Name"]
    FileInfo -->|"shows"| FilePath["File Path"]
    FileInfo -->|"shows"| FileChanges["File Changes Statistics"]
    FileInfo -->|"contains"| DiscardBtn["Discard Changes Button"]
```

The UI workflow:
1. User provides GitHub credentials (username and token)
2. System displays repository status (files changed, insertions, deletions)
3. User enters commit messages for repositories
4. User contributes changes using the Contribute buttons
5. User can update repositories from upstream or reset to match upstream

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:45-152]()
- [Platform/WebServer/css/contributions.css]()

## Contribution Action Flow

When contributing changes, the system follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant UI as "ContributionsPage"
    participant HTTP as "HTTP Interface"
    participant Git as "Git Operations"
    participant GitHub as "GitHub"

    User->>UI: Click Contribute Button
    
    alt Contribute All Repositories
        UI->>UI: Collect commit messages for each repo
        UI->>HTTP: /App/Contribute with messages array
    else Contribute Single Repository
        UI->>HTTP: /App/ContributeSingleRepo with message
    end
    
    HTTP->>Git: Add changes
    HTTP->>Git: Commit with message
    HTTP->>Git: Push to origin
    Git->>GitHub: Push changes to user's fork
    GitHub-->>Git: Confirm push
    Git-->>HTTP: Success response
    HTTP-->>UI: Display success message
    UI-->>User: Show "Changes Contributed!" status
```

The contribution process supports:
- Contributing all changes across multiple repositories
- Contributing changes to a single repository
- Custom commit messages for each repository
- Fallback to default commit message if none provided

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:304-352]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:354-399]()

## GitHub Credentials Management

GitHub credentials are essential for the contribution process and are managed securely:

```mermaid
graph TD
    UI["ContributionsPage UI"]
    SecretDir["My-Secrets directory"]
    CredFile["githubCredentials.json"]
    
    UI -->|"saveCreds()"| HTTPSave["HTTP /App/SaveCreds"]
    HTTPSave -->|"writes to"| SecretDir
    SecretDir -->|"contains"| CredFile
    
    UI -->|"getCreds()"| HTTPGet["HTTP /App/GetCreds"]
    HTTPGet -->|"reads from"| CredFile
    CredFile -->|"returns to"| UI
    
    SetupScript["setupPlugins.js"]
    SetupScript -->|"saves initial"| CredFile
```

Key aspects of credential management:
- Credentials stored in `My-Secrets/githubCredentials.json`
- Initial credentials saved during plugin setup
- UI provides interface to view and update credentials
- Credentials required for contributing changes and repository operations

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:209-244]()
- [Launch-Scripts/runSetupPlugins.js:136-145]()

## Licensing and Contribution Policies

The Contribution System operates under the Apache License 2.0, which governs how contributions are licensed when submitted to the project:

```mermaid
graph TD
    Contributor["Contributor"]
    License["Apache License 2.0"]
    ContribSystem["Contribution System"]
    Project["Superalgos Project"]
    
    Contributor -->|"agrees to"| License
    Contributor -->|"submits via"| ContribSystem
    ContribSystem -->|"integrates with"| Project
    License -->|"governs"| Project
```

Key aspects of the contribution licensing:
- All contributions are submitted under the Apache License 2.0
- Section 5 of the license specifies that contributions are made under the same license
- The CODE_OF_CONDUCT.md file establishes behavior standards for contributors
- The CONTRIBUTING.md file provides high-level guidance on contribution processes

Sources:
- [LICENSE:1-201]()
- [CODE_OF_CONDUCT.md:1-47]()
- [CONTRIBUTING.md:1-8]()

## Integration with System Architecture

The Contribution System integrates with the broader Superalgos platform architecture:

```mermaid
graph TD
    ContribSystem["Contribution System"]
    PlatformSetup["Platform Setup"]
    WebServer["Web Server/UI"]
    PluginSystem["Plugin System"]
    P2PNetwork["P2P Network"]
    
    ContribSystem -->|"updates"| PluginSystem
    ContribSystem -->|"updates"| PlatformSetup
    ContribSystem -->|"communicates via"| WebServer
    ContribSystem -->|"can update"| P2PNetwork
    
    WebServer -->|"serves"| ContribUI["Contributions UI"]
    ContribUI -->|"calls"| HTTPInterface["HTTP Interface"]
    HTTPInterface -->|"executes"| GitOperations["Git Operations"]
    GitOperations -->|"manages"| Repositories["Local Repositories"]
```

The Contribution System:
- Interfaces with the platform's HTTP server for API communication
- Updates plugin repositories used by the Plugin System
- Can modify core platform components via contributions
- Provides a UI that integrates with the main Superalgos interface

Sources:
- [Platform/Client/httpInterface.js:1-63]()
- [Projects/Contributions/UI/System-Action-Functions/SystemActionSwitch.js:1-42]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js:1-244]()

## Technical Implementation Notes

### UI Rendering and Interaction

The Contribution UI is rendered through a combination of JavaScript and HTML manipulation:

- `buildEditorHTML()` constructs the HTML structure for the contributions interface
- Repository status is displayed with statistics and branch information
- File changes are shown with detailed insertion and deletion counts
- Interactive elements include commit message inputs and action buttons
- The UI is styled using CSS rules defined in `contributions.css`

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:45-152]()
- [Platform/WebServer/css/contributions.css:1-232]()

### GitHub API Integration

The system interacts with GitHub through the Octokit API:

- `Octokit` is used to create forks of repositories
- The API is also used to update repository references
- Authentication is handled with the user's GitHub token
- The system includes retry logic for API operations

Sources:
- [Launch-Scripts/runSetupPlugins.js:8-47]()
- [Launch-Scripts/runUpdateGithubRepos.js:98-102]()

### Git Operations

Git operations are performed using the `simpleGit` library:

- Repository status is retrieved with git commands
- Changes are committed and pushed programmatically
- Remote configurations are managed through git operations
- Branch management is handled for updates and contributions

Sources:
- [Launch-Scripts/runSetupPlugins.js:90-107]()
- [Launch-Scripts/runUpdateGithubRepos.js:74-127]()

This comprehensive system enables contributors to seamlessly interact with the Superalgos project, making the process of submitting code changes more accessible and integrated into the platform's interface.

---

# Page: Contribution Process

# Contribution Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [Launch-Scripts/runSetupPlugins.js](Launch-Scripts/runSetupPlugins.js)
- [Launch-Scripts/runUpdateGithubRepos.js](Launch-Scripts/runUpdateGithubRepos.js)
- [Platform/Client/httpInterface.js](Platform/Client/httpInterface.js)
- [Platform/WebServer/css/contributions.css](Platform/WebServer/css/contributions.css)
- [Projects/Contributions/Icons-SVG-Sources/contributions-project.svg](Projects/Contributions/Icons-SVG-Sources/contributions-project.svg)
- [Projects/Contributions/Icons/contributions-project.png](Projects/Contributions/Icons/contributions-project.png)
- [Projects/Contributions/Schemas/App-Schema/contributions-project.json](Projects/Contributions/Schemas/App-Schema/contributions-project.json)
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js](Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js)
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js](Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js)
- [Projects/Contributions/UI/System-Action-Functions/SystemActionSwitch.js](Projects/Contributions/UI/System-Action-Functions/SystemActionSwitch.js)
- [Projects/Data-Mining/Icons/study-bot.png](Projects/Data-Mining/Icons/study-bot.png)
- [Projects/Data-Mining/Schemas/App-Schema/Api/api-data-fetcher-bot.json](Projects/Data-Mining/Schemas/App-Schema/Api/api-data-fetcher-bot.json)
- [Projects/Data-Mining/Schemas/App-Schema/data-mine.json](Projects/Data-Mining/Schemas/App-Schema/data-mine.json)
- [Projects/Data-Mining/Schemas/App-Schema/data-mining-project.json](Projects/Data-Mining/Schemas/App-Schema/data-mining-project.json)
- [Projects/Data-Mining/Schemas/App-Schema/indicator-bot.json](Projects/Data-Mining/Schemas/App-Schema/indicator-bot.json)
- [Projects/Data-Mining/Schemas/App-Schema/sensor-bot.json](Projects/Data-Mining/Schemas/App-Schema/sensor-bot.json)
- [Projects/Data-Mining/Schemas/App-Schema/study-bot.json](Projects/Data-Mining/Schemas/App-Schema/study-bot.json)
- [Projects/Network/Icons-SVG-Sources/http-network-interface.svg](Projects/Network/Icons-SVG-Sources/http-network-interface.svg)
- [Projects/Network/Icons-SVG-Sources/network-interface.svg](Projects/Network/Icons-SVG-Sources/network-interface.svg)
- [Projects/Network/Icons-SVG-Sources/network-interfaces.svg](Projects/Network/Icons-SVG-Sources/network-interfaces.svg)
- [Projects/Network/Icons-SVG-Sources/network-services.svg](Projects/Network/Icons-SVG-Sources/network-services.svg)
- [Projects/Network/Icons-SVG-Sources/online-workspaces.svg](Projects/Network/Icons-SVG-Sources/online-workspaces.svg)
- [Projects/Network/Icons-SVG-Sources/p2p-network-node.svg](Projects/Network/Icons-SVG-Sources/p2p-network-node.svg)
- [Projects/Network/Icons-SVG-Sources/p2p-network-nodes.svg](Projects/Network/Icons-SVG-Sources/p2p-network-nodes.svg)
- [Projects/Network/Icons-SVG-Sources/p2p-network-reference.svg](Projects/Network/Icons-SVG-Sources/p2p-network-reference.svg)
- [Projects/Network/Icons-SVG-Sources/permissioned-p2p-network.svg](Projects/Network/Icons-SVG-Sources/permissioned-p2p-network.svg)
- [setupPlugins.js](setupPlugins.js)
- [setupWithTf.js](setupWithTf.js)

</details>



This document explains the technical process for contributing code, documentation, and other resources to the Superalgos project. It covers the architecture of the contribution system, setup procedures, making contributions, and the underlying implementation details.

## Contribution System Architecture

The Superalgos contribution system uses a multi-repository architecture with GitHub integration. It provides a user interface for managing credentials, viewing changes, and submitting contributions to both the main repository and plugin repositories.

### Contribution System Overview

```mermaid
graph TD
    subgraph "Client Interface"
        CS["ContributionsSpace"]
        CP["ContributionsPage"]
        SAS["SystemActionSwitch"]
    end
    
    subgraph "Server Components"
        HI["httpInterface.js"]
        HR["Http-Routes"]
    end
    
    subgraph "GitHub Integration"
        GC["GitHub Credentials"]
        MC["Main Repository"]
        PR["Plugin Repositories"]
    end
    
    CS --> CP
    SAS --"executeAction()"---> CP
    CP --"HTTP Requests"--> HI
    HI --"Routes"--> HR
    HR --"Git Operations"--> MC
    HR --"Git Operations"--> PR
    HR --"Uses"--> GC
```

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js]()
- [Projects/Contributions/UI/System-Action-Functions/SystemActionSwitch.js]()
- [Platform/Client/httpInterface.js]()

## Setting Up for Contributions

Before contributing to Superalgos, you need to set up your environment by creating GitHub forks of the repositories and configuring your local environment.

### Prerequisites

1. GitHub account
2. GitHub personal access token with appropriate permissions
3. Local installation of Superalgos

### Setup Process

```mermaid
sequenceDiagram
    participant User
    participant Setup as "setupPlugins.js"
    participant GitHub
    participant Local as "Local Environment"
    
    User->>Setup: Run "node setupPlugins.js username token"
    Setup->>GitHub: Check if forks exist
    alt Forks don't exist
        Setup->>GitHub: Create forks of plugin repositories
        GitHub-->>Setup: Confirm fork creation
    end
    Setup->>Local: Clone repositories
    Setup->>Local: Configure git remotes
    Setup->>Local: Save GitHub credentials
    Setup-->>User: Setup complete
```

The setup script performs the following operations:

1. Forks plugin repositories to your GitHub account if they don't already exist
2. Clones the repositories locally
3. Sets up remote connections (origin to your fork, upstream to Superalgos)
4. Saves your GitHub credentials for future use

Sources:
- [setupPlugins.js]()
- [Launch-Scripts/runSetupPlugins.js]()

## Making Contributions

Once your environment is set up, you can make changes to the codebase and use the Contribution UI to submit them.

### Contribution Workflow

```mermaid
flowchart TD
    Start["Start"] --> MakeChanges["Make Code or Documentation Changes"]
    MakeChanges --> OpenUI["Open Contributions UI"]
    OpenUI --> ViewChanges["View Changed Files and Diffs"]
    ViewChanges --> Decision{"Submit Changes?"}
    Decision -- "No" --> DiscardChanges["Discard Changes"]
    Decision -- "Yes" --> EnterMessage["Enter Commit Message"]
    EnterMessage --> ChooseScope{"Contribute Scope"}
    ChooseScope -- "Single Repository" --> ContributeRepo["Contribute Single Repository"]
    ChooseScope -- "All Repositories" --> ContributeAll["Contribute All"]
    ContributeRepo --> CreatePR["Create Pull Request on GitHub"]
    ContributeAll --> CreatePR
    CreatePR --> End["End"]
    DiscardChanges --> End
```

### Using the Contributions UI

The Contributions UI provides a visual interface for managing your contributions:

1. Access via the Contributions tab in the right sidebar
2. Set your GitHub credentials (username and token)
3. View status of all repositories including:
   - Files changed
   - Insertions and deletions
   - Repository status compared to upstream
4. Enter commit messages for repositories with changes
5. Contribute changes to individual repositories or all at once
6. Update repositories to get latest changes
7. Reset repositories if needed

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:80-154]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:304-352]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:354-399]()

## Technical Implementation

### UI Components

The Contributions UI consists of the following components:

| Component | File | Purpose |
|-----------|------|---------|
| ContributionsSpace | ContributionsSpace.js | Container for the contributions UI |
| ContributionsPage | ContributionsPage.js | Main UI component for contributions |
| SystemActionSwitch | SystemActionSwitch.js | Handles actions triggered from the UI |

### Key Functions in ContributionsPage

```mermaid
classDiagram
    class ContributionsPage {
        +repoStatus
        +githubUsername
        +githubToken
        +commandStatus
        +initialize()
        +finalize()
        +reset()
        +setCommandStatus()
        +getStatus()
        +getCreds()
        +discardChange()
        +update()
        +resetRepo()
        +contributeAll()
        +contributeSingleRepo()
    }
    
    class HttpRequests {
        +App/Status
        +App/GetCreds
        +App/SaveCreds
        +App/Discard
        +App/Update
        +App/Reset
        +App/Contribute
        +App/ContributeSingleRepo
    }
    
    ContributionsPage --> HttpRequests : "uses"
```

The `ContributionsPage` component is the central UI element for managing contributions. It:

1. Displays repository status
2. Manages GitHub credentials
3. Provides interfaces for contributing, updating, and resetting
4. Handles file diffs and allows discarding changes
5. Makes HTTP requests to the server for Git operations

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js]()

### Backend Operations

The HTTP interface handles requests from the UI and performs Git operations:

```mermaid
sequenceDiagram
    participant UI as "Contributions UI"
    participant Server as "HTTP Server"
    participant Git as "Git Operations"
    participant GitHub
    
    UI->>Server: HTTP Request (e.g., App/Status)
    Server->>Git: Execute Git Command
    Git-->>Server: Command Result
    Server-->>UI: HTTP Response (JSON)
    
    UI->>Server: App/Contribute
    Server->>Git: Commit Changes
    Git->>GitHub: Push to Fork
    GitHub->>GitHub: Create Pull Request
    GitHub-->>Git: PR Created
    Git-->>Server: Operation Complete
    Server-->>UI: Success Response
```

Each HTTP endpoint corresponds to a specific Git operation, such as:

- `App/Status`: Get repository status (changes, branches)
- `App/GetCreds`: Get saved GitHub credentials
- `App/SaveCreds`: Save GitHub credentials
- `App/Discard`: Discard changes to a file
- `App/Update`: Update repositories from upstream
- `App/Reset`: Reset repositories to upstream state
- `App/Contribute`: Contribute changes to all repositories
- `App/ContributeSingleRepo`: Contribute changes to a single repository

Sources:
- [Platform/Client/httpInterface.js]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:179-399]()

### Repository Structure

Superalgos uses a multi-repository architecture with:

1. Main repository (`Superalgos/Superalgos`)
2. Plugin repositories (e.g., `Superalgos/Algorithmic-Trading`)

Each contributor:
1. Forks these repositories to their GitHub account
2. Clones them locally
3. Sets up remotes:
   - `origin`: Points to their fork
   - `upstream`: Points to the Superalgos repository

```mermaid
graph LR
    subgraph "GitHub: Superalgos"
        SR["Superalgos/Superalgos"]
        SPR["Superalgos/Plugins"]
    end
    
    subgraph "GitHub: User"
        UR["username/Superalgos"]
        UPR["username/Plugins"]
    end
    
    subgraph "Local Environment"
        LR["Local Superalgos"]
        LPR["Local Plugins"]
    end
    
    SR -.fork.-> UR
    SPR -.fork.-> UPR
    
    UR -.clone.-> LR
    UPR -.clone.-> LPR
    
    LR -.upstream.-> SR
    LR -.origin.-> UR
    
    LPR -.upstream.-> SPR
    LPR -.origin.-> UPR
```

Sources:
- [Launch-Scripts/runSetupPlugins.js:8-111]()
- [Launch-Scripts/runUpdateGithubRepos.js:34-155]()

## Legal and Community Aspects

Superalgos is licensed under the Apache License 2.0. All contributions are subject to this license. Contributors are also expected to adhere to the project's Code of Conduct, which promotes a respectful and inclusive community environment.

Contributors retain ownership of their contributions while granting the project the license to use and distribute them as specified in the Apache License.

Sources:
- [LICENSE]()
- [CODE_OF_CONDUCT.md]()
- [CONTRIBUTING.md]()

## Related Pages

For information about how the GitHub integration is technically implemented, see [GitHub Integration](#8.2).

---

# Page: GitHub Integration

# GitHub Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [Launch-Scripts/runSetupPlugins.js](Launch-Scripts/runSetupPlugins.js)
- [Launch-Scripts/runUpdateGithubRepos.js](Launch-Scripts/runUpdateGithubRepos.js)
- [Platform/Client/Http-Routes/app.js](Platform/Client/Http-Routes/app.js)
- [Platform/Client/Http-Routes/ccxt.js](Platform/Client/Http-Routes/ccxt.js)
- [Platform/Client/Http-Routes/dex.js](Platform/Client/Http-Routes/dex.js)
- [Platform/Client/Http-Routes/environment.js](Platform/Client/Http-Routes/environment.js)
- [Platform/Client/Http-Routes/schema.js](Platform/Client/Http-Routes/schema.js)
- [Platform/Client/Http-Routes/social-bots.js](Platform/Client/Http-Routes/social-bots.js)
- [Platform/Client/Http-Routes/webhook.js](Platform/Client/Http-Routes/webhook.js)
- [Platform/Client/bitcoinFactoryServer.js](Platform/Client/bitcoinFactoryServer.js)
- [Platform/Client/githubServer.js](Platform/Client/githubServer.js)
- [Platform/Client/httpInterface.js](Platform/Client/httpInterface.js)
- [Platform/Client/taskManagerServer.js](Platform/Client/taskManagerServer.js)
- [Platform/WebServer/css/contributions.css](Platform/WebServer/css/contributions.css)
- [Plugins/project-plugin-map.json](Plugins/project-plugin-map.json)
- [Projects/Community-Plugins/SA/Utilities/Plugins.js](Projects/Community-Plugins/SA/Utilities/Plugins.js)
- [Projects/Contributions/Icons-SVG-Sources/contributions-project.svg](Projects/Contributions/Icons-SVG-Sources/contributions-project.svg)
- [Projects/Contributions/Icons/contributions-project.png](Projects/Contributions/Icons/contributions-project.png)
- [Projects/Contributions/Schemas/App-Schema/contributions-project.json](Projects/Contributions/Schemas/App-Schema/contributions-project.json)
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js](Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js)
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js](Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsSpace.js)
- [Projects/Contributions/UI/System-Action-Functions/SystemActionSwitch.js](Projects/Contributions/UI/System-Action-Functions/SystemActionSwitch.js)
- [Projects/Data-Mining/Icons/study-bot.png](Projects/Data-Mining/Icons/study-bot.png)
- [Projects/Data-Mining/Schemas/App-Schema/Api/api-data-fetcher-bot.json](Projects/Data-Mining/Schemas/App-Schema/Api/api-data-fetcher-bot.json)
- [Projects/Data-Mining/Schemas/App-Schema/data-mine.json](Projects/Data-Mining/Schemas/App-Schema/data-mine.json)
- [Projects/Data-Mining/Schemas/App-Schema/data-mining-project.json](Projects/Data-Mining/Schemas/App-Schema/data-mining-project.json)
- [Projects/Data-Mining/Schemas/App-Schema/indicator-bot.json](Projects/Data-Mining/Schemas/App-Schema/indicator-bot.json)
- [Projects/Data-Mining/Schemas/App-Schema/sensor-bot.json](Projects/Data-Mining/Schemas/App-Schema/sensor-bot.json)
- [Projects/Data-Mining/Schemas/App-Schema/study-bot.json](Projects/Data-Mining/Schemas/App-Schema/study-bot.json)
- [Projects/Network/Icons-SVG-Sources/http-network-interface.svg](Projects/Network/Icons-SVG-Sources/http-network-interface.svg)
- [Projects/Network/Icons-SVG-Sources/network-interface.svg](Projects/Network/Icons-SVG-Sources/network-interface.svg)
- [Projects/Network/Icons-SVG-Sources/network-interfaces.svg](Projects/Network/Icons-SVG-Sources/network-interfaces.svg)
- [Projects/Network/Icons-SVG-Sources/network-services.svg](Projects/Network/Icons-SVG-Sources/network-services.svg)
- [Projects/Network/Icons-SVG-Sources/online-workspaces.svg](Projects/Network/Icons-SVG-Sources/online-workspaces.svg)
- [Projects/Network/Icons-SVG-Sources/p2p-network-node.svg](Projects/Network/Icons-SVG-Sources/p2p-network-node.svg)
- [Projects/Network/Icons-SVG-Sources/p2p-network-nodes.svg](Projects/Network/Icons-SVG-Sources/p2p-network-nodes.svg)
- [Projects/Network/Icons-SVG-Sources/p2p-network-reference.svg](Projects/Network/Icons-SVG-Sources/p2p-network-reference.svg)
- [Projects/Network/Icons-SVG-Sources/permissioned-p2p-network.svg](Projects/Network/Icons-SVG-Sources/permissioned-p2p-network.svg)
- [setupPlugins.js](setupPlugins.js)
- [setupWithTf.js](setupWithTf.js)

</details>



The GitHub Integration system in Superalgos provides mechanisms for managing repositories, contributing code, and synchronizing with the upstream Superalgos project. This system handles repository forking, pull request creation, credential management, and repository updates to facilitate seamless collaboration with the Superalgos codebase.

## Architecture Overview

The GitHub Integration system consists of several interconnected components that work together to provide a comprehensive GitHub integration experience:

```mermaid
graph TD
    subgraph "Client Components"
        GS["githubServer.js"] --> OCTO["Octokit API Client"]
        CR["app.js (HTTP Routes)"] --> GS
        CR --> SG["SimpleGit Client"]
        CP["ContributionsPage.js"] --> CR
    end
    
    subgraph "Setup and Update"
        SP["setupPlugins.js"] --> RSP["runSetupPlugins.js"]
        UGR["runUpdateGithubRepos.js"] --> SG
        RSP --> GS
    end
    
    OCTO --> GH["GitHub API"]
    SG --> GL["Local Git"]
    GL --> LR["Local Repositories"]
    GH --> RR["Remote Repositories"]
```

Sources:
- [Platform/Client/githubServer.js:1-168]()
- [Platform/Client/Http-Routes/app.js:1-385]()
- [Launch-Scripts/runSetupPlugins.js:1-48]()
- [Launch-Scripts/runUpdateGithubRepos.js:1-166]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:1-40]()

## Repository Structure

Superalgos uses a main repository with multiple plugin repositories as git submodules. This modular structure allows for focused development and contribution while maintaining a cohesive codebase.

```mermaid
graph TD
    subgraph "Main Repository"
        MR["Superalgos"] --> PD["Plugins Directory"]
    end
    
    subgraph "Plugin Repositories"
        PD --> GV["Governance-Plugins"]
        PD --> FN["Foundations-Plugins"]
        PD --> AT["Algorithmic-Trading-Plugins"]
        PD --> TF["TensorFlow-Plugins"]
        PD --> TS["Trading-Signals-Plugins"]
        PD --> PM["Portfolio-Management-Plugins"]
        PD --> ML["Machine-Learning-Plugins"]
        PD --> DM["Data-Mining-Plugins"]
        PD --> NW["Network-Plugins"]
    end
```

Sources:
- [.gitmodules:1-31]()
- [Plugins/project-plugin-map.json:1-39]()

## Core Components

### GitHub Server

The GitHub Server component (`githubServer.js`) provides core functions for interacting with GitHub's API:

```mermaid
classDiagram
    class GithubServer {
        +getGithubStars(repository, username, token)
        +getGithubWatchers(repository, username, token)
        +getGithubForks(repository, username, token)
        +createGithubFork(username, token, repo)
        +mergePullRequests(commitMessage, username, token)
    }
    
    GithubServer --> Octokit : uses
```

The GitHub Server provides functions to:
- Retrieve repository stars, watchers, and forks information
- Create repository forks
- Merge pull requests (with validation)
- Process user profile validations

Sources:
- [Platform/Client/githubServer.js:1-30]()
- [Platform/Client/githubServer.js:29-167]()
- [Platform/Client/githubServer.js:168-222]()

### HTTP Routes for GitHub Operations

The App HTTP Routes (`app.js`) provide endpoints for GitHub-related operations:

| Route | Description |
|-------|-------------|
| `/App/GetCreds` | Retrieves stored GitHub credentials |
| `/App/SaveCreds` | Saves GitHub credentials |
| `/App/Contribute` | Handles the contribution workflow for all repositories |
| `/App/ContributeSingleRepo` | Contributes to a specific repository |
| `/App/Update` | Updates repositories from upstream |
| `/App/Reset` | Resets local repositories |
| `/App/Status` | Gets repository status |
| `/App/Discard` | Discards changes in a file |

Sources:
- [Platform/Client/Http-Routes/app.js:9-96]()
- [Platform/Client/Http-Routes/app.js:132-385]()
- [Platform/Client/Http-Routes/app.js:387-565]()

### Contributions UI

The Contributions UI (`ContributionsPage.js`) provides a user-friendly interface for GitHub operations:

```mermaid
classDiagram
    class ContributionsPage {
        -githubUsername
        -githubToken
        -repoStatus
        -commandStatus
        +initialize()
        +getStatus()
        +getCreds()
        +saveCreds()
        +contributeAll()
        +contributeSingleRepo()
        +update()
        +resetRepo()
        +discardChange()
    }
```

The Contributions UI allows users to:
- Manage GitHub credentials
- View repository status (files changed, insertions, deletions)
- Contribute changes to repositories
- Update repositories from upstream
- Reset local repositories
- Discard specific changes

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:1-44]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:192-302]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:304-399]()

## Key Workflows

### Setup Process

The setup process involves forking and cloning repositories:

```mermaid
flowchart TD
    Start["node setupPlugins.js username token"] --> Fork["Fork plugin repositories"]
    Fork --> Clone["Clone repositories locally"]
    Clone --> Config["Configure Git remotes"]
    Config --> SaveCreds["Save GitHub credentials"]
    SaveCreds --> End["Setup complete"]
```

This process:
1. Forks all plugin repositories to the user's GitHub account
2. Clones the forked repositories locally
3. Sets up remote references to both the user's fork and the upstream repository
4. Saves GitHub credentials for future use

Sources:
- [setupPlugins.js:1-4]()
- [Launch-Scripts/runSetupPlugins.js:8-129]()

### Contribution Workflow

The contribution workflow enables users to submit changes to the Superalgos repositories:

```mermaid
sequenceDiagram
    participant User
    participant CP as ContributionsPage
    participant App as App HTTP Routes
    participant Git as SimpleGit
    participant GH as GitHub API
    
    User->>CP: Enter GitHub credentials
    CP->>App: Save credentials
    App->>User: Credentials saved
    
    User->>CP: Make code changes
    User->>CP: Enter commit message
    User->>CP: Click "Contribute"
    CP->>App: Send contribution request
    App->>Git: Commit and push changes
    App->>GH: Create pull request
    GH->>User: Pull request created
```

The process involves:
1. Saving GitHub credentials for authentication
2. Making changes to code files
3. Entering a commit message
4. Contributing changes by creating a pull request

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:304-352]()
- [Platform/Client/Http-Routes/app.js:132-385]()

### Update Mechanism

The update mechanism synchronizes local repositories with upstream changes:

```mermaid
flowchart TD
    Start["Update process"] --> CheckRepo["Check repository status"]
    CheckRepo --> Fetch["Fetch from upstream"]
    Fetch --> UpdateFork["Update fork on GitHub"]
    UpdateFork --> PullLocal["Pull changes to local repo"]
    PullLocal --> End["Update complete"]
```

This process:
1. Checks the status of local repositories
2. Fetches changes from the upstream repository
3. Updates the user's fork on GitHub
4. Pulls changes to the local repository

Sources:
- [Launch-Scripts/runUpdateGithubRepos.js:41-155]()

## Credentials Management

GitHub credentials are securely stored and managed through the system:

```mermaid
flowchart TD
    Input["User inputs credentials"] --> Save["Save to My-Secrets directory"]
    Save --> Store["Store as JSON file"]
    Store --> Use["Use for GitHub operations"]
    Use --> API["Authenticate with GitHub API"]
```

The credentials management process:
1. Collects GitHub username and token from the user
2. Stores them in the `My-Secrets/githubCredentials.json` file
3. Retrieves and uses them for GitHub API authentication

Sources:
- [Platform/Client/Http-Routes/app.js:20-64]()
- [Platform/Client/Http-Routes/app.js:67-126]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:226-244]()

## Automated Pull Request Management

For certain types of pull requests (specifically User Profiles), the system can automatically validate and merge them:

```mermaid
flowchart TD
    PR["Pull Request received"] --> Check["Check if single file PR"]
    Check -->|Yes| ValidateFile["Validate is User Profile"]
    Check -->|No| Reject["Reject PR"]
    ValidateFile -->|Valid| CheckName["Check filename equals GitHub username"]
    ValidateFile -->|Invalid| Reject
    CheckName -->|Match| ValidateSignature["Validate cryptographic signature"]
    CheckName -->|No match| Reject
    ValidateSignature -->|Valid| MergePR["Automatically merge PR"]
    ValidateSignature -->|Invalid| Reject
```

This automated process:
1. Validates that the PR contains only a single file
2. Confirms the file is a User Profile
3. Verifies the filename matches the GitHub username
4. Validates cryptographic signatures
5. Merges valid PRs automatically

Sources:
- [Platform/Client/githubServer.js:223-400]()
- [Platform/Client/githubServer.js:400-500]()
- [Platform/Client/githubServer.js:500-564]()

## Technical Implementation

### GitHub API Integration

The system uses the Octokit library for GitHub API interactions:

```javascript
const { Octokit } = SA.nodeModules.octokit

const octokit = new Octokit({
    auth: token,
    userAgent: 'Superalgos ' + SA.version
})
```

This enables operations such as:
- Repository information retrieval
- Fork creation
- Pull request management
- Repository synchronization

Sources:
- [Platform/Client/githubServer.js:78-90]()
- [Platform/Client/githubServer.js:180-194]()
- [Platform/Client/Http-Routes/app.js:284-290]()

### Git Operations

Local Git operations use the SimpleGit library:

```javascript
const simpleGit = SA.nodeModules.simpleGit
let options = {
    baseDir: process.cwd(),
    binary: 'git',
    maxConcurrentProcesses: 6,
}
let git = simpleGit(options)
```

This enables operations such as:
- Committing changes
- Pushing to remote repositories
- Pulling from remote repositories
- Managing branches

Sources:
- [Platform/Client/Http-Routes/app.js:209-215]()
- [Platform/Client/Http-Routes/app.js:452-457]()

## Usage Instructions

### Setting Up GitHub Credentials

To set up GitHub credentials:

1. Navigate to the Contributions Space
2. Enter your GitHub username and personal access token
3. Click "Save"

### Contributing Changes

To contribute changes:

1. Make changes to code files
2. In the Contributions Space, enter a commit message
3. Click "Contribute All" or "Contribute" for a specific repository

### Updating Repositories

To update repositories from upstream:

1. Navigate to the Contributions Space
2. Click "Update"

### Resetting Repositories

To reset local repositories:

1. Navigate to the Contributions Space
2. Click "Reset"

Sources:
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:46-153]()
- [Projects/Contributions/UI/Spaces/Contributions-Space/ContributionsPage.js:304-399]()

## Troubleshooting

Common issues and solutions:

1. **Authentication Failures**
   - Verify your GitHub username and token are correct
   - Ensure your token has the necessary permissions (repo, workflow)
   - Check if your token has expired

2. **Repository Conflicts**
   - Use the "Reset" button to reset local repositories
   - Pull latest changes from upstream before making new changes
   - Resolve merge conflicts manually if necessary

3. **API Rate Limiting**
   - GitHub API has rate limits that may temporarily prevent operations
   - Wait and retry operations if you encounter rate limit errors
   - Consider using a token with higher rate limits

Sources:
- [Platform/Client/Http-Routes/app.js:269-275]()
- [Platform/Client/Http-Routes/app.js:353-362]()

The GitHub Integration system in Superalgos provides a robust framework for collaborating with the project, managing repositories, and contributing code back to the community.
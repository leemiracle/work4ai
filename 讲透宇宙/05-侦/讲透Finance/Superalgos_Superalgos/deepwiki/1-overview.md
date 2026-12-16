<!-- source: DeepWiki mcp.deepwiki.com · repo Superalgos/Superalgos · page 1 Overview · fetched 2026-11-12 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo StockSharp/StockSharp · page 2 Core Infrastructure · fetched 2026-11-12 -->

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/Algo.csproj](Algo/Algo.csproj)
- [BusinessEntities/BusinessEntities.csproj](BusinessEntities/BusinessEntities.csproj)
- [Configuration/Configuration.csproj](Configuration/Configuration.csproj)
- [Configuration/ConfigurationServicesRegistry.cs](Configuration/ConfigurationServicesRegistry.cs)
- [Configuration/DefaultCredentialsProvider.cs](Configuration/DefaultCredentialsProvider.cs)
- [Configuration/Extensions.cs](Configuration/Extensions.cs)
- [Configuration/ICredentialsProvider.cs](Configuration/ICredentialsProvider.cs)
- [Configuration/InMemoryMessageAdapterProvider.cs](Configuration/InMemoryMessageAdapterProvider.cs)
- [Localization/Localization.csproj](Localization/Localization.csproj)
- [Localization/LocalizedStrings_Dots.cs](Localization/LocalizedStrings_Dots.cs)
- [Messages/IMessageAdapterProvider.cs](Messages/IMessageAdapterProvider.cs)
- [Messages/MessageTypes.cs](Messages/MessageTypes.cs)
- [Messages/Messages.csproj](Messages/Messages.csproj)

</details>



## Purpose and Scope

This document provides an overview of the foundational systems that support the entire StockSharp trading platform. These core infrastructure components form the backbone upon which all other systems are built, including message processing, data storage, trading strategies, and user applications.

The core infrastructure encompasses four primary subsystems:

- **Message System** - Message-passing architecture with message types, adapters, and processing pipeline ([2.1](#2.1))
- **Localization Framework** - Multi-language support with 1000+ string resources ([2.2](#2.2))
- **Configuration and Paths** - Centralized path management, credentials, and serialization ([2.3](#2.3))
- **Adapter Discovery** - Plugin architecture for dynamically loading exchange connectors ([2.4](#2.4))

This page provides a high-level overview of how these systems work together. For detailed documentation of each subsystem, refer to the child pages listed above.

---

## Infrastructure Component Overview

The following diagram illustrates the relationships between core infrastructure components and their dependencies on external libraries (Ecng ecosystem):

```mermaid
graph TB
    subgraph "Core Infrastructure Projects"
        Localization["Localization<br/>LocalizedStrings<br/>Translation Resources"]
        Messages["Messages<br/>Message Classes<br/>MessageTypes Enum<br/>IMessageAdapter"]
        Configuration["Configuration<br/>Paths Class<br/>ICredentialsProvider<br/>IMessageAdapterProvider"]
        BusinessEntities["BusinessEntities<br/>Domain Model"]
        Algo["Algo<br/>Strategy Framework<br/>Storage<br/>Risk Management"]
    end
    
    subgraph "External Dependencies"
        EcngLogging["Ecng.Logging"]
        EcngConfiguration["Ecng.Configuration"]
        EcngReflection["Ecng.Reflection"]
        EcngComponentModel["Ecng.ComponentModel"]
        NuGetConfiguration["NuGet.Configuration"]
    end
    
    Messages --> Localization
    Messages --> EcngLogging
    
    Configuration --> Messages
    Configuration --> NuGetConfiguration
    Configuration --> EcngConfiguration
    
    BusinessEntities --> Messages
    BusinessEntities --> EcngConfiguration
    
    Algo --> BusinessEntities
    Algo --> Configuration
    Algo --> EcngReflection
    Algo --> EcngComponentModel
    
    Localization --> EcngComponentModel
```

**Sources:** [Localization/Localization.csproj](), [Messages/Messages.csproj](), [Configuration/Configuration.csproj](), [BusinessEntities/BusinessEntities.csproj](), [Algo/Algo.csproj]()

---

## Message-Based Architecture Foundation

StockSharp uses a message-passing architecture where all communication between components occurs through typed messages. This design enables loose coupling, testability, and extensibility.

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `MessageTypes` | Enumeration of all message types in the system | [Messages/MessageTypes.cs]() |
| `Message` | Base class for all messages | Messages project |
| `IMessageAdapter` | Interface for message adapters that process messages | Messages project |
| `MessageTypeInfo` | Extended metadata for message types | [Messages/MessageTypes.cs:452-517]() |

### Message Type Categories

The `MessageTypes` enumeration defines approximately 120 message types organized into categories:

```mermaid
graph LR
    MessageTypes["MessageTypes Enum"]
    
    MessageTypes --> MarketData["Market Data<br/>Level1Change<br/>QuoteChange<br/>Execution<br/>Various Candles"]
    MessageTypes --> Trading["Trading Commands<br/>OrderRegister<br/>OrderReplace<br/>OrderCancel<br/>OrderGroupCancel"]
    MessageTypes --> Connection["Connection Control<br/>Connect<br/>Disconnect<br/>ConnectionLost<br/>ConnectionRestored"]
    MessageTypes --> Lookup["Lookup Requests<br/>SecurityLookup<br/>PortfolioLookup<br/>BoardLookup<br/>DataTypeLookup"]
    MessageTypes --> Subscription["Subscription Management<br/>SubscriptionOnline<br/>SubscriptionResponse<br/>SubscriptionFinished"]
    MessageTypes --> System["System Messages<br/>Time<br/>Reset<br/>Error<br/>Command"]
```

**Sample Message Types:**

- `Security` - Security information message ([Messages/MessageTypes.cs:11]())
- `Level1Change` - Level 1 market data updates ([Messages/MessageTypes.cs:16]())
- `OrderRegister` - Order registration request ([Messages/MessageTypes.cs:21]())
- `QuoteChange` - Order book depth changes ([Messages/MessageTypes.cs:78]())
- `Execution` - Order executions and trades ([Messages/MessageTypes.cs:83]())
- `CandleTimeFrame` - Time-based candle data ([Messages/MessageTypes.cs:73]())

**Sources:** [Messages/MessageTypes.cs:1-447]()

For detailed documentation of the message system architecture, see [Message System](#2.1).

---

## Localization Framework

The localization system provides multi-language support across the entire platform with over 1000 string resources.

### Localization Architecture

```mermaid
graph TB
    Application["Application Code"]
    
    LocalizedStrings["LocalizedStrings<br/>Primary String Resources<br/>~1000+ Properties"]
    LocalizedStringsDots["LocalizedStrings_Dots<br/>Period-Appended Variants<br/>For UI Labels"]
    
    TranslationJSON["translation.json<br/>Multi-Language Data"]
    XMLComments["XML Comments CSV<br/>API Documentation"]
    
    Application --> LocalizedStrings
    Application --> LocalizedStringsDots
    
    LocalizedStrings --> TranslationJSON
    LocalizedStrings --> XMLComments
    
    LocalizedStringsDots -.->|"AppendDot() Method"| LocalizedStrings
```

### Dot-Appended Variants

A unique feature of the localization system is the generation of period-appended string variants for use in UI labels. This is implemented in `LocalizedStrings_Dots`:

```csharp
// Example from LocalizedStrings_Dots.cs
private static string AppendDot(string value)
{
    return value + ".";
}

public static string LoginDot => AppendDot(Login);
public static string PasswordDot => AppendDot(Password);
public static string TokenDot => AppendDot(Token);
```

This pattern provides over 100 specialized UI label variants, such as:
- `LoginDot`, `PasswordDot`, `TokenDot` - Authentication fields
- `SecurityIdDot`, `PositionDot`, `PnLDot` - Trading data fields
- `TimeZoneDot`, `DataDirectoryDot` - Configuration fields

**Sources:** [Localization/LocalizedStrings_Dots.cs:1-639](), [Localization/Localization.csproj]()

For comprehensive localization documentation, see [Localization Framework](#2.2).

---

## Configuration and Path Management

The configuration system provides centralized management of file system paths, application settings, and user credentials.

### Configuration System Architecture

```mermaid
graph TB
    subgraph "Configuration Management"
        Paths["Paths Class<br/>Static Path Properties<br/>CompanyPath, AppDataPath, etc."]
        ConfigManager["ConfigManager<br/>Service Registry"]
        ICredentialsProvider["ICredentialsProvider<br/>Credentials Interface"]
    end
    
    subgraph "Implementations"
        DefaultCredentialsProvider["DefaultCredentialsProvider<br/>File-Based Storage"]
        TokenCredentialsProvider["TokenCredentialsProvider<br/>In-Memory Storage"]
    end
    
    subgraph "Registry"
        ConfigurationServicesRegistry["ConfigurationServicesRegistry<br/>TryCredentialsProvider<br/>CredentialsProvider"]
    end
    
    ConfigManager --> ICredentialsProvider
    ICredentialsProvider --> DefaultCredentialsProvider
    ICredentialsProvider --> TokenCredentialsProvider
    
    ConfigurationServicesRegistry --> ConfigManager
    
    Paths -.->|"Uses"| ConfigManager
```

### Credential Management

The platform supports multiple credential storage strategies through the `ICredentialsProvider` interface:

| Provider | Storage | Use Case |
|----------|---------|----------|
| `DefaultCredentialsProvider` | File system (encrypted) | Desktop applications with persistent login |
| `TokenCredentialsProvider` | In-memory only | Server applications with token-based auth |

**Key Methods:**

- `TryLoad(out ServerCredentials credentials)` - Attempts to load saved credentials ([Configuration/ICredentialsProvider.cs:13]())
- `Save(ServerCredentials credentials, bool keepSecret)` - Persists credentials to storage ([Configuration/ICredentialsProvider.cs:20]())
- `Delete()` - Removes stored credentials ([Configuration/ICredentialsProvider.cs:25]())

**Sources:** [Configuration/ICredentialsProvider.cs:1-56](), [Configuration/DefaultCredentialsProvider.cs:1-73](), [Configuration/ConfigurationServicesRegistry.cs:1-17]()

For detailed path management and configuration documentation, see [Configuration and Paths](#2.3).

---

## Adapter Discovery and Plugin Architecture

The adapter discovery system enables dynamic loading of exchange connectors and other message adapters at runtime, supporting a plugin architecture.

### Adapter Provider System

```mermaid
graph TB
    subgraph "Provider Interface"
        IMessageAdapterProvider["IMessageAdapterProvider<br/>CurrentAdapters<br/>PossibleAdapters<br/>CreateTransportAdapter<br/>CreateStockSharpAdapters"]
    end
    
    subgraph "Implementation"
        InMemoryMessageAdapterProvider["InMemoryMessageAdapterProvider<br/>Dynamic Discovery<br/>Assembly Resolution"]
    end
    
    subgraph "Discovery Process"
        FindAdapters["Extensions.FindAdapters()<br/>Scan Directory for DLLs<br/>Filter by Naming Convention<br/>Load Adapter Types"]
    end
    
    subgraph "Adapter Collections"
        CurrentAdapters["CurrentAdapters<br/>Active Connections"]
        PossibleAdapters["PossibleAdapters<br/>Discovered Adapters"]
    end
    
    IMessageAdapterProvider --> InMemoryMessageAdapterProvider
    InMemoryMessageAdapterProvider --> FindAdapters
    FindAdapters --> PossibleAdapters
    
    InMemoryMessageAdapterProvider --> CurrentAdapters
    InMemoryMessageAdapterProvider --> PossibleAdapters
```

### Dynamic Adapter Discovery

The `FindAdapters` extension method implements the core discovery logic:

**Discovery Algorithm:**

1. **Scan Directory** - Searches for `*.dll` files in the specified directory
2. **Filter by Naming** - Includes assemblies starting with "StockSharp." ([Configuration/Extensions.cs:73-74]())
3. **Exclusion List** - Skips known non-adapter assemblies (e.g., UI, Core, Messages) ([Configuration/Extensions.cs:18-52]())
4. **Assembly Validation** - Verifies files are valid .NET assemblies ([Configuration/Extensions.cs:84-85]())
5. **Type Discovery** - Finds types implementing `IMessageAdapter` ([Configuration/Extensions.cs:91]())
6. **Dialect Filtering** - Excludes types ending with "Dialect" ([Configuration/Extensions.cs:91]())
7. **Error Handling** - Continues discovery even if individual assemblies fail to load ([Configuration/Extensions.cs:93-96]())

**Excluded Assemblies:**

The discovery process maintains a hardcoded list of assemblies that should not be scanned for adapters:

| Category | Assemblies |
|----------|------------|
| Core Infrastructure | `StockSharp.Messages`, `StockSharp.Configuration`, `StockSharp.Localization` |
| UI Components | `StockSharp.Xaml`, `StockSharp.Xaml.Charting`, `StockSharp.Studio.Controls` |
| Export/Import | `StockSharp.Algo.Export`, `StockSharp.Media` |
| Legacy Connectors | `StockSharp.QuikLua`, `StockSharp.MT4`, `StockSharp.MT5` |
| Server Components | `StockSharp.Server.Database`, `StockSharp.Server.Core` |

**Sources:** [Configuration/Extensions.cs:55-105](), [Configuration/InMemoryMessageAdapterProvider.cs:1-67](), [Messages/IMessageAdapterProvider.cs:1-35]()

### Assembly Resolution

The `InMemoryMessageAdapterProvider` includes custom assembly resolution logic to handle dependencies:

```csharp
// From InMemoryMessageAdapterProvider.cs:13-21
private static Assembly CurrentDomain_AssemblyResolve(object sender, ResolveEventArgs args)
{
    var folderPath = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);
    var assemblyPath = Path.Combine(folderPath, new AssemblyName(args.Name).Name + ".dll");
    
    return File.Exists(assemblyPath)
        ? Assembly.LoadFrom(assemblyPath)
        : null;
}
```

This ensures that adapter assemblies can resolve their dependencies even when loaded dynamically.

**Sources:** [Configuration/InMemoryMessageAdapterProvider.cs:8-21]()

For detailed adapter discovery and provider documentation, see [Adapter Discovery and Providers](#2.4).

---

## Project Dependency Structure

The core infrastructure projects form a dependency hierarchy that establishes layering and separation of concerns:

```mermaid
graph TB
    subgraph "Layer 1: Foundation"
        Localization["Localization<br/>String Resources"]
    end
    
    subgraph "Layer 2: Messaging"
        Messages["Messages<br/>Message Types<br/>IMessageAdapter<br/>IMessageAdapterProvider"]
    end
    
    subgraph "Layer 3: Configuration"
        Configuration["Configuration<br/>Paths<br/>Credentials<br/>Adapter Discovery"]
    end
    
    subgraph "Layer 4: Domain Model"
        BusinessEntities["BusinessEntities<br/>Trading Entities"]
    end
    
    subgraph "Layer 5: Algorithms"
        Algo["Algo<br/>Strategies<br/>Storage<br/>Risk"]
    end
    
    subgraph "External Libraries"
        Ecng["Ecng Ecosystem<br/>Logging, Configuration,<br/>Reflection, ComponentModel"]
        NuGet["NuGet.Configuration"]
    end
    
    Messages --> Localization
    Messages --> Ecng
    
    Configuration --> Messages
    Configuration --> NuGet
    Configuration --> Ecng
    
    BusinessEntities --> Messages
    BusinessEntities --> Ecng
    
    Algo --> Configuration
    Algo --> BusinessEntities
    Algo --> Ecng
```

**Dependency Rules:**

1. **Localization** has no dependencies on other StockSharp projects (only Ecng.ComponentModel)
2. **Messages** depends only on Localization
3. **Configuration** depends on Messages (for adapter interfaces)
4. **BusinessEntities** depends on Messages (for domain-to-message mapping)
5. **Algo** depends on Configuration and BusinessEntities (combines all layers)

This layered architecture prevents circular dependencies and ensures that lower-level infrastructure can be used independently.

**Sources:** [Localization/Localization.csproj:1-16](), [Messages/Messages.csproj:1-23](), [Configuration/Configuration.csproj:1-13](), [BusinessEntities/BusinessEntities.csproj:1-13](), [Algo/Algo.csproj:1-20]()

---

## Cross-Cutting Infrastructure Utilities

The Configuration project includes several utility methods that support the entire platform:

### Path Construction

The `MakeFullPath` extension method converts relative paths to absolute paths:

```csharp
// From Extensions.cs:116-117
public static string MakeFullPath(this string relative, string baseDir)
    => Path.IsPathRooted(relative) ? relative : Path.Combine(baseDir, relative);
```

This utility is used throughout the platform to resolve configuration-specified paths relative to the application's base directory.

**Sources:** [Configuration/Extensions.cs:107-118]()

---

## Integration with Higher-Level Systems

The core infrastructure supports all higher-level systems in the StockSharp platform:

| System | Infrastructure Usage |
|--------|---------------------|
| Message Adapter Chain | Uses `MessageTypes`, `IMessageAdapter`, adapter discovery |
| Data Storage | Uses `Paths` for directory management, serialization utilities |
| Strategy Framework | Uses localization for UI, message types for trading, credentials for connection |
| User Applications | Uses all infrastructure: paths, localization, adapter discovery, configuration |

The infrastructure is designed to be:
- **Stateless** where possible (static utility classes)
- **Thread-safe** for concurrent access
- **Extensible** through interfaces and plugin architecture
- **Testable** with dependency injection support

---

## Summary

The core infrastructure provides four foundational capabilities:

1. **Message-Passing Architecture** - Typed messages enable loose coupling between components
2. **Localization** - Multi-language support with specialized UI variants
3. **Configuration Management** - Centralized paths, settings, and credentials
4. **Plugin Architecture** - Dynamic adapter discovery for extensibility

These systems are used pervasively throughout StockSharp and must be understood before working with higher-level components like the message adapter chain, data storage, or trading strategies.

For detailed documentation of each subsystem:
- Message system details: [Message System](#2.1)
- Localization details: [Localization Framework](#2.2)
- Configuration details: [Configuration and Paths](#2.3)
- Adapter discovery details: [Adapter Discovery and Providers](#2.4)

---


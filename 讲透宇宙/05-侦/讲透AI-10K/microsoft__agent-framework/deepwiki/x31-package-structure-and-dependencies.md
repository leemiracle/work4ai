<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Package Structure and Dependencies · fetched 2026-11-19 -->

# Package Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotnet/Directory.Packages.props](dotnet/Directory.Packages.props)
- [dotnet/agent-framework-dotnet.slnx](dotnet/agent-framework-dotnet.slnx)
- [dotnet/eng/MSBuild/Shared.props](dotnet/eng/MSBuild/Shared.props)
- [dotnet/eng/verify-samples/AgentsSamples.cs](dotnet/eng/verify-samples/AgentsSamples.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/ProductCatalog.cs](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/ProductCatalog.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/Program.cs](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/Program.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/README.md](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/README.md)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/AgentWithMemory_Step07_FileMemoryProvider.csproj](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/AgentWithMemory_Step07_FileMemoryProvider.csproj)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/Program.cs](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/Program.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/README.md](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/README.md)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/AgentWithMemory_Step08_MemoryUsingCosmosNoSql.csproj](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/AgentWithMemory_Step08_MemoryUsingCosmosNoSql.csproj)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/Program.cs](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/Program.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/README.md](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/README.md)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step09_MemoryUsingMem0Sharp/README.md](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step09_MemoryUsingMem0Sharp/README.md)
- [dotnet/samples/02-agents/AgentWithMemory/README.md](dotnet/samples/02-agents/AgentWithMemory/README.md)
- [dotnet/samples/05-end-to-end/AGUIClientServer/AGUIDojoServer/ChatClientAgentFactory.cs](dotnet/samples/05-end-to-end/AGUIClientServer/AGUIDojoServer/ChatClientAgentFactory.cs)
- [dotnet/samples/05-end-to-end/AGUIClientServer/AGUIDojoServer/Program.cs](dotnet/samples/05-end-to-end/AGUIClientServer/AGUIDojoServer/Program.cs)
- [dotnet/samples/05-end-to-end/AGUIClientServer/AGUIServer/AGUIServer.csproj](dotnet/samples/05-end-to-end/AGUIClientServer/AGUIServer/AGUIServer.csproj)
- [dotnet/samples/05-end-to-end/AGUIClientServer/AGUIServer/Program.cs](dotnet/samples/05-end-to-end/AGUIClientServer/AGUIServer/Program.cs)
- [dotnet/samples/05-end-to-end/AGUIClientServer/README.md](dotnet/samples/05-end-to-end/AGUIClientServer/README.md)
- [dotnet/samples/AGENTS.md](dotnet/samples/AGENTS.md)
- [dotnet/src/Microsoft.Agents.AI.DevUI/Microsoft.Agents.AI.DevUI.csproj](dotnet/src/Microsoft.Agents.AI.DevUI/Microsoft.Agents.AI.DevUI.csproj)
- [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/AGUIEndpointRouteBuilderExtensions.cs](dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/AGUIEndpointRouteBuilderExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.csproj](dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.csproj)
- [dotnet/src/Microsoft.Agents.AI.Mem0/Microsoft.Agents.AI.Mem0.csproj](dotnet/src/Microsoft.Agents.AI.Mem0/Microsoft.Agents.AI.Mem0.csproj)
- [dotnet/src/Shared/HostedAgents/HostedAgentResolution.cs](dotnet/src/Shared/HostedAgents/HostedAgentResolution.cs)
- [dotnet/src/Shared/IntegrationTests/README.md](dotnet/src/Shared/IntegrationTests/README.md)
- [dotnet/tests/AgentConformance.IntegrationTests/Support/Constants.cs](dotnet/tests/AgentConformance.IntegrationTests/Support/Constants.cs)
- [dotnet/tests/AgentConformance.IntegrationTests/Support/TestConfiguration.cs](dotnet/tests/AgentConformance.IntegrationTests/Support/TestConfiguration.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/BasicStreamingTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/BasicStreamingTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/ForwardedPropertiesTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/ForwardedPropertiesTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests.csproj](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests.csproj)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/SessionPersistenceTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/SessionPersistenceTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/SharedStateTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/SharedStateTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/ToolCallingTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/ToolCallingTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests/AGUIEndpointRouteBuilderExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests/AGUIEndpointRouteBuilderExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests/AGUIRequestScopedAgentTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests/AGUIRequestScopedAgentTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests.csproj](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests.csproj)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/AgentHostingServiceCollectionExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/AgentHostingServiceCollectionExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Workflows.UnitTests/TestEchoAgent.cs](dotnet/tests/Microsoft.Agents.AI.Workflows.UnitTests/TestEchoAgent.cs)

</details>



This page documents the .NET package organization, Central Package Management via `Directory.Packages.props`, MSBuild shared assets, multi-targeting strategy, and dependency management for the Microsoft Agent Framework.

For information about the Python package structure, see [Monorepo Structure and Package Management](7.2.1). For details on NuGet package publishing configuration, see [NuGet Build System](7.1.5).

Sources: [dotnet/Directory.Packages.props:1-7](), [dotnet/agent-framework-dotnet.slnx:1-45]()

## Solution Structure

The .NET implementation is organized as a Visual Studio solution file (`agent-framework-dotnet.slnx`) that governs source projects, integration tests, unit tests, and samples [dotnet/agent-framework-dotnet.slnx:1-75](). The layout segregates foundational abstractions, core runtime engines, feature add-ons, protocol adapters, and provider integrations.

Title: ".NET Solution Logical Organization"
```mermaid
graph TB
    Solution["agent-framework-dotnet.slnx"]
    
    subgraph SourceProjects["Source Projects (/src/)"]
        Abstractions["Microsoft.Agents.AI.Abstractions"]
        Core["Microsoft.Agents.AI"]
        Workflows["Microsoft.Agents.AI.Workflows"]
        HostingAGUI["Microsoft.Agents.AI.Hosting.AGUI.AspNetCore"]
        Mem0["Microsoft.Agents.AI.Mem0"]
    end
    
    subgraph BuildConfiguration["Build & Package Configuration"]
        DirectoryPackages["dotnet/Directory.Packages.props"]
        SharedProps["dotnet/eng/MSBuild/Shared.props"]
    end
    
    Solution --> SourceProjects
    Solution --> BuildConfiguration
```

Sources: [dotnet/agent-framework-dotnet.slnx:1-45](), [dotnet/Directory.Packages.props:1-7](), [dotnet/eng/MSBuild/Shared.props:1-10]()

## Core Package Dependency Hierarchy

Projects follow a strict layered dependency architecture where abstractions form the base layer, core engines build upon abstractions, and specific protocol or storage extensions reference the core layer.

Title: "Core Library Dependency Flow"
```mermaid
graph TB
    subgraph External["External Dependencies"]
        MEAIAbs["Microsoft.Extensions.AI.Abstractions"]
        MELogging["Microsoft.Extensions.Logging.Abstractions"]
    end
    
    subgraph Foundation["Foundation Layer"]
        Abstractions["Microsoft.Agents.AI.Abstractions"]
    end
    
    subgraph CoreLayer["Core Implementation Layer"]
        Core["Microsoft.Agents.AI"]
    end
    
    subgraph FeatureLayer["Feature & Extension Layer"]
        Workflows["Microsoft.Agents.AI.Workflows"]
        HostingAGUI["Microsoft.Agents.AI.Hosting.AGUI.AspNetCore"]
        Mem0["Microsoft.Agents.AI.Mem0"]
    end
    
    Abstractions --> MEAIAbs
    
    Core --> Abstractions
    Core --> MELogging
    
    Workflows --> Core
    HostingAGUI --> Core
    Mem0 --> Abstractions
    Mem0 --> Core
```

* **Foundation Layer (`Microsoft.Agents.AI.Abstractions`)**: Defines core interfaces and contracts for agents, sessions, and tool structures without taking heavy provider dependencies.
* **Core Implementation Layer (`Microsoft.Agents.AI`)**: Implements `ChatClientAgent`, session stores, and execution loops, integrating directly with `Microsoft.Extensions.AI`.
* **Feature Layer (`Microsoft.Agents.AI.Workflows`, `Microsoft.Agents.AI.Hosting.AGUI.AspNetCore`, etc.)**: Implements orchestration engines, ASP.NET Core protocol handlers, and specialized memory providers.

Sources: [dotnet/src/Microsoft.Agents.AI.Mem0/Microsoft.Agents.AI.Mem0.csproj:19-25](), [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.csproj:21-26]()

## Shared Code Injection via MSBuild (`Shared.props`)

To maintain code consistency across projects without duplicating utility classes (such as exception throw helpers, shared sample utilities, or feature telemetry tracking), the build system utilizes a centralized MSBuild props file (`Shared.props`) that conditionally includes source files from `src/Shared/` directly into consuming projects.

Title: "Shared Source Code Injection Pipeline"
```mermaid
graph LR
    SharedProps["dotnet/eng/MSBuild/Shared.props"]
    SharedSource["src/Shared/"]
    ProjectFile["Microsoft.Agents.AI.Mem0.csproj<br/>or Hosting Project"]
    
    ProjectFile -- "Sets InjectSharedThrow=true<br/>InjectSharedRedaction=true" --> SharedProps
    SharedProps -- "Compiles linkBase" --> SharedSource
    SharedSource -- "Source Included in Build" --> ProjectFile
```

For instance, `Microsoft.Agents.AI.Mem0.csproj` enables shared throw helpers and redaction modules by setting project-level MSBuild properties [dotnet/src/Microsoft.Agents.AI.Mem0/Microsoft.Agents.AI.Mem0.csproj:8-11]():
```xml
<PropertyGroup>
  <InjectSharedThrow>true</InjectSharedThrow>
  <InjectSharedRedaction>true</InjectSharedRedaction>
</PropertyGroup>
```
These properties are evaluated in `Shared.props` to include matching source files at compile time [dotnet/eng/MSBuild/Shared.props:2-37]().

Sources: [dotnet/eng/MSBuild/Shared.props:1-50](), [dotnet/src/Microsoft.Agents.AI.Mem0/Microsoft.Agents.AI.Mem0.csproj:1-12]()

## Central Package Management (CPM)

The solution enforces Central Package Management (CPM) to ensure uniform dependency versions across all projects. All third-party NuGet package versions are declared centrally in `Directory.Packages.props` [dotnet/Directory.Packages.props:1-7]().

* **`ManagePackageVersionsCentrally`**: Set to `true` to disable decentralized package versions in individual `.csproj` files [dotnet/Directory.Packages.props:5]().
* **`CentralPackageTransitivePinningEnabled`**: Set to `true` to automatically pin transitive dependencies (e.g., pinning `MessagePack` to `3.1.12` to mitigate older vulnerabilities) [dotnet/Directory.Packages.props:6-25]().

Individual project files reference packages via `<PackageReference Include="..." />` without specifying a `Version` attribute, inheriting the version specified in `Directory.Packages.props`.

Sources: [dotnet/Directory.Packages.props:1-100]()

## Multi-Targeting and Framework Compatibility

The framework projects target modern target frameworks (such as `net10.0` or shared library targets via `$(TargetFrameworksCore)`) while conditionally referencing compatibility packages where needed. For instance, `Microsoft.Agents.AI.Hosting.AGUI.AspNetCore` targets core frameworks and conditionally includes `System.Net.ServerSentEvents` when running on compatible runtimes [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.csproj:4-34]().

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.csproj:1-41]()

---


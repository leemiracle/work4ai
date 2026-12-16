<!-- source: DeepWiki mcp.deepwiki.com · repo jjbott/RocketLeagueReplayParser · page 5 Testing and Release Engineering · fetched 2026-11-16 -->

# Testing and Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser.Tests/GlobalUsings.cs](RocketLeagueReplayParser.Tests/GlobalUsings.cs)
- [RocketLeagueReplayParser.Tests/ReplayFileSource.cs](RocketLeagueReplayParser.Tests/ReplayFileSource.cs)
- [RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj](RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj)

</details>



## Purpose and Scope

This section provides a high-level overview of the testing infrastructure, build pipelines, packaging scripts, and debugging mechanisms used within the `RocketLeagueReplayParser` codebase. The test project validates parsing and serialization correctness across real-world replay files, while the release engineering setup handles multi-framework compilation and NuGet packaging.

For deep technical details, see the respective child pages:
- [Test Suite](#5.1)
- [Build, Packaging and Publishing](#5.2)
- [Debugging Parser Failures](#5.3)

```mermaid
graph TD
    A["Testing Infrastructure"] --> B["RocketLeagueReplayParser.Tests.csproj"]
    B --> C["ReplayFileSource.cs"]
    C --> D["NUnit Test Suite"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj:1-20`, `RocketLeagueReplayParser.Tests/ReplayFileSource.cs:11-25`

---

## 5.1 Test Suite

The test framework is implemented in `RocketLeagueReplayParser.Tests.csproj` using NUnit and the .NET Test SDK [`RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj:12-16`](). It relies heavily on local replay files discovered dynamically via `ReplayFileSource` [`RocketLeagueReplayParser.Tests/ReplayFileSource.cs:11-23`] to run integration, deserialization, serialization round-trip, and property-level assertions.

For details, see [Test Suite](#5.1).

Sources: `RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj:1-20`, `RocketLeagueReplayParser.Tests/ReplayFileSource.cs:11-25`

---

## 5.2 Build, Packaging and Publishing

The solution targets multiple runtime frameworks (`net8.0` and `net462`) to support modern .NET environments as well as legacy .NET Framework consumers [`RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj:3`] (and matching library configurations). Release assets are bundled via custom scripts and configuration files for publishing to NuGet.

For details, see [Build, Packaging and Publishing](#5.2).

Sources: `RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj:1-10`

---

## 5.3 Debugging Parser Failures

When encountering malformed or unhandled replay versions, the parser uses conditional compilation flags (`DEBUG`), detailed exception messages, and state inspection helpers (`ToDebugString`) to trace failures, track stream offsets, and expose incomplete parsing operations.

For details, see [Debugging Parser Failures](#5.3).

Sources: `RocketLeagueReplayParser.Tests/GlobalUsings.cs:1-5`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · page 5 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [manta_test.go](manta_test.go)
- [parser.go](parser.go)
- [replays/.gitkeep](replays/.gitkeep)
- [sendtable.go](sendtable.go)

</details>



This section covers the development workflow, testing procedures, and project configuration for the manta Dota 2 replay parser. The testing framework provides comprehensive validation of parser functionality across different Dota 2 game builds and replay formats, while the project configuration enables continuous integration and performance monitoring.

For detailed information about the test framework implementation, see [Test Framework](#5.1). For build system and CI/CD configuration, see [Project Configuration](#5.2).

## Testing Architecture Overview

The manta testing system is built around a comprehensive test scenario framework that validates parser functionality against real Dota 2 replay files. The system supports both functional testing and performance benchmarking across multiple game builds.

### Test Execution Flow

```mermaid
flowchart TD
    A["Test Runner"] --> B["testScenario struct"]
    B --> C["mustGetReplayReader()"]
    C --> D["NewStreamParser()"]
    D --> E["Register Callbacks"]
    E --> F["parser.Start()"]
    F --> G["Collect Metrics"]
    G --> H["Assert Expectations"]
    H --> I["Test Result"]
    
    J["Benchmark Runner"] --> K["BenchmarkMatch*()"]
    K --> L["testScenario.bench()"]
    L --> M["Performance Metrics"]
    
    N["CI Environment"] --> O{"skipInCI flag"}
    O -->|true| P["Skip Test"]
    O -->|false| A
```

**Test Execution Flow Diagram**

Sources: [manta_test.go:601-621](), [manta_test.go:623-768]()

### Test Scenario Structure

The test framework uses a structured approach to validate parser functionality across different Dota 2 game builds and match types:

```mermaid
graph TB
    subgraph "testScenario Structure"
        A["testScenario struct"] --> B["matchId string"]
        A --> C["replayUrl string"]
        A --> D["expectGameBuild uint32"]
        A --> E["expectEntityEvents int32"]
        A --> F["expectCombatLogEvents int32"]
        A --> G["expectUnitOrderEvents int32"]
        A --> H["expectPlayer6Name string"]
        A --> I["skipInCI bool"]
    end
    
    subgraph "Test Validation"
        J["Entity Event Counting"] --> K["gotEntityEvents counter"]
        L["Combat Log Processing"] --> M["gotCombatLogDamage counter"]
        L --> N["gotCombatLogHealing counter"]
        L --> O["gotCombatLogDeaths counter"]
        P["Unit Order Tracking"] --> Q["gotUnitOrderEvents counter"]
        R["Player Data Extraction"] --> S["gotPlayer6Name string"]
        R --> T["gotPlayer6Steamid uint64"]
    end
    
    A --> J
    A --> L
    A --> P
    A --> R
```

**Test Scenario Data Structure**

Sources: [manta_test.go:60-79](), [manta_test.go:81-599]()

## Test Coverage Matrix

The testing framework covers multiple dimensions of parser functionality:

| Test Category | Validation Target | Example Assertion |
|---------------|-------------------|-------------------|
| Game Build | `parser.GameBuild` | `expectGameBuild: 5682` |
| Entity Events | Entity creation/updates | `expectEntityEvents: 2806164` |
| Combat Log | Damage/healing/deaths | `expectCombatLogDamage: 955729` |
| Unit Orders | Player commands | `expectUnitOrderEvents: 58902` |
| Player Data | Names and Steam IDs | `expectPlayer6Name: "JiimoxD"` |
| Hero Entities | Mana values | `expectHeroEntityMana: 1281.9387` |

Sources: [manta_test.go:82-88](), [manta_test.go:357-370]()

## Callback Registration Pattern

Tests register specific callbacks to collect metrics during replay parsing:

```mermaid
sequenceDiagram
    participant T as "Test Function"
    participant P as "Parser"
    participant C as "Callbacks"
    participant E as "Entity System"
    participant G as "Game Events"
    
    T->>P: NewStreamParser(reader)
    T->>C: OnCDOTAUserMsg_SpectatorPlayerUnitOrders()
    T->>C: OnCDemoFileInfo()
    T->>P: OnEntity(entityHandler)
    T->>P: OnGameEvent("dota_combatlog")
    T->>P: Start()
    
    loop During Parsing
        P->>C: Process Messages
        C->>T: Increment Counters
        E->>T: Track Entity Changes
        G->>T: Process Combat Events
    end
    
    T->>T: Assert Expectations
```

**Callback Registration and Metric Collection**

Sources: [manta_test.go:672-675](), [manta_test.go:682-709](), [manta_test.go:711-731]()

## Performance Benchmarking System

The framework includes dedicated benchmarking capabilities for performance regression testing:

### Benchmark Implementation

```mermaid
graph LR
    A["BenchmarkMatch*()"] --> B["testScenario.bench()"]
    B --> C["for n := 0; n < b.N; n++"]
    C --> D["mustGetReplayReader()"]
    D --> E["NewStreamParser()"]
    E --> F["Register Minimal Callbacks"]
    F --> G["parser.Start()"]
    G --> H["b.ReportAllocs()"]
    
    I["Makefile bench target"] --> J["go test -bench=BenchmarkMatch"]
    J --> K["Performance Metrics"]
```

**Benchmark Execution Flow**

Sources: [manta_test.go:601-621](), [manta_test.go:11](), [Makefile:14-15]()

## CI/CD Integration

The testing system includes CI/CD-aware features for managing test execution in different environments:

### CI Environment Handling

```mermaid
flowchart TD
    A["Test Start"] --> B{"Check skipInCI flag"}
    B -->|true| C{"os.Getenv('CI') != ''"}
    C -->|true| D["t.Skip()"]
    C -->|false| E["Run Test"]
    B -->|false| E
    E --> F["t.Parallel()"]
    F --> G["Execute Test Logic"]
```

**CI Environment Test Skipping**

Sources: [manta_test.go:636-638](), [manta_test.go:640]()

## Development Workflow Commands

The `Makefile` provides a comprehensive set of commands for development and testing:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `make test` | Run all tests with coverage | `go test -cover -v` |
| `make testnew` | Run newer test scenarios | `go test -cover -run=TestMatchNew -v` |
| `make bench` | Run performance benchmarks | `go test -run=XXX -bench=BenchmarkMatch -benchtime=1m -v` |
| `make cover` | Generate coverage report | `go test -cover -coverpkg ... -coverprofile /tmp/manta.cov -v` |
| `make cpuprofile` | CPU profiling | `go test -v -run=TestMatch2159568145 -test.cpuprofile=/tmp/manta.cpuprof` |
| `make memprofile` | Memory profiling | `go test -v -run=TestMatch2159568145 -test.memprofile=/tmp/manta.memprof` |

Sources: [Makefile:8-28]()

## Test Data Management

The testing system manages replay files through S3 storage and local caching:

### Replay File Storage Structure

```mermaid
graph TB
    subgraph "S3 Storage"
        A["s3://manta.dotabuff/"] --> B["7116386145.dem"]
        A --> C["7047839963.dem"]
        A --> D["...other replays"]
    end
    
    subgraph "Local Development"
        E["./replays/"] --> F["*.dem files"]
        F --> G[".gitignore excludes"]
    end
    
    subgraph "Test Execution"
        H["mustGetReplayReader()"] --> I["Download from S3"]
        I --> J["Parse with NewStreamParser()"]
    end
    
    A --> H
    E --> H
```

**Replay File Management**

Sources: [manta_test.go:84](), [.gitignore:3](), [Makefile:55-56]()

## Validation Metrics

The test framework validates parser accuracy across multiple dimensions:

### Entity and Event Validation

```mermaid
graph TB
    subgraph "Entity Validation"
        A["OnEntity callback"] --> B["gotEntityEvents counter"]
        A --> C["Hero entity checks"]
        C --> D["expectHeroEntityName"]
        C --> E["expectHeroEntityMana"]
        C --> F["expectHeroEntityPlayerId"]
    end
    
    subgraph "Combat Log Validation"
        G["OnGameEvent('dota_combatlog')"] --> H["DOTA_COMBATLOG_DAMAGE"]
        G --> I["DOTA_COMBATLOG_DEATH"]
        G --> J["DOTA_COMBATLOG_HEAL"]
        H --> K["gotCombatLogDamage"]
        I --> L["gotCombatLogDeaths"]
        J --> M["gotCombatLogHealing"]
    end
    
    subgraph "Player Resource Validation"
        N["CDOTA_PlayerResource entity"] --> O["m_vecPlayerData.0006.m_iszPlayerName"]
        N --> P["m_vecPlayerData.0006.m_iPlayerSteamID"]
        O --> Q["gotPlayer6Name"]
        P --> R["gotPlayer6Steamid"]
    end
```

**Test Validation Categories**

Sources: [manta_test.go:682-709](), [manta_test.go:711-731](), [manta_test.go:694-706]()

---


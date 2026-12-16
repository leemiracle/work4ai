<!-- source: DeepWiki mcp.deepwiki.com · repo LaihoE/demoparser · page 5 Testing and Validation · fetched 2026-11-16 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/node/tests/parser.test.js](src/node/tests/parser.test.js)
- [src/node/tests/zipped_testdata.zip](src/node/tests/zipped_testdata.zip)
- [src/parser/src/e2e_test.rs](src/parser/src/e2e_test.rs)
- [src/parser/src/second_pass/collect_data.rs](src/parser/src/second_pass/collect_data.rs)

</details>



This document covers the comprehensive testing and validation infrastructure for demoparser2, including end-to-end testing, cross-language validation, and automated test generation systems. The testing framework ensures parsing accuracy and consistency across Python, Node.js, and WebAssembly bindings.

For information about the core parsing architecture being tested, see [Architecture](#2). For details on the specific language bindings being validated, see [Language Bindings](#3).

## Testing Architecture Overview

The demoparser2 testing system employs a multi-layered approach combining end-to-end validation, property-based testing, and cross-language consistency checks. The architecture ensures that demo parsing produces identical results across all language bindings.

```mermaid
graph TB
    subgraph "Test Data Sources"
        DEMO["test_demo.dem<br/>Reference demo file"]
        GOLDEN["Golden JSON Files<br/>Expected outputs"]
    end
    
    subgraph "Core Testing Engine"
        E2E["e2e_test.rs<br/>End-to-end validation"]
        TESTGEN["_create_tests()<br/>Test case generation"]
        GETEST["_create_ge_tests()<br/>Game event testing"]
        DATACREATE["create_data()<br/>Reference data creation"]
    end
    
    subgraph "Language-Specific Tests"
        NODETEST["parser.test.js<br/>Node.js validation"]
        PYTEST["Python test suite<br/>PyO3 binding tests"]
        WASMTEST["WASM validation<br/>Browser compatibility"]
    end
    
    subgraph "Validation Targets"
        PROPS["Property Validation<br/>X, Y, Z coordinates<br/>weapon_name, health"]
        EVENTS["Game Event Validation<br/>player_death, bomb_planted<br/>weapon_fire"]
        METADATA["Metadata Validation<br/>Header info, player data"]
    end
    
    DEMO --> E2E
    E2E --> TESTGEN
    E2E --> GETEST
    E2E --> DATACREATE
    
    DATACREATE --> GOLDEN
    
    GOLDEN --> NODETEST
    GOLDEN --> PYTEST
    GOLDEN --> WASMTEST
    
    NODETEST --> PROPS
    NODETEST --> EVENTS
    NODETEST --> METADATA
    
    E2E --> PROPS
    E2E --> EVENTS
    E2E --> METADATA
```

Sources: [src/parser/src/e2e_test.rs:1-760](), [src/node/tests/parser.test.js:1-1610]()

## End-to-End Testing System

The core end-to-end testing is implemented in the Rust parser crate, providing comprehensive validation of parsing logic before it reaches language bindings.

### Test Data Generation

The system uses automated test generation to create comprehensive validation suites:

```mermaid
graph LR
    subgraph "Test Generation Pipeline"
        DEMOSRC["test_demo.dem<br/>Source demo file"]
        PARSERINPUTS["ParserInputs<br/>Configuration"]
        PARSER["Parser::new()<br/>Parser instance"]
        OUTPUT["DemoOutput<br/>Parsed results"]
        PROPCONTROLLER["PropController<br/>Property mapping"]
    end
    
    subgraph "Generated Test Cases"
        PROPTESTS["Property Tests<br/>Individual field validation"]
        EVENTTESTS["Event Tests<br/>Game event validation"]
        CUSTOMTESTS["Custom Prop Tests<br/>Calculated properties"]
    end
    
    DEMOSRC --> PARSERINPUTS
    PARSERINPUTS --> PARSER
    PARSER --> OUTPUT
    OUTPUT --> PROPCONTROLLER
    
    OUTPUT --> PROPTESTS
    OUTPUT --> EVENTTESTS
    OUTPUT --> CUSTOMTESTS
```

The `_create_tests()` function generates property validation tests by parsing a reference demo and creating test cases for each property:

| Test Category | Example Properties | Validation Method |
|---------------|-------------------|------------------|
| Player Coordinates | `X`, `Y`, `Z` | Cell coordinate calculation |
| Weapon Properties | `weapon_name`, `weapon_skin` | Item definition mapping |
| Game State | `is_alive`, `health`, `armor` | Entity state validation |
| Custom Properties | `velocity`, `pitch`, `yaw` | Calculated field validation |

Sources: [src/parser/src/e2e_test.rs:393-759](), [src/parser/src/e2e_test.rs:761-1080]()

### Game Event Testing

Game events are validated through the `_create_ge_tests()` function, which generates test cases for all game event types:

```mermaid
graph TB
    subgraph "Event Testing Process"
        ALLEVENTS["wanted_events: vec![\"all\"]<br/>Parse all event types"]
        EVENTPARSE["Parser with event parsing<br/>parse_ents: true"]
        EVENTOUTPUT["GameEvent collection<br/>Timestamped events"]
        EVENTFILTER["Event filtering by type<br/>player_death, bomb_planted"]
    end
    
    subgraph "Event Categories"
        PLAYEREVENTS["Player Events<br/>player_death<br/>player_hurt<br/>player_spawn"]
        WEAPONEVENTS["Weapon Events<br/>weapon_fire<br/>weapon_reload<br/>item_equip"]
        BOMBEVENTS["Bomb Events<br/>bomb_planted<br/>bomb_exploded<br/>bomb_defused"]
        UTILITYEVENTS["Utility Events<br/>flashbang_detonate<br/>smokegrenade_expired<br/>hegrenade_detonate"]
    end
    
    ALLEVENTS --> EVENTPARSE
    EVENTPARSE --> EVENTOUTPUT
    EVENTOUTPUT --> EVENTFILTER
    
    EVENTFILTER --> PLAYEREVENTS
    EVENTFILTER --> WEAPONEVENTS
    EVENTFILTER --> BOMBEVENTS
    EVENTFILTER --> UTILITYEVENTS
```

The system validates 40+ different event types, ensuring comprehensive coverage of CS2 gameplay events.

Sources: [src/parser/src/e2e_test.rs:16-391](), [src/parser/src/e2e_test.rs:328-391]()

## Cross-Language Validation Framework

The Node.js test suite provides cross-language validation by comparing parser outputs against golden JSON files.

### Property Validation Tests

Each property is tested individually to ensure consistent parsing across language bindings:

```mermaid
graph LR
    subgraph "Node.js Test Structure"
        TESTFILE["parser.test.js<br/>Test definitions"]
        PARSEFUNCS["Parse Functions<br/>parseTicks()<br/>parseEvent()<br/>parsePlayerInfo()"]
        GOLDENFILES["Golden JSON Files<br/>tests/data/per_prop/<br/>tests/data/per_event/"]
    end
    
    subgraph "Test Execution"
        DEMOPARSING["Demo Parsing<br/>filePath: test.dem"]
        JSONCOMPARE["JSON Comparison<br/>expect(result).toBe(expected)"]
        VALIDATION["Test Validation<br/>Pass/Fail result"]
    end
    
    TESTFILE --> PARSEFUNCS
    PARSEFUNCS --> DEMOPARSING
    GOLDENFILES --> JSONCOMPARE
    DEMOPARSING --> JSONCOMPARE
    JSONCOMPARE --> VALIDATION
```

### Event Testing Matrix

The system validates events with additional context properties:

| Test Function | Purpose | Example Usage |
|---------------|---------|---------------|
| `parseEvent(filePath, eventName)` | Single event validation | `parseEvent(filePath, "player_death")` |
| `parseEvents(filePath, eventList, playerProps, otherProps)` | Multi-event with context | `parseEvents(filePath, ["all"], ["X", "Y"], ["game_time"])` |
| `parseTicks(filePath, props, ticks)` | Property validation at specific ticks | `parseTicks(filePath, ["health"], wantedTicks)` |

Sources: [src/node/tests/parser.test.js:10-32](), [src/node/tests/parser.test.js:1339-1589]()

## Property Collection and Validation

The property collection system ensures accurate data extraction and validation across different entity types.

### Data Collection Architecture

```mermaid
graph TB
    subgraph "Property Collection Pipeline"
        ENTITIES["entities: Vec<Option<Entity>><br/>Game entities"]
        PLAYERS["players: AHashMap<i32, PlayerMetaData><br/>Player metadata"]
        PROPINFO["prop_infos: Vec<PropInfo><br/>Property definitions"]
        FINDPROP["find_prop()<br/>Property resolution"]
    end
    
    subgraph "Property Types"
        TICK["PropType::Tick<br/>Game tick numbers"]
        PLAYER["PropType::Player<br/>Entity properties"]
        CUSTOM["PropType::Custom<br/>Calculated properties"]
        WEAPON["PropType::Weapon<br/>Active weapon data"]
        CONTROLLER["PropType::Controller<br/>Player controller data"]
    end
    
    subgraph "Output Generation"
        PROPCOLUMN["PropColumn<br/>Columnar data storage"]
        VARIANTS["Variant enum<br/>Typed property values"]
        DATAFRAME["DataFrame output<br/>Structured results"]
    end
    
    ENTITIES --> FINDPROP
    PLAYERS --> FINDPROP
    PROPINFO --> FINDPROP
    
    FINDPROP --> TICK
    FINDPROP --> PLAYER
    FINDPROP --> CUSTOM
    FINDPROP --> WEAPON
    FINDPROP --> CONTROLLER
    
    TICK --> PROPCOLUMN
    PLAYER --> PROPCOLUMN
    CUSTOM --> PROPCOLUMN
    WEAPON --> PROPCOLUMN
    CONTROLLER --> PROPCOLUMN
    
    PROPCOLUMN --> VARIANTS
    VARIANTS --> DATAFRAME
```

### Custom Property Validation

Custom properties require special handling and validation logic:

| Custom Property | Calculation Method | Validation Approach |
|-----------------|-------------------|-------------------|
| `X`, `Y`, `Z` coordinates | `coord_from_cell(cell, offset)` | Cell-based coordinate calculation |
| `velocity` | `sqrt(x² + y²)` from position deltas | Multi-tick coordinate comparison |
| `weapon_name` | `WEAPINDICIES.get(&def_idx)` | Item definition index mapping |
| `inventory` | Weapon entity enumeration | Active weapon handle resolution |

Sources: [src/parser/src/second_pass/collect_data.rs:417-451](), [src/parser/src/second_pass/collect_data.rs:123-137]()

## Test Data and Golden Files

The testing system relies on a comprehensive set of golden files that represent expected parser output.

### Test File Organization

```mermaid
graph TB
    subgraph "Test Data Structure"
        TESTDIR["tests/data/<br/>Test data root"]
        PERPROP["per_prop/<br/>Individual property tests"]
        PEREVENT["per_event/<br/>Game event tests"]
        INTEGRATION["Integration test files<br/>eventWithProps.json<br/>eventsWithProps.json"]
    end
    
    subgraph "Property Test Files"
        COORDS["X.json, Y.json, Z.json<br/>Coordinate validation"]
        WEAPONS["active_weapon_name.json<br/>weapon_skin.json<br/>inventory.json"]
        MOVEMENT["velocity.json<br/>velocity_X.json<br/>FORWARD.json, LEFT.json"]
        GAMESTATE["health.json<br/>is_alive.json<br/>team_num.json"]
    end
    
    subgraph "Event Test Files"
        PLAYEREVENTS2["player_death.json<br/>player_hurt.json<br/>player_spawn.json"]
        BOMBEVENTS2["bomb_planted.json<br/>bomb_exploded.json<br/>bomb_defused.json"]
        UTILITYEVENTS2["flashbang_detonate.json<br/>smokegrenade_expired.json"]
    end
    
    TESTDIR --> PERPROP
    TESTDIR --> PEREVENT
    TESTDIR --> INTEGRATION
    
    PERPROP --> COORDS
    PERPROP --> WEAPONS
    PERPROP --> MOVEMENT
    PERPROP --> GAMESTATE
    
    PEREVENT --> PLAYEREVENTS2
    PEREVENT --> BOMBEVENTS2
    PEREVENT --> UTILITYEVENTS2
```

### Validation Process

Each test follows a consistent validation pattern:

1. **Parse Reference Demo**: Load `test_demo.dem` with specific parser configuration
2. **Extract Target Data**: Parse requested properties or events
3. **Compare Against Golden**: JSON comparison with expected output files
4. **Validate Consistency**: Ensure identical results across language bindings

Sources: [src/node/tests/parser.test.js:49-1337](), [src/node/tests/parser.test.js:6-7]()

## Performance and Regression Testing

The testing infrastructure includes performance validation and regression detection to ensure parsing efficiency and accuracy over time.

### Test Configuration Matrix

| Test Scenario | Parser Mode | Thread Strategy | Validation Focus |
|---------------|-------------|-----------------|------------------|
| Single-threaded E2E | `ForceSingleThreaded` | Sequential processing | Accuracy validation |
| Multi-threaded validation | Auto-detection | Parallel segments | Performance + accuracy |
| Property subset tests | Selective parsing | Optimized extraction | Targeted validation |
| Event-only parsing | Events only | Event-focused parsing | Event accuracy |

The system uses specific tick sampling for performance testing:
```
wantedTicks = (0..5).map(|x| x * 10000) // Ticks: 0, 10000, 20000, 30000, 40000
```

This sampling strategy provides comprehensive coverage while maintaining reasonable test execution times.

Sources: [src/parser/src/e2e_test.rs:321-325](), [src/parser/src/e2e_test.rs:697-700](), [src/node/tests/parser.test.js:7]()

---


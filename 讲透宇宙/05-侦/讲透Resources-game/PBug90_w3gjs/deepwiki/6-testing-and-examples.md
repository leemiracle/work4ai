<!-- source: DeepWiki mcp.deepwiki.com · repo PBug90/w3gjs · page 6 Testing and Examples · fetched 2026-11-16 -->

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/replays/126/replays.test.ts](test/replays/126/replays.test.ts)
- [test/replays/129/replays.test.ts](test/replays/129/replays.test.ts)
- [test/replays/130/replays.test.ts](test/replays/130/replays.test.ts)
- [test/replays/132/replays.test.ts](test/replays/132/replays.test.ts)
- [test/replays/200/2.0.2-FloTVSavedByWc3.w3g](test/replays/200/2.0.2-FloTVSavedByWc3.w3g)
- [test/replays/200/replays.test.ts](test/replays/200/replays.test.ts)

</details>



This document provides an overview of the testing structure in the w3gjs library and how example replay files are used throughout the system. It explains the organization of tests, the types of tests employed, and the sample replay files available for validating parser functionality.

For information about the general parsing architecture, see [System Architecture](#2). For details on adding new features and contributing to the project, see [Development and Contribution](#7).

## Test Organization

The w3gjs project employs a comprehensive testing approach to ensure the parser correctly handles various Warcraft 3 replay file formats across different game versions. Tests are organized by Warcraft 3 version number, with dedicated test suites for each major game version.

```mermaid
flowchart TD
    subgraph "Test Structure"
        TestRoot["test/"]
        Replays["test/replays/"]
        Schema["test/schema.json"]
        
        Version126["test/replays/126/"]
        Version129["test/replays/129/"]
        Version130["test/replays/130/"]
        Version132["test/replays/132/"]
        Version200["test/replays/200/"]
        
        TestsFiles126["Test Files + Replay Samples"]
        TestsFiles129["Test Files + Replay Samples"]
        TestsFiles130["Test Files + Replay Samples"]
        TestsFiles132["Test Files + Replay Samples"]
        TestsFiles200["Test Files + Replay Samples"]
    end
    
    TestRoot --> Replays
    TestRoot --> Schema
    
    Replays --> Version126
    Replays --> Version129
    Replays --> Version130
    Replays --> Version132
    Replays --> Version200
    
    Version126 --> TestsFiles126
    Version129 --> TestsFiles129
    Version130 --> TestsFiles130
    Version132 --> TestsFiles132
    Version200 --> TestsFiles200
```

Sources: [test/replays/126/replays.test.ts](), [test/replays/129/replays.test.ts](), [test/replays/130/replays.test.ts](), [test/replays/132/replays.test.ts](), [test/replays/200/replays.test.ts]()

### Test File Organization

The testing system follows a consistent organization pattern:

1. **Version-based Directories**: Tests are organized in folders named after Warcraft 3 version numbers.
2. **Test Suite Files**: Each version folder contains a `replays.test.ts` file with Jest tests.
3. **Sample Replay Files**: Each folder contains sample replay files (.w3g or .nwg) used for testing.

This structure ensures that replay parsing is correctly maintained across all supported Warcraft 3 versions, from older 1.26 versions to the newest 2.00 (Reforged) versions.

Sources: [test/replays/126/replays.test.ts](), [test/replays/132/replays.test.ts]()

## Test Implementation

The w3gjs project uses Jest for its testing framework. Tests typically follow a pattern of loading a replay file, parsing it with the `W3GReplay` parser, and then asserting that the output matches expected values.

```mermaid
flowchart LR
    subgraph "Test Process Flow"
        Init["Initialize W3GReplay"]
        Load["Load Replay File"]
        Parse["Parse Replay"]
        Assert["Assert Expected Results"]
    end
    
    Init --> Load
    Load --> Parse
    Parse --> Assert
```

Basic test pattern:

1. Initialize a `W3GReplay` parser instance
2. Parse a replay file (either by path or as a buffer)
3. Assert that the parsed results match expected values

Sources: [test/replays/200/replays.test.ts:9-13](), [test/replays/130/replays.test.ts:8-13]()

## Types of Tests

The test suite covers various aspects of replay parsing functionality:

### 1. Feature Tests

Tests that verify specific parser functionality:

- **Replay Version Detection**: Ensuring correct game version identification
- **Player Data Extraction**: Verifying player names, races, and team assignments
- **Game Settings Detection**: Testing settings like random heroes, team arrangements
- **Chat Log Parsing**: Validating extraction of in-game chat
- **Hero Abilities**: Tracking hero level progression and ability selection
- **Building/Unit Tracking**: Verifying building construction and unit production

Sources: [test/replays/200/replays.test.ts:15-18](), [test/replays/132/replays.test.ts:138-144]()

### 2. Regression Tests

Tests that ensure previously fixed bugs remain fixed:

- **Issue-specific Tests**: Tests marked with issue numbers (e.g., "#191")
- **Edge Case Handling**: Testing parser behavior with uncommon replay features

Sources: [test/replays/200/replays.test.ts:20-25]()

### 3. Specialized Tests

Tests for specific replay parsing features:

- **APM Calculation**: Verifying Actions Per Minute calculations
- **Hotkey Usage**: Testing detection of control group assignments and usage
- **Winner Detection**: Confirming correct identification of the winning team
- **Retraining Detection**: Testing hero retraining identification
- **Metadata Parsing**: Verifying extraction of game metadata

Sources: [test/replays/129/replays.test.ts:99-113](), [test/replays/132/replays.test.ts:178-184](), [test/replays/132/replays.test.ts:258-323]()

## Example Replay Files

The repository includes a comprehensive collection of example replay files from various Warcraft 3 versions, each demonstrating specific features or edge cases.

### Example Replay Types by Version

| Version | File Format | Special Features | Example Files |
|---------|-------------|------------------|--------------|
| 1.26    | .w3g        | Standard format, 2on2 games | standard_126.w3g, 999.w3g |
| 1.29    | .w3g, .nwg  | NetEase format, observer support | netease_129_obs.nwg, standard_129_obs.w3g |
| 1.30    | .w3g        | Hero level tracking, schema validation | standard_130.w3g, standard_1302.w3g |
| 1.32    | .w3g, .nwg  | Reforged metadata, game settings | reforged1.w3g, reforged2.w3g, netease_132.nwg |
| 2.00    | .w3g        | Reforged data, chat logs, hero retraining | goldmine test.w3g, retrainingissues.w3g |

Sources: [test/replays/126/replays.test.ts:6-51](), [test/replays/129/replays.test.ts:5-113](), [test/replays/130/replays.test.ts:8-87](), [test/replays/132/replays.test.ts:19-322](), [test/replays/200/replays.test.ts:9-129]()

### Notable Example Files

Some example replays demonstrate specific features or test cases:

- **retrainingissues.w3g**: Tests hero retraining detection logic
- **goldmine test.w3g**: Tests building detection for special buildings
- **netease_132.nwg**: Example of NetEase platform replay format
- **reforged_metadata_ghostplayer.w3g**: Tests handling of ghost players in metadata
- **replay_randomhero_randomraces.w3g**: Tests detection of random heroes and random races settings

Sources: [test/replays/200/replays.test.ts:27-96](), [test/replays/132/replays.test.ts:138-169]()

## Parser Testing Workflow

The test suite verifies the entire parsing pipeline, from raw data extraction to the final structured output. Tests cover both lower-level components and high-level integrations.

```mermaid
flowchart TD
    subgraph "Test Components"
        TestInit["Test Initialization"]
        ReplayLoading["Replay File Loading"]
        
        subgraph "Parser Components Testing"
            RawParserTest["RawParser Tests"]
            MetadataParserTest["MetadataParser Tests"]
            GameDataParserTest["GameDataParser Tests"]
            EventTest["Event Emission Tests"]
        end
        
        subgraph "Output Validation"
            PlayerDataTest["Player Data Validation"]
            HeroDataTest["Hero Data Validation"]
            GameSettingsTest["Game Settings Validation"]
            MatchupTest["Matchup Validation"]
            ChatTest["Chat Log Validation"]
            SchemaTest["Schema Validation"]
        end
    end
    
    TestInit --> ReplayLoading
    ReplayLoading --> RawParserTest
    RawParserTest --> MetadataParserTest
    MetadataParserTest --> GameDataParserTest
    GameDataParserTest --> EventTest
    
    EventTest --> PlayerDataTest
    EventTest --> HeroDataTest
    EventTest --> GameSettingsTest
    EventTest --> MatchupTest
    EventTest --> ChatTest
    
    PlayerDataTest & HeroDataTest & GameSettingsTest & MatchupTest & ChatTest --> SchemaTest
```

Sources: [test/replays/130/replays.test.ts:75-79](), [test/replays/200/replays.test.ts:98-111]()

## Adding New Tests

The test suite is designed to be easily extensible. When adding new tests, follow these guidelines:

1. Place new test replay files in the appropriate version directory
2. Add new test cases to the corresponding `replays.test.ts` file
3. Use descriptive test names with issue numbers when applicable
4. Focus on testing specific parser functionality or regression cases

The typical pattern for adding a new test:

```typescript
it("should [describe expected behavior]", async () => {
  const test = await Parser.parse(path.resolve(__dirname, "example_replay.w3g"));
  expect(test.[property]).toBe([expected value]);
});
```

Sources: [test/replays/132/replays.test.ts:19-49](), [test/replays/200/replays.test.ts:9-18]()

## Test Suite and CI Integration

The test suite is integrated with the project's CI/CD pipeline, ensuring that all tests pass before new changes are merged. The testing process includes:

1. Running all replay parsing tests
2. Schema validation
3. Edge case detection
4. Regression testing

For details about the CI/CD pipeline integration, see [CI/CD Pipeline](#7.2).

Sources: [test/replays/130/replays.test.ts:75-79]()

---


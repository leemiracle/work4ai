<!-- source: DeepWiki mcp.deepwiki.com · repo gtker/wow_messages · page 8 Message Statistics and Analysis · fetched 2026-11-16 -->

# Message Statistics and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_message_parser/src/parser/stats/mod.rs](wow_message_parser/src/parser/stats/mod.rs)
- [wow_message_parser/src/parser/stats/tbc_messages.rs](wow_message_parser/src/parser/stats/tbc_messages.rs)
- [wow_message_parser/src/parser/stats/vanilla_messages.rs](wow_message_parser/src/parser/stats/vanilla_messages.rs)
- [wow_message_parser/src/parser/stats/wrath_messages.rs](wow_message_parser/src/parser/stats/wrath_messages.rs)
- [wow_world_messages/src/helper/tbc/opcode_to_name.rs](wow_world_messages/src/helper/tbc/opcode_to_name.rs)
- [wow_world_messages/src/helper/vanilla/opcode_to_name.rs](wow_world_messages/src/helper/vanilla/opcode_to_name.rs)
- [wow_world_messages/src/helper/wrath/opcode_to_name.rs](wow_world_messages/src/helper/wrath/opcode_to_name.rs)

</details>



This page documents the systems that track and analyze the completeness of World of Warcraft (WoW) message definitions in the wow_messages repository. It covers how the project monitors which network messages have been implemented, tests that verify their correctness, and tools for developers to identify which messages still need work.

## Overview of Message Tracking

The wow_messages project provides detailed tracking of message implementation status across all supported WoW versions (Vanilla, The Burning Crusade, and Wrath of the Lich King). This system allows developers to understand the project's current coverage of the WoW network protocol and identify which messages still need implementation.

```mermaid
flowchart TD
    subgraph "Message Definition Sources"
        WOWM["WOWM Files"]
        VanillaList["Vanilla Message List<br>(.wowm and stats/vanilla_messages.rs)"]
        TBCList["TBC Message List<br>(.wowm and stats/tbc_messages.rs)"]
        WrathList["Wrath Message List<br>(.wowm and stats/wrath_messages.rs)"]
    end

    subgraph "Message Analysis System"
        Stats["Message Statistics Module<br>(stats/mod.rs)"]
        StatsGen["Statistics Generation"]
        Tracking["Message Tracking"]
    end

    subgraph "Output"
        ImplementedStats["Implementation Statistics<br>(by Version)"]
        TestStats["Test Coverage Statistics<br>(by Version)"]
        NextMessage["Next Message to Implement"]
    end

    WOWM --> Stats
    VanillaList --> Stats
    TBCList --> Stats
    WrathList --> Stats
    
    Stats --> StatsGen
    Stats --> Tracking
    
    StatsGen --> ImplementedStats
    StatsGen --> TestStats
    Tracking --> NextMessage
```

Sources: [wow_message_parser/src/parser/stats/mod.rs:90-130](), [wow_message_parser/src/parser/stats/vanilla_messages.rs:1-3](), [wow_message_parser/src/parser/stats/tbc_messages.rs:1-3](), [wow_message_parser/src/parser/stats/wrath_messages.rs:1-3]()

## Message Data Structure

Each message in the WoW protocol is tracked using a `Data` structure that holds vital information about the message's implementation status. This allows the system to generate comprehensive statistics about protocol implementation completeness.

```mermaid
classDiagram
    class Data {
        +name: &'static str
        +opcode: usize
        +definition: bool
        +tests: usize
        +reason: Reason
        +new(name, opcode) Data
        +nyi(name, opcode) Data
        +needs_work() bool
    }
    
    class Reason {
        <<enumeration>>
        None
        NotImplementedInAnyEmulator
        +is_none() bool
        +is_some() bool
    }
    
    class MessageType {
        <<enumeration>>
        Cmsg
        Smsg
        Msg
        +wowm_str() &'static str
    }
    
    Data --> Reason
    MessageType --> "used with" Data
```

The `Data` structure captures:

- **name**: The message's name (e.g., "CMSG_CHAR_ENUM")
- **opcode**: The numeric identifier for the message
- **definition**: Whether the message has been implemented
- **tests**: The number of tests for this message
- **reason**: If not implemented, an optional reason (e.g., not implemented in any emulator)

Sources: [wow_message_parser/src/parser/stats/mod.rs:12-41](), [wow_message_parser/src/parser/stats/mod.rs:45-89]()

## Message Tracking Process

The message tracking system compares the defined message list for each version against the actual implemented messages in the `.wowm` files. This allows it to generate statistics and identify which messages still need implementation work.

```mermaid
flowchart LR
    subgraph "Input"
        Objects["Objects from WOWM Files"]
        VersionData["Version-Specific Messages<br>(Reference List)"]
    end

    subgraph "Processing"
        GetData["get_data_for()"]
        MatchDefinitions["Match Definitions"]
        CheckOpcodes["Validate Opcodes"]
        CountStats["Calculate Statistics"]
    end

    subgraph "Output"
        MissingDefs["Messages without Definition"]
        Stats["Version Statistics"]
    end

    Objects --> GetData
    VersionData --> GetData
    
    GetData --> MatchDefinitions
    MatchDefinitions --> CheckOpcodes
    CheckOpcodes --> CountStats
    
    CountStats --> MissingDefs
    CountStats --> Stats
```

This process:

1. Takes WOWM objects and a reference list of expected messages
2. Matches implemented messages against the reference list
3. Validates opcodes match between implementation and reference
4. Calculates statistics about implementation status
5. Outputs missing definitions and status by version

Sources: [wow_message_parser/src/parser/stats/mod.rs:91-130](), [wow_message_parser/src/parser/stats/mod.rs:132-175](), [wow_message_parser/src/parser/stats/mod.rs:177-221]()

## Version-Specific Message Lists

The system maintains separate reference lists for each supported WoW version. These lists serve as the "source of truth" for which messages should exist in each version of the protocol. 

Here's a table showing the size of each reference list:

| Version | File Path | Number of Messages |
|---------|-----------|-------------------|
| Vanilla | vanilla_messages.rs | ~567 messages |
| TBC | tbc_messages.rs | ~800 messages |
| Wrath | wrath_messages.rs | ~840 messages |

Each version list contains message entries like:

```
Data::new("CMSG_CHAR_CREATE", 0x036)
Data::new("SMSG_CHAR_ENUM", 0x03B)
Data::new("MSG_MOVE_START_FORWARD", 0x0B5)
```

Sources: [wow_message_parser/src/parser/stats/vanilla_messages.rs:3-567](), [wow_message_parser/src/parser/stats/tbc_messages.rs:3-476](), [wow_message_parser/src/parser/stats/wrath_messages.rs:3-802]()

## Analyzing Message Completeness

The system generates comprehensive statistics about the implementation status of messages for each supported version. These metrics help developers understand:

1. How much of the protocol has been implemented
2. Which messages have tests
3. Which messages still need work

```mermaid
flowchart LR
    subgraph "Message Data"
        Data["Message Data Entries"]
    end

    subgraph "Analysis"
        CountDef["Count Messages with Definition"]
        CountReason["Count Messages with Implementation Reason"]
        CountTest["Count Messages with Tests"]
        CalcPercent["Calculate Percentages"]
    end

    subgraph "Statistics Output"
        DefStats["Definition Statistics"]
        TestStats["Test Coverage Statistics"]
        WorkLeft["Work Remaining"]
    end

    Data --> CountDef
    Data --> CountReason
    Data --> CountTest
    
    CountDef --> CalcPercent
    CountReason --> CalcPercent
    CountTest --> CalcPercent
    
    CalcPercent --> DefStats
    CalcPercent --> TestStats
    CalcPercent --> WorkLeft
```

The output statistics include:
- Total messages with definitions vs. total messages (with percentage)
- Messages remaining to be implemented
- Messages with implementation reasons (e.g., not implemented in any emulator)
- Total messages with tests vs. total messages (with percentage)

Sources: [wow_message_parser/src/parser/stats/mod.rs:177-221]()

## Finding Messages That Need Work

The system provides functionality to identify which messages still need implementation. This helps developers quickly find the next message to work on.

```
Wrath Messages without definition:
    CMSG_BOOTME: Not implemented in any emulator yet
    CMSG_DBLOOKUP: Not implemented in any emulator yet
    [additional messages listed...]
```

The system can also be configured to output just a single message that needs work, which is helpful for developers looking for their next task:

```
CMSG_NEXT_MESSAGE_NEEDED 0x123 Wrath
```

Sources: [wow_message_parser/src/parser/stats/mod.rs:91-121](), [wow_message_parser/src/parser/stats/mod.rs:177-188]()

## Message Types and Prefixes

All WoW protocol messages follow a naming pattern that indicates the direction of the message:

```mermaid
flowchart LR
    subgraph "Message Types"
        CMSG["CMSG_ (Client to Server)"]
        SMSG["SMSG_ (Server to Client)"]
        MSG["MSG_ (Bidirectional)"]
    end
    
    subgraph "MessageType Enum"
        MessageType["MessageType Enum<br>- Cmsg<br>- Smsg<br>- Msg"]
    end
    
    CMSG --> "represented by" MessageType
    SMSG --> "represented by" MessageType
    MSG --> "represented by" MessageType
```

- **CMSG_**: Client to Server messages (e.g., `CMSG_CHAR_ENUM`)
- **SMSG_**: Server to Client messages (e.g., `SMSG_CHAR_CREATE`)
- **MSG_**: Bidirectional messages that can flow both ways (e.g., `MSG_MOVE_HEARTBEAT`)

The `MessageType` enum in the codebase categorizes these message types, which helps with generating appropriate code for each type of message.

Sources: [wow_message_parser/src/parser/stats/mod.rs:12-17](), [wow_message_parser/src/parser/stats/mod.rs:35-43]()

## Opcode Mapping 

The system also includes mapping between numeric opcodes and their string names. These maps are maintained in the `opcode_to_name.rs` files for each version.

```mermaid
flowchart TD
    subgraph "Opcode Mapping Files"
        VanillaMap["Vanilla opcode_to_name.rs"]
        TBCMap["TBC opcode_to_name.rs"]
        WrathMap["Wrath opcode_to_name.rs"]
    end
    
    subgraph "Function"
        OpcodeToName["opcode_to_name(opcode: u32)"]
    end
    
    subgraph "Usage"
        LookupByOpcode["Lookup Message by Opcode"]
        NameValidation["Name Validation"]
        ErrorReporting["Error Reporting"]
    end
    
    VanillaMap --> OpcodeToName
    TBCMap --> OpcodeToName
    WrathMap --> OpcodeToName
    
    OpcodeToName --> LookupByOpcode
    OpcodeToName --> NameValidation
    OpcodeToName --> ErrorReporting
```

These mapping files serve several purposes:
1. Provide a way to look up message names from opcodes
2. Ensure consistency between opcode values and message names
3. Aid in error reporting when inconsistencies are found

Sources: [wow_world_messages/src/helper/tbc/opcode_to_name.rs:1-487](), [wow_world_messages/src/helper/wrath/opcode_to_name.rs:1-775]()

## Practical Use

For developers working on the project, the message statistics system serves several practical purposes:

1. **Progress Tracking**: Monitor how much of the WoW protocol has been implemented
2. **Work Prioritization**: Identify messages that still need implementation
3. **Quality Assurance**: Track test coverage for implemented messages
4. **Validation**: Verify opcodes match between implementation and reference
5. **Documentation**: Provide insight into which messages exist in each version

To access these statistics, developers can examine the output of the message parser which will print comprehensive statistics about message implementation status across all versions.

Sources: [wow_message_parser/src/parser/stats/mod.rs:91-130]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/behavioral-model · page 3 Match-Action Tables · fetched 2026-11-22 -->

# Match-Action Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_actions.cpp](tests/test_actions.cpp)
- [tests/test_tables.cpp](tests/test_tables.cpp)

</details>



This document explains match-action tables in the behavioral-model (bmv2), which represent one of the core constructs in P4 data planes. Match-action tables allow packets to be processed by looking up packet fields against a set of programmed entries and executing actions when matches are found. For information about specific actions and primitives, see [Actions and Primitives](#3.2).

## Overview

Match-action tables are key-value stores where:
- **Keys** are fields extracted from packets (match keys)
- **Values** are actions to execute when a key matches

The basic operation involves:
1. Extracting fields from a packet
2. Looking up these fields in the table
3. Executing the corresponding action if a match is found
4. Applying a default action if no match exists

```mermaid
graph TD
    subgraph "Match-Action Table Operation"
        A["Packet with\nextracted fields"] --> B["Table Lookup"]
        B -->|"Match found"| C["Execute action\nfor matching entry"]
        B -->|"No match"| D["Execute default action\nor miss action"]
        C --> E["Continue to next table\nor egress processing"]
        D --> E
    end
```

Sources: [tests/test_tables.cpp:350-370](), [tests/test_tables.cpp:484-510]()

## Table Types

BMv2 implements three types of match-action tables:

```mermaid
classDiagram
    class MatchTableAbstract {
        +apply_action(Packet*): const ControlFlowNode*
        +lookup(Packet&, bool* hit, entry_handle_t*): const ActionEntry&
        +add_entry(): MatchErrorCode
        +delete_entry(): MatchErrorCode
        +modify_entry(): MatchErrorCode
    }
    
    class MatchTable {
        +add_entry(): MatchErrorCode
        +delete_entry(): MatchErrorCode
        +modify_entry(): MatchErrorCode
    }
    
    class MatchTableIndirect {
        -ActionProfile* action_profile
        +add_entry(): MatchErrorCode
        +modify_entry(): MatchErrorCode
    }
    
    class MatchTableIndirectWS {
        +add_entry_ws(): MatchErrorCode
        +modify_entry_ws(): MatchErrorCode
    }
    
    MatchTableAbstract <|-- MatchTable
    MatchTableAbstract <|-- MatchTableIndirect
    MatchTableIndirect <|-- MatchTableIndirectWS
```

### Direct Tables (MatchTable)

Direct tables map match keys directly to actions. When a packet matches an entry, the associated action is executed immediately.

```
Match Key → Action
```

Sources: [tests/test_tables.cpp:105-143](), [tests/test_tables.cpp:286-308]()

### Indirect Tables (MatchTableIndirect)

Indirect tables map match keys to members of an action profile. This allows multiple tables to reference the same actions.

```
Match Key → Action Profile Member → Action
```

Sources: [tests/test_tables.cpp:1018-1104](), [tests/test_tables.cpp:1222-1280]()

### Indirect Tables with Selectors (MatchTableIndirectWS)

These tables map match keys to groups of action profile members. A hash of packet fields determines which member of the group is selected.

```
Match Key → Action Profile Group → [Hash selection] → Action Profile Member → Action
```

Sources: [tests/test_tables.cpp:1506-1605](), [tests/test_tables.cpp:1672-1834]()

## Match Key Types

BMv2 supports four types of match operations:

```mermaid
classDiagram
    class MatchKeyParam {
        <<class>>
        +Type type
        +std::string key
        +std::string mask
        +int prefix_length
    }

    class "MatchUnitExact<ActionEntry>" {
        +lookup(packet): entry
        +add_entry(key, entry): status
    }

    class "MatchUnitLPM<ActionEntry>" {
        +lookup(packet): entry
        +add_entry(key, prefix_length, entry): status
    }

    class "MatchUnitTernary<ActionEntry>" {
        +lookup(packet): entry
        +add_entry(key, mask, priority, entry): status
    }

    class "MatchUnitRange<ActionEntry>" {
        +lookup(packet): entry
        +add_entry(key_start, key_end, priority, entry): status
    }
```

### Exact Match

The packet field must exactly match the entry key:
```
Field value == Entry key
```

Sources: [tests/test_tables.cpp:182-188](), [tests/test_tables.cpp:382-397]()

### Longest Prefix Match (LPM)

The packet field is matched against a prefix, with the longest prefix taking precedence:
```
Field value & Prefix mask == Entry key & Prefix mask
```

Sources: [tests/test_tables.cpp:190-197](), [tests/test_tables.cpp:2398-2435]()

### Ternary Match

The packet field is matched using a mask, allowing wildcard patterns:
```
Field value & Entry mask == Entry key & Entry mask
```

Sources: [tests/test_tables.cpp:199-206](), [tests/test_tables.cpp:2438-2486]()

### Range Match

The packet field is matched if it falls within a range:
```
Entry key_start <= Field value <= Entry key_end
```

Sources: [tests/test_tables.cpp:208-218](), [tests/test_tables.cpp:2485-2546]()

## Table Operations

### Adding Entries

Entries are added to tables with a match key, an action function, and action data:

```mermaid
sequenceDiagram
    participant Control_Plane as "Control Plane"
    participant Table as "Match Table"
    participant MatchUnit as "Match Unit"
    
    Control_Plane->>Table: add_entry(match_key, action_fn, action_data)
    Table->>MatchUnit: add_entry(match_key, action_entry)
    MatchUnit-->>Table: entry_handle or error
    Table-->>Control_Plane: entry_handle or error
```

Sources: [tests/test_tables.cpp:286-308](), [tests/test_tables.cpp:1106-1150]()

### Looking Up Entries

When a packet arrives, its fields are extracted and used to look up a matching entry:

```mermaid
sequenceDiagram
    participant Packet as "Packet"
    participant Table as "Match Table"
    participant MatchUnit as "Match Unit"
    participant ActionFn as "Action Function"
    
    Packet->>Table: apply_action(packet)
    Table->>MatchUnit: lookup(packet_fields)
    MatchUnit-->>Table: match_entry or miss
    
    alt match found
        Table->>ActionFn: execute(packet, action_data)
        ActionFn-->>Table: modified packet
    else no match
        Table->>ActionFn: execute default action
        ActionFn-->>Table: modified packet
    end
    
    Table-->>Packet: next node
```

Sources: [tests/test_tables.cpp:382-411](), [tests/test_tables.cpp:495-510]()

### Modifying Entries

Entry actions can be modified without changing the match key:

```
table.modify_entry(handle, new_action_fn, new_action_data)
```

Sources: [tests/test_tables.cpp:633-667](), [tests/test_tables.cpp:1222-1244]()

### Deleting Entries

Entries can be removed from tables:

```
table.delete_entry(handle)
```

Sources: [tests/test_tables.cpp:323-341](), [tests/test_tables.cpp:418-455]()

### Setting Default Actions

A default action is executed when no entry matches:

```
table.set_default_action(action_fn, action_data)
```

Sources: [tests/test_tables.cpp:535-559](), [tests/test_tables.cpp:1197-1220]()

## Table Entry Structure

A table entry contains:

1. **Match key**: The key to match against packet fields
2. **Action function**: The function to execute when matched
3. **Action data**: The parameters for the action function
4. **Optional metadata**: Counters, meters, etc.

```mermaid
graph LR
    subgraph "Table Entry"
        A["Match Key"] --> B["Entry Handle"]
        B --> C["Action Function"]
        B --> D["Action Data"]
        B --> E["Metadata\n(counters, meters, etc.)"]
    end
```

Sources: [tests/test_tables.cpp:663-667](), [tests/test_tables.cpp:977-990]()

## Action Profiles

Action profiles allow multiple tables to share actions and enable dynamic action selection.

```mermaid
classDiagram
    class ActionProfile {
        +add_member(action_fn, action_data): mbr_hdl_t
        +delete_member(mbr_hdl_t): MatchErrorCode
        +modify_member(mbr_hdl_t, action_fn, action_data): MatchErrorCode
        +create_group(): grp_hdl_t
        +delete_group(grp_hdl_t): MatchErrorCode
        +add_member_to_group(mbr_hdl_t, grp_hdl_t): MatchErrorCode
        +remove_member_from_group(mbr_hdl_t, grp_hdl_t): MatchErrorCode
    }
```

### Members

An action profile member consists of an action function and its parameters:

```
Member = (ActionFn, ActionData)
```

Sources: [tests/test_tables.cpp:1574-1580](), [tests/test_tables.cpp:1106-1117]()

### Groups

Groups contain multiple members and allow for dynamic member selection:

```
Group = [Member1, Member2, ..., MemberN]
```

A hash of packet fields determines which member is selected when the group is referenced.

Sources: [tests/test_tables.cpp:1607-1672](), [tests/test_tables.cpp:1707-1783]()

## Special Features

### Counters

Tables can track statistics for each entry:

```
table.query_counters(handle, &bytes, &packets)
```

Sources: [tests/test_tables.cpp:669-710](), [tests/test_tables.cpp:712-755]()

### Meters

Meters measure and enforce packet/byte rates:

```
table.set_meter_rates(handle, rates)
```

Sources: [tests/test_tables.cpp:757-836](), [tests/test_actions.cpp:575-608]()

### Aging

Entries can be automatically removed after a period without matches:

```
table.set_entry_ttl(handle, timeout_ms)
```

Sources: [tests/test_tables.cpp:867-884]()

## Interaction with Control Flow

Match-action tables can determine the next node in the control flow:

```mermaid
graph TD
    subgraph "Control Flow"
        A["Table Lookup"] -->|"Match"| B["Hit Path\n(matched action)"]
        A -->|"No Match"| C["Miss Path\n(default action)"]
        B --> D["Next Table/Exit"]
        C --> D
    end
```

Sources: [tests/test_tables.cpp:484-533]()

## Implementation Details

### Table Size and Capacity

Tables have a maximum capacity defined at creation time:

```
table = MatchTable::create(name, id, size, key_builder)
```

When the table is full, attempts to add new entries return `TABLE_FULL`.

Sources: [tests/test_tables.cpp:304-307](), [tests/test_tables.cpp:1148-1150]()

### Match Key Building

Match keys are built from packet fields using the `MatchKeyBuilder`:

```mermaid
graph TD
    subgraph "Match Key Building"
        A["PHV (Packet Header Vector)"] --> B["MatchKeyBuilder"]
        B --> C["Extract field values"]
        C --> D["Apply masks/prefixes"]
        D --> E["Construct ByteContainer key"]
    end
```

Sources: [tests/test_tables.cpp:2240-2298]()

### Error Handling

Operations return `MatchErrorCode` values to indicate success or specific error conditions:

- `SUCCESS`: Operation succeeded
- `TABLE_FULL`: Table has reached capacity
- `INVALID_HANDLE`: Entry handle is invalid
- `EXPIRED_HANDLE`: Entry handle is expired
- `DUPLICATE_ENTRY`: Entry with same key already exists
- `BAD_MATCH_KEY`: Match key format is invalid

Sources: [tests/test_tables.cpp:286-308](), [tests/test_tables.cpp:323-363]()

## Conclusion

Match-action tables form the foundation of the P4 data plane in bmv2. They provide flexible packet processing through configurable match types, actions, and additional features like counters and meters. Understanding how these tables work is essential for effective P4 programming and debugging.

---


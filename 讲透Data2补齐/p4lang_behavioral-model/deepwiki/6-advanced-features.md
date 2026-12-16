<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/behavioral-model · page 6 Advanced Features · fetched 2026-11-22 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bm/bm_sim/calculations.h](include/bm/bm_sim/calculations.h)
- [src/bm_sim/calculations.cpp](src/bm_sim/calculations.cpp)
- [tests/test_ageing.cpp](tests/test_ageing.cpp)
- [tests/test_calculations.cpp](tests/test_calculations.cpp)
- [tests/test_checksums.cpp](tests/test_checksums.cpp)
- [tests/test_learning.cpp](tests/test_learning.cpp)

</details>



This page documents advanced functionality provided by BMv2 (Behavioral Model v2) that extends its core packet processing capabilities. These features enable more complex networking behaviors such as MAC address learning, entry timeout mechanisms, flexible checksums, and advanced hash calculations.

For information about basic match-action table functionality, see [Match-Action Tables](#3). For target-specific implementations, see [Target Implementations](#4).

## Learning Engine

The Learning Engine provides mechanisms for control plane notification when the data plane encounters specific packets. This is particularly useful for implementing MAC address learning and similar features where the switch needs to dynamically build forwarding tables.

```mermaid
graph TB
    subgraph "Learning Flow"
        Packet[["Packet"]] --> |"1. learn(list_id, packet)"| LearnEngine["LearnEngine"]
        LearnEngine --> |"2. Buffer sample"| SampleBuffer["Sample Buffer"]
        SampleBuffer --> |"3. Trigger notification (max samples or timeout)"| LearnWriter["MemoryAccessor (writer)"]
        LearnWriter --> |"4. Read notification"| ControlPlane["Control Plane"]
        ControlPlane --> |"5. ack(list_id, buffer_id)"| LearnEngine
    end

    subgraph "Learning Components"
        LearnList["LearnList"]
        LearnEngine --> LearnList
        LearnList --> ListFields["Fields to extract"]
        LearnList --> ListConsts["Constants to include"]
        LearnList --> MaxSamples["Max samples"]
        LearnList --> Timeout["Timeout (ms)"]
    end
```

The learning engine operates by:

1. **Creating learn lists**: Each list specifies which packet fields to extract and buffer
2. **Collecting samples**: When `learn()` is called, fields are extracted from the packet
3. **Filtering**: Duplicate notifications for the same values are suppressed
4. **Notification**: When either max samples is reached or timeout occurs
5. **Acknowledgment**: Control plane must acknowledge notifications

### Key Components

- **LearnEngineIface**: Interface for the learning engine
- **Learn Lists**: Define what fields to extract from packets
- **Notification Buffer**: Collects samples before sending them to control plane
- **Filtering Mechanism**: Prevents duplicate notifications until acknowledgment

### Configuration Options

| Parameter | Description | Dynamic Update |
|-----------|-------------|----------------|
| `max_samples` | Maximum samples before notification | Yes |
| `timeout_ms` | Time in milliseconds before notification | Yes |
| `learn_writer` | Output channel for notifications | No |
| `fields/constants` | Data to extract from packets | No |

### Code Example

Learning engine usage involves three main steps:

1. **List creation and configuration**
```
learn_engine->list_create(list_id, "digest_name", max_samples, timeout_ms);
learn_engine->list_push_back_field(list_id, header_id, field_offset);
learn_engine->list_init(list_id);
```

2. **Learning from packets**
```
learn_engine->learn(list_id, packet);
```

3. **Acknowledging notifications**
```
learn_engine->ack(list_id, buffer_id, sample_id);
// or
learn_engine->ack_buffer(list_id, buffer_id);
```

Sources: [tests/test_learning.cpp:95-100](), [tests/test_learning.cpp:134-136](), [tests/test_learning.cpp:328-329]()

## Ageing Monitor

The Ageing Monitor automatically tracks and notifies the control plane about table entries that have expired (aged out). This is essential for implementing MAC learning tables with timeouts, flow tables, and other stateful mechanisms that require cleanup.

```mermaid
graph TB
    subgraph "Ageing Components"
        AgeingMonitor["AgeingMonitorIface"] --> |"monitors"| Tables["Match Tables"]
        Tables --> |"stores"| Entries["Table Entries"]
        Entries --> |"have"| TTL["Time-to-Live (TTL)"]
        AgeingMonitor --> |"notifies via"| Writer["MemoryAccessor"]
        Writer --> ControlPlane["Control Plane"]
    end

    subgraph "Ageing Workflow"
        Packet[["Packet"]] --> |"1. lookup()"| Tables
        Tables --> |"2. update timestamp"| Entries
        AgeingMonitor --> |"3. periodic sweep"| Tables
        Tables --> |"4. expired entries"| AgeingMonitor
        AgeingMonitor --> |"5. notification"| Writer
    end
```

### Key Components

- **AgeingMonitorIface**: Tracks TTL for table entries
- **Sweep Interval**: Periodically checks for expired entries
- **TTL Mechanism**: Each entry has a time-to-live value
- **Notification System**: Alerts control plane about expired entries

### Entry TTL Management

Entries can be assigned a TTL when added to a table. The ageing monitor will:
- Track which entries are due to expire
- Periodically sweep tables to find expired entries
- Send notifications to the control plane when entries expire
- Automatically handle timestamps when entries are accessed

Sources: [tests/test_ageing.cpp:113-121](), [tests/test_ageing.cpp:142-144]()

## Calculations and Hashing

BMv2 provides a flexible system for calculating hash values, checksums, and other derived values from packet fields. This is used for implementing features like ECMP (Equal-Cost Multi-Path), load balancing, and checksum verification.

```mermaid
classDiagram
    class Calculation {
        +output(packet)
    }
    
    class NamedCalculation {
        +name
        +id
        +output(packet)
    }
    
    class BufBuilder {
        +push_back_field()
        +push_back_constant()
        +push_back_header()
        +append_payload()
    }
    
    class RawCalculationIface {
        +output(buffer, size)
        +clone()
    }
    
    class RawCalculation {
        +output_(buffer, size)
        +clone_()
        +get_hash_fn()
    }
    
    class CalculationsMap {
        +register_one()
        +get_copy()
    }
    
    Calculation --> BufBuilder: uses
    Calculation --> RawCalculationIface: uses
    NamedCalculation --|> Calculation
    RawCalculation --|> RawCalculationIface
    CalculationsMap --> RawCalculationIface: stores
```

### Supported Hash Algorithms

BMv2 supports numerous hash algorithms out of the box:

| Algorithm | Description | Use Cases |
|-----------|-------------|-----------|
| xxh64 | Fast non-cryptographic hash | General purpose |
| crc16/crc32 | Cyclic redundancy check | Error detection |
| cksum16/csum16 | 16-bit checksum | IP/TCP/UDP checksums |
| xor16/xor32 | XOR-based hash | Simple hash functions |
| toeplitz | Toeplitz hash | RSS (Receive Side Scaling) |
| identity | Identity function | Testing, debugging |
| round_robin | Counter-based distribution | Load balancing |

### Custom CRC Configurations

BMv2 supports runtime-configurable CRC calculations with the following parameters:

- Polynomial
- Initial remainder
- Final XOR value
- Data reflection flag
- Remainder reflection flag

Example of custom CRC configuration:
```
CustomCrcMgr<uint16_t>::update_config(
    calculation, {0x1021, 0xffff, 0x0000, false, false}
);
```

Sources: [src/bm_sim/calculations.cpp:198-201](), [tests/test_calculations.cpp:491-494]()

## Checksums

BMv2 provides flexible checksum calculation and verification, which is essential for protocols like IP, TCP, and UDP. The checksum system can verify existing checksums in packets and update them when fields change.

```mermaid
graph TB
    subgraph "Checksum Types"
        CalcBasedChecksum["CalcBasedChecksum"] --> |"uses"| Calculation
        IPv4Checksum["IPv4Checksum"] --> |"specialized for"| IPHeader["IP Header Checksum"]
    end
    
    subgraph "Checksum Operations"
        Packet[["Packet"]] --> |"verify()"| ChecksumEngine["Checksum Engine"]
        ChecksumEngine --> |"if valid"| Valid["Valid Result"]
        ChecksumEngine --> |"if invalid"| Invalid["Invalid Result"]
        
        Packet --> |"update()"| ChecksumEngine
        ChecksumEngine --> |"modify"| PacketChecksum["Packet Checksum Field"]
    end
    
    subgraph "Conditional Checksums"
        Expression["Expression"] --> |"controls"| ChecksumEngine
        Expression --> |"evaluates to"| Boolean["true/false"]
        Boolean --> |"determines if"| Execute["Execute Checksum"]
    end
```

### Checksum Features

- **Verification**: Validates packet checksums against calculated values
- **Update**: Recalculates and updates checksum fields
- **Conditional Execution**: Conditional expressions determine when checksums are applied
- **IPv4 Specialized Implementation**: Optimized for IPv4 header checksum
- **Calculation-Based Implementation**: Flexible checksumming using the calculations framework

### Checksum Types

1. **IPv4Checksum**: Specifically for IPv4 header checksum
2. **CalcBasedChecksum**: General-purpose checksum based on `Calculation` objects

Checksums can be made conditional by setting conditions that determine when they should be applied:

```
auto condition = std::unique_ptr<Expression>(new Expression);
condition->push_back_load_bool(true);
condition->build();
checksum_engine->set_checksum_condition(std::move(condition));
```

Sources: [tests/test_checksums.cpp:208-214](), [tests/test_checksums.cpp:316-317]()

## Hash Function Registration and Extensibility

BMv2 provides a registration mechanism that allows adding new hash algorithms through a simple interface. This makes the system extensible for supporting custom algorithms.

### Registering a New Hash Function

To register a new hash function:

1. Define a hash functor with the correct signature:
```
struct new_hash {
  uint32_t operator()(const char *buf, size_t s) const {
    // Implementation
  }
};
```

2. Register the hash using the `REGISTER_HASH` macro:
```
REGISTER_HASH(new_hash)
```

3. The hash is now available via the `CalculationsMap` for use in calculations

This extensibility allows implementing custom algorithms without modifying the core system.

Sources: [include/bm/bm_sim/calculations.h:333-341](), [src/bm_sim/calculations.cpp:520-529]()

## Integrating Advanced Features

These advanced features can be combined to implement complex network functionality:

```mermaid
graph TB
    subgraph "Integrated Feature Example: MAC Learning Table"
        Packet[["Packet"]] --> |"1. learn source MAC"| LearnEngine["Learning Engine"]
        LearnEngine --> |"2. notify"| ControlPlane["Control Plane"]
        ControlPlane --> |"3. add entry with TTL"| Table["MAC Table"]
        Table --> |"4. monitored by"| AgeingMonitor["Ageing Monitor"]
        AgeingMonitor --> |"5. notify expired entries"| ControlPlane
        Packet --> |"6. lookup destination MAC"| Table
        Table --> |"7. apply action"| Packet
        Packet --> |"8. verify/update checksums"| Checksums["Checksum Engine"]
    end
```

By leveraging these advanced features together, you can create sophisticated networking devices that dynamically learn, age out stale information, load balance traffic, and maintain packet integrity.

Sources: [tests/test_learning.cpp](), [tests/test_ageing.cpp](), [tests/test_checksums.cpp](), [tests/test_calculations.cpp]()

---


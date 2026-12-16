<!-- source: DeepWiki mcp.deepwiki.com · repo ainfosec/FISSURE · page 7 Development and Extension · fetched 2026-11-16 -->

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_continuous_insert.block.yml](Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_continuous_insert.block.yml)
- [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_fuzzer.block.yml](Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_fuzzer.block.yml)
- [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_packet_insert.block.yml](Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_packet_insert.block.yml)
- [Custom_Blocks/maint-3.10/gr-fuzzer/python/fuzzer/fuzzer.py](Custom_Blocks/maint-3.10/gr-fuzzer/python/fuzzer/fuzzer.py)
- [Custom_Blocks/maint-3.8/gr-fuzzer/grc/fuzzer_fuzzer.block.yml](Custom_Blocks/maint-3.8/gr-fuzzer/grc/fuzzer_fuzzer.block.yml)
- [Custom_Blocks/maint-3.8/gr-fuzzer/python/fuzzer.py](Custom_Blocks/maint-3.8/gr-fuzzer/python/fuzzer.py)
- [Tools/Demo_Support/DEMO.zip](Tools/Demo_Support/DEMO.zip)
- [Tools/Demo_Support/DEMO_Wifi_Exploit_Finder.py](Tools/Demo_Support/DEMO_Wifi_Exploit_Finder.py)
- [fissure/Dashboard/Slots/AttackTabSlots.py](fissure/Dashboard/Slots/AttackTabSlots.py)
- [fissure/Dashboard/Slots/LibraryTabSlots.py](fissure/Dashboard/Slots/LibraryTabSlots.py)
- [fissure/Dashboard/Slots/TopBarSlots.py](fissure/Dashboard/Slots/TopBarSlots.py)

</details>



This page provides comprehensive guidance for developers who want to extend FISSURE with new capabilities. It covers the framework's extension points, development workflows, and best practices for creating custom components. For information about using existing functionality, refer to the specific component documentation in [System Architecture](#2) and [Dashboard](#4).

## Extension Points Overview

FISSURE is designed as an extensible framework with several key extension points that allow developers to add new functionality without modifying the core system.

```mermaid
graph TD
    FISSURE["FISSURE Framework"] --> CustomBlocks["Custom GNU Radio Blocks"]
    FISSURE --> AttackModules["Attack Modules"]
    FISSURE --> ProtocolLibs["Protocol Libraries"]
    FISSURE --> Documentation["Documentation"]
    
    CustomBlocks --> BlockYAML["Block YAML Definition"]
    CustomBlocks --> BlockPython["Python Implementation"]
    CustomBlocks --> BlockCpp["C++ Implementation (optional)"]
    
    AttackModules --> SingleStage["Single-Stage Attacks"]
    AttackModules --> MultiStage["Multi-Stage Attacks"]
    
    SingleStage --> FlowGraph["GNU Radio Flow Graph"]
    SingleStage --> PyScript["Python Script"]
    MultiStage --> MSAFile["Multi-Stage Attack File (.msa)"]
    
    ProtocolLibs --> Protocols["Protocols"]
    ProtocolLibs --> ModTypes["Modulation Types"]
    ProtocolLibs --> PacketTypes["Packet Types"]
    ProtocolLibs --> PacketFields["Packet Fields"]
    ProtocolLibs --> DemodFGs["Demodulation Flow Graphs"]
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py](). [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_fuzzer.block.yml]().

## Creating Custom GNU Radio Blocks

FISSURE uses GNU Radio as its signal processing foundation. Custom blocks enhance GNU Radio's capabilities for specialized RF operations.

### Block Development Workflow

```mermaid
sequenceDiagram
    participant Developer
    participant YAMLFile as "Block YAML Definition"
    participant PythonImpl as "Python Implementation"
    participant CMakeBuild as "CMake Build System"
    participant FISSURE as "FISSURE Framework"
    
    Developer->>YAMLFile: Define block interface
    Developer->>PythonImpl: Implement block functionality
    Developer->>CMakeBuild: Configure build
    CMakeBuild->>FISSURE: Install block
    FISSURE-->>Developer: Block available in GRC
```

### Block Structure

Custom blocks in FISSURE are organized in the `Custom_Blocks` directory, separated by GNU Radio version (maint-3.8, maint-3.10). Each block requires:

1. **Block YAML Definition** - Defines parameters, inputs, outputs, and templates
2. **Python Implementation** - Contains the block's functionality
3. **Optional C++ Implementation** - For performance-critical blocks

#### Example: Fuzzer Block

The fuzzer block allows protocol fuzzing by manipulating packet fields according to specific rules:

```yaml
id: fuzzer_fuzzer
label: fuzzer
category: '[fuzzer]'

templates:
  imports: import gnuradio.fuzzer as fuzzer
  make: fuzzer.fuzzer(${fuzzing_seed},${fuzzing_fields},${fuzzing_type},${fuzzing_min},${fuzzing_max},${fuzzing_data},${fuzzing_interval},${fuzzing_protocol},${fuzzing_packet_type},${packet_types_fields})

parameters:
- id: fuzzing_seed
  label: Fuzzing Seed
  dtype: string
  default: "0"
# Additional parameters omitted for brevity
```

The corresponding Python implementation creates a GNU Radio block that:
- Accepts packet specifications
- Modifies fields according to fuzzing parameters
- Calculates appropriate CRCs
- Outputs the modified packets

Sources: [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_fuzzer.block.yml](), [Custom_Blocks/maint-3.10/gr-fuzzer/python/fuzzer/fuzzer.py]().

### Creating New Blocks

To implement a new custom block:

1. Create a directory structure under `Custom_Blocks/maint-[version]/gr-[blockname]/`
2. Define the block interface in a `.block.yml` file
3. Implement the block functionality in Python
4. Use the provided build system to install the block
5. The block will then be available in GNU Radio Companion

## Developing New Attack Modules

Attack modules are implementations that target specific protocols or devices. FISSURE supports several types of attack modules.

### Attack Module Types

| Type | Description | File Format | Integration Method |
|------|-------------|-------------|-------------------|
| GNU Radio Flow Graph | Signal-based attacks using GNU Radio | .py (with optional .grc) | Library Tab → Attack → Flow Graph |
| Python Script | Protocol/device-specific attack scripts | .py | Library Tab → Attack → Python3 Script |
| Multi-Stage Attack | Sequence of coordinated attacks | .msa | Library Tab → Attack → Multi-Stage |

### Attack Development Workflow

```mermaid
graph TD
    Start["Start Development"] --> IdentifyProtocol["Identify Target Protocol"]
    IdentifyProtocol --> AnalyzeProtocol["Analyze Protocol Structure"]
    AnalyzeProtocol --> LibraryExists{"Protocol in Library?"}
    
    LibraryExists -->|"Yes"| DevelopAttack["Develop Attack"]
    LibraryExists -->|"No"| AddProtocol["Add Protocol to Library"]
    AddProtocol --> AddModulation["Add Modulation Types"]
    AddModulation --> AddPackets["Add Packet Types"]
    AddPackets --> DevelopAttack
    
    DevelopAttack --> ImplementApproach{"Implementation Approach"}
    ImplementApproach -->|"Flow Graph"| CreateFlowGraph["Create Flow Graph"]
    ImplementApproach -->|"Python Script"| CreateScript["Create Python Script"]
    
    CreateFlowGraph --> TestAttack["Test Attack"]
    CreateScript --> TestAttack
    TestAttack --> Successful{"Attack Successful?"}
    
    Successful -->|"No"| RefineAttack["Refine Attack"]
    RefineAttack --> TestAttack
    
    Successful -->|"Yes"| ImportLibrary["Import to Library"]
    ImportLibrary --> End["End Development"]
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:154-186](), [Tools/Demo_Support/DEMO_Wifi_Exploit_Finder.py]().

### Example: WiFi Exploit Finder

The WiFi Exploit Finder demonstrates a Python script-based attack that:
1. Scans WiFi channels for target devices
2. Identifies exploitable devices by vendor
3. Outputs exploit commands when vulnerable devices are found

Key components include:

```python
def add_ap(self, mac, freq, row):
    # ...detection logic...
    if vendor_plain == 'tp-link':
        sys.stdout.write(json.dumps({
            'msg': 'exploit',
            'protocol': '802.11x',
            'modulation': 'Default',
            'hardware': '802.11x Adapter',
            'type': 'Python3 Script',
            'attack': 'TP-Link Archer A7 Exploit',
            'variables': json.dumps({}, separators=(',', ':'))
        }) + '\n')
```

This shows how an attack module communicates with FISSURE through standardized JSON messages.

Sources: [Tools/Demo_Support/DEMO_Wifi_Exploit_Finder.py:151-173]().

### Attack Integration Flow

The attack integration and execution flow involves multiple FISSURE components:

```mermaid
sequenceDiagram
    participant Developer
    participant AttackModule as "Attack Module"
    participant Dashboard as "FISSURE Dashboard"
    participant HiprFisr as "HiprFisr Server"
    participant SensorNode as "Sensor Node"
    participant Target as "Target Device"
    
    Developer->>AttackModule: Implement attack
    Developer->>Dashboard: Import to library
    Dashboard->>HiprFisr: Register attack
    
    Note over Dashboard,SensorNode: Attack Execution Phase
    
    Dashboard->>HiprFisr: Execute attack request
    HiprFisr->>SensorNode: Forward attack command
    SensorNode->>Target: Transmit attack signal
    Target-->>SensorNode: Response/Effect
    SensorNode-->>HiprFisr: Report results
    HiprFisr-->>Dashboard: Update UI
```

Sources: [fissure/Dashboard/Slots/AttackTabSlots.py](), [fissure/Dashboard/Slots/TopBarSlots.py]().

## Extending Protocol Libraries

The protocol library system enables FISSURE to understand and interact with different RF protocols. Developers can extend this system to add support for new protocols.

### Library Structure

```mermaid
classDiagram
    class Protocol {
        +name: string
        +getModulationTypes()
        +getPacketTypes()
    }
    
    class ModulationType {
        +name: string
        +protocol: string
        +getDemodulationFlowGraphs()
    }
    
    class PacketType {
        +name: string
        +protocol: string
        +getFields()
    }
    
    class Field {
        +name: string
        +length: int
        +defaultValue: string
        +isCRC: bool
        +crcRange: string
    }
    
    class DemodulationFlowGraph {
        +name: string
        +protocol: string
        +modulationType: string
        +filepath: string
        +hardware: string
        +snifferType: string
    }
    
    Protocol "1" -- "many" ModulationType
    Protocol "1" -- "many" PacketType
    PacketType "1" -- "many" Field
    ModulationType "1" -- "many" DemodulationFlowGraph
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:131-232]().

### Adding Protocol Components

FISSURE provides a structured process for adding new protocol components through the Library tab:

1. **New Protocol**: Create a new protocol entry
2. **Modulation Types**: Add modulation schemes used by the protocol
3. **Packet Types**: Define packet structures with fields
4. **Demodulation Flow Graphs**: Add GNU Radio graphs for receiving the protocol
5. **Attacks**: Associate attack modules with the protocol

The process is managed through the Library tab interface, which adds entries to the library database:

```python
@qasync.asyncSlot(QtCore.QObject)
async def _slotLibraryAddAddToLibrary_Clicked(dashboard: QtCore.QObject):
    # Protocol Name
    if dashboard.ui.stackedWidget2_library_pd.currentIndex() == 0:
        protocol_name = str(dashboard.ui.textEdit_library_pd_new_protocol.toPlainText())
        # Validation and submission
    
    # Packet Type
    elif dashboard.ui.stackedWidget2_library_pd.currentIndex() == 2:
        new_packet_name = str(dashboard.ui.textEdit_library_pd_packet_name.toPlainText())
        # Get field definitions and submit
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:539-614]().

### Packet Structure and CRC Calculation

FISSURE provides tools for defining packet structures, including CRC fields that are automatically calculated based on protocol specifications:

```python
def _slotPacketCalculateCRCsClicked(dashboard: QtCore.QObject):
    # Get Protocol and Subcategory
    current_protocol = dashboard.ui.comboBox_packet_protocols.currentText()
    
    # Protocol-specific CRC calculation
    if current_protocol == "SimpliciTI":
        # SimpliciTI CRC algorithm implementation
    elif current_protocol == "Mode S":
        # Mode S CRC algorithm implementation
    elif current_protocol == "RDS":
        # RDS CRC algorithm implementation
```

The CRC calculation logic is specific to each protocol and is implemented in the `AttackTabSlots.py` file.

Sources: [fissure/Dashboard/Slots/AttackTabSlots.py:316-656]().

## Fuzzing and Custom Block Extensions

FISSURE includes custom blocks for protocol fuzzing and manipulation:

### Fuzzer Block

The fuzzer block systematically modifies packet fields to test protocol implementations:

```python
class fuzzer(gr.sync_block):
    def __init__(self, fuzzing_seed, fuzzing_fields, fuzzing_type, fuzzing_min, fuzzing_max, fuzzing_data, fuzzing_interval, fuzzing_protocol, fuzzing_packet_type, packet_types_fields):
        # Initialize block
        # Setup message port
        # Start fuzzing thread
```

The fuzzer supports:
- Random value generation
- Sequential value scanning
- Field-specific targeting
- Protocol-aware CRC recalculation

Sources: [Custom_Blocks/maint-3.10/gr-fuzzer/python/fuzzer/fuzzer.py:33-67]().

### Packet Insert Blocks

FISSURE provides blocks for packet injection:

| Block | Purpose | Key Parameters |
|-------|---------|----------------|
| `fuzzer_packet_insert` | Periodic packet insertion | Vector, Period, Offset |
| `fuzzer_continuous_insert` | Continuous packet insertion | Vector |

These blocks facilitate packet injection attacks and protocol manipulation.

Sources: [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_packet_insert.block.yml](), [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_continuous_insert.block.yml]().

## Creating Custom Flow Graphs

For detailed information on creating custom flow graphs for new attacks or protocols, see [Creating Custom Flow Graphs](#7.1).

## Documentation Development

For guidelines on contributing to FISSURE documentation, see [Documentation Development](#7.2).

## Best Practices for Development

When extending FISSURE, follow these best practices:

1. **Modular Design**: Create self-contained components with clear interfaces
2. **Consistent Naming**: Follow FISSURE naming conventions
3. **Error Handling**: Implement robust error handling
4. **Testing**: Test components in isolation and integrated with FISSURE
5. **Documentation**: Document parameters, requirements, and usage
6. **Version Compatibility**: Ensure compatibility with supported GNU Radio versions

Sources: [fissure/Dashboard/Slots/AttackTabSlots.py](), [fissure/Dashboard/Slots/LibraryTabSlots.py](), [Custom_Blocks/maint-3.10/gr-fuzzer/python/fuzzer/fuzzer.py]().

---


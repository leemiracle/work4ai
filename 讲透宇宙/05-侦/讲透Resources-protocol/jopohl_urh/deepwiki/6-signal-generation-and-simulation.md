<!-- source: DeepWiki mcp.deepwiki.com · repo jopohl/urh · page 6 Signal Generation and Simulation · fetched 2026-11-16 -->

# Signal Generation and Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/pyinstaller_helper.py](data/pyinstaller_helper.py)
- [data/requirements.txt](data/requirements.txt)
- [src/urh/controller/GeneratorTabController.py](src/urh/controller/GeneratorTabController.py)
- [src/urh/signalprocessing/Modulator.py](src/urh/signalprocessing/Modulator.py)
- [src/urh/signalprocessing/ProtocolAnalyzerContainer.py](src/urh/signalprocessing/ProtocolAnalyzerContainer.py)
- [src/urh/ui/views/SimulatorMessageTableView.py](src/urh/ui/views/SimulatorMessageTableView.py)
- [tests/test_simulator.py](tests/test_simulator.py)
- [tests/test_simulator_tab_gui.py](tests/test_simulator_tab_gui.py)
- [tests/utils_testing.py](tests/utils_testing.py)

</details>



The Signal Generation and Simulation subsystem allows users to create, modify, and transmit wireless signals based on defined protocols and modulation schemes. This page documents the architecture and functionality of the signal generation and simulation capabilities in URH.

For information about protocol analysis and decoding, see [Protocol Analysis](#5). For details on device interfaces and hardware connections, see [Device Abstraction Layer](#3).

## Signal Generation Overview

The signal generation system enables users to create modulated signals from protocol messages. These signals can be saved to files, sent directly to SDR hardware, or used in simulations.

```mermaid
flowchart TD
    subgraph "Generator Components"
        Generator["GeneratorTabController"]
        ModulatorManager["Modulators"]
        MessageTable["Message Table"]
        LabelList["Label List"]
        Fuzzer["Fuzzing Engine"]
    end

    subgraph "External Systems"
        SDR["SDR Hardware"]
        FileSystem["Signal Files"]
        Simulator["Simulator"]
    end

    Message["Protocol Message"] --> Generator
    Generator --> ModulatorManager
    Generator --> MessageTable
    Generator --> LabelList
    Generator --> Fuzzer
    
    ModulatorManager --> IQData["IQ Data"]
    IQData --> SDR
    IQData --> FileSystem
    IQData --> Simulator
    
    Fuzzer --> MessageTable
```

Sources: [src/urh/controller/GeneratorTabController.py:39-764](), [src/urh/signalprocessing/Modulator.py:17-389]()

## Modulation System

The modulation system is responsible for converting digital bits into analog signals through different modulation schemes. URH supports multiple modulation types for signal generation.

### Supported Modulation Types

| Modulation Type | Description | Parameters |
|-----------------|-------------|------------|
| ASK | Amplitude Shift Keying | Amplitude values (%) |
| FSK | Frequency Shift Keying | Frequency values (Hz) |
| PSK | Phase Shift Keying | Phase values (degrees) |
| GFSK | Gaussian Frequency Shift Keying | Frequency values (Hz), BT product |
| OQPSK | Offset Quadrature Phase Shift Keying | Phase values (degrees) |

The `Modulator` class handles conversion from bits to IQ samples using the configured modulation parameters.

```mermaid
classDiagram
    class Modulator {
        +name: str
        +carrier_freq_hz: float
        +carrier_amplitude: float
        +carrier_phase_deg: float
        +samples_per_symbol: int
        +sample_rate: float
        +modulation_type: str
        +bits_per_symbol: int
        +parameters: array
        +modulate(data, pause, start, dtype) IQArray
        +get_default_parameters() array
        +to_xml() Element
    }
    
    class IQArray {
        +data: ndarray
        +real
        +imag
        +min_max_for_dtype()
    }
    
    Modulator --> IQArray: creates
```

Sources: [src/urh/signalprocessing/Modulator.py:17-389]()

### Modulation Process

The modulation process converts binary message data into IQ samples that represent the analog signal:

1. The message bits are read from the protocol message
2. The modulator applies the selected modulation scheme to convert bits to samples
3. The resulting IQ data can be saved to a file, visualized, or transmitted

```mermaid
sequenceDiagram
    participant User
    participant Generator as "Generator Tab"
    participant Modulator
    participant Transmitter as "Transmitter (SDR/File)"
    
    User->>Generator: Create/Edit Message
    User->>Generator: Configure Modulation
    User->>Generator: Generate Signal
    Generator->>Modulator: modulate(message_bits)
    Modulator-->>Generator: IQ Samples
    Generator->>Transmitter: Send IQ Samples
```

Sources: [src/urh/controller/GeneratorTabController.py:465-535](), [src/urh/signalprocessing/Modulator.py:215-255]()

## Message Generation

The message generation system allows users to create protocol messages that can be modulated into signals. Messages can be created from scratch, imported from captured signals, or generated through fuzzing.

### Message Types and Structure

Messages consist of:
- Binary data (the actual message content)
- Modulation parameters (which modulation to use)
- Timing information (pauses between messages)
- Labels (marking specific parts of the message)

```mermaid
flowchart LR
    subgraph "Message Components"
        Data["Binary Data"]
        Modulator["Modulator Index"]
        Pause["Pause"]
        Labels["Protocol Labels"]
    end
    
    Data --> Message
    Modulator --> Message
    Pause --> Message
    Labels --> Message
    
    Message --> Generator["Generator"]
    Generator --> ModulatedSignal["Modulated Signal"]
```

Sources: [src/urh/controller/GeneratorTabController.py:98-110](), [src/urh/controller/GeneratorTabController.py:465-489]()

### Managing Pauses

Pauses between messages are essential for proper signal generation and transmission. The Generator tab provides functionality to:
- Add pauses between messages
- Edit pause durations
- Visualize timing information

The total transmission time is calculated based on message lengths, modulation parameters, and pauses.

Sources: [src/urh/controller/GeneratorTabController.py:396-448](), [src/urh/controller/GeneratorTabController.py:640-659]()

## Protocol Fuzzing

Fuzzing is a technique used to test protocol implementations by generating variations of valid messages. URH provides a comprehensive fuzzing system for wireless protocols.

### Fuzzing Modes

URH supports three fuzzing modes:

| Mode | Description |
|------|-------------|
| Successive | Modifies one label at a time, keeping others at default values |
| Concurrent | Modifies all labels simultaneously, cycling through available values |
| Exhaustive | Generates all possible combinations of label values (Cartesian product) |

```mermaid
flowchart TD
    OriginalMessage["Original Message"]
    
    subgraph "Fuzzing Modes"
        Successive["Successive Fuzzing"]
        Concurrent["Concurrent Fuzzing"]
        Exhaustive["Exhaustive Fuzzing"]
    end
    
    OriginalMessage --> Successive
    OriginalMessage --> Concurrent
    OriginalMessage --> Exhaustive
    
    Successive --> FuzzedMessages1["Fuzzed Messages"]
    Concurrent --> FuzzedMessages2["Fuzzed Messages"]
    Exhaustive --> FuzzedMessages3["Fuzzed Messages"]
    
    FuzzedMessages1 --> TestTarget["Test Target Device"]
    FuzzedMessages2 --> TestTarget
    FuzzedMessages3 --> TestTarget
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzerContainer.py:17-23](), [src/urh/signalprocessing/ProtocolAnalyzerContainer.py:79-168]()

### Fuzzing Workflow

1. Define fuzzing labels on message fields
2. Configure fuzzing values for each label
3. Select fuzzing mode
4. Generate fuzzed messages
5. Transmit or simulate with fuzzed messages

Fuzzing can generate a large number of test messages, which can be used to test device behavior against invalid or unexpected inputs.

Sources: [src/urh/controller/GeneratorTabController.py:537-560](), [src/urh/controller/GeneratorTabController.py:574-606]()

## Simulation System

The Simulation system allows users to define and execute complex communication scenarios between virtual participants. This enables testing protocols without physical hardware or in controlled environments.

### Simulation Architecture

The simulation architecture consists of:
- Participants (virtual devices that send/receive messages)
- Messages (the data exchanged between participants)
- Rules (conditions that control message flow)
- Actions (operations performed during simulation)

```mermaid
classDiagram
    class SimulatorTabController {
        +simulator_scene
        +simulator_config
        +participant_table_model
        +simulator_message_table_model
        +get_simulator_dialog()
    }
    
    class SimulatorScene {
        +add_message_item()
        +add_rule()
        +add_goto_action()
        +add_sleep_action()
        +add_counter_action()
        +add_trigger_command_action()
    }
    
    class SimulatorConfig {
        +participants
        +get_all_messages()
        +get_all_items()
    }
    
    class SimulatorDialog {
        +simulator
        +device_settings_rx_widget
        +device_settings_tx_widget
    }
    
    SimulatorTabController --> SimulatorScene
    SimulatorTabController --> SimulatorConfig
    SimulatorTabController --> SimulatorDialog: creates
```

Sources: [tests/test_simulator_tab_gui.py:32-493](), [tests/test_simulator.py:36-335]()

### Simulation Process

The simulation process follows these steps:

1. Define participants and their roles (sender/receiver)
2. Create messages to be exchanged between participants
3. Define rules and conditions for message flow
4. Add actions (sleep, goto, counter, trigger external commands)
5. Run the simulation and monitor communication

```mermaid
sequenceDiagram
    participant User
    participant SimController as "Simulator Controller"
    participant Participant1 as "Participant A"
    participant Participant2 as "Participant B"
    
    User->>SimController: Configure Simulation
    User->>SimController: Start Simulation
    SimController->>Participant1: Activate
    
    loop Simulation Loop
        Participant1->>Participant2: Send Message
        Participant2->>SimController: Process Message
        SimController->>SimController: Check Rules
        SimController->>Participant2: Execute Actions
        Participant2->>Participant1: Send Response
    end
    
    User->>SimController: Stop Simulation
```

Sources: [tests/test_simulator.py:55-179](), [tests/test_simulator.py:180-311]()

## Integration with SDR Hardware

The generated signals can be sent directly to SDR hardware for transmission. URH supports various SDR devices through its [Device Abstraction Layer](#3).

### Transmission Options

| Method | Description | Use Case |
|--------|-------------|----------|
| File Export | Save signal to file | Offline analysis or sharing |
| Direct Transmission | Send to connected SDR | Real-time testing |
| Network SDR | Send over network interface | Remote testing |
| Continuous Mode | Stream large signals | Long messages or stress testing |

URH provides dialog interfaces for configuring transmission parameters such as sample rate, gain, and frequency.

Sources: [src/urh/controller/GeneratorTabController.py:695-751](), [src/urh/controller/GeneratorTabController.py:825-868]()

## Practical Usage Example

### Signal Generation Workflow

1. Create messages in the Generator tab
2. Configure modulation parameters
3. Add pauses between messages if needed
4. Generate the signal
5. Choose to save to file or transmit directly

```mermaid
flowchart TD
    Start[Start] --> CreateMessage["Create Message"]
    CreateMessage --> ConfigureModulation["Configure Modulation"]
    ConfigureModulation --> AddPauses["Add Pauses"]
    AddPauses --> GenerateSignal["Generate Signal"]
    
    GenerateSignal --> SaveToFile["Save to File"]
    GenerateSignal --> Transmit["Transmit via SDR"]
    GenerateSignal --> Simulate["Use in Simulation"]
    
    SaveToFile --> End[End]
    Transmit --> End
    Simulate --> End
```

### Advanced Features

The signal generation and simulation system provides several advanced features:

1. **Modulation Profiles**: Save and load modulation settings for reuse
2. **External Command Triggers**: Execute system commands during simulation
3. **Checksum Calculation**: Automatically calculate and update checksums
4. **Counter Actions**: Create sequences of incrementing values
5. **Flipper Zero Integration**: Export generated signals to Flipper Zero SubGHz format

Sources: [src/urh/controller/GeneratorTabController.py:803-823](), [tests/test_simulator.py:180-311]()

---


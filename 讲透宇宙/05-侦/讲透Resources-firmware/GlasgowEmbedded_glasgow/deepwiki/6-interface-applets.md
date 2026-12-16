<!-- source: DeepWiki mcp.deepwiki.com · repo GlasgowEmbedded/glasgow · page 6 Interface Applets · fetched 2026-11-16 -->

# Interface Applets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manual/src/applets/interface/i2c_controller.rst](docs/manual/src/applets/interface/i2c_controller.rst)
- [software/glasgow/applet/debug/arc/__init__.py](software/glasgow/applet/debug/arc/__init__.py)
- [software/glasgow/applet/debug/mips/__init__.py](software/glasgow/applet/debug/mips/__init__.py)
- [software/glasgow/applet/interface/i2c_controller/__init__.py](software/glasgow/applet/interface/i2c_controller/__init__.py)
- [software/glasgow/applet/interface/i2c_controller/test.py](software/glasgow/applet/interface/i2c_controller/test.py)
- [software/glasgow/applet/interface/jtag_probe/__init__.py](software/glasgow/applet/interface/jtag_probe/__init__.py)
- [software/glasgow/applet/interface/jtag_svf/__init__.py](software/glasgow/applet/interface/jtag_svf/__init__.py)
- [software/glasgow/applet/interface/uart/__init__.py](software/glasgow/applet/interface/uart/__init__.py)
- [software/glasgow/applet/program/mec16xx/__init__.py](software/glasgow/applet/program/mec16xx/__init__.py)
- [software/glasgow/applet/program/xpla3/__init__.py](software/glasgow/applet/program/xpla3/__init__.py)
- [software/glasgow/gateware/__init__.py](software/glasgow/gateware/__init__.py)
- [software/glasgow/gateware/i2c.py](software/glasgow/gateware/i2c.py)
- [software/glasgow/gateware/uart.py](software/glasgow/gateware/uart.py)

</details>



Interface applets implement standard communication protocols and provide analysis capabilities for digital interfaces. These applets enable the Glasgow Interface Explorer to communicate with target devices using protocols like UART, I2C, SPI, and QSPI, as well as capture and analyze traffic on these buses.

For memory device programming capabilities, see [Memory and Programming Applets](#6). For debugging interfaces and protocol support, see [Debug and Protocol Support](#7). For specialized audio and display interfaces, see [Specialized Applets](#8).

## Overview

Interface applets serve two primary functions within the Glasgow ecosystem:

1. **Protocol Implementation**: Providing active communication interfaces that can initiate transactions on standard buses (UART, I2C, SPI)
2. **Protocol Analysis**: Capturing and decoding traffic on communication buses for debugging and reverse engineering

All interface applets inherit from `GlasgowAppletV2` and follow the standard applet lifecycle of build, setup, and run phases. They leverage both software interfaces and underlying FPGA gateware to achieve high-speed, real-time protocol handling.

## Architecture Overview

Interface applets are built on a layered architecture that separates protocol logic from hardware abstraction:

```mermaid
graph TD
    subgraph "Python Application Layer"
        UARTApplet["UARTApplet"]
        SPIAnalyzerApplet["SPIAnalyzerApplet"]
        QSPIAnalyzerApplet["QSPIAnalyzerApplet"]
    end
    
    subgraph "Interface Layer"
        UARTInterface["UARTInterface"]
        SPIAnalyzerInterface["SPIAnalyzerInterface"]
        QSPIAnalyzerInterface["QSPIAnalyzerInterface"]
    end
    
    subgraph "Component Layer"
        UARTComponent["UARTComponent"]
        SPIAnalyzerComponent["SPIAnalyzerComponent"]
        QSPIAnalyzerComponent["QSPIAnalyzerComponent"]
    end
    
    subgraph "Gateware Layer"
        UART["UART"]
        UARTAutoBaud["UARTAutoBaud"]
        SPIAnalyzerFrontend["SPIAnalyzerFrontend"]
        QSPIAnalyzerFrontend["QSPIAnalyzerFrontend"]
    end
    
    subgraph "Hardware Abstraction"
        AbstractAssembly["AbstractAssembly"]
        Pipes["Data Pipes"]
        Registers["Hardware Registers"]
    end
    
    UARTApplet --> UARTInterface
    SPIAnalyzerApplet --> SPIAnalyzerInterface
    QSPIAnalyzerApplet --> QSPIAnalyzerInterface
    
    UARTInterface --> UARTComponent
    SPIAnalyzerInterface --> SPIAnalyzerComponent
    QSPIAnalyzerInterface --> QSPIAnalyzerComponent
    
    UARTComponent --> UART
    UARTComponent --> UARTAutoBaud
    SPIAnalyzerComponent --> SPIAnalyzerFrontend
    QSPIAnalyzerComponent --> QSPIAnalyzerFrontend
    
    UARTInterface --> AbstractAssembly
    SPIAnalyzerInterface --> AbstractAssembly
    QSPIAnalyzerInterface --> AbstractAssembly
    
    AbstractAssembly --> Pipes
    AbstractAssembly --> Registers
```

**Architecture Layers**:
- **Applet Layer**: User-facing command-line interface and operation modes
- **Interface Layer**: High-level protocol APIs with async/await support
- **Component Layer**: Amaranth HDL components that implement protocol logic
- **Gateware Layer**: Low-level hardware description for FPGA implementation

Sources: [software/glasgow/applet/interface/uart/__init__.py:255-428](), [software/glasgow/applet/interface/spi_analyzer/__init__.py:216-290](), [software/glasgow/applet/interface/qspi_analyzer/__init__.py:206-277]()

## Communication Protocol Implementation

### UART Implementation

The UART applet provides full-duplex asynchronous serial communication with automatic baud rate detection:

```mermaid
graph LR
    subgraph "UART Data Flow"
        PythonAPI["Python API<br/>UARTInterface"]
        Component["UARTComponent"]
        Gateware["UART Gateware"]
        AutoBaud["UARTAutoBaud"]
        Hardware["Physical Pins"]
    end
    
    subgraph "Control Registers"
        ManualCyc["manual_cyc"]
        UseAuto["use_auto"]
        BitCyc["bit_cyc"]
        RxErrors["rx_errors"]
    end
    
    PythonAPI -->|"read/write"| Component
    Component --> Gateware
    Component --> AutoBaud
    Gateware --> Hardware
    AutoBaud -->|"baud detection"| Gateware
    
    Component --> ManualCyc
    Component --> UseAuto
    Component --> BitCyc
    Component --> RxErrors
    
    ManualCyc -->|"manual baud"| Gateware
    UseAuto -->|"auto enable"| Component
    BitCyc -->|"current rate"| PythonAPI
    RxErrors -->|"error count"| PythonAPI
```

Key features of the UART implementation:

- **Automatic Baud Rate Detection**: The `UARTAutoBaud` component analyzes incoming bit patterns to determine baud rate automatically
- **Configurable Parameters**: Supports any baud rate, 8 data bits, 1 stop bit, and configurable parity (none, odd, even, zero, one)
- **Error Handling**: Tracks frame errors, parity errors, and overflow conditions
- **Multiple Operation Modes**: TTY, PTY, and socket connectivity options

Sources: [software/glasgow/applet/interface/uart/__init__.py:17-146](), [software/glasgow/gateware/uart.py:43-259]()

### Protocol Analysis Architecture

SPI and QSPI analyzer applets use a specialized frontend architecture for high-speed capture:

```mermaid
graph TD
    subgraph "Analysis Frontend"
        ClockDomain["SCK Clock Domain<br/>cd_spi/cd_qspi"]
        FifoDomain["FIFO Domain<br/>cd_fifo"]
        SyncDomain["Sync Domain<br/>System Clock"]
    end
    
    subgraph "Data Capture Pipeline"
        Frontend["Analyzer Frontend<br/>SPIAnalyzerFrontend"]
        AsyncFIFO["AsyncQueue<br/>CDC FIFO"]
        Encoder["COBS Encoder<br/>Stream Encoding"]
        OutputPipe["Output Pipe<br/>to Host"]
    end
    
    subgraph "Signal Processing"
        BufferCS["CS Buffer"]
        BufferSCK["SCK Buffer"]
        BufferData["Data Buffers"]
        ShiftReg["Shift Registers"]
    end
    
    BufferCS --> ClockDomain
    BufferSCK --> ClockDomain
    BufferData --> ClockDomain
    
    ClockDomain --> ShiftReg
    ShiftReg --> Frontend
    Frontend --> AsyncFIFO
    AsyncFIFO --> Encoder
    Encoder --> OutputPipe
    
    FifoDomain -->|"Reset-less"| AsyncFIFO
    ClockDomain -->|"CS# Reset"| Frontend
    SyncDomain --> Encoder
```

The analyzer frontend uses several clock domains to achieve high-speed capture:

- **Protocol Clock Domain**: Driven by the target's SCK signal for synchronous capture
- **FIFO Clock Domain**: Reset-less domain to preserve data during CS# transitions  
- **System Clock Domain**: For data processing and host communication

Sources: [software/glasgow/applet/interface/spi_analyzer/__init__.py:23-118](), [software/glasgow/applet/interface/qspi_analyzer/__init__.py:23-121]()

## Core Gateware Components

### I2C Protocol Engine

The I2C gateware provides both initiator and target implementations:

| Component | Function | Key Features |
|-----------|----------|--------------|
| `I2CBus` | Bus condition detection | Start/stop detection, sampling/setup strobes |
| `I2CInitiator` | Master functionality | Clock generation, clock stretching support |
| `I2CTarget` | Slave functionality | Address matching, automatic ACK/NAK |

The I2C implementation includes sophisticated state machines for protocol compliance:

Sources: [software/glasgow/gateware/i2c.py:11-437]()

### Clock Generation and Timing

The `ClockGen` component provides flexible clock generation for protocol timing:

```mermaid
graph LR
    subgraph "Clock Generation"
        InputClock["System Clock"]
        Calculator["ClockGen.calculate()"]
        Generator["ClockGen Component"]
        OutputSignals["clk, stb_r, stb_f"]
    end
    
    subgraph "Timing Parameters"
        InputHz["input_hz"]
        OutputHz["output_hz"]
        MaxDeviation["max_deviation_ppm"]
        CycleCount["cyc"]
    end
    
    InputClock --> Generator
    Calculator --> CycleCount
    CycleCount --> Generator
    Generator --> OutputSignals
    
    InputHz --> Calculator
    OutputHz --> Calculator
    MaxDeviation --> Calculator
```

The clock generator handles three special cases:
- **100% Input Frequency** (`cyc = 0`): Direct wire connection
- **50% Input Frequency** (`cyc = 1`): Simple flip-flop divider  
- **General Case** (`cyc >= 2`): Counter-based implementation

Sources: [software/glasgow/gateware/clockgen.py:7-160]()

### Register Interface System

The register system provides I2C-accessible configuration and status registers:

| Register Type | Access | Usage |
|---------------|--------|-------|
| Read-Only | `add_ro()` | Status monitoring, measurements |
| Read-Write | `add_rw()` | Configuration parameters |
| Existing | `add_existing_rw()` | External signal integration |

The `I2CRegisters` class implements register access with endianness handling - read operations use little-endian while write operations use big-endian to optimize hardware implementation.

Sources: [software/glasgow/gateware/registers.py:7-113]()

## Interface Applet Operations

### Data Transfer Patterns

Interface applets implement common data transfer patterns:

**Streaming Operations**:
- `read(length)` - Read specified number of bytes
- `read_all()` - Read all available buffered data
- `write(data)` - Buffer data for transmission
- `flush()` - Force transmission of buffered data

**Protocol-Specific Operations**:
- `set_baud(rate)` - Configure UART baud rate
- `use_auto_baud()` - Enable automatic baud detection
- `capture()` - Capture complete protocol transactions (analyzers)

Sources: [software/glasgow/applet/interface/uart/__init__.py:188-253](), [software/glasgow/applet/interface/spi_analyzer/__init__.py:208-214]()

### Operation Modes

Interface applets support multiple operation modes:

| Mode | Description | Use Case |
|------|-------------|----------|
| `run` | Default streaming mode | Basic protocol communication |
| `tty` | Terminal interface | Interactive device communication |
| `pty` | Pseudo-terminal | Integration with terminal applications |
| `socket` | Network interface | Remote access and automation |
| `repl` | Interactive Python | Advanced scripting and debugging |

Sources: [software/glasgow/applet/interface/uart/__init__.py:303-423]()

## Testing and Validation

Interface applets include comprehensive test suites using the simulation framework:

```mermaid
graph LR
    subgraph "Test Architecture"
        TestCase["GlasgowAppletV2TestCase"]
        SimAssembly["SimulationAssembly"]
        TestBench["Protocol Testbench"]
        VCDOutput["VCD Waveforms"]
    end
    
    subgraph "Test Categories"
        SynthesisTest["synthesis_test"]
        SimulationTest["simulation_test"]
        InterfaceTest["Interface Testing"]
    end
    
    TestCase --> SimAssembly
    SimAssembly --> TestBench
    TestBench --> VCDOutput
    
    SynthesisTest --> TestCase
    SimulationTest --> TestCase
    InterfaceTest --> TestCase
```

Test implementations validate both gateware behavior and Python interface functionality using realistic protocol transactions.

Sources: [software/glasgow/applet/interface/spi_analyzer/test.py:17-94](), [software/glasgow/applet/interface/qspi_analyzer/test.py:17-117](), [software/tests/gateware/test_uart.py:9-195](), [software/tests/gateware/test_i2c.py:10-494]()

---


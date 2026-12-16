<!-- source: DeepWiki mcp.deepwiki.com · repo GlasgowEmbedded/glasgow · page 5 Gateware Architecture · fetched 2026-11-16 -->

# Gateware and Hardware Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manual/src/applets/interface/i2c_controller.rst](docs/manual/src/applets/interface/i2c_controller.rst)
- [software/glasgow/applet/interface/i2c_controller/__init__.py](software/glasgow/applet/interface/i2c_controller/__init__.py)
- [software/glasgow/applet/interface/i2c_controller/test.py](software/glasgow/applet/interface/i2c_controller/test.py)
- [software/glasgow/applet/interface/uart/__init__.py](software/glasgow/applet/interface/uart/__init__.py)
- [software/glasgow/gateware/__init__.py](software/glasgow/gateware/__init__.py)
- [software/glasgow/gateware/analyzer.py](software/glasgow/gateware/analyzer.py)
- [software/glasgow/gateware/fx2_crossbar.py](software/glasgow/gateware/fx2_crossbar.py)
- [software/glasgow/gateware/i2c.py](software/glasgow/gateware/i2c.py)
- [software/glasgow/gateware/uart.py](software/glasgow/gateware/uart.py)

</details>



This page documents the FPGA gateware components, event analysis systems, trace decoders, and hardware abstraction layers that bridge between Glasgow's software framework and physical hardware. The gateware is implemented using Amaranth HDL and provides real-time event processing, hardware register access, and data streaming capabilities.

For information about applet-level hardware abstractions and assembly patterns, see [Applet System Architecture](#4.2). For details about the underlying FX2 firmware and USB communication, see [Firmware Layer](#3).

## Event Analysis System Architecture

The Glasgow gateware includes a sophisticated event analysis system designed to observe parallel, bursty processes in real-time while gracefully handling continuous event streams through throttling mechanisms.

### Event Analysis Components

```mermaid
graph TD
    subgraph "Event Analysis Gateware"
        EventSource[EventSource<br/>"Individual event generator"]
        EventAnalyzer[EventAnalyzer<br/>"Real-time event processor"]  
        OutputFIFO[output_fifo<br/>"8-bit output stream"]
    end
    
    subgraph "Event Processing Pipeline"
        EventFIFO[event_fifo<br/>"SyncFIFOBuffered"]
        DelayFIFO[delay_fifo<br/>"Timestamp compression"]
        DataFIFOs[event_data_fifos<br/>"Per-source data storage"]
    end
    
    subgraph "Flow Control"
        ThrottleCtrl[throttle_control<br/>"FIFO level monitoring"]
        PriorityEncoder[_PriorityEncoder<br/>"Event arbitration"]
        PriorityDecoder[_PriorityDecoder<br/>"Event selection"]
    end
    
    subgraph "Host Software"
        TraceDecoder[TraceDecoder<br/>"Stream parser"]
        EventTimeline[event_timeline<br/>"Timestamped events"]
    end
    
    EventSource --> EventAnalyzer
    EventAnalyzer --> EventFIFO
    EventAnalyzer --> DelayFIFO  
    EventAnalyzer --> DataFIFOs
    EventAnalyzer --> ThrottleCtrl
    EventAnalyzer --> PriorityEncoder
    EventAnalyzer --> PriorityDecoder
    EventAnalyzer --> OutputFIFO
    OutputFIFO --> TraceDecoder
    TraceDecoder --> EventTimeline
```

The `EventAnalyzer` class implements a resource-efficient design that separates event occurrence from event data, using timestamp compression to minimize FIFO usage. Events are only stored when they occur, with delay counters tracking time between events.

Sources: [software/glasgow/gateware/analyzer.py:91-371]()

### Event Source Configuration

```mermaid
graph LR
    subgraph "EventSource Configuration"
        SourceConfig[EventSource<br/>name, kind, width, fields]
        ChangeEvents[kind="change"<br/>"State transitions"]
        StrobeEvents[kind="strobe"<br/>"Pulse events"]
        FieldMapping[fields<br/>"Data field definitions"]
    end
    
    subgraph "Data Storage"
        ZeroWidth[width=0<br/>"No data storage"]
        DataFIFO[SyncFIFOBuffered<br/>"width × depth"]
        DepthCalc[_depth_for_width<br/>"Optimized FIFO sizing"]
    end
    
    SourceConfig --> ChangeEvents
    SourceConfig --> StrobeEvents
    SourceConfig --> FieldMapping
    SourceConfig --> ZeroWidth
    SourceConfig --> DataFIFO
    DataFIFO --> DepthCalc
```

Event sources support two kinds of events: `"change"` events that capture state transitions and `"strobe"` events that mark discrete occurrences. The system automatically sizes data FIFOs based on width requirements to efficiently use block RAM resources.

Sources: [software/glasgow/gateware/analyzer.py:58-89](), [software/glasgow/gateware/analyzer.py:114-126]()

### Trace Protocol and Decoding  

The event analyzer outputs a compressed binary protocol that encodes timestamps, events, and flow control information:

| Report Type | Encoding | Purpose |
|-------------|----------|---------|
| `REPORT_DELAY` | `0b10xxxxxx` | Timestamp delta (7-bit segments) |
| `REPORT_EVENT` | `0b01xxxxxx` | Event occurrence + source ID |
| `REPORT_SPECIAL` | `0b00xxxxxx` | Control messages (throttle, done, overrun) |

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> DELAY: delay_bytes
    DELAY --> DELAY: more_delay_bytes
    DELAY --> EVENT: event_byte
    DELAY --> SPECIAL: throttle/done/overrun
    EVENT --> EVENT_DATA: has_event_data
    EVENT_DATA --> EVENT_DATA: more_data_bytes
    EVENT_DATA --> IDLE: data_complete
    EVENT --> IDLE: no_data
    SPECIAL --> IDLE: control_processed
    IDLE --> DONE: special_done
    DELAY --> OVERRUN: special_overrun
```

The `TraceDecoder` class parses this protocol incrementally, maintaining state across data chunks and reconstructing absolute timestamps from compressed deltas.

Sources: [software/glasgow/gateware/analyzer.py:10-20](), [software/glasgow/gateware/analyzer.py:378-515]()

## Hardware Device Abstraction

The `GlasgowDevice` class provides the primary hardware abstraction layer, managing USB communication, FPGA configuration, and hardware control functions.

### Device Communication Stack

```mermaid
graph TD
    subgraph "Python Application Layer"
        AppletCode[Applet Code<br/>"User applications"]
        DeviceAPI[GlasgowDevice<br/>"Hardware abstraction"]
    end
    
    subgraph "USB Communication"
        ControlTransfers[control_read/write<br/>"Configuration & registers"]
        BulkTransfers[bulk_read/write<br/>"Data streaming"]
        TransferQueue[_do_transfer<br/>"Async USB operations"]
    end
    
    subgraph "Hardware Control"
        FPGAConfig[download_bitstream<br/>"FPGA configuration"]
        RegisterAccess[read/write_register<br/>"FPGA register I/O"]
        VoltageControl[set_voltage/measure_voltage<br/>"I/O voltage management"]
        EEPROMAccess[read/write_eeprom<br/>"Configuration storage"]
    end
    
    subgraph "USB Device Management"
        DeviceEnum[_enumerate_devices<br/>"Device discovery"]
        FirmwareLoad[firmware_data<br/>"FX2 firmware upload"]
        PollerThread[_PollerThread<br/>"Event handling"]
    end
    
    AppletCode --> DeviceAPI
    DeviceAPI --> ControlTransfers
    DeviceAPI --> BulkTransfers
    ControlTransfers --> TransferQueue
    BulkTransfers --> TransferQueue
    DeviceAPI --> FPGAConfig
    DeviceAPI --> RegisterAccess
    DeviceAPI --> VoltageControl
    DeviceAPI --> EEPROMAccess
    DeviceAPI --> DeviceEnum
    DeviceAPI --> FirmwareLoad
    DeviceAPI --> PollerThread
```

The device abstraction handles automatic firmware loading, device enumeration, and provides async-friendly interfaces for all hardware operations.

Sources: [software/glasgow/hardware/device.py:79-700]()

### FPGA Configuration and Register Access

```mermaid
graph LR
    subgraph "FPGA Management"
        BitstreamDownload[download_bitstream<br/>"REQ_FPGA_CFG"]
        BitstreamID[bitstream_id<br/>"REQ_BITSTREAM_ID"] 
        HealthCheck[magic_check<br/>"Register 0x00 = 0xa5"]
    end
    
    subgraph "Register Interface"
        RegisterRead[read_register<br/>"REQ_REGISTER"]
        RegisterWrite[write_register<br/>"REQ_REGISTER"]
        StatusCheck[_status<br/>"REQ_STATUS"]
    end
    
    subgraph "Status Flags"
        FPGA_RDY[ST_FPGA_RDY<br/>"FPGA configured"]
        ST_ERROR[ST_ERROR<br/>"Operation error"]
        ST_ALERT[ST_ALERT<br/>"Voltage alert"]
    end
    
    BitstreamDownload --> BitstreamID
    BitstreamID --> HealthCheck
    RegisterRead --> StatusCheck
    RegisterWrite --> StatusCheck
    StatusCheck --> FPGA_RDY
    StatusCheck --> ST_ERROR
    StatusCheck --> ST_ALERT
```

FPGA configuration includes automatic health checking through a magic number read from register 0x00, ensuring proper configuration and I2C bus functionality.

Sources: [software/glasgow/hardware/device.py:464-490](), [software/glasgow/hardware/device.py:681-699]()

## FIFO and Data Flow Management

The FX2 firmware provides FIFO management for data streaming between the FPGA and host, with configurable endpoint assignments and buffering strategies.

### FX2 FIFO Configuration  

```mermaid
graph TD
    subgraph "FIFO Initialization"
        FIFOInit[fifo_init<br/>"Basic FIFO setup"]
        PinConfig[FIFOPINPOLAR/PINFLAGSAB<br/>"Control signal polarity"]
        BusWidth[8-bit_bus<br/>"EP2/4/6/8FIFOCFG"]
    end
    
    subgraph "Endpoint Configuration"
        EP2OUT[EP2CFG<br/>"OUT BULK 512B"]
        EP4OUT[EP4CFG<br/>"OUT BULK 512B"]  
        EP6IN[EP6CFG<br/>"IN BULK 512B"]
        EP8IN[EP8CFG<br/>"IN BULK 512B"]
    end
    
    subgraph "Buffering Strategy"
        TwoEP[two_ep=true<br/>"EP2/6 quad buffered"]
        FourEP[two_ep=false<br/>"All endpoints double buffered"]
        BufferReset[fifo_reset<br/>"Manual FIFO clearing"]
    end
    
    FIFOInit --> PinConfig
    FIFOInit --> BusWidth
    FIFOInit --> EP2OUT
    FIFOInit --> EP4OUT  
    FIFOInit --> EP6IN
    FIFOInit --> EP8IN
    EP2OUT --> TwoEP
    EP6IN --> TwoEP
    EP4OUT --> FourEP
    EP8IN --> FourEP
    TwoEP --> BufferReset
    FourEP --> BufferReset
```

The firmware supports two operational modes: two-endpoint mode with quad buffering for high-throughput applications, and four-endpoint mode with double buffering for complex protocols requiring multiple data channels.

Sources: [firmware/fifo.c:5-39](), [firmware/fifo.c:41-77](), [firmware/fifo.c:79-136]()

### FIFO Reset and Flow Control

| Endpoint | Direction | Buffer Mode | Flag Assignment |
|----------|-----------|-------------|-----------------|
| EP2 | OUT | Double/Quad | FLAGA (~EF) |
| EP4 | OUT | Double | FLAGB (~EF) |  
| EP6 | IN | Double/Quad | FLAGC (~FF) |
| EP8 | IN | Double | FLAGD (~FF) |

The reset procedure ensures proper FIFO state by clearing all buffers and configuring flow control flags. The `_AUTOOUT` and `_ZEROLENIN` modes enable automatic packet handling for streaming applications.

Sources: [firmware/fifo.c:79-136]()

## Hardware Assembly Pattern

Glasgow uses an abstract assembly pattern to provide consistent interfaces for both real hardware and simulation environments, enabling comprehensive testing without physical devices.

```mermaid
graph TD
    subgraph "Abstract Assembly Interface"
        AbstractAssembly[AbstractAssembly<br/>"Common interface"]
        ResourceAllocation[resource_allocation<br/>"Pin and peripheral management"]
        SignalBinding[signal_binding<br/>"HDL signal connections"]
    end
    
    subgraph "Hardware Implementation"
        HardwareAssembly[HardwareAssembly<br/>"Real device backend"]
        GlasgowDevice[GlasgowDevice<br/>"USB device interface"]
        FPGABitstream[bitstream_generation<br/>"Amaranth synthesis"]
    end
    
    subgraph "Simulation Implementation"  
        SimulationAssembly[SimulationAssembly<br/>"Testing backend"]
        VirtualDevice[virtual_device<br/>"Simulated hardware"]
        TestBench[test_bench<br/>"HDL simulation"]
    end
    
    AbstractAssembly --> ResourceAllocation
    AbstractAssembly --> SignalBinding
    AbstractAssembly --> HardwareAssembly
    AbstractAssembly --> SimulationAssembly
    HardwareAssembly --> GlasgowDevice
    HardwareAssembly --> FPGABitstream
    SimulationAssembly --> VirtualDevice
    SimulationAssembly --> TestBench
```

This pattern allows applets to be developed and tested using identical interfaces, with the assembly implementation handling the differences between hardware and simulation environments.

Sources: References to assembly patterns appear throughout the system architecture diagrams

## Integration with Amaranth HDL

The gateware components are implemented using Amaranth HDL, providing a Python-based hardware description language that integrates naturally with Glasgow's software framework. The `EventAnalyzer` demonstrates advanced HDL patterns including:

- **Finite State Machines**: Complex serialization state machine for trace output
- **FIFO Management**: Automatic depth calculation and throttling based on utilization  
- **Priority Encoding**: Hardware-efficient event arbitration using priority encoders
- **Resource Optimization**: Block RAM usage optimization through strategic FIFO sizing

The gateware provides the critical bridge between Glasgow's high-level Python applet framework and the low-level FPGA hardware, enabling real-time signal processing and protocol implementation while maintaining the flexibility needed for a universal digital interface tool.

Sources: [software/glasgow/gateware/analyzer.py:1-515]()

---


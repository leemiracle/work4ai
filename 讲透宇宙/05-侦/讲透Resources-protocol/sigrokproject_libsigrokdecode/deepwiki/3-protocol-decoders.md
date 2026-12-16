<!-- source: DeepWiki mcp.deepwiki.com · repo sigrokproject/libsigrokdecode · page 3 Protocol Decoders · fetched 2026-11-16 -->

# Protocol Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoder.c](decoder.c)
- [decoders/can/pd.py](decoders/can/pd.py)
- [decoders/i2c/pd.py](decoders/i2c/pd.py)
- [decoders/i2cfilter/pd.py](decoders/i2cfilter/pd.py)
- [decoders/i2s/pd.py](decoders/i2s/pd.py)
- [decoders/jtag/pd.py](decoders/jtag/pd.py)
- [decoders/onewire_link/pd.py](decoders/onewire_link/pd.py)
- [decoders/parallel/pd.py](decoders/parallel/pd.py)
- [decoders/spi/pd.py](decoders/spi/pd.py)
- [decoders/tlc5620/pd.py](decoders/tlc5620/pd.py)
- [decoders/uart/pd.py](decoders/uart/pd.py)
- [decoders/usb_packet/pd.py](decoders/usb_packet/pd.py)
- [decoders/usb_signalling/pd.py](decoders/usb_signalling/pd.py)
- [exception.c](exception.c)
- [log.c](log.c)
- [module_sigrokdecode.c](module_sigrokdecode.c)
- [util.c](util.c)

</details>



This page provides a comprehensive overview of the protocol decoder architecture, implementation, and usage within the libsigrokdecode project. Protocol decoders are the core components that transform raw digital signals into human-readable protocol information.

For information about the core library that manages these decoders, see [Core Library Architecture](#2).

## Protocol Decoder Architecture

Protocol decoders in libsigrokdecode are implemented as Python classes that inherit from the base `srd.Decoder` class. Each decoder is responsible for decoding a specific protocol (e.g., UART, SPI, I²C) from raw digital signals.

```mermaid
classDiagram
    class Decoder {
        +api_version: int
        +id: string
        +name: string
        +longname: string
        +desc: string
        +license: string
        +inputs: list
        +outputs: list
        +tags: list
        +channels: tuple
        +optional_channels: tuple
        +options: tuple
        +annotations: tuple
        +annotation_rows: tuple
        +binary: tuple
        +__init__()
        +reset()
        +start()
        +metadata(key, value)
        +decode()
    }
    
    class UARTDecoder {
        +api_version = 3
        +id = "uart"
        +name = "UART"
        +inputs = ["logic"]
        +outputs = ["uart"]
        +decode()
    }
    
    class SPIDecoder {
        +api_version = 3
        +id = "spi"
        +name = "SPI"
        +inputs = ["logic"]
        +outputs = ["spi"]
        +decode()
    }
    
    class I2CDecoder {
        +api_version = 3
        +id = "i2c"
        +name = "I²C"
        +inputs = ["logic"]
        +outputs = ["i2c"]
        +decode()
    }
    
    Decoder <|-- UARTDecoder
    Decoder <|-- SPIDecoder
    Decoder <|-- I2CDecoder
```

Sources: [decoder.c:94-113](decoder.c:94-113), [decoders/uart/pd.py:94-104](decoders/uart/pd.py:94-104), [decoders/spi/pd.py:76-86](decoders/spi/pd.py:76-86), [decoders/i2c/pd.py:69-75](decoders/i2c/pd.py:69-75)

## Protocol Decoder Lifecycle

Protocol decoders follow a specific lifecycle from instantiation to decoding:

```mermaid
graph TB
    A["Instantiation\n__init__()"] --> B["Reset\nreset()"]
    B --> C["Start\nstart()"]
    C --> D["Metadata\nmetadata()"]
    D --> E["Decoding\ndecode()"]
    E --> F{"Stop?"}
    F -->|"No"| E
    F -->|"Yes"| G["End"]
    
    subgraph "Initialization Phase"
    A
    B
    C
    D
    end
    
    subgraph "Processing Phase"
    E
    F
    end
```

Sources: [decoders/uart/pd.py:203-234](decoders/uart/pd.py:203-234), [decoders/spi/pd.py:128-155](decoders/spi/pd.py:128-155), [decoders/i2c/pd.py:112-135](decoders/i2c/pd.py:112-135)

## Required Attributes and Methods

Every protocol decoder must define certain attributes and methods:

### Required Attributes

| Attribute | Description | Example |
|-----------|-------------|---------|
| `api_version` | API version number | `3` |
| `id` | Unique identifier | `"uart"` |
| `name` | Human-readable name | `"UART"` |
| `longname` | Longer description | `"Universal Asynchronous Receiver/Transmitter"` |
| `desc` | Protocol description | `"Asynchronous, serial bus."` |
| `license` | License information | `"gplv2+"` |
| `inputs` | Input types accepted | `["logic"]` |
| `outputs` | Output types produced | `["uart"]` |
| `channels` | Required input channels | `[{'id': 'clk', 'name': 'CLK', 'desc': 'Clock'}]` |
| `optional_channels` | Optional input channels | `[{'id': 'rx', 'name': 'RX', 'desc': 'UART receive line'}]` |

Sources: [decoders/uart/pd.py:94-132](decoders/uart/pd.py:94-132), [decoders/spi/pd.py:76-126](decoders/spi/pd.py:76-126)

### Required Methods

| Method | Purpose | Description |
|--------|---------|-------------|
| `__init__()` | Constructor | Initializes the decoder |
| `reset()` | Reset state | Resets the decoder's internal state |
| `start()` | Start decoding | Registers outputs and prepares for decoding |
| `metadata()` | Set metadata | Receives metadata like sample rate |
| `decode()` | Main decoder | Core decoding implementation |

Sources: [decoders/uart/pd.py:203-635](decoders/uart/pd.py:203-635), [decoders/spi/pd.py:128-347](decoders/spi/pd.py:128-347)

## Decoder Stacking and Data Flow

A key feature of libsigrokdecode is the ability to stack decoders, where the output of one decoder becomes the input for another:

```mermaid
graph LR
    Logic["Logic Analyzer\nRaw Samples"] --> BaseProtocol["Base Protocol\nDecoders\n(UART/SPI/I2C/etc)"]
    BaseProtocol --> HighLevel["Higher-Level\nProtocol Decoders"]
    HighLevel --> Filter["Protocol Filters\nand Analyzers"]
    
    subgraph "Example Stack"
        direction TB
        Logic1["Logic Input"] --> UART["UART Decoder"]
        UART --> MIDI["MIDI Decoder"]
        
        Logic2["Logic Input"] --> SPI["SPI Decoder"]
        SPI --> SDCard["SD Card Decoder"]
        
        Logic3["Logic Input"] --> I2C["I2C Decoder"]
        I2C --> EEPROM["EEPROM Decoder"]
        I2C --> I2CFilter["I2C Filter"]
    end
```

Sources: [decoders/i2cfilter/pd.py:29-106](decoders/i2cfilter/pd.py:29-106), [decoder.c:1143-1159](decoder.c:1143-1159)

## Protocol Decoder Output Types

Protocol decoders can produce several types of output:

1. **Annotations**: Human-readable textual information
2. **Python Objects**: Structured data for other decoders
3. **Binary Data**: Raw binary output for saving or further processing
4. **Logic Signals**: Reconstructed logic signals

```mermaid
graph TD
    Decoder["Protocol Decoder"] --> Ann["Annotations\n(Human-readable text)"]
    Decoder --> Python["Python Objects\n(Structured data)"]
    Decoder --> Binary["Binary Data\n(Raw output)"]
    Decoder --> Meta["Meta output\n(e.g., Bitrate)"]
    
    subgraph "Output Registration"
        Start["decoder.start()"] --> RegAnn["register(OUTPUT_ANN)"]
        Start --> RegPy["register(OUTPUT_PYTHON)"]
        Start --> RegBin["register(OUTPUT_BINARY)"]
        Start --> RegMeta["register(OUTPUT_META)"]
    end
    
    subgraph "Output Usage"
        Put["put(ss, es, output, data)"]
    end
```

Sources: [decoders/uart/pd.py:225-227](decoders/uart/pd.py:225-227), [decoders/spi/pd.py:145-149](decoders/spi/pd.py:145-149), [decoders/i2c/pd.py:132-136](decoders/i2c/pd.py:132-136)

## Protocol Decoder Loading Process

The core library loads protocol decoders dynamically:

```mermaid
sequenceDiagram
    participant App as "Frontend Application"
    participant Core as "libsigrokdecode Core"
    participant Python as "Python Interpreter"
    participant PD as "Protocol Decoder Module"
    
    App->>Core: srd_init()
    Core->>Python: Initialize Python interpreter
    Core->>Core: Setup search paths
    App->>Core: srd_decoder_load_all()
    
    loop For each search path
        Core->>Core: Search for decoder modules
        Core->>Core: For each module directory
        Core->>Core: srd_decoder_load(module_name)
        Core->>Python: Import module
        Python->>PD: Load Python module
        PD-->>Python: Return module object
        Python-->>Core: Return module object
        Core->>Core: Verify Decoder class
        Core->>Core: Check API version
        Core->>Core: Extract decoder metadata
        Core->>Core: Add to decoder list
    end
    
    App->>Core: Create decoder instance
```

Sources: [decoder.c:826-1073](decoder.c:826-1073), [decoder.c:1276-1286](decoder.c:1276-1286)

## Common Protocol Decoders

LibSigrokDecode provides decoders for many common protocols, organized in categories:

### UART-based Decoders

UART (Universal Asynchronous Receiver/Transmitter) provides the foundation for many serial protocols:

```mermaid
graph TD
    UART["UART"] --> MIDI["MIDI"]
    UART --> Modbus["Modbus"]
    UART --> DMX["DMX-512"]
    UART --> LIN["LIN Bus"]
    UART --> HDLC["HDLC"]
```

Sources: [decoders/uart/pd.py:94-635](decoders/uart/pd.py:94-635)

### SPI-based Decoders

SPI (Serial Peripheral Interface) is used by many devices for high-speed synchronous communication:

```mermaid
graph TD
    SPI["SPI"] --> SDCard["SD Card"]
    SPI --> Flash["SPI Flash Memory"]
    SPI --> EEPROM["SPI EEPROM"]
    SPI --> LCD["LCD Displays"]
    SPI --> Sensors["Various Sensors"]
```

Sources: [decoders/spi/pd.py:76-347](decoders/spi/pd.py:76-347)

### I²C-based Decoders

I²C (Inter-Integrated Circuit) is common in embedded systems for connecting peripherals:

```mermaid
graph TD
    I2C["I²C"] --> EEPROM["I²C EEPROM"]
    I2C --> Sensors["Sensors (Temp, Pressure, etc.)"]
    I2C --> RTC["Real-Time Clocks"]
    I2C --> GPIO["GPIO Expanders"]
    I2C --> PMU["Power Management ICs"]
```

Sources: [decoders/i2c/pd.py:69-365](decoders/i2c/pd.py:69-365)

## Protocol Decoder API

### Data Output Methods

Protocol decoders use the `put()` method to output data with specific sample ranges:

```python
# Output annotation
self.put(start_sample, end_sample, self.out_ann, [annotation_class, texts])

# Output Python object
self.put(start_sample, end_sample, self.out_python, ['COMMAND', data])

# Output binary data
self.put(start_sample, end_sample, self.out_binary, [binary_class, byte_data])
```

Sources: [decoders/uart/pd.py:173-201](decoders/uart/pd.py:173-201), [decoders/spi/pd.py:156-196](decoders/spi/pd.py:156-196)

### The `decode()` Method

The `decode()` method is the heart of each protocol decoder:

```python
def decode(self):
    # Check for required configuration
    if not self.samplerate:
        raise SamplerateError('Cannot decode without samplerate.')
    
    # Main decoding loop
    while True:
        # Wait for specific conditions in the input signal
        condition = self.wait([{0: 'r'}, {1: 'f'}])
        
        # Process the data based on current state
        if self.state == 'IDLE':
            # Handle IDLE state
            pass
        elif self.state == 'DATA':
            # Handle DATA state
            pass
        
        # Output decoded information
        self.put(start, end, self.out_ann, [0, ['Decoded data', 'Data', 'D']])
```

Sources: [decoders/uart/pd.py:575-635](decoders/uart/pd.py:575-635), [decoders/spi/pd.py:316-347](decoders/spi/pd.py:316-347), [decoders/i2c/pd.py:316-365](decoders/i2c/pd.py:316-365)

## Creating Custom Protocol Decoders

To create a new protocol decoder:

1. Create a new directory under `decoders/`
2. Create a `pd.py` file with your decoder implementation
3. Inherit from `srd.Decoder`
4. Implement required attributes and methods
5. Test with sample data

### Minimum Decoder Template

```python
import sigrokdecode as srd

class Decoder(srd.Decoder):
    api_version = 3
    id = 'myprotocol'
    name = 'My Protocol'
    longname = 'My Protocol Decoder'
    desc = 'Decoder for My Protocol.'
    license = 'gplv2+'
    inputs = ['logic']
    outputs = ['myprotocol']
    channels = (
        {'id': 'data', 'name': 'DATA', 'desc': 'Data line'},
    )
    
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.state = 'IDLE'
        
    def start(self):
        self.out_ann = self.register(srd.OUTPUT_ANN)
        
    def decode(self):
        while True:
            # Implement decoding logic here
            pass
```

Sources: [decoders/uart/pd.py:94-635](decoders/uart/pd.py:94-635), [decoders/spi/pd.py:76-347](decoders/spi/pd.py:76-347)

## Protocol Decoder Registration and Discovery

The library uses a registration mechanism to discover and load protocol decoders:

```mermaid
flowchart TD
    Init["srd_init()"] --> SearchPaths["Setup Search Paths"]
    SearchPaths --> LoadAll["srd_decoder_load_all()"]
    LoadAll --> ScanDirs["Scan directories in search paths"]
    ScanDirs --> LoadMod["For each module:\nsrd_decoder_load()"]
    LoadMod --> PyImport["Import Python module"]
    PyImport --> CheckClass["Verify Decoder class"]
    CheckClass --> CheckAPI["Check API version"]
    CheckAPI --> ExtractMeta["Extract metadata"]
    ExtractMeta --> AddList["Add to decoder list"]
    
    subgraph "Search Hierarchy"
        SysPath["System path /usr/share/libsigrokdecode/decoders"]
        UserPath["User path ~/.local/share/libsigrokdecode/decoders"]
        CWD["Current working directory"]
    end
```

Sources: [decoder.c:1276-1286](decoder.c:1276-1286), [decoder.c:826-1073](decoder.c:826-1073)

## Protocol Decoder Stacking

One of the powerful features of libsigrokdecode is the ability to stack decoders:

```mermaid
graph TD
    subgraph "Protocol Stack Example"
        Logic["Logic Input"] --> UART["UART Decoder"]
        UART --> MIDI["MIDI Decoder"]
        
        SPI["SPI Decoder"] --> SDCard["SD Card Decoder"]
        
        I2C["I2C Decoder"] --> EEPROM["EEPROM Decoder"]
        I2C --> TempSensor["Temperature Sensor"]
        
        USB_Signal["USB Signalling"] --> USB_Packet["USB Packet"]
        USB_Packet --> USB_Device["USB Device Class"]
    end
    
    subgraph "Data Flow"
        D1["Decoder 1\nOutputs: ['proto1']"] --> D2["Decoder 2\nInputs: ['proto1']\nOutputs: ['proto2']"]
        D2 --> D3["Decoder 3\nInputs: ['proto2']"]
    end
```

Sources: [decoders/usb_packet/pd.py:175-1060](decoders/usb_packet/pd.py:175-1060), [decoders/i2cfilter/pd.py:29-106](decoders/i2cfilter/pd.py:29-106)

## Conclusion

Protocol decoders are the core components of libsigrokdecode that transform raw digital signals into human-readable protocol information. They are implemented as Python classes that follow a specific structure and API, allowing for easy extensibility and stacking for complex protocol analysis.

For information on writing new protocol decoders, see [Writing and Testing Protocol Decoders](#4.1).

---


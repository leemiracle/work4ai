<!-- source: DeepWiki mcp.deepwiki.com · repo bemasher/rtlamr · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/run_rtlamr.gif](assets/run_rtlamr.gif)
- [flags.go](flags.go)
- [idm/idm.go](idm/idm.go)
- [main.go](main.go)
- [meters.csv](meters.csv)
- [protocol/decode.go](protocol/decode.go)
- [protocol/parse.go](protocol/parse.go)
- [r900/r900.go](r900/r900.go)
- [scm/scm.go](scm/scm.go)

</details>



This glossary provides technical definitions, architectural context, and code pointers for terms used within the `rtlamr` codebase.

## Core Concepts & Signal Processing

### SDR (Software Defined Radio)
A radio communication system where components that have been traditionally implemented in hardware are instead implemented by means of software. `rtlamr` acts as the software receiver for raw IQ samples provided by a hardware dongle [README.md:7-7]().

### rtl_tcp
A network server for RTL2832U based SDR receivers. It allows `rtlamr` to receive IQ samples over a TCP connection [README.md:37-45](). The `Receiver` struct embeds `rtltcp.SDR` to manage this connection [main.go:50-51]().

### ISM Band
Industrial, Scientific, and Medical radio bands. `rtlamr` specifically targets the **900MHz** band (902-928 MHz), where most automated meter reading (AMR) devices operate [README.md:5-5](), [main.go:1-1]().

### Manchester Coding
A line code in which the encoding of each data bit has at least one transition and occupies the same time. `rtlamr` uses a **Matched Filter** to decode Manchester signals by analyzing the sign of the signal at each sample point [protocol/decode.go:228-233]().

### MagLUT (Magnitude Lookup Table)
A performance optimization used during demodulation. It pre-computes the squares of IQ samples to quickly calculate signal magnitude without expensive floating-point multiplication at runtime [protocol/decode.go:206-216]().
*   **Implementation:** `protocol.NewMagLUT()` [protocol/decode.go:209-216]().
*   **Usage:** `lut.Execute(input, output)` [protocol/decode.go:219-225]().

### SymbolLength & ChipLength
*   **ChipLength:** The number of samples per "chip" (the smallest pulse in the transmission). It is derived from the sample rate and data rate [protocol/decode.go:132-133]().
*   **SymbolLength:** The number of samples per bit. In Manchester coding, this is typically `ChipLength << 1` [protocol/decode.go:132-132](). The user can override this via the `-symbollength` flag [flags.go:43-43]().

---

## Data Flow & Architecture

### Receiver
The primary orchestrator in `main.go`. It manages the connection to `rtl_tcp`, initializes the `Decoder`, and runs the concurrent loops for reading samples and processing messages [main.go:50-60]().

### FilterChain
A mechanism for applying multiple `MessageFilter` implementations to a decoded message. If any filter in the chain returns `false`, the message is discarded [protocol/parse.go:133-151]().
*   **Code:** `type FilterChain []MessageFilter` [protocol/parse.go:133]().

### UniqueFilter
A specific filter that suppresses duplicate messages from the same meter ID by comparing the message checksum with previously seen values [flags.go:242-259]().

### Digest
A unique identifier for a message, generated from the message type, meter type, meter ID, and checksum. It is used to prevent processing the same packet twice if it spans across two sample blocks [protocol/parse.go:87-101]().

### LogMessage
A wrapper struct that associates a decoded `Message` with metadata like arrival time, file offset, and signal length [protocol/parse.go:105-111]().

### Signal Processing Data Flow
The following diagram maps the logical flow of RF data to the Go entities responsible for each stage.

**Data Transformation Pipeline**
```mermaid
graph TD
    subgraph "External Space"
        A["rtl_tcp Server"]
    end

    subgraph "Code Entity Space (main.go / protocol/)"
        B["Receiver.Run() loop"]
        C["protocol.Decoder.Decode()"]
        D["protocol.Demodulator (MagLUT)"]
        E["protocol.Decoder.Filter()"]
        F["protocol.Parser.Parse()"]
        G["protocol.FilterChain.Match()"]
        H["Encoder.Encode()"]
    end

    A -- "Raw IQ Bytes" --> B
    B -- "Sample Blocks" --> C
    C -- "Execute()" --> D
    D -- "float64 Magnitudes" --> E
    E -- "Bitstream" --> F
    F -- "protocol.Message" --> G
    G -- "Filtered Message" --> H
    H -- "Output (JSON/CSV/etc)" --> I["Stdout / File"]
```
*Sources: [main.go:138-208](), [protocol/decode.go:163-197](), [protocol/parse.go:139-151]()*

---

## Protocol Specifics

### ERT (Encoder Receiver Transmitter)
A protocol created by Itron for smart meters. It operates in the 900MHz ISM band and is the primary target of this project [README.md:5-7]().

### Supported Message Types
| Type | Description | Code Pointer |
| :--- | :--- | :--- |
| **SCM** | Standard Consumption Message. Basic total consumption. | [scm/scm.go:94-101]() |
| **SCM+** | Enhanced SCM with higher precision and longer IDs. | [main.go:45-45]() |
| **IDM** | Interval Data Message. 47 intervals of 5-minute data. | [idm/idm.go:101-119]() |
| **NetIDM** | Variant for net meters (e.g., solar production). | [main.go:41-41]() |
| **R900** | Neptune R900 protocol for water meters. | [r900/r900.go:250-260]() |
| **R900BCD** | R900 variant using Binary Coded Digits. | [main.go:43-43]() |

### BCH / CRC
Error detection and correction codes used to validate packet integrity.
*   **BCH:** Used by SCM [scm/scm.go:41-41]().
*   **CRC:** Used by IDM (CCITT) [idm/idm.go:48-48]().

### Galois Field & Reed-Solomon
Advanced error correction used specifically by the **R900** protocol. The R900 parser uses a Galois Field of order 32 (polynomial 37, generator 2) to perform Reed-Solomon syndrome calculation [r900/r900.go:67-68](), [r900/r900.go:217-217]().

### BCD (Binary Coded Decimal)
A class of binary encodings of decimal numbers where each digit is represented by a fixed number of bits. Supported via the `r900bcd` message type [README.md:63-63]().

---

## Configuration & Tooling

### PacketConfig
A struct defining the physical layer parameters for a specific protocol, including frequency, data rate, and preamble patterns [protocol/decode.go:27-42]().

### samplefile
A command-line flag (`-samplefile`) that allows the user to dump raw signal data to a file for later analysis or debugging [flags.go:37-37](), [main.go:283-288]().

### Parser Registration
`rtlamr` uses a plugin-like architecture where parsers register themselves during initialization.

**Parser Registration Flow**
```mermaid
graph LR
    subgraph "Initialization (main.go)"
        Init["Anonymous Imports"]
    end

    subgraph "Protocol Packages (scm, idm, r900)"
        Reg["init()"]
        Call["protocol.RegisterParser()"]
    end

    subgraph "Decoder Logic (protocol/parse.go)"
        Map["parsers map[string]NewParserFunc"]
    end

    Init --> Reg
    Reg --> Call
    Call --> Map
```
*Sources: [main.go:40-46](), [scm/scm.go:29-31](), [protocol/parse.go:28-39]()*

### System State Mapping
| System Term | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Input Buffer** | `Receiver.SDR` | [main.go:51-51]() |
| **Demodulator** | `protocol.MagLUT` | [protocol/decode.go:206-206]() |
| **Bit Slicer** | `protocol.Decoder.Filter` | [protocol/decode.go:229-229]() |
| **Protocol Logic** | `protocol.Parser` | [protocol/parse.go:72-76]() |
| **Output Formatter** | `main.Encoder` | [flags.go:156-158]() |

*Sources: [main.go:48-60](), [protocol/decode.go:45-63](), [flags.go:54-54]()*
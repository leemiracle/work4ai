<!-- source: DeepWiki mcp.deepwiki.com · repo merbanan/rtl_433 · page 4 Device Decoders · fetched 2026-11-16 -->

# Device Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/devices/acurite.c](src/devices/acurite.c)
- [src/devices/alecto.c](src/devices/alecto.c)
- [src/devices/ambient_weather.c](src/devices/ambient_weather.c)
- [src/devices/companion_wtr001.c](src/devices/companion_wtr001.c)
- [src/devices/directv.c](src/devices/directv.c)
- [src/devices/fineoffset.c](src/devices/fineoffset.c)
- [src/devices/fineoffset_wh1050.c](src/devices/fineoffset_wh1050.c)
- [src/devices/fineoffset_wh1080.c](src/devices/fineoffset_wh1080.c)
- [src/devices/honeywell_wdb.c](src/devices/honeywell_wdb.c)
- [src/devices/lacrosse.c](src/devices/lacrosse.c)
- [src/devices/m_bus.c](src/devices/m_bus.c)
- [src/devices/nexus.c](src/devices/nexus.c)
- [src/devices/oregon_scientific.c](src/devices/oregon_scientific.c)
- [src/devices/prologue.c](src/devices/prologue.c)
- [src/devices/rubicson.c](src/devices/rubicson.c)
- [src/devices/silvercrest.c](src/devices/silvercrest.c)
- [src/devices/solight_te44.c](src/devices/solight_te44.c)
- [src/devices/waveman.c](src/devices/waveman.c)

</details>



This document provides an overview of the device decoder system in rtl_433, which is responsible for interpreting RF signals from various wireless sensors and devices. Device decoders take the data produced by the pulse detection and bitbuffer handling stages and convert it into structured data that can be formatted for output.

For information about the signal processing pipeline before data reaches the decoders, see [Signal Processing Pipeline](#2.1). For details on how to create new device decoders, see [Extending RTL_433](#9).

## Overview of Device Decoder Architecture

Device decoders are the heart of rtl_433's signal interpretation capabilities. Each decoder is specialized for recognizing and processing data from a specific type or family of devices, and has knowledge of the unique protocol used by those devices.

```mermaid
graph TB
    subgraph "Pre-Decoder Processing"
        RF[RF Signal]
        SDR[SDR Device]
        AM[AM Demodulation]
        FM[FM Demodulation]
        PD[Pulse Detection]
        BB[Bitbuffer Creation]
    end

    subgraph "Device Decoder System"
        DR["Decoder Registry<br>(r_device array)"]
        DM["Decoder Matching<br>(find appropriate decoder)"]
        
        subgraph "Individual Decoders"
            A[Acurite Decoders]
            O[Oregon Scientific Decoders]
            F[Fine Offset Decoders]
            L[LaCrosse Decoders]
            M[M-Bus Decoders]
            X[Other Decoders...]
        end
        
        DP["Decoder Processing<br>(decode_fn callbacks)"]
        MIC["Message Integrity Check<br>(CRC, checksum, parity)"]
        VL["Value Extraction<br>(temperature, humidity, etc.)"]
    end
    
    subgraph "Post-Decoder Processing"
        DS["Data Structure Creation<br>(data_make)"]
        OF[Output Formatting]
    end
    
    RF --> SDR
    SDR --> AM
    SDR --> FM
    AM --> PD
    FM --> PD
    PD --> BB
    BB --> DM
    
    DR --> DM
    DM --> DP
    DP --> MIC
    MIC --> VL
    VL --> DS
    DS --> OF
    
    A --> DP
    O --> DP
    F --> DP
    L --> DP
    M --> DP
    X --> DP
```

Sources: [src/devices/acurite.c](). [src/devices/oregon_scientific.c](). [src/devices/fineoffset.c](). [src/devices/lacrosse.c](). [src/devices/m_bus.c](). [src/devices/ambient_weather.c]().

## Device Decoder Registration and Initialization

Each device decoder is registered with the system through a common structure called `r_device`, which defines the decoder's characteristics and capabilities.

```mermaid
classDiagram
    class r_device {
        +name: char*
        +modulation: modulation_t
        +short_width: int
        +long_width: int
        +reset_limit: int
        +gap_limit: int
        +decode_fn: function pointer
        +create_fn: function pointer
        +fields: char**
        +priority: int
    }
    
    r_device --> "1" decode_fn : uses
    
    class decode_fn {
        +int function(r_device *decoder, bitbuffer_t *bitbuffer)
    }
    
    class acurite_callback
    class oregon_scientific_v2_1_decode 
    class fineoffset_WH2_callback
    class lacrossetx_decode
    class m_bus_decode
    
    decode_fn <|-- acurite_callback
    decode_fn <|-- oregon_scientific_v2_1_decode
    decode_fn <|-- fineoffset_WH2_callback
    decode_fn <|-- lacrossetx_decode
    decode_fn <|-- m_bus_decode
```

Sources: [src/devices/acurite.c:396-448](). [src/devices/oregon_scientific.c:197-257](). [src/devices/fineoffset.c:64-150](). [src/devices/lacrosse.c:50-175](). [src/devices/m_bus.c:178-399]().

### Key Components of an r_device Structure:

- **name**: Human-readable name of the device
- **modulation**: Type of modulation used (OOK_PULSE_PWM, OOK_PULSE_PPM, etc.)
- **short_width**, **long_width**: Expected pulse widths for decoding
- **reset_limit**, **gap_limit**: Timing parameters for signal segmentation
- **decode_fn**: Function pointer to the actual decoding logic
- **fields**: List of field names that this decoder produces

## Decoder Processing Flow

When rtl_433 receives a signal, it attempts to match it against registered device decoders. Once a match is found, the signal is processed by the decoder's `decode_fn`:

```mermaid
flowchart TD
    Start["Decoder Function Start"] --> ValidateLength["Validate Message Length"]
    ValidateLength -- "Too short/long" --> ReturnError["Return DECODE_ABORT_LENGTH"]
    ValidateLength -- "Correct length" --> CheckFormat["Check Signal Format/Pattern"]
    CheckFormat -- "Wrong format" --> ReturnError2["Return DECODE_ABORT_EARLY"]
    CheckFormat -- "Correct format" --> ValidateChecksum["Validate CRC/Checksum/Parity"]
    ValidateChecksum -- "Invalid" --> ReturnError3["Return DECODE_FAIL_MIC"]
    ValidateChecksum -- "Valid" --> ExtractData["Extract Data Fields"]
    ExtractData --> SanityCheck["Perform Sanity Checks"]
    SanityCheck -- "Failed" --> ReturnError4["Return DECODE_FAIL_SANITY"]
    SanityCheck -- "Passed" --> FormatData["Format Data"]
    FormatData --> CreateDataStruct["Create data_t Structure"]
    CreateDataStruct --> OutputData["Call decoder_output_data()"]
    OutputData --> ReturnSuccess["Return 1 (Success)"]
```

Sources: [src/devices/acurite.c:142-180](). [src/devices/fineoffset.c:64-150](). [src/devices/lacrosse.c:50-175](). [src/devices/nexus.c:40-98]().

### Common Decoder Return Codes:

- **1 (or positive number)**: Successful decode, number of messages decoded
- **DECODE_ABORT_EARLY**: Signal doesn't match expected format
- **DECODE_ABORT_LENGTH**: Message length is incorrect
- **DECODE_FAIL_MIC**: Message Integrity Check failed (CRC, checksum)
- **DECODE_FAIL_SANITY**: Data fails basic sanity checks

## Major Device Families

rtl_433 supports a wide range of device families, each with their own protocol characteristics:

| Device Family | Description | Key Models | Protocol Characteristics |
|---------------|-------------|------------|--------------------------|
| Acurite | Weather sensors | 592TXR, 5n1, 6045M, Atlas | Various formats with checksum validation |
| Fine Offset | Weather stations | WH1080, WH2, WH24/65B, WH1050 | Manchester encoding, CRC-8 |
| Oregon Scientific | Weather sensors | THGR122N, WGR968, THN132N | V2.1 and V3 protocols with checksum |
| LaCrosse | Temperature/humidity sensors | TX3, TX4, TX6U, TX7U | PWM encoding with checksum |
| M-Bus | Utility meters | Various | Wireless M-Bus protocol (EN 13757-4) |
| Ambient Weather | Weather sensors | F007TH, F012TH | PPM encoding with LFSR digest |
| Nexus | Thermometers | Various | PPM encoding, simple format |
| Remote Controls | Various | Honeywell, DirecTV, Silvercrest, Waveman | Simple command encoding |

Sources: [src/devices/acurite.c:12-29](). [src/devices/oregon_scientific.c:15-51](). [src/devices/fineoffset.c:36-58](). [src/devices/m_bus.c:12-17](). [src/devices/ambient_weather.c:14-39](). [src/devices/lacrosse.c:12-42]().

## Decoder Implementation Details

### Bitbuffer Processing

Decoders work with a `bitbuffer_t` structure that contains rows of bits. Each row typically represents a single message or a repetition of the same message.

```mermaid
graph LR
    subgraph "Bitbuffer Structure"
        BR["bitbuffer_t"]
        R0["Row 0: First message"]
        R1["Row 1: Second message/repeat"]
        R2["Row 2: Third message/repeat"]
    end
    
    BR -->|contains| R0
    BR -->|contains| R1
    BR -->|contains| R2
    
    subgraph "Bit Processing"
        EP["Extract message patterns<br>from bitbuffer row"]
        BP["Convert bits to bytes"]
        VP["Validate packet structure"]
        CP["Check message integrity<br>(CRC, checksum, parity)"]
    end
    
    R0 --> EP
    EP --> BP
    BP --> VP
    VP --> CP
```

Sources: [src/devices/acurite.c:142-180](). [src/devices/fineoffset.c:78-104](). [src/devices/nexus.c:41-62](). [src/devices/rubicson.c:39-69]().

### Data Extraction

After validating the message structure and integrity, decoders extract various fields according to the device's protocol:

```mermaid
graph TD
    C["Extract Channel/ID<br>information"] --> B["Check Battery Status"]
    B --> T["Decode Temperature<br>(apply scaling & offset)"]
    T --> H["Extract Humidity<br>(if available)"]
    H --> W["Process Wind Data<br>(if available)"]
    W --> R["Process Rain Data<br>(if available)"]
    R --> O["Extract Other<br>device-specific data"]
```

Sources: [src/devices/acurite.c:514-587](). [src/devices/fineoffset.c:119-130](). [src/devices/oregon_scientific.c:242-270](). [src/devices/lacrosse.c:121-135]().

### Data Structure Creation

Decoders create a consistent data structure using the `data_make()` function:

```mermaid
graph LR
    F1["Temperature<br>Field"] --> DM["data_make()"]
    F2["Humidity<br>Field"] --> DM
    F3["Battery<br>Status"] --> DM
    F4["Device ID<br>Field"] --> DM
    F5["Channel<br>Field"] --> DM
    F6["Device-specific<br>Fields"] --> DM
    
    DM --> DS["data_t<br>Structure"]
    DS --> DOD["decoder_output_data()"]
    DOD --> JSON["JSON Output"]
    DOD --> CSV["CSV Output"]
    DOD --> MQTT["MQTT Output"]
```

Sources: [src/devices/acurite.c:570-582](). [src/devices/fineoffset.c:135-146](). [src/devices/lacrosse.c:139-158](). [src/devices/nexus.c:72-94]().

## Device Protocol Types

Devices use various encoding and modulation schemes:

| Protocol Type | Description | Examples |
|---------------|-------------|----------|
| OOK_PULSE_PWM | Pulse Width Modulation with On-Off Keying | LaCrosse TX, Fineoffset WH1080 |
| OOK_PULSE_PPM | Pulse Position Modulation with On-Off Keying | Nexus, Rubicson |
| OOK_PULSE_MANCHESTER_ZEROBIT | Manchester encoding with zero-bit reference | Ambient Weather F007TH |
| FSK_PULSE_PCM | Frequency Shift Keying with Pulse Code Modulation | DirecTV Remote, Some Fineoffset models |

Sources: [src/devices/lacrosse.c:186-196](). [src/devices/fineoffset_wh1080.c:352-363](). [src/devices/ambient_weather.c:166-174](). [src/devices/directv.c:499-507]().

## Message Integrity Checking

Most decoders implement one or more integrity checks:

| Check Type | Description | Examples |
|------------|-------------|----------|
| CRC | Cyclic Redundancy Check | Fineoffset (CRC-8), Oregon Scientific |
| Checksum | Simple sum of bytes or nibbles | Acurite, LaCrosse |
| Parity | Bit parity checks | Oregon Scientific, Ambient Weather |
| LFSR Digest | Linear Feedback Shift Register | Ambient Weather (LFSR Digest-8) |

Sources: [src/devices/fineoffset.c:104](). [src/devices/acurite.c:186-189](). [src/devices/oregon_scientific.c:152-179](). [src/devices/ambient_weather.c:50-52]().

## Common Device Decoder Patterns

### Temperature Decoding

Most temperature sensors follow similar patterns for temperature encoding:

- 10-12 bits for temperature value
- Often includes scaling factor (typically 0.1)
- May include offset (e.g., +40°C to handle negative values)
- Often in Celsius or Fahrenheit with conversion

```mermaid
graph TD
    EB["Extract temperature bits<br>from message"] --> TP["Apply temperature<br>processing"]
    TP --> O["Remove offset<br>(often +40 or +50)"]
    O --> S["Apply scaling<br>(typically × 0.1)"]
    S --> SC["Handle sign bit<br>for negative temps"]
    SC --> C["Convert to<br>desired unit"]
```

Sources: [src/devices/acurite.c:401-415](). [src/devices/fineoffset.c:119-129](). [src/devices/nexus.c:67-68](). [src/devices/lacrosse.c:138]().

### Humidity Decoding

Humidity sensors typically provide:
- 7-8 bits for humidity value
- Direct percentage value (0-100%)
- Sometimes BCD encoded

Sources: [src/devices/acurite.c:229-233](). [src/devices/fineoffset.c:132](). [src/devices/lacrosse.c:144]().

## Handling Different Device Variants

Many decoders support multiple device variants within the same family by:

1. Identifying the device subtype from the message
2. Using conditional data fields based on the subtype
3. Applying different scaling factors based on the model

For example, the Oregon Scientific decoder handles multiple sensor types (temperature, humidity, wind, rain) by checking a sensor ID field in the message and branching to appropriate decoding logic.

Sources: [src/devices/oregon_scientific.c:242-570](). [src/devices/acurite.c:137-907](). [src/devices/fineoffset.c:64-553]().

## Conclusion

The device decoder system in rtl_433 provides a flexible and extensible framework for interpreting signals from a wide variety of wireless devices. Each decoder implements device-specific knowledge of protocols and data formats, transforming raw radio signals into structured data that can be used by applications.

Understanding how these decoders work is essential for both using rtl_433 effectively and for implementing support for new devices. The modular architecture allows for independent development and testing of decoders for different device families.

---


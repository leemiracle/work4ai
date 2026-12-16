<!-- source: DeepWiki mcp.deepwiki.com · repo merbanan/rtl_433 · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conf/rtl_433.example.conf](conf/rtl_433.example.conf)
- [include/decoder.h](include/decoder.h)
- [include/rtl_433.h](include/rtl_433.h)
- [include/rtl_433_devices.h](include/rtl_433_devices.h)
- [man/man1/rtl_433.1](man/man1/rtl_433.1)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/rtl_433.c](src/rtl_433.c)

</details>



rtl_433 is a generic RF data receiver and decoder for ISM band devices, primarily focused on the 433.92 MHz, 868 MHz (SRD), 315 MHz, 345 MHz, and 915 MHz frequency ranges. Despite its name (which comes from its original purpose to use RTL2832 based DVB dongles as 433 MHz receivers), the project has evolved into a comprehensive platform supporting a wide range of radio protocols and hardware devices.

This document provides a high-level overview of the rtl_433 system, its architecture, and key capabilities. For detailed information about specific components, see the related wiki pages on [System Architecture](#2), [Device Decoders](#4), or [Output Systems](#7).

## System Purpose and Capabilities

rtl_433 serves several key purposes:

- Receiving and decoding RF signals from a wide variety of wireless devices
- Supporting multiple SDR (Software Defined Radio) hardware platforms
- Processing and analyzing signal characteristics
- Decoding device-specific protocols (275+ supported devices)
- Outputting decoded data in multiple formats for integration with other systems

### System Overview Diagram

```mermaid
flowchart TD
    subgraph "Signal Sources"
        rf["RF Signal"] --> sdr["SDR Hardware"]
        file["Recorded Files"] --> in["Input Handling"]
        sdr --> in
    end

    subgraph "Core Processing"
        in --> demod["Demodulation\n(baseband.c)"]
        demod --> pdetect["Pulse Detection\n(pulse_detect.c)"]
        pdetect --> bbuf["Bitbuffer\n(bitbuffer.c)"]
        bbuf --> decoder["Device Decoders\n(r_device)"]
        decoder --> dhandle["Data Handling\n(data.c)"]
    end

    subgraph "Output System"
        dhandle --> out["Output Formatting"]
        out --> json["JSON Output"]
        out --> csv["CSV Output"]
        out --> mqtt["MQTT Output"]
        out --> influx["InfluxDB Output"]
        out --> other["Other Outputs"]
    end
```

Sources: [src/rtl_433.c:1-21](), [README.md:1-13]()

## Hardware Support

rtl_433 works with multiple SDR platforms:

- **RTL-SDR**: Realtek RTL2832 based DVB dongles (using the rtlsdr library)
- **SoapySDR**: A hardware abstraction layer for various SDR devices, including:
  - LimeSDR (USB and mini)
  - PlutoSDR
  - HackRF One
  - SoapyRemote (network-connected SDRs)
- **rtl_tcp**: Network protocol for remotely accessing RTL-SDR devices

### Signal Flow Pipeline

```mermaid
flowchart LR
    rf["RF Signal"] --> sdr["SDR Device"]
    sdr --> iq["I/Q Samples"]
    iq --> am["AM Demodulation\n(envelope_detect)"]
    iq --> fm["FM Demodulation\n(baseband_demod_FM)"]
    am --> ook["OOK Pulse Detection\n(pulse_detect_package)"]
    fm --> fsk["FSK Pulse Detection\n(pulse_detect_fsk)"]
    ook --> bit["Bitbuffer Creation\n(bitbuffer.c)"]
    fsk --> bit
    bit --> proto["Protocol Detection\n(r_device decode)"]
    proto --> data["Data Extraction\n(data.c)"]
    data --> out["Output Formatting\n(output_*.c)"]
```

Sources: [src/rtl_433.c:400-783](), [include/rtl_433.h:13-25]()

## Core Components

The rtl_433 system comprises several key components that work together to receive, process, and decode RF signals:

### 1. Signal Acquisition

The signal acquisition component interfaces with SDR hardware or input files to obtain raw I/Q (In-phase/Quadrature) samples. This is primarily implemented through:

- **SDR Interface**: Abstract interface for different SDR hardware (`sdr.c`)
- **File Input**: Support for reading sample data from files for offline analysis

### 2. Signal Processing

Signal processing transforms raw I/Q samples into digital pulses that can be decoded:

- **Baseband Processing**: Demodulation of AM or FM signals (`baseband.c`)
- **Pulse Detection**: Detection of digital pulses in the demodulated signal (`pulse_detect.c`, `pulse_detect_fsk.c`)
- **Pulse Analysis**: Optional analysis of pulse characteristics for debugging (`pulse_analyzer.c`)

### 3. Device Decoders

The system includes a large collection of protocol-specific decoders:

- **Decoder Framework**: Framework for implementing device-specific decoders (`r_device` structure)
- **Device Decoders**: Over 275 device-specific decoders for various RF devices
- **Flexible Decoder**: Generic configurable decoder for simple protocols (`flex.c`)

### 4. Output System

The output system formats and delivers decoded data:

- **Output Formatting**: Converts decoded data into different formats
- **Output Destinations**: Sends data to files, network services, or other systems

## Device Decoder Architecture

```mermaid
classDiagram
    class r_device {
        +char* name
        +unsigned protocol_num
        +unsigned modulation
        +float short_width
        +float long_width
        +float reset_limit
        +float gap_limit
        +int(*decode)(r_device*, bitbuffer_t*)
        +output_fn_t output_fn
        +void* output_ctx
    }

    class bitbuffer_t {
        +uint8_t bb[BITBUF_ROWS][BITBUF_COLS]
        +uint16_t bits_per_row[BITBUF_ROWS]
        +unsigned num_rows
        +add_bit()
        +add_row()
        +extract_bytes()
    }

    class data_t {
        +data_data_type_t data_type
        +datalist_t* elements
        +add_data()
        +add_double()
        +add_int()
        +add_string()
    }

    r_device --> bitbuffer_t: decodes
    r_device --> data_t: produces
```

Sources: [include/rtl_433_devices.h:1-294](), [src/CMakeLists.txt:46-288]()

## Configuration and Usage

rtl_433 can be configured through command-line options or a configuration file (`rtl_433.conf`). The key configuration areas include:

### Input Configuration

- SDR device selection and parameters
- Frequency selection (single or multiple with hopping)
- Sample rate configuration
- Gain settings

### Processing Configuration

- Enabling/disabling specific device decoders
- Pulse detection sensitivity and method
- Signal analysis options

### Output Configuration

- Output format selection (JSON, CSV, KV, MQTT, etc.)
- Output destinations (stdout, files, network services)
- Metadata inclusion (time, signal levels, etc.)

### Common Usage Examples

| Command | Description |
|---------|-------------|
| `rtl_433` | Default receive mode at 433.92 MHz |
| `rtl_433 -f 868M -s 1024k` | Listen at 868 MHz with 1024k sample rate |
| `rtl_433 -R 1 -R 8 -R 43` | Enable only specific device decoders |
| `rtl_433 -F json -M utc` | Output JSON format with UTC timestamps |
| `rtl_433 -r recorded_file.cu8` | Analyze a previously recorded signal file |

Sources: [README.md:35-570](), [conf/rtl_433.example.conf:1-190]()

## Integration Capabilities

rtl_433 is designed to integrate with other systems through its flexible output options:

- **MQTT**: Publishing decoded data to MQTT brokers for home automation systems
- **InfluxDB**: Direct writing to InfluxDB for data storage and visualization
- **HTTP Server**: Built-in web server for API access and browser-based UI
- **File Output**: Writing decoded data to files in various formats
- **Custom Integrations**: Through the standard output formats (JSON, CSV, etc.)

The system's modular design makes it suitable for various applications, from home automation and weather monitoring to security systems and energy monitoring.

Sources: [README.md:180-213](), [src/rtl_433.c:277-310]()

## Summary

rtl_433 is a powerful and flexible system for receiving and decoding RF signals from a wide variety of devices. Its modular architecture and extensive device support make it a valuable tool for hobbyists, researchers, and professionals working with wireless devices. The system continues to evolve with new device support and features being added regularly.

---


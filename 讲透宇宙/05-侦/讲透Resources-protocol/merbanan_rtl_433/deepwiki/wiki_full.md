# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conf/rtl_433.example.conf](conf/rtl_433.example.conf)
- [include/data.h](include/data.h)
- [include/decoder.h](include/decoder.h)
- [include/r_api.h](include/r_api.h)
- [include/rtl_433.h](include/rtl_433.h)
- [include/rtl_433_devices.h](include/rtl_433_devices.h)
- [man/man1/rtl_433.1](man/man1/rtl_433.1)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/data.c](src/data.c)
- [src/data_tag.c](src/data_tag.c)
- [src/r_api.c](src/r_api.c)
- [src/rtl_433.c](src/rtl_433.c)
- [tests/data-test.c](tests/data-test.c)

</details>



This document provides a comprehensive overview of the rtl_433 system architecture, explaining the main components and their interactions. For information about specific device protocols, see [Device Decoders](#4), and for details on configuration options, see [Configuration System](#2.2).

## Core System Architecture

rtl_433 is a versatile RF (Radio Frequency) signal receiver and decoder, primarily targeting devices operating in the 433.92 MHz ISM band, but also supporting 315 MHz, 868 MHz, and other frequencies. The system captures RF signals via SDR (Software Defined Radio) hardware, processes them through a signal processing pipeline, decodes device-specific protocols, and outputs the decoded data in various formats.

```mermaid
graph TD
    subgraph "Signal Acquisition"
        sdr["SDR Interface (sdr.c)"]
        rtlsdr["RTL-SDR Device"]
        soapysdr["SoapySDR Device"]
        rtl_tcp["RTL_TCP Connection"]
        file["Input File"]
    end
    
    subgraph "Signal Processing"
        baseband["Baseband Processing (baseband.c)"]
        pulse_detect["Pulse Detection (pulse_detect.c)"]
        pulse_detect_fsk["FSK Pulse Detection (pulse_detect_fsk.c)"]
        pulse_data["Pulse Data (pulse_data.c)"]
    end
    
    subgraph "Protocol Decoding"
        r_devs["Device Decoders (r_device[])"]
        bitbuffer["Bit Buffer Handling (bitbuffer.c)"]
        decoder_util["Decoder Utilities (decoder_util.c)"]
    end
    
    subgraph "Data Management"
        data["Data Structures (data.c)"]
        data_tag["Data Tags (data_tag.c)"]
    end
    
    subgraph "Output System"
        output_handler["Output Handler"]
        json["JSON Output"]
        csv["CSV Output"]
        kv["Key-Value Output"]
        mqtt["MQTT Output"]
        influx["InfluxDB Output"]
        http["HTTP Server"]
    end
    
    rtlsdr --> sdr
    soapysdr --> sdr
    rtl_tcp --> sdr
    file --> sdr
    
    sdr --> baseband
    baseband --> pulse_detect
    baseband --> pulse_detect_fsk
    pulse_detect --> pulse_data
    pulse_detect_fsk --> pulse_data
    
    pulse_data --> r_devs
    r_devs --> bitbuffer
    r_devs --> decoder_util
    r_devs --> data
    
    data --> data_tag
    data --> output_handler
    
    output_handler --> json
    output_handler --> csv
    output_handler --> kv
    output_handler --> mqtt
    output_handler --> influx
    output_handler --> http
    
    subgraph "Configuration & Control"
        r_cfg["Configuration (r_cfg_t)"]
        optparse["Options Parsing (optparse.c)"]
        confparse["Config File Parsing (confparse.c)"]
    end
    
    optparse --> r_cfg
    confparse --> r_cfg
    r_cfg --> sdr
    r_cfg --> baseband
    r_cfg --> r_devs
    r_cfg --> output_handler
```

Sources: [src/rtl_433.c](), [include/rtl_433.h](), [src/r_api.c](), [src/CMakeLists.txt]()

## Main Application Structure

The central structure in rtl_433 is `r_cfg_t`, defined in rtl_433.h, which manages all runtime configuration and state:

```mermaid
classDiagram
    class r_cfg_t {
        +device_mode_t dev_mode
        +device_state_t dev_state
        +char *dev_query
        +char *gain_str
        +char *settings_str
        +int ppm_error
        +uint32_t out_block_size
        +uint32_t frequency[MAX_FREQS]
        +uint32_t center_frequency
        +int fsk_pulse_detect_mode
        +uint32_t samp_rate
        +struct sdr_dev *dev
        +struct dm_state *demod
        +struct r_device *devices
        +uint16_t num_r_devices
        +list_t data_tags
        +list_t output_handler
        +list_t raw_handler
    }

    class dm_state {
        +pulse_data_t pulse_data
        +pulse_data_t fsk_pulse_data
        +pulse_detect_t *pulse_detect
        +struct pulse_FSK_state *fsk_pulse_state
        +list_t r_devs
        +list_t dumper
        +struct am_analyze *am_analyze
    }

    class r_device {
        +char *name
        +unsigned protocol_num
        +int enabled
        +int disabled
        +int(*decode_fn)(r_device*, bitbuffer_t*)
        +unsigned fields
        +char const *const *fields_spec
        +void *decode_ctx
        +void(*output_fn)(r_device*, data_t*)
    }

    r_cfg_t --> dm_state : demod
    r_cfg_t --> r_device : devices
    dm_state --> "r_device*" : r_devs
```

Sources: [include/rtl_433.h:60-134](), [src/rtl_433.c]()

## Signal Processing Pipeline

The signal processing pipeline handles the journey from raw RF signals to device-specific data:

```mermaid
flowchart LR
    RF["RF Signal"] --> SDR["sdr_dev_t\nsdr.c"]
    SDR --> IQ["I/Q Samples"]
    
    subgraph "Demodulation (baseband.c)"
        IQ --> AM["AM Demodulation\nenvelope_detect()"]
        IQ --> FM["FM Demodulation\nbaseband_demod_FM()"]
    end
    
    subgraph "Pulse Detection"
        AM --> OOK["OOK Pulse Detection\npulse_detect_package()"]
        FM --> FSK["FSK Pulse Detection\npulse_detect_package()"]
    end
    
    OOK --> PULSE["pulse_data_t"]
    FSK --> PULSE
    
    PULSE --> DECODER["Device-specific Decode\nr_device->decode_fn()"]
    DECODER --> DATA["data_t\ndata.c"]
    DATA --> OUTPUT["data_output_t\nOutput Formatters"]
```

Sources: [src/rtl_433.c:400-517](), [src/baseband.c](), [src/pulse_detect.c](), [src/pulse_detect_fsk.c]()

## Data Flow

Data flows through the system in the following sequence:

```mermaid
sequenceDiagram
    participant SDR as "SDR Interface (sdr_callback)"
    participant Demod as "Demodulation (baseband_*.c)"
    participant PulseDetect as "Pulse Detection (pulse_detect.c)"
    participant Decoder as "Protocol Decoder (r_device->decode_fn)"
    participant Data as "Data Handling (data.c)"
    participant Output as "Output System (data_output_*.c)"
    
    SDR->>Demod: I/Q Samples
    Demod->>PulseDetect: Demodulated Signal
    PulseDetect->>Decoder: Pulse Data
    Decoder->>Data: Decoded Values (data_make())
    Data->>Output: Structured Data
    Output->>Output: Format & Output
```

Sources: [src/rtl_433.c:400-783](), [src/data.c:159-325]()

## Device Decoder Architecture

The device decoder framework is built around the `r_device` structure, which defines everything needed to recognize and parse a specific protocol:

```mermaid
graph TD
    subgraph "Decoder Registration"
        register["register_protocol()"]
        r_devices["r_devices[] array"]
        config["r_cfg->demod->r_devs"]
    end
    
    subgraph "Pulse Processing"
        pulse_data["pulse_data_t"]
        run_ook["run_ook_demods()"]
        run_fsk["run_fsk_demods()"]
    end
    
    subgraph "Device Decoder"
        decode_fn["r_device->decode_fn()"]
        bitbuffer["bitbuffer_t"]
        data_make["data_make()"]
    end
    
    subgraph "Output Processing"
        output_fn["r_device->output_fn()"]
        data_acquired["data_acquired_handler()"]
        event_occurred["event_occurred_handler()"]
    end
    
    register --> r_devices
    register --> config
    
    pulse_data --> run_ook
    pulse_data --> run_fsk
    
    run_ook --> decode_fn
    run_fsk --> decode_fn
    
    decode_fn --> bitbuffer
    decode_fn --> data_make
    
    data_make --> output_fn
    output_fn --> data_acquired
    data_acquired --> event_occurred
    event_occurred --> "Output Handlers"
```

Sources: [src/r_api.c:265-323](), [src/rtl_433.c:541-604](), [include/rtl_433_devices.h]()

## Data Handling System

The data handling system forms the heart of rtl_433's output architecture, providing a flexible structure for representing decoded device data:

```mermaid
classDiagram
    class data_t {
        +struct data *next
        +char *key
        +char *pretty_key
        +char *format
        +data_value_t value
        +data_type_t type
        +unsigned retain
    }
    
    class data_array_t {
        +int num_values
        +data_type_t type
        +void *values
    }
    
    class data_output_t {
        +void(*print_data)()
        +void(*print_array)()
        +void(*print_string)()
        +void(*print_double)()
        +void(*print_int)()
        +void(*output_start)()
        +void(*output_print)()
        +void(*output_free)()
    }
    
    data_t *-- data_t : linked list
    data_t o-- data_array_t : DATA_ARRAY type
    data_t o-- data_t : DATA_DATA type
    data_output_t ..> data_t : processes
```

Sources: [include/data.h:45-78](), [src/data.c]()

## Output System

The output system employs a plugin architecture where different formatters implement the `data_output_t` interface:

```mermaid
graph TD
    subgraph "Output Interface"
        data_output["data_output_t"]
        print_data["print_data()"]
        print_array["print_array()"]
        print_string["print_string()"]
        print_double["print_double()"]
        print_int["print_int()"]
        output_print["output_print()"]
    end
    
    subgraph "Output Implementations"
        json["JSON (output_json.c)"]
        csv["CSV (output_csv.c)"]
        kv["Key-Value (output_kv.c)"]
        mqtt["MQTT (output_mqtt.c)"]
        influx["InfluxDB (output_influx.c)"]
        trigger["Trigger (output_trigger.c)"]
        rtl_tcp["RTL_TCP (output_rtltcp.c)"]
        http["HTTP (http_server.c)"]
    end
    
    data_output --> print_data
    data_output --> print_array
    data_output --> print_string
    data_output --> print_double
    data_output --> print_int
    data_output --> output_print
    
    data_output --> json
    data_output --> csv
    data_output --> kv
    data_output --> mqtt
    data_output --> influx
    data_output --> trigger
    data_output --> rtl_tcp
    data_output --> http
```

Sources: [src/r_api.c:74-109](), [src/data.c:395-419]()

## Application Initialization and Main Loop

The rtl_433 application follows a structured initialization and main processing loop:

```mermaid
flowchart TD
    Main["main()"] --> ParseArgs["Parse Command Line Args"]
    ParseArgs --> SetupConfig["Set Up r_cfg_t"]
    SetupConfig --> RegisterDecoders["Register Device Decoders"]
    RegisterDecoders --> SetupOutputs["Set Up Output Handlers"]
    SetupOutputs --> OpenSDR["Open SDR Device"]
    OpenSDR --> ReadSamples{"Read Input Source"}
    ReadSamples -->|"File"| ReadFile["Read From File"]
    ReadSamples -->|"SDR"| StartAsync["Start Async Reading"]
    
    StartAsync --> SDRCallback["sdr_callback()"]
    ReadFile --> ProcessBlock["Process IQ Block"]
    
    SDRCallback --> DemodAM["Demodulate AM"]
    DemodAM --> PulseDetect["Detect Pulses"]
    PulseDetect --> RunDecoders["Run Device Decoders"]
    RunDecoders --> OutputData["Output Decoded Data"]
    OutputData --> CheckFreq["Check Frequency Hop"]
    CheckFreq --> SDRCallback
```

Sources: [src/rtl_433.c:2000-2753](), [src/rtl_433.c:400-783]()

## Integration and Extension Points

The rtl_433 system provides several integration and extension points:

1. **Device Decoders**: New protocols can be added by implementing new `r_device` instances
2. **Output Formats**: New output formats can be created by implementing the `data_output_t` interface
3. **Flexible Decoder**: Runtime protocol definition without C code using the `-X` option
4. **External Integration**: HTTP API, MQTT, and other output formats enable integration with home automation systems

```mermaid
graph TD
    rtl_433["rtl_433 Core"] --> NewDevice["New Device Decoders"]
    rtl_433 --> NewOutput["New Output Formats"]
    rtl_433 --> FlexDecoder["Flexible Decoder (-X)"]
    rtl_433 --> APIServer["HTTP API Server"]
    rtl_433 --> MQTTBroker["MQTT Broker"]
    rtl_433 --> HomeAssistant["Home Assistant"]
    rtl_433 --> InfluxDB["InfluxDB Monitoring"]
    
    MQTTBroker --> HomeAssistant
    InfluxDB --> Grafana["Grafana Dashboards"]
```

Sources: [src/r_api.c:265-323](), [conf/rtl_433.example.conf]()

## Configuration System

The configuration system provides flexible control through both configuration files and command-line arguments:

| Configuration Method | Description | Implementation |
|----------------------|-------------|----------------|
| Configuration Files | Load settings from rtl_433.conf | confparse.c |
| Command-line Options | Override settings via command line | optparse.c |
| Environment Variables | Configure settings via environment | r_api.c |
| Runtime API | Modify settings via HTTP API | http_server.c |

Sources: [conf/rtl_433.example.conf](), [src/rtl_433.c:127-198]()

## Memory Management

rtl_433 manages memory carefully, particularly for the signal processing components and data structures:

```mermaid
graph TD
    subgraph "Signal Processing Buffers"
        iq_buf["I/Q Sample Buffer"]
        am_buf["AM Demodulation Buffer"]
        fm_buf["FM Demodulation Buffer"]
        temp_buf["Temporary Working Buffer"]
    end
    
    subgraph "Data Structures"
        data_alloc["data_make() - Allocate Data"]
        data_free["data_free() - Release Data"]
        array_alloc["data_array() - Allocate Arrays"]
        array_free["data_array_free() - Release Arrays"]
    end
    
    subgraph "Memory Management"
        malloc["malloc() / calloc()"]
        free["free()"]
        retain["data_retain() - Reference Counting"]
    end
    
    iq_buf --> malloc
    am_buf --> malloc
    fm_buf --> malloc
    temp_buf --> malloc
    
    data_alloc --> malloc
    array_alloc --> malloc
    
    data_free --> free
    array_free --> free
    
    data_alloc --> retain
    data_free --> retain
```

Sources: [src/data.c:119-389](), [src/rtl_433.c:400-783]()

In summary, rtl_433 employs a well-designed modular architecture that separates concerns between signal acquisition, processing, decoding, and output. This architecture allows for straightforward extension with new device protocols and output formats, making rtl_433 a versatile tool for RF signal analysis and integration with other systems.

---

# Page: Signal Processing Pipeline

# Signal Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/baseband.h](include/baseband.h)
- [include/bitbuffer.h](include/bitbuffer.h)
- [include/pulse_detect.h](include/pulse_detect.h)
- [include/pulse_detect_fsk.h](include/pulse_detect_fsk.h)
- [include/r_private.h](include/r_private.h)
- [src/baseband.c](src/baseband.c)
- [src/bitbuffer.c](src/bitbuffer.c)
- [src/devices/honeywell_cm921.c](src/devices/honeywell_cm921.c)
- [src/devices/tpms_abarth124.c](src/devices/tpms_abarth124.c)
- [src/pulse_detect.c](src/pulse_detect.c)
- [src/pulse_detect_fsk.c](src/pulse_detect_fsk.c)
- [tests/baseband-test.c](tests/baseband-test.c)

</details>



The Signal Processing Pipeline in rtl_433 describes the end-to-end processing of radio frequency (RF) signals, from their reception as raw samples to their transformation into structured data outputs. This page details each stage of the pipeline and explains how signals are processed, detected, decoded, and interpreted by the rtl_433 system.

For information about the device-specific decoders that interpret the processed data, see [Device Decoders](#4).

## Pipeline Overview

The rtl_433 signal processing pipeline transforms RF signals captured by SDR devices into structured data through a series of processing stages. The pipeline handles both Amplitude Modulation (AM) and Frequency Modulation (FM) signals, with corresponding paths for On-Off Keying (OOK) and Frequency Shift Keying (FSK) modulation schemes.

```mermaid
flowchart LR
    RF["RF Signal"] --> SDR["SDR Device"]
    SDR --> IQ["I/Q Samples"]
    IQ --> AM["Baseband AM Detection"]
    IQ --> FM["Baseband FM Demodulation"]
    AM --> OOK["OOK Pulse Detection"]
    FM --> FSK["FSK Pulse Detection"]
    OOK --> BB["Bitbuffer Construction"]
    FSK --> BB
    BB --> PD["Protocol Detection"]
    PD --> DE["Data Extraction"]
    DE --> OF["Output Formatting"]
    OF --> JSON["JSON"]
    OF --> CSV["CSV"]
    OF --> MQTT["MQTT"]
    OF --> INFLUX["InfluxDB"]
    OF --> OTHER["Other Formats"]
```

Sources: [src/baseband.c](), [src/pulse_detect.c](), [src/bitbuffer.c]()

## Baseband Processing

Baseband processing is the first stage of signal processing after I/Q samples are received from the SDR device. This stage converts the complex I/Q samples into a form suitable for pulse detection.

### AM Detection

For OOK modulation, the envelope (magnitude) of the signal needs to be detected. rtl_433 provides several methods:

1. **Standard Envelope Detection**: Uses a lookup table for fast computation
   ```c
   float envelope_detect(uint8_t const *iq_buf, uint16_t *y_buf, uint32_t len)
   ```

2. **Magnitude Estimation**: A faster approximation of signal magnitude
   ```c
   float magnitude_est_cu8(uint8_t const *iq_buf, uint16_t *y_buf, uint32_t len)
   ```

3. **True Magnitude**: More accurate but computationally expensive
   ```c
   float magnitude_true_cu8(uint8_t const *iq_buf, uint16_t *y_buf, uint32_t len)
   ```

These functions convert I/Q samples to amplitude values, which are then processed by the OOK pulse detector.

### FM Demodulation

For FSK modulation, the frequency deviation of the signal needs to be detected:

```c
void baseband_demod_FM(uint8_t const *x_buf, int16_t *y_buf, unsigned long num_samples, 
                        uint32_t samp_rate, float low_pass, demodfm_state_t *state)
```

This function calculates the instantaneous frequency of each sample using the `atan2_int16` function:

```mermaid
flowchart LR
    IQ["I/Q Samples"] --> PD["Phase Difference\nCalculation"]
    PD --> AT["Arctangent\nCalculation"]
    AT --> LP["Low-pass\nFiltering"]
    LP --> FO["FM Output"]
```

### Low-pass Filtering

Both AM and FM signals can be low-pass filtered to reduce noise:

```c
void baseband_low_pass_filter(uint16_t const *x_buf, int16_t *y_buf, uint32_t len, 
                             filter_state_t *state)
```

Sources: [src/baseband.c:36-47](), [src/baseband.c:65-79](), [src/baseband.c:82-93](), [src/baseband.c:141-165](), [src/baseband.c:201-263]()

## Pulse Detection

The pulse detection stage identifies pulses in the baseband signal and converts them into a sequence of pulse widths and gap widths.

### OOK Pulse Detection

OOK pulse detection works with the envelope of AM signals. It uses an adaptive threshold to distinguish between high (pulse) and low (gap) signal levels.

```mermaid
stateDiagram-v2
    state "OOK State Machine" as OOK {
        IDLE --> PULSE: Signal > Threshold
        PULSE --> GAP_START: Signal < Threshold
        GAP_START --> PULSE: Signal > Threshold\n(Spurious gap)
        GAP_START --> GAP: Gap duration > Min samples
        GAP --> PULSE: Signal > Threshold\n(New pulse)
        GAP --> IDLE: Max gap ratio exceeded\nor End Of Package
        PULSE --> IDLE: Max pulses exceeded
    }
```

The OOK pulse detector has the following key features:
- Adaptive level estimation for noise and signal
- Hysteresis to prevent rapid toggling
- Spurious pulse suppression
- End-of-package detection based on maximum gap ratio

The main function is:
```c
int pulse_detect_package(pulse_detect_t *pulse_detect, int16_t const *envelope_data, 
                         int16_t const *fm_data, int len, uint32_t samp_rate, 
                         uint64_t sample_offset, pulse_data_t *pulses, 
                         pulse_data_t *fsk_pulses, unsigned fpdm)
```

### FSK Pulse Detection

FSK pulse detection works with the demodulated FM signal. It identifies transitions between two frequency levels (F1 and F2).

Two methods are available:
1. **Classic Method**: Uses adaptive frequency estimation
   ```c
   void pulse_detect_fsk_classic(pulse_detect_fsk_t *s, int16_t fm_n, pulse_data_t *fsk_pulses)
   ```

2. **Min/Max Method**: Uses min/max tracking for frequency levels
   ```c
   void pulse_detect_fsk_minmax(pulse_detect_fsk_t *s, int16_t fm_n, pulse_data_t *fsk_pulses)
   ```

The FSK pulse detector maintains estimates of the two frequencies and transitions between states when the current frequency is closer to the other frequency estimate.

Sources: [src/pulse_detect.c:186-393](), [src/pulse_detect_fsk.c:34-141](), [src/pulse_detect_fsk.c:158-221]()

## Bitbuffer Handling

The bitbuffer stage converts sequences of pulses and gaps into binary data that can be analyzed by protocol decoders.

### Bitbuffer Structure

The bitbuffer is a two-dimensional buffer that stores bits organized in rows:

```mermaid
classDiagram
    class bitbuffer_t {
        +uint16_t num_rows
        +uint16_t free_row
        +uint16_t bits_per_row[BITBUF_ROWS]
        +uint16_t syncs_before_row[BITBUF_ROWS]
        +bitarray_t bb
        +bitbuffer_clear()
        +bitbuffer_add_bit()
        +bitbuffer_add_row()
        +bitbuffer_extract_bytes()
        +bitbuffer_search()
        +bitbuffer_manchester_decode()
    }
```

Each row in the bitbuffer represents a separate message or a part of a message. The bits are packed into bytes for efficient storage.

### Bit Manipulation Functions

The bitbuffer module provides various functions for manipulating and analyzing bits:

1. **Basic Operations**:
   - `bitbuffer_add_bit()`: Add a single bit to the current row
   - `bitbuffer_add_row()`: Start a new row
   - `bitbuffer_clear()`: Clear the entire buffer

2. **Encoding/Decoding**:
   - `bitbuffer_manchester_decode()`: Decode Manchester-encoded data
   - `bitbuffer_nrzs_decode()`: Decode Non-Return-to-Zero Space data
   - `bitbuffer_nrzm_decode()`: Decode Non-Return-to-Zero Mark data

3. **Analysis**:
   - `bitbuffer_search()`: Search for a bit pattern
   - `bitbuffer_compare_rows()`: Compare rows for similarity
   - `bitbuffer_find_repeated_row()`: Find repeated patterns

4. **Data Extraction**:
   - `bitbuffer_extract_bytes()`: Extract bytes from potentially unaligned bit positions

Sources: [include/bitbuffer.h:33-39](), [src/bitbuffer.c:17-57](), [src/bitbuffer.c:248-271](), [src/bitbuffer.c:147-185](), [src/bitbuffer.c:222-246](), [src/bitbuffer.c:187-213]()

## Protocol Decoding

The protocol decoding stage interprets the bits in the bitbuffer according to specific device protocols. Each device type has its own decoder function.

### Decoder Operation Flow

```mermaid
flowchart TD
    BB["Bitbuffer Data"] --> PS["Protocol Search/Matching"]
    PS --> FP["Frame Parsing"]
    FP --> FI["Field Interpretation"]
    FI --> DO["Data Output Creation"]
```

Protocol decoders typically perform these operations:
1. Search for preamble or sync patterns
2. Parse the frame structure
3. Extract and interpret fields (ID, temperature, humidity, etc.)
4. Validate checksums
5. Create data output

### Example Decoder

The Honeywell CM921 decoder provides a good example of the protocol decoding stage:

```c
static int honeywell_cm921_decode(r_device *decoder, bitbuffer_t *bitbuffer)
```

This decoder:
1. Searches for a preamble pattern
2. Decodes Manchester-encoded data
3. Parses message fields
4. Validates checksums
5. Creates structured data output

Sources: [src/devices/honeywell_cm921.c:160-443](), [src/devices/tpms_abarth124.c:39-102]()

## Data Flow Between Pipeline Stages

The following diagram illustrates how data flows between the different stages of the signal processing pipeline:

```mermaid
classDiagram
    class sdr_dev_t {
        +Produces I/Q samples
    }
    
    class baseband {
        +envelope_detect()
        +baseband_demod_FM()
        +baseband_low_pass_filter()
        +Produces amplitude or frequency data
    }
    
    class pulse_detect_t {
        +pulse_detect_package()
        +Produces pulse_data_t structures
    }
    
    class pulse_data_t {
        +num_pulses
        +pulse[]
        +gap[]
        +Stores pulse and gap widths
    }
    
    class bitbuffer_t {
        +bb[ROWS][COLS]
        +bits_per_row[]
        +Stores binary data
    }
    
    class r_device {
        +decode_fn()
        +Interprets binary data
        +Produces structured output
    }
    
    sdr_dev_t --> baseband: I/Q samples
    baseband --> pulse_detect_t: AM/FM signal
    pulse_detect_t --> pulse_data_t: Creates
    pulse_data_t --> bitbuffer_t: Converted to bits
    bitbuffer_t --> r_device: Analyzed by
    r_device --> data_t: Creates
```

Sources: [include/r_private.h:19-62]()

## Performance Considerations

The signal processing pipeline is designed with performance in mind, as it needs to process large volumes of data in real-time. Key performance optimizations include:

1. **Lookup Tables**: For envelope detection and other calculations
2. **Fixed-point Arithmetic**: Used in several processing functions
3. **Buffer Reuse**: Union of buffers in the dm_state structure
4. **Adaptive Processing**: Level estimation adapts to signal conditions

Sources: [src/baseband.c:22-32](), [src/baseband.c:96-135](), [include/r_private.h:31-37]()

## Overall Signal Path

To summarize the entire signal processing pipeline:

| Stage | Input | Output | Key Functions |
|-------|-------|--------|--------------|
| Signal Acquisition | RF signal | I/Q samples | SDR device drivers |
| Baseband Processing | I/Q samples | AM/FM signal | `envelope_detect()`, `baseband_demod_FM()` |
| Pulse Detection | AM/FM signal | Pulse/gap data | `pulse_detect_package()` |
| Bit Construction | Pulse/gap data | Binary data | `bitbuffer_add_bit()` |
| Protocol Decoding | Binary data | Structured data | Device-specific decode functions |
| Output Formatting | Structured data | JSON, CSV, etc. | Output formatter functions |

The pipeline processes signals sample by sample, allowing for real-time operation even on embedded systems with limited resources.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conf/CMakeLists.txt](conf/CMakeLists.txt)
- [conf/rtl_433.example.conf](conf/rtl_433.example.conf)
- [include/CMakeLists.txt](include/CMakeLists.txt)
- [include/decoder.h](include/decoder.h)
- [include/rtl_433.h](include/rtl_433.h)
- [include/rtl_433_devices.h](include/rtl_433_devices.h)
- [man/man1/rtl_433.1](man/man1/rtl_433.1)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/rtl_433.c](src/rtl_433.c)

</details>



The rtl_433 Configuration System provides a flexible and hierarchical mechanism for configuring all aspects of the application's behavior. This page describes the structure of the configuration system, how configuration options are loaded and processed, and the relationships between command line arguments, configuration files, and internal settings.

## Configuration Sources and Loading Sequence

rtl_433 uses multiple sources for configuration settings, with a well-defined loading sequence that determines which settings take precedence.

```mermaid
flowchart TD
    A["Default Values (Hardcoded)"] --> D["Final Configuration (r_cfg_t)"]
    B["Configuration Files"] --> D
    C["Command Line Arguments"] --> D
    
    subgraph "Configuration Files"
        B1["./rtl_433.conf<br>(Current Working Directory)"]
        B2["$HOME/.config/rtl_433/rtl_433.conf<br>(XDG_CONFIG_HOME)"]
        B3["/usr/local/etc/rtl_433/rtl_433.conf<br>(SYSCONFDIR)"]
        B4["Additional files specified with -c"]
    end
    
    B1 --> B
    B2 --> B
    B3 --> B
    B4 --> B
```

1. **Default Values**: The application starts with hardcoded default values for all settings.
2. **Configuration Files**: The system searches for a `rtl_433.conf` file in multiple locations in the order listed above, and applies settings from the first file found.
3. **Additional Config Files**: Any configuration files specified with the `-c` option are processed in order.
4. **Command Line Arguments**: Finally, any settings provided on the command line are applied, overriding previous values.

Each configuration source can override settings from previous sources, with command line arguments having the highest precedence.

Sources: [src/rtl_433.c:135-146](), [README.md:40-41]()

## Configuration Storage

All configuration settings are stored in the `r_cfg_t` structure, which is passed to various components of the system that need access to configuration options.

```mermaid
classDiagram
    class r_cfg_t {
        +device_mode_t dev_mode
        +device_state_t dev_state
        +char* dev_query
        +char* gain_str
        +int ppm_error
        +uint32_t frequency[MAX_FREQS]
        +int frequency_index
        +uint32_t samp_rate
        +int verbosity
        +conversion_mode_t conversion_mode
        +int report_meta
        +int report_time_hires
        +struct r_device* devices
        +uint16_t num_r_devices
        +list_t output_handler
        +struct dm_state* demod
        +...many more fields
    }
    
    class dm_state {
        +pulse_detect_t* pulse_detect
        +pulse_data_t pulse_data
        +pulse_data_t fsk_pulse_data
        +...other fields
    }
    
    r_cfg_t --o "1" dm_state: demod
    r_cfg_t --o "*" r_device: devices

    class device_mode_t {
        <<enumeration>>
        DEVICE_MODE_QUIT
        DEVICE_MODE_RESTART
        DEVICE_MODE_PAUSE
        DEVICE_MODE_MANUAL
    }

    class conversion_mode_t {
        <<enumeration>>
        CONVERT_NATIVE
        CONVERT_SI
        CONVERT_CUSTOMARY
    }
    
    r_cfg_t --> device_mode_t
    r_cfg_t --> conversion_mode_t
```

The `r_cfg_t` structure contains fields for all types of configuration options, including device settings, input/output parameters, processing options, and more. This central structure ensures that all components of the application have consistent access to the same configuration settings.

Sources: [include/rtl_433.h:60-134]()

## Configuration File Format

Configuration files use a simple key-value format. Each valid line contains a keyword followed by an argument to the end of the line.

Example configuration file entry:
```
frequency 433.92M
verbose
pulse_detect autolevel
```

Key rules for configuration files:
- Lines starting with `#` are comments
- Empty lines are ignored
- Whitespace around keywords is ignored
- Boolean options can be specified as true/false, yes/no, on/off, enable/disable, or 1/0
- Options are applied in the order specified, overwriting previous values
- Configuration files can be nested using the `config_file` option

Sources: [conf/rtl_433.example.conf:1-9]()

## Configuration Options Mapping

There's a direct mapping between command line options, configuration file keys, and fields in the `r_cfg_t` structure.

```mermaid
flowchart LR
    subgraph "Command Line Options"
        A1["-v"]
        A2["-f <frequency>"]
        A3["-s <sample rate>"]
        A4["-g <gain>"]
        A5["-C native|si|customary"]
    end
    
    subgraph "Configuration File Keys"
        B1["verbose"]
        B2["frequency <value>"]
        B3["sample_rate <value>"]
        B4["gain <value>"]
        B5["convert native|si|customary"]
    end
    
    subgraph "r_cfg_t Fields"
        C1["verbosity"]
        C2["frequency[MAX_FREQS]"]
        C3["samp_rate"]
        C4["gain_str"]
        C5["conversion_mode"]
    end
    
    A1 -- "Increases" --> C1
    B1 -- "Sets" --> C1
    A2 -- "Sets" --> C2
    B2 -- "Sets" --> C2
    A3 -- "Sets" --> C3
    B3 -- "Sets" --> C3
    A4 -- "Sets" --> C4
    B4 -- "Sets" --> C4
    A5 -- "Sets" --> C5
    B5 -- "Sets" --> C5
```

This consistent mapping allows users to configure rtl_433 using either command line arguments or configuration files, depending on their preference and needs.

Sources: [src/rtl_433.c:132-196](), [conf/rtl_433.example.conf:20-76]()

## Categories of Configuration Options

The configuration options are organized into several categories:

### General Options

| Option | CLI Flag | Config Key | Description |
|--------|----------|------------|-------------|
| Verbosity | `-v` | `verbose` | Logging verbosity level |
| Config File | `-c <path>` | `config_file` | Load additional config file |

Sources: [src/rtl_433.c:147-151](), [conf/rtl_433.example.conf:20-29]()

### Tuner Options

| Option | CLI Flag | Config Key | Description |
|--------|----------|------------|-------------|
| Device | `-d <device>` | `device` | SDR device selection |
| Gain | `-g <gain>` | `gain` | Receiver gain setting |
| Frequency | `-f <freq>` | `frequency` | Center frequency to receive |
| Sample Rate | `-s <rate>` | `sample_rate` | Sample rate for the receiver |
| PPM Error | `-p <ppm>` | `ppm_error` | Frequency correction |
| Hop Interval | `-H <seconds>` | `hop_interval` | Time between frequency changes |
| Device Settings | `-t <settings>` | `settings` | Additional device-specific settings |
| Device Mode | `-D <mode>` | `device_mode` | Input device run mode |

Sources: [src/rtl_433.c:152-177](), [conf/rtl_433.example.conf:32-76]()

### Demodulator Options

| Option | CLI Flag | Config Key | Description |
|--------|----------|------------|-------------|
| Protocol Selection | `-R <device>` | `protocol <n>` | Enable specific protocol decoders |
| Flex Decoder | `-X <spec>` | `decoder <spec>` | Add general purpose decoder |
| Pulse Detection | `-Y <option>` | `pulse_detect <option>` | Configure pulse detector |

Sources: [src/rtl_433.c:178-193](), [conf/rtl_433.example.conf:80-114]()

### Analyze/Debug Options

| Option | CLI Flag | Config Key | Description |
|--------|----------|------------|-------------|
| Pulse Analyzer | `-A` | `analyze_pulses` | Enable pulse analysis |
| Test Data | `-y <code>` | `test_data` | Verify decoding with test data |

Sources: [src/rtl_433.c:174-177](), [conf/rtl_433.example.conf:122-132]()

### File I/O Options

| Option | CLI Flag | Config Key | Description |
|--------|----------|------------|-------------|
| Signal Auto Save | `-S <mode>` | `signal_grabber` | Automatically save signals |
| Read File | `-r <filename>` | `read_file` | Read from file instead of device |
| Write File | `-w <filename>` | `write_file` | Save data stream to file |
| Overwrite File | `-W <filename>` | `overwrite_file` | Save data overwriting existing file |

Sources: [src/rtl_433.c:179-180](), [conf/rtl_433.example.conf:164-179]()

### Data Output Options

| Option | CLI Flag | Config Key | Description |
|--------|----------|------------|-------------|
| Output Format | `-F <format>` | `output` | Format for decoded output |
| Metadata | `-M <type>` | `report_meta` | Add metadata to output |
| Tags | `-K <tag>` | `output_tag` | Add tags to output |
| Unit Conversion | `-C <mode>` | `convert` | Convert units in output |
| Duration | `-T <seconds>` | `duration` | Run time limit |
| Stop Condition | `-E <condition>` | `stop_after_successful_events` | When to stop |

Sources: [src/rtl_433.c:184-196](), [conf/rtl_433.example.conf:182-245]()

## Configuration Processing Flow

The following diagram illustrates how configuration options are processed within the rtl_433 application:

```mermaid
sequenceDiagram
    participant Main as rtl_433 main
    participant Search as Configuration Search
    participant Parser as Config Parser
    participant Storage as r_cfg_t Structure
    participant Components as System Components
    
    Main->>Storage: Initialize with defaults
    Main->>Search: Search for config files
    Search-->>Main: Return found config file paths
    
    loop For each config file
        Main->>Parser: Parse config file
        Parser->>Storage: Update config settings
    end
    
    Main->>Parser: Parse command line args
    Parser->>Storage: Update config settings
    
    Main->>Components: Provide configuration (r_cfg_t)
```

1. The main application initializes the `r_cfg_t` structure with default values.
2. It searches for configuration files in standard locations.
3. When found, each configuration file is parsed and settings are applied to the `r_cfg_t` structure.
4. Command line arguments are parsed and applied, overriding any previous settings.
5. The fully populated `r_cfg_t` structure is then used to configure various components of the system.

Sources: [src/rtl_433.c](), [include/rtl_433.h:60-134]()

## Configuration Example

Below is an example of a basic configuration file that sets up rtl_433 to listen on 868 MHz with JSON output and SI units:

```
# Basic rtl_433 configuration
frequency     868M
sample_rate   1024k
output        json
convert       si

# Enable specific protocols
protocol      1     # Silvercrest
protocol      38    # Generic temperature sensor
protocol      40    # Acurite 592TXR
protocol      70    # Honeywell Door/Window Sensor

# Pulse detector settings
pulse_detect  autolevel
pulse_detect  magest
```

This configuration can be saved to a file (e.g., `my_config.conf`) and loaded with:
```
rtl_433 -c my_config.conf
```

Or the same configuration can be provided via command line:
```
rtl_433 -f 868M -s 1024k -F json -C si -R 1 -R 38 -R 40 -R 70 -Y autolevel -Y magest
```

Sources: [conf/rtl_433.example.conf](), [README.md:546-559]()

## Integration with Other Systems

The configuration system interacts with all other major components of rtl_433, providing them with the settings they need to operate:

```mermaid
flowchart TD
    Config["Configuration System"]
    SDR["SDR Interface"]
    Demod["Demodulators"]
    Protocols["Protocol Decoders"]
    Output["Output Formatters"]
    
    Config --> SDR
    Config --> Demod
    Config --> Protocols
    Config --> Output
    
    SDR -- "Signal Data" --> Demod
    Demod -- "Pulse Data" --> Protocols
    Protocols -- "Decoded Data" --> Output
```

The configuration system controls key aspects of each component:
- **SDR Interface**: device selection, frequency, sample rate, gain
- **Demodulators**: pulse detection parameters, FSK/OOK settings
- **Protocol Decoders**: which protocols are enabled/disabled
- **Output Formatters**: output format, metadata inclusion, unit conversion

Sources: [src/rtl_433.c:400-783](), [include/rtl_433.h:60-134]()

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake/Modules/FindLibRTLSDR.cmake](cmake/Modules/FindLibRTLSDR.cmake)
- [cmake/Modules/FindLibUSB.cmake](cmake/Modules/FindLibUSB.cmake)
- [cmake/Modules/GetGitRevisionDescription.cmake](cmake/Modules/GetGitRevisionDescription.cmake)
- [cmake/Modules/GetGitRevisionDescription.cmake.in](cmake/Modules/GetGitRevisionDescription.cmake.in)
- [cmake/cmake_uninstall.cmake.in](cmake/cmake_uninstall.cmake.in)
- [conf/CMakeLists.txt](conf/CMakeLists.txt)
- [conf/rtl_433.example.conf](conf/rtl_433.example.conf)
- [docs/BUILDING.md](docs/BUILDING.md)
- [include/CMakeLists.txt](include/CMakeLists.txt)
- [include/compat_pthread.h](include/compat_pthread.h)
- [include/rtl_433_devices.h](include/rtl_433_devices.h)
- [man/man1/rtl_433.1](man/man1/rtl_433.1)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This page provides comprehensive instructions for building and installing rtl_433 from source code on various platforms. It also covers package installations and container options. For information about running rtl_433 after installation, see [Running](#4).

## Overview of rtl_433 Build System

rtl_433 is written in portable C (C99 standard) and is designed to compile on a wide range of platforms including Linux (including embedded systems), macOS, and Windows. The project uses CMake as its build system, which provides a consistent build experience across platforms.

```mermaid
flowchart TB
    subgraph "Build Prerequisites"
        source["Source Code"]
        cmake["CMake (2.6+)"]
        compilers["C Compiler (C99)"]
    end
    
    subgraph "Optional Dependencies"
        rtlsdr["librtlsdr"]
        soapy["SoapySDR"]
        openssl["OpenSSL"]
        libusb["libusb-1.0"]
    end
    
    subgraph "Build Process"
        config["CMake Configuration"]
        compile["Compilation"]
        install["Installation"]
    end
    
    source --> config
    cmake --> config
    compilers --> compile
    rtlsdr -.-> config
    soapy -.-> config
    openssl -.-> config
    libusb -.-> rtlsdr
    
    config --> compile
    compile --> install
```

Sources: [CMakeLists.txt:1-395](), [docs/BUILDING.md:1-222](), [README.md:13-27]()

## Supported Platforms and System Requirements

rtl_433 has been successfully built and tested on the following platforms:

| Platform | Supported Architectures | Minimum Requirements |
|----------|-------------------------|-----------------------|
| Linux    | x86, x86_64, ARM, MIPS | C99 compiler, CMake 2.6+ |
| macOS    | x86_64, ARM64          | C99 compiler, CMake 2.6+ |
| Windows  | x86, x86_64            | Visual Studio 2017+, MinGW-w64, or MSys2 |
| FreeBSD  | x86_64                 | C99 compiler, CMake 2.6+ |

The project is specifically designed for use on resource-constrained systems, making it suitable for embedded platforms such as routers and single-board computers like the Raspberry Pi.

Sources: [README.md:14-18](), [docs/BUILDING.md:1-10]()

## Dependencies

rtl_433 has both required and optional dependencies:

### Required Dependencies

- **CMake** (version 2.6 or higher): Build system
- **C Compiler** with C99 support: GCC, Clang, or MSVC

### Optional Dependencies

- **librtlsdr**: Support for RTL-SDR devices (highly recommended)
- **SoapySDR**: Support for additional SDR hardware
- **OpenSSL**: For TLS support (MQTT over TLS, etc.)
- **Threads**: For multi-threading capabilities

```mermaid
flowchart LR
    rtl_433["rtl_433"]
    
    subgraph "Required"
        cmake["CMake (2.6+)"]
        compiler["C99 Compiler"]
    end
    
    subgraph "Optional"
        rtlsdr["RTL-SDR\n(librtlsdr)"]
        soapysdr["SoapySDR\n(v0.6+)"]
        openssl["OpenSSL"]
        threads["Threads"]
    end
    
    subgraph "Platform Specific"
        getopt["getopt.c\n(Windows only)"]
        libusb["libusb-1.0"]
    end
    
    cmake --> rtl_433
    compiler --> rtl_433
    rtlsdr -.-> rtl_433
    soapysdr -.-> rtl_433
    openssl -.-> rtl_433
    threads -.-> rtl_433
    getopt -.-> rtl_433
    libusb -.-> rtlsdr
```

The dependency lookup is handled by CMake modules in the `cmake/Modules` directory, specifically:
- `FindLibRTLSDR.cmake` - For finding librtlsdr
- `FindLibUSB.cmake` - For finding libusb-1.0 (used by librtlsdr)
- OpenSSL is found using CMake's built-in `FindOpenSSL.cmake`
- SoapySDR is found using CMake's `find_package` with the NO_MODULE option

Sources: [CMakeLists.txt:153-275](), [cmake/Modules/FindLibRTLSDR.cmake:1-42](), [cmake/Modules/FindLibUSB.cmake:1-56](), [docs/BUILDING.md:36-67]()

## Building on Linux and macOS

### Installing Dependencies

#### Debian/Ubuntu

```
sudo apt-get install libtool libusb-1.0-0-dev librtlsdr-dev rtl-sdr build-essential cmake pkg-config
```

For TLS support, add:
```
sudo apt-get install libssl-dev
```

#### Fedora/CentOS/RHEL

```
sudo dnf install libtool libusb1-devel rtl-sdr-devel rtl-sdr cmake
```

For TLS support, add:
```
sudo dnf install openssl-devel
```

#### macOS with Homebrew

```
brew install rtl-sdr cmake pkg-config
```

For TLS support, add:
```
brew install openssl
```

#### macOS with MacPorts

```
sudo port install rtl-sdr cmake
```

For TLS support, add:
```
sudo port install openssl
```

### Building with CMake

Once dependencies are installed, building rtl_433 is straightforward:

1. Clone the repository:
   ```
   git clone https://github.com/merbanan/rtl_433.git
   cd rtl_433/
   ```

2. Build using CMake:
   ```
   cmake -B build
   cmake --build build
   ```

3. Install (may require sudo):
   ```
   sudo cmake --build build --target install
   ```

Alternatively, you can use Ninja for faster builds:
   ```
   cmake -DFORCE_COLORED_BUILD:BOOL=ON -GNinja -B build
   cmake --build build -j 4
   sudo cmake --build build --target install
   ```

Sources: [docs/BUILDING.md:35-108](), [CMakeLists.txt:138-151]()

## Building on Windows

### Visual Studio 2017 or newer

1. Install [PothosSDR](https://downloads.myriadrf.org/builds/PothosSDR/) which provides RTL-SDR and SoapySDR libraries
   - When installing, choose "Add PothosSDR to the system PATH for the current user"

2. For TLS support, install OpenSSL:
   - Using Chocolatey: `choco install openssl`

3. Clone and build using Visual Studio:
   - Open Visual Studio
   - Select "Team Explorer" > "Projects" > "Manage Connections" > "Clone"
   - Enter `https://github.com/merbanan/rtl_433.git`
   - Build using "CMake" > "Build all"

Alternatively, build from command prompt:
   ```
   cd rtl_433
   cmake -G "Visual Studio 15 2017 Win64" -B build
   cmake --build build
   ```

### MinGW-w64

Building with MinGW-w64 is more involved and requires:
1. Installing MinGW-w64 and CMake
2. Downloading and installing libusb
3. Building librtlsdr from source with MinGW-specific modifications
4. Building rtl_433 with CMake using MinGW

Detailed instructions are available in the BUILDING.md file for this more complex setup.

Sources: [docs/BUILDING.md:118-222]()

## CMake Build Options

rtl_433 provides several CMake options to customize the build:

| Option | Default | Description |
|--------|---------|-------------|
| `ENABLE_RTLSDR` | `ON` | Enable RTL-SDR support |
| `ENABLE_SOAPYSDR` | `AUTO` | Enable SoapySDR support (auto-detected) |
| `ENABLE_OPENSSL` | `AUTO` | Enable OpenSSL TLS support (auto-detected) |
| `ENABLE_THREADS` | `AUTO` | Enable threading support (auto-detected) |
| `ENABLE_IPV6` | `TRUE` | Enable IPv6 support |
| `BUILD_DOCUMENTATION` | `OFF` | Build documentation with Doxygen |
| `BUILD_TESTING` | `ON` | Build tests |
| `FORCE_COLORED_BUILD` | `FALSE` | Force colored output in build logs |

Example of specifying options:
```
cmake -DENABLE_SOAPYSDR=ON -DENABLE_OPENSSL=ON -B build
```

For package maintainers, it's recommended to explicitly set all options:
```
cmake -DENABLE_RTLSDR=ON -DENABLE_SOAPYSDR=ON -DENABLE_OPENSSL=ON -DBUILD_DOCUMENTATION=OFF -DCMAKE_BUILD_TYPE=Release -GNinja -B build
```

Sources: [CMakeLists.txt:153-275](), [docs/BUILDING.md:110-116]()

## Installation Structure

When installed, rtl_433 files are placed in the following locations:

```mermaid
graph TD
    subgraph "Filesystem Structure"
        bin["bin/\nrtl_433 executable"]
        include["include/\nrtl_433.h\nrtl_433_devices.h"]
        etc["etc/rtl_433/\nConfiguration files"]
        man["share/man/\nMan pages"]
    end
```

The installation directories are determined by CMake's GNUInstallDirs module on Unix-like systems, or standard locations on Windows.

Key files installed:
- Executable: `rtl_433` (in `bin/`)
- Header files: `rtl_433.h`, `rtl_433_devices.h` (in `include/`)
- Configuration examples: `rtl_433.example.conf` (in `etc/rtl_433/`)
- Man page: `rtl_433.1` (in `share/man/man1/`)

Sources: [src/CMakeLists.txt:320-333](), [include/CMakeLists.txt:1-9](), [conf/CMakeLists.txt:1-15](), [CMakeLists.txt:387-394]()

## Package Installation

For users who prefer not to build from source, rtl_433 is available through several package managers:

### Debian/Ubuntu

```
sudo apt-get install rtl-433
```
Available in Debian (sid) and Ubuntu (19.10+).

### FreeBSD

```
pkg install rtl-433
```

### macOS (Homebrew)

```
brew install rtl_433
```

### Nightly Builds

#### openSUSE

```
sudo zypper addrepo -f obs://home:mnhauke:rtl_433:nightly/rtl_433 rtl_433-nightly
sudo zypper install rtl_433
```

#### Fedora

```
sudo dnf copr enable tvass/rtl_433
sudo dnf install rtl_433
```

Sources: [README.md:20-27](), [docs/BUILDING.md:12-34]()

## Docker Images

Docker images are available for users who prefer containerized deployment:

```
docker pull hertzg/rtl_433
```

These images can be found at [https://github.com/hertzg/rtl_433_docker](https://github.com/hertzg/rtl_433_docker).

Running with Docker requires passing through the RTL-SDR USB device and potentially setting up volume mounts for configuration and output files.

Sources: [README.md:28]()

## Build System Architecture

rtl_433's build system is organized in a modular way, with different components built and linked together:

```mermaid
flowchart TD
    subgraph "Build System Architecture"
        cmake_main["CMakeLists.txt\nMain project configuration"]
        cmake_src["src/CMakeLists.txt\nExecutable and library build"]
        cmake_include["include/CMakeLists.txt\nHeader installation"]
        cmake_conf["conf/CMakeLists.txt\nConfig installation"]
        cmake_modules["cmake/Modules/\nCMake modules"]
    end
    
    subgraph "Build Products"
        r_433["r_433.a\nStatic library"]
        rtl_433["rtl_433\nExecutable"]
    end
    
    cmake_main --> cmake_src
    cmake_main --> cmake_include
    cmake_main --> cmake_conf
    cmake_modules -.-> cmake_main
    
    cmake_src --> r_433
    cmake_src --> rtl_433
    r_433 --> rtl_433
```

The build system first compiles a static library `r_433` containing most of the application code, and then links it with the main executable `rtl_433`. This structure provides good organization while maintaining the simplicity of a single executable deployment.

Sources: [CMakeLists.txt:365-370](), [src/CMakeLists.txt:7-288](), [src/CMakeLists.txt:295-296]()

## Troubleshooting

### Common Build Issues

1. **Missing dependencies**: Ensure all required dependencies are installed for your platform.

2. **RTL-SDR device conflicts**: You may see this error when trying to use the RTL-SDR:
   ```
   Kernel driver is active, or device is claimed by second instance of librtlsdr.
   In the first case, please either detach or blacklist the kernel module
   (dvb_usb_rtl28xxu), or enable automatic detaching at compile time.
   ```
   
   Solution:
   ```
   sudo rmmod rtl2832_sdr dvb_usb_rtl28xxu rtl2832
   ```
   
   Or add `blacklist dvb_usb_rtl28xxu` to `/etc/modprobe.d/blacklist.conf`.

3. **CMake version too old**: Some features require newer CMake versions. If you see syntax errors in the CMake files, consider upgrading CMake.

4. **SoapySDR version conflict**: If you mix SoapySDR v0.7 and v0.8 headers and libraries, you may encounter compilation or runtime issues. Purge all SoapySDR packages and install either from packages only or from source only.

Sources: [README.md:578-593](), [docs/BUILDING.md:104-108]()

---

# Page: Device Decoders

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

# Page: Decoder Framework

# Decoder Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/decoder_util.h](include/decoder_util.h)
- [maintainer_update.py](maintainer_update.py)
- [src/decoder_util.c](src/decoder_util.c)
- [src/devices/bresser_st1005h.c](src/devices/bresser_st1005h.c)
- [src/devices/cardin.c](src/devices/cardin.c)
- [src/devices/digitech_xc0324.c](src/devices/digitech_xc0324.c)
- [src/devices/elv.c](src/devices/elv.c)
- [src/devices/flex.c](src/devices/flex.c)
- [src/devices/ge_coloreffects.c](src/devices/ge_coloreffects.c)
- [src/devices/generic_motion.c](src/devices/generic_motion.c)
- [src/devices/govee.c](src/devices/govee.c)
- [src/devices/lacrossews.c](src/devices/lacrossews.c)
- [src/devices/oregon_scientific_v1.c](src/devices/oregon_scientific_v1.c)
- [src/devices/rubicson_pool_48942.c](src/devices/rubicson_pool_48942.c)
- [src/devices/schou_72543_rain.c](src/devices/schou_72543_rain.c)
- [src/devices/springfield.c](src/devices/springfield.c)
- [src/devices/ttx201.c](src/devices/ttx201.c)
- [src/devices/x10_rf.c](src/devices/x10_rf.c)

</details>



The Decoder Framework is the central architecture in rtl_433 that enables the decoding of RF signals from various devices. This system provides a consistent interface for implementing device-specific decoders while maintaining separation between signal acquisition, decoding logic, and output formatting. For information about specific decoders for different device types, see [Device Decoders](#4).

## Overview

The Decoder Framework defines how device decoders are structured, registered, and executed. It handles the flow of data from the pulse detection system through device-specific decoding logic to produce structured data for output.

```mermaid
graph TD
    subgraph "Decoder Framework"
        r_device["r_device Structure"]
        decode_fn["Decode Function"]
        device_data["Device-Specific Context"]
        output_fields["Output Fields"]
    end
    
    subgraph "Input"
        bitbuffer["bitbuffer_t"]
    end
    
    subgraph "Output"
        data_t["data_t Structure"]
        output["Output System"]
    end
    
    bitbuffer --> decode_fn
    r_device --> decode_fn
    decode_fn --> data_t
    device_data --- r_device
    output_fields --- r_device
    data_t --> output
```

Sources: [src/devices/cardin.c:26-109](), [src/decoder_util.c:17-45](), [src/devices/flex.c:140-337]()

## The r_device Structure

The core of the Decoder Framework is the `r_device` structure, which encapsulates all the information needed to decode a specific device type.

```mermaid
classDiagram
    class r_device {
        +name: const char*
        +modulation: enum
        +short_width: float
        +long_width: float
        +sync_width: float
        +gap_limit: float
        +reset_limit: float
        +tolerance: float
        +decode_fn: int (*)(r_device*, bitbuffer_t*)
        +fields: const char*const[]
        +decode_ctx: void*
        +priority: int
        +disabled: int
        +verbose: int
        +verbose_bits: int
    }
```

Key components of the r_device structure:

| Field | Description |
|-------|-------------|
| `name` | Human-readable name of the device |
| `modulation` | Type of modulation (OOK_PULSE_PPM, OOK_PULSE_PWM, etc.) |
| `short_width` | Width of short pulses (in µs) |
| `long_width` | Width of long pulses (in µs) |
| `sync_width` | Width of sync pulses (in µs) |
| `gap_limit` | Maximum gap size before new row of bits (in µs) |
| `reset_limit` | Maximum gap size before End Of Message (in µs) |
| `decode_fn` | Function that implements the device-specific decoding logic |
| `fields` | Array of field names for the device's output |
| `decode_ctx` | Pointer to device-specific decoder context data |
| `priority` | Lower priority causes the decoder to be run later |

Sources: [src/devices/cardin.c:119-129](), [src/devices/digitech_xc0324.c:187-195](), [src/devices/elv.c:108-118]()

## Device Registration

Devices are defined by creating an instance of the `r_device` structure:

```c
r_device const device_name = {
    .name        = "Device Name",
    .modulation  = OOK_PULSE_PPM,
    .short_width = 500,
    .long_width  = 1000,
    .reset_limit = 2500,
    .decode_fn   = &device_decode,
    .fields      = output_fields,
};
```

This structure is then registered with the system to make it available for decoding signals.

Source: [src/devices/cardin.c:119-129](), [src/devices/lacrossews.c:217-225](), [src/devices/oregon_scientific_v1.c:98-107]()

## Decoder Creation and Context

For dynamically created decoders, such as the flex decoder, the framework provides functions to create an `r_device` structure and allocate memory for decoder-specific data:

```mermaid
graph LR
    decoder_create["decoder_create()"] --> r_device["r_device Structure"]
    r_device --> decode_ctx["decode_ctx"]
    decode_ctx --> decoder_user_data["decoder_user_data()"]
```

The `decoder_create()` function allocates a new `r_device` structure and optionally a user data area for decoder-specific context:

```c
r_device *decoder_create(r_device const *dev_template, unsigned user_data_size);
```

The allocated user data can be accessed using:

```c
void *decoder_user_data(r_device *decoder);
```

Sources: [src/decoder_util.c:19-44](), [src/devices/flex.c:621-635]()

## The Decoding Process

### Bitbuffer Input

Device decoders receive input data in a `bitbuffer_t` structure, which contains arrays of bits captured from the RF signal:

```mermaid
classDiagram
    class bitbuffer_t {
        +uint8_t bb[BITBUF_ROWS][BITBUF_COLS]
        +int bits_per_row[BITBUF_ROWS]
        +int num_rows
    }
```

The bitbuffer represents a sequence of bit patterns detected by the pulse analyzer.

### Decode Function

Each device defines a decode function with the signature:

```c
int device_decode(r_device *decoder, bitbuffer_t *bitbuffer)
```

This function is responsible for:
1. Analyzing the bitbuffer to find valid messages
2. Verifying message integrity (checksums, pattern validation)
3. Extracting device-specific data (ID, temperature, humidity, etc.)
4. Creating a data structure with the decoded information
5. Returning a status code indicating success or failure

Example flow of a typical decode function:

```mermaid
graph TD
    Start["Start"] --> CheckRows["Check bitbuffer rows"]
    CheckRows -- "Valid rows found" --> ValidateBits["Validate bit patterns"]
    ValidateBits -- "Valid patterns" --> CheckChecksum["Check message integrity"]
    CheckChecksum -- "Valid checksum" --> ExtractData["Extract device data"]
    ExtractData --> CreateDataStruct["Create data_t structure"]
    CreateDataStruct --> OutputData["Call decoder_output_data()"]
    OutputData --> ReturnSuccess["Return success (1)"]
    
    CheckRows -- "No valid rows" --> ReturnAbort["Return DECODE_ABORT_LENGTH"]
    ValidateBits -- "Invalid patterns" --> ReturnAbortEarly["Return DECODE_ABORT_EARLY"]
    CheckChecksum -- "Invalid checksum" --> ReturnFailMic["Return DECODE_FAIL_MIC"]
```

The decode function returns one of several status codes:
- `1` or greater: Success (number of messages decoded)
- `DECODE_ABORT_LENGTH`: Message length doesn't match expected
- `DECODE_ABORT_EARLY`: Message fails basic validation
- `DECODE_FAIL_MIC`: Message fails integrity check (checksum error)
- `DECODE_FAIL_SANITY`: Message fails sanity check

Sources: [src/devices/digitech_xc0324.c:137-175](), [src/devices/x10_rf.c:45-149](), [src/devices/lacrossews.c:89-203]()

### Data Output

After decoding, the device creates a `data_t` structure with the extracted information:

```c
data_t *data = data_make(
    "model",            "",             DATA_STRING, "Device-Model",
    "id",               "ID",           DATA_INT,    device_id,
    "temperature_C",    "Temperature",  DATA_FORMAT, "%.1f C", DATA_DOUBLE, temperature,
    "humidity",         "Humidity",     DATA_FORMAT, "%u %%", DATA_INT, humidity,
    "battery_ok",       "Battery",      DATA_INT,    battery_ok,
    "mic",              "Integrity",    DATA_STRING, "CHECKSUM",
    NULL);
```

The data is then output using:

```c
decoder_output_data(decoder, data);
```

This sends the data to the configured output system (JSON, CSV, etc.).

Sources: [src/devices/schou_72543_rain.c:90-103](), [src/devices/springfield.c:72-83](), [src/devices/bresser_st1005h.c:133-142]()

## Output Fields

Each device defines an array of output field names:

```c
static char const *const output_fields[] = {
    "model",
    "id",
    "temperature_C",
    "humidity",
    "battery_ok",
    "mic",
    NULL,
};
```

This array is referenced in the `r_device` structure and ensures consistency between the fields created in the `data_t` structure and the fields expected by the output system.

Sources: [src/devices/x10_rf.c:151-159](), [src/devices/govee.c:255-265](), [src/devices/bresser_st1005h.c:149-159]()

## Logging and Debugging

The framework provides functions for logging debug information during decoding:

```c
decoder_log(decoder, level, __func__, "message");
decoder_logf(decoder, level, __func__, "formatted %s", "message");
decoder_log_bitbuffer(decoder, level, __func__, bitbuffer, "message");
decoder_log_bitrow(decoder, level, __func__, bits, len, "message");
```

The `level` parameter controls when the message is displayed based on the verbosity setting.

Sources: [src/decoder_util.c:118-251](), [src/devices/ttx201.c:130-134]()

## The Flexible Decoder

The framework includes a flexible general-purpose decoder (`flex.c`) that can decode various protocols based on runtime parameters. This allows for quick prototyping and support of new devices without writing dedicated decoders.

The flex decoder is configured with parameters such as modulation type, pulse widths, and pattern matching rules:

```
-X "n=doorbell,m=OOK_PWM,s=400,l=800,r=7000,g=1000,match={24}0xa9878c,repeats>=3"
```

Key features of the flex decoder:

- Match specific bit patterns
- Apply transformations (invert, reflect)
- Extract fields by bit position
- Map values to human-readable strings
- Perform checksums

The flex decoder creates an `r_device` structure dynamically and registers it with the system.

Sources: [src/devices/flex.c:139-336](), [src/devices/flex.c:357-416](), [src/devices/flex.c:621-819]()

## Creating a New Decoder

To implement a new device decoder:

1. Create a new file in `src/devices/` for your device
2. Implement a decode function that processes the bitbuffer
3. Define the output fields
4. Create an `r_device` structure with the device parameters
5. Make the `r_device` structure available to the system

Example template:

```c
#include "decoder.h"

static int mydevice_decode(r_device *decoder, bitbuffer_t *bitbuffer)
{
    // Validate and decode the message
    // ...
    
    // Create and output the data
    data_t *data = data_make(
            "model",         "",            DATA_STRING, "My-Device",
            "id",            "ID",          DATA_INT,    id,
            "temperature_C", "Temperature", DATA_FORMAT, "%.1f C", DATA_DOUBLE, temp_c,
            "mic",           "Integrity",   DATA_STRING, "CHECKSUM",
            NULL);
    
    decoder_output_data(decoder, data);
    return 1;
}

static char const *const output_fields[] = {
    "model",
    "id",
    "temperature_C",
    "mic",
    NULL,
};

r_device const mydevice = {
    .name        = "My Device Name",
    .modulation  = OOK_PULSE_PPM,
    .short_width = 500,
    .long_width  = 1000,
    .gap_limit   = 1200,
    .reset_limit = 2500,
    .decode_fn   = &mydevice_decode,
    .fields      = output_fields,
};
```

Sources: [src/devices/generic_motion.c:30-77](), [src/devices/bresser_st1005h.c:90-170](), [src/devices/rubicson_pool_48942.c:52-115]()

## Summary

The Decoder Framework provides a unified approach to implementing RF protocol decoders in rtl_433. By standardizing the interface and providing common utilities, it allows for efficient development of new device decoders while maintaining a consistent user experience.

The framework's modular design separates signal acquisition, protocol decoding, and output formatting, making it easy to extend and maintain the growing number of supported device types.

---

# Page: Weather Sensors

# Weather Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/devices/acurite.c](src/devices/acurite.c)
- [src/devices/alecto.c](src/devices/alecto.c)
- [src/devices/ambient_weather.c](src/devices/ambient_weather.c)
- [src/devices/blueline.c](src/devices/blueline.c)
- [src/devices/bresser_5in1.c](src/devices/bresser_5in1.c)
- [src/devices/fineoffset.c](src/devices/fineoffset.c)
- [src/devices/fineoffset_wh1050.c](src/devices/fineoffset_wh1050.c)
- [src/devices/fineoffset_wh1080.c](src/devices/fineoffset_wh1080.c)
- [src/devices/geo_minim.c](src/devices/geo_minim.c)
- [src/devices/gt_tmbbq05.c](src/devices/gt_tmbbq05.c)
- [src/devices/ikea_sparsnas.c](src/devices/ikea_sparsnas.c)
- [src/devices/insteon.c](src/devices/insteon.c)
- [src/devices/lacrosse.c](src/devices/lacrosse.c)
- [src/devices/lacrosse_ws7000.c](src/devices/lacrosse_ws7000.c)
- [src/devices/nexus.c](src/devices/nexus.c)
- [src/devices/oregon_scientific.c](src/devices/oregon_scientific.c)
- [src/devices/prologue.c](src/devices/prologue.c)
- [src/devices/rubicson.c](src/devices/rubicson.c)
- [src/devices/secplus_v1.c](src/devices/secplus_v1.c)
- [src/devices/secplus_v2.c](src/devices/secplus_v2.c)
- [src/devices/silvercrest.c](src/devices/silvercrest.c)
- [src/devices/solight_te44.c](src/devices/solight_te44.c)
- [src/devices/waveman.c](src/devices/waveman.c)

</details>



This page documents the various weather sensor devices supported by rtl_433 and their integration into the codebase. Weather sensors typically measure temperature, humidity, wind, rain, and other meteorological parameters. For information about energy and utility meters, see [Energy and Utility Meters](#4.3), and for security systems and remote controls, see [Security and Remote Controls](#4.4).

## Overview of Supported Sensors

The rtl_433 project supports a wide range of weather sensors from different manufacturers. Each sensor type uses its own radio protocol and data format, but all are processed through the common decoder framework described in [Decoder Framework](#4.1).

The main supported weather sensor brands include:

| Manufacturer | Examples | Measured Parameters |
|--------------|----------|---------------------|
| Acurite | 5n1, 606TX, 592TXR, Atlas | Temperature, Humidity, Wind, Rain, Lightning |
| Oregon Scientific | THGR122N, WGR968, BTHR918 | Temperature, Humidity, Wind, Rain, Pressure |
| Fine Offset | WH1080, WH2, WH24, WH3080 | Temperature, Humidity, Wind, Rain, UV, Light |
| Ambient Weather | F007TH | Temperature, Humidity |
| LaCrosse | TX7U, TX6U, TX3 | Temperature, Humidity |
| Nexus | T/TH | Temperature, Humidity |
| Alecto | WS3500, WS4500 | Temperature, Humidity, Wind, Rain |
| Rubicson | Temperature sensor | Temperature |
| Prologue | Temperature/Humidity sensor | Temperature, Humidity |
| Bresser | 5-in-1 | Temperature, Humidity, Wind, Rain, Pressure |
| Solight | TE44 | Temperature |
| Globaltronics | GT-TMBBQ-05 | Temperature |

Sources: [src/devices/acurite.c](), [src/devices/oregon_scientific.c](), [src/devices/fineoffset.c](), [src/devices/ambient_weather.c](), [src/devices/lacrosse.c](), [src/devices/nexus.c](), [src/devices/alecto.c](), [src/devices/rubicson.c](), [src/devices/prologue.c](), [src/devices/bresser_5in1.c](), [src/devices/solight_te44.c](), [src/devices/gt_tmbbq05.c]()

## Sensor Data Flow

The following diagram illustrates how weather sensor data flows through the rtl_433 system, from RF signal to processed output:

```mermaid
flowchart LR
    subgraph "RF Signals"
        A["433/868/915 MHz\nRF Signals"]
    end
    
    subgraph "Signal Processing"
        B["SDR Device"]
        C["Baseband\nProcessing"]
        D["Pulse Detection"]
        E["Bitbuffer\nAssembly"]
    end
    
    subgraph "Protocol Decoders"
        F["Specific Weather\nSensor Decoders"]
        G["Checksum/Parity\nValidation"]
        H["Data Extraction"]
    end
    
    subgraph "Data Output"
        I["Data Formatting"]
        J["Output Handler"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

Sources: [src/devices/acurite.c](), [src/decoder.h](), [src/bitbuffer.h]()

## Common Sensor Parameters

Weather sensors typically measure some combination of the following parameters:

| Parameter | Unit | Description | Example Code Reference |
|-----------|------|-------------|------------------------|
| Temperature | °C or °F | Air temperature | [src/devices/acurite.c:224-225]() |
| Humidity | % | Relative humidity | [src/devices/acurite.c:233]() |
| Wind Speed | m/s, km/h, mph | Average wind speed | [src/devices/acurite.c:567-569]() |
| Wind Direction | degrees | Direction from which wind blows | [src/devices/acurite.c:619]() |
| Rainfall | mm | Accumulated rainfall or rain rate | [src/devices/acurite.c:621-622]() |
| UV Index | index | Ultraviolet radiation intensity | [src/devices/acurite.c:884-885]() |
| Light Intensity | lux | Ambient light level | [src/devices/acurite.c:876-877]() |
| Barometric Pressure | hPa/mbar | Atmospheric pressure | [src/devices/oregon_scientific.c:297]() |
| Battery Status | boolean | Low battery indicator | [src/devices/acurite.c:380-381]() |

Sources: [src/devices/acurite.c](), [src/devices/oregon_scientific.c](), [src/devices/fineoffset.c]()

## Sensor Architecture and Integration

The following diagram shows how weather sensor decoders are integrated into the rtl_433 architecture:

```mermaid
classDiagram
    class r_device {
        +name: const char*
        +modulation: enum
        +short_width: unsigned int
        +long_width: unsigned int
        +reset_limit: unsigned int
        +decode_fn: int (*)(r_device*, bitbuffer_t*)
        +fields: char const *const*
    }
    
    class decoder_t {
        +protocol_num: int
        +r_dev: r_device*
        +decode: int (*)(r_device*, bitbuffer_t*)
    }
    
    class data_t {
        +key: char*
        +value: void*
        +next: data_t*
    }
    
    class bitbuffer_t {
        +num_rows: unsigned
        +bits_per_row[BITBUF_ROWS]: unsigned
        +bb[BITBUF_ROWS][BITBUF_COLS]: uint8_t
    }
    
    r_device --> decoder_t: registered as
    decoder_t --> bitbuffer_t: processes
    decoder_t --> data_t: produces
    
    class acurite_device {
        +decode_fn: acurite_*_decode()
    }
    
    class oregon_device {
        +decode_fn: oregon_scientific_*_decode()
    }
    
    class fineoffset_device {
        +decode_fn: fineoffset_*_callback()
    }
    
    acurite_device --|> r_device: implements
    oregon_device --|> r_device: implements
    fineoffset_device --|> r_device: implements
```

Sources: [src/decoder.h](), [src/devices/acurite.c](), [src/devices/oregon_scientific.c](), [src/devices/fineoffset.c]()

## Protocol Details

### Packet Structure

Most weather sensors transmit data in packets that follow a similar general structure, though the specifics vary by manufacturer and model:

```mermaid
flowchart LR
    A["Preamble"] --> B["Sync Word"]
    B --> C["Device ID"]
    C --> D["Message Type"]
    D --> E["Sensor Data"]
    E --> F["Battery Status"]
    F --> G["Checksum"]
```

The packet contents are usually encoded using one of these modulation schemes:
- OOK (On-Off Keying)
- FSK (Frequency Shift Keying)
- Manchester encoding
- PWM (Pulse Width Modulation)
- PPM (Pulse Position Modulation)

Sources: [src/devices/acurite.c](), [src/devices/oregon_scientific.c](), [src/devices/fineoffset.c]()

### Common Protocol Patterns

Weather sensor protocols typically implement these features:

1. **Device Identification**: Each sensor has a unique ID that identifies it to the receiver
2. **Message Types**: Different message types for different data (temperature, rain, wind, etc.)
3. **Data Integrity**: Checksums or CRC values to validate packet integrity
4. **Battery Status**: Indication of low battery conditions
5. **Channel Selection**: Many sensors support multiple channels for using several sensors with one receiver

Sources: [src/devices/acurite.c:129-142](), [src/devices/oregon_scientific.c:241-248](), [src/devices/fineoffset.c:110-118]()

## Example Sensor Implementation: Acurite

Acurite sensors are a popular brand that rtl_433 supports extensively. Let's look at how these are implemented:

```mermaid
flowchart TD
    A["Acurite RF Signal"] --> B["Pulse Detection"]
    B --> C["Bitbuffer"]
    
    C --> D1["acurite_rain_896_decode()"]
    C --> D2["acurite_th_decode()"]
    C --> D3["acurite_6045_decode()"]
    C --> D4["acurite_3n1_decode()"]
    C --> D5["acurite_5n1_decode()"]
    C --> D6["acurite_atlas_decode()"]
    C --> D7["acurite_tower_decode()"]
    
    D1 --> E["Rain Data"]
    D2 --> F["Temperature/Humidity Data"]
    D3 --> G["Lightning Data"]
    D4 --> H["Temperature/Humidity/Wind Data"]
    D5 --> I["Temperature/Humidity/Wind/Rain Data"]
    D6 --> J["Atlas Complete Weather Data"]
    D7 --> K["Tower Temperature/Humidity Data"]
    
    E --> L["Data Formatting"]
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
    
    L --> M["Output"]
```

The Acurite decoders all follow a similar pattern:

1. Validate the message format and length
2. Extract data fields from the bitbuffer
3. Verify checksums and perform sanity checks
4. Convert raw values to appropriate units (°C, mm, etc.)
5. Create data structure with formatted values
6. Output the data through the decoder output handler

Sources: [src/devices/acurite.c:146-180](), [src/devices/acurite.c:197-257](), [src/devices/acurite.c:374-458](), [src/devices/acurite.c:513-587](), [src/devices/acurite.c:596-683](), [src/devices/acurite.c:753-915](), [src/devices/acurite.c:948-989]()

## Fine Offset Weather Stations

Fine Offset Electronics manufactures a variety of weather stations that are rebranded and sold under different names. These share similar protocols but have some variations:

```mermaid
flowchart LR
    A["Fine Offset RF Signal"] --> B["bitbuffer_t"]
    
    B --> C1["fineoffset_WH2_callback()"]
    B --> C2["fineoffset_WH24_callback()"]
    B --> C3["fineoffset_WH0290_callback()"]
    B --> C4["fineoffset_WH25_callback()"]
    B --> C5["fineoffset_WH1080_callback()"]
    
    C1 --> D1["WH2, WH2A, WH5\nTemperature/Humidity"]
    C2 --> D2["WH24, WH65B\nComplete Weather Station"]
    C3 --> D3["WH0290\nAir Quality (PM2.5)"]
    C4 --> D4["WH25, WH32B\nTemperature/Humidity/Pressure"]
    C5 --> D5["WH1080, WH3080\nComplete Weather Station"]
    
    D1 --> E["Data Formatting"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    
    E --> F["Output Handler"]
```

Sources: [src/devices/fineoffset.c:64-150](), [src/devices/fineoffset.c:193-308](), [src/devices/fineoffset.c:384-432](), [src/devices/fineoffset.c:434-553](), [src/devices/fineoffset_wh1080.c:123-309]()

## Oregon Scientific Sensors

Oregon Scientific weather sensors use their own protocol with Manchester encoding and a specific packet structure:

```mermaid
flowchart LR
    A["Oregon Scientific RF Signal"] --> B["Manchester Decoding"]
    B --> C["oregon_scientific_v2_1_decode()"]
    C --> D1["THGR122N/THGR968\nTemperature/Humidity"]
    C --> D2["WGR968\nWind Speed/Direction"]
    C --> D3["BHTR968\nTemperature/Humidity/Pressure"]
    C --> D4["RGR968\nRainfall"]
    C --> D5["THR228N/THN132N\nTemperature"]
    C --> D6["RTGN318\nTemperature/Humidity"]
    
    D1 --> E["Data Validation\nChecksum & Parity"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    D6 --> E
    
    E --> F["Data Formatting"]
    F --> G["Output Handler"]
```

Sources: [src/devices/oregon_scientific.c:197-580](), [src/devices/oregon_scientific.c:590-1183]()

## Debugging and Troubleshooting Weather Sensors

When working with weather sensors, several common issues may arise:

1. **Signal Reception Issues**: Weak signals or interference can cause packet loss or corruption
2. **Checksum Failures**: Invalid checksums often indicate signal interference or packet corruption
3. **Unexpected Values**: Sanity checks may fail if sensor readings are outside expected ranges
4. **Battery Issues**: Low batteries can cause erratic readings or signal problems

The rtl_433 project provides tools for debugging these issues:

- Verbose logging to see raw bit patterns using `decoder_log_bitrow()`
- Checksum validation functions across all protocols
- Sanity checks for sensor readings (e.g., temperature ranges)
- Battery status indicators in most weather sensor outputs

Sources: [src/devices/acurite.c:167-169](), [src/devices/fineoffset.c:234-236](), [src/devices/oregon_scientific.c:175-177]()

## Implementing New Weather Sensor Support

To add support for a new weather sensor to rtl_433, follow these steps:

1. **Signal Analysis**: Capture the raw signal and analyze its modulation scheme and timing
2. **Protocol Reverse Engineering**: Determine packet structure, data fields, and checksum algorithm
3. **Decoder Implementation**: Create a new decoder function or extend an existing one
4. **Registration**: Register the decoder with the r_device structure
5. **Testing and Validation**: Test with multiple sensors and verify data accuracy

The typical structure of a weather sensor decoder follows this pattern:

```c
static int new_sensor_callback(r_device *decoder, bitbuffer_t *bitbuffer)
{
    // Validate packet structure and length
    // Extract fields from bitbuffer
    // Verify checksum
    // Convert raw values to appropriate units
    // Create data structure with formatted values
    // Output data
    return 1; // Return 1 for success, 0 for failure
}

r_device const new_sensor = {
    .name        = "New Weather Sensor",
    .modulation  = OOK_PULSE_PPM,
    .short_width = 500,
    .long_width  = 1500,
    .reset_limit = 5000,
    .decode_fn   = &new_sensor_callback,
    .fields      = output_fields,
};
```

Sources: [src/devices/acurite.c:1583-1589](), [src/devices/fineoffset.c:946-953](), [src/devices/oregon_scientific.c:1337-1344]()

## Summary

The rtl_433 project supports a wide range of weather sensors from various manufacturers. These sensors measure parameters such as temperature, humidity, wind speed/direction, rainfall, and barometric pressure. Each sensor type uses its own protocol and data format, but all are processed through a common decoder framework.

The weather sensor decoders in rtl_433 follow a consistent pattern of:
1. Detecting and validating packets
2. Extracting and decoding data fields
3. Verifying checksums and performing sanity checks
4. Converting raw values to appropriate units
5. Formatting and outputting data

This consistent approach makes it straightforward to add support for new weather sensor types as they become available.

---

# Page: Energy and Utility Meters

# Energy and Utility Meters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/decoder_util.h](include/decoder_util.h)
- [src/decoder_util.c](src/decoder_util.c)
- [src/devices/blueline.c](src/devices/blueline.c)
- [src/devices/bresser_5in1.c](src/devices/bresser_5in1.c)
- [src/devices/calibeur.c](src/devices/calibeur.c)
- [src/devices/current_cost.c](src/devices/current_cost.c)
- [src/devices/danfoss.c](src/devices/danfoss.c)
- [src/devices/efergy_optical.c](src/devices/efergy_optical.c)
- [src/devices/emontx.c](src/devices/emontx.c)
- [src/devices/flex.c](src/devices/flex.c)
- [src/devices/ge_coloreffects.c](src/devices/ge_coloreffects.c)
- [src/devices/geo_minim.c](src/devices/geo_minim.c)
- [src/devices/gt_tmbbq05.c](src/devices/gt_tmbbq05.c)
- [src/devices/ikea_sparsnas.c](src/devices/ikea_sparsnas.c)
- [src/devices/insteon.c](src/devices/insteon.c)
- [src/devices/lacrosse_ws7000.c](src/devices/lacrosse_ws7000.c)
- [src/devices/radiohead_ask.c](src/devices/radiohead_ask.c)
- [src/devices/secplus_v1.c](src/devices/secplus_v1.c)
- [src/devices/secplus_v2.c](src/devices/secplus_v2.c)

</details>



This page documents the energy and utility meter decoders implemented in rtl_433. These include power consumption monitors, energy meters, thermostats, weather stations, and other utility-related sensors that transmit their readings via RF. The focus is on how these devices encode data, how the signals are processed, and the specific characteristics of each supported device.

For weather-specific sensors, see also [Weather Sensors](#4.2).

## Overview of Energy and Utility Meter Support

rtl_433 supports a variety of energy and utility monitoring devices from different manufacturers. These devices typically measure:

- Electricity consumption (power in watts, energy in kWh)
- Temperature and humidity
- Water or gas usage via pulse counting
- Environmental conditions (pressure, rain, wind)

The decoders handle the RF protocol details including signal demodulation, packet validation, and data parsing to extract the relevant measurements.

## Core Energy Meter Architecture

The energy meter decoders follow the same general pattern as other decoders in rtl_433, but with specific attention to the unique requirements of utility meters such as accumulating readings and pulse counting.

```mermaid
flowchart TD
    A["RF Signal"] --> B["SDR Device"]
    B --> C["Signal Processing"]
    C --> D["Pulse Detection"]
    D --> E["Bitbuffer Construction"]
    E --> F["Protocol Detection"]
    
    subgraph "Energy Meter Decoders"
        G1["Efergy Optical"]
        G2["OpenEnergyMonitor emonTx"]
        G3["CurrentCost"]
        G4["IKEA Sparsnäs"]
        G5["Blueline PowerCost"]
        G6["GEO minim+"]
    end
    
    F --> G1
    F --> G2
    F --> G3
    F --> G4
    F --> G5
    F --> G6
    
    G1 --> H["Data Formatting"]
    G2 --> H
    G3 --> H
    G4 --> H
    G5 --> H
    G6 --> H
    
    H --> I["Output Systems"]
```

Sources: [src/devices/efergy_optical.c:1-136](), [src/devices/emontx.c:1-169](), [src/devices/current_cost.c:1-136](), [src/devices/ikea_sparsnas.c:1-294](), [src/devices/blueline.c:1-928](), [src/devices/geo_minim.c:1-368]()

## Protocol Structures

Energy and utility meter protocols typically follow a structured format with fields for identification, measurements, and data integrity validation.

```mermaid
flowchart LR
    A["Preamble"] --> B["Device ID"]
    B --> C["Message Type"]
    C --> D["Data Payload"]
    D --> E["CRC/Checksum"]
    
    subgraph "Data Payload Examples"
        F1["Power (W)"]
        F2["Energy (kWh)"]
        F3["Temperature (°C)"]
        F4["Pulse Count"]
        F5["Battery Status"]
    end
```

Sources: [src/devices/efergy_optical.c:1-136](), [src/devices/emontx.c:1-169](), [src/devices/current_cost.c:1-136](), [src/devices/ikea_sparsnas.c:1-294]()

## Common Protocol Elements

While each device implements its own protocol, many share common elements:

1. **Preamble/Sync Pattern**: A fixed bit sequence to identify the start of a transmission
2. **Device ID/Address**: A unique identifier for the transmitter
3. **Message Type**: Indicator of what data is being transmitted
4. **Measurement Data**: The actual sensor readings
5. **Checksum/CRC**: Error detection codes to validate data integrity

## Supported Energy Meters

### Efergy Optical Energy Meter

The Efergy Optical is an IR-based energy consumption meter that monitors energy usage by counting pulses from your electricity meter's LED indicator.

```mermaid
flowchart TD
    subgraph "Efergy Optical Protocol"
        P["Preamble"]
        I["Device ID (3 bytes)"]
        T["Measurement Interval (1 byte)"]
        Z["Zero bytes (4 bytes)"]
        PC["Pulse Count (1 byte)"]
        SF["Sample Frequency (1 byte)"]
        CRC["CRC-16 XOR with FF (2 bytes)"]
    end
    
    P --> I --> T --> Z --> PC --> SF --> CRC
    
    PC -- "Conversion" --> Power["Energy Calculation\n(pulses/imp-per-kwh) * (3600/seconds)"]
```

Key features:
- FSK pulse PWM modulation
- 96-100 bit message length
- Reports pulse counts for energy calculation
- Multiple pulse rate settings (500, 1000, 2000 imp/kWh)

Sources: [src/devices/efergy_optical.c:1-136]()

### OpenEnergyMonitor emonTx

The emonTx is an open-source energy monitoring transmitter that can measure electricity consumption using current transformer (CT) sensors.

```mermaid
flowchart TD
    subgraph "emonTx Packet Structure"
        P["Preamble (0xAA 0xAA 0xAA)"]
        S["Start Symbol (0xB38)"]
        G["Group ID (1 byte)"]
        N["Node ID (1 byte)"]
        L["Length (1 byte)"]
        D["Data (CT1-CT4, Vrms, Temp, Pulse)"]
        C["CRC (2 bytes)"]
    end
    
    P --> S --> G --> N --> L --> D --> C
    
    D --> CT["Current Readings (CT1-CT4)"]
    D --> V["Voltage Reading (Vrms)"]
    D --> T["Temperature Readings (6 sensors)"]
    D --> PC["Pulse Count"]
```

Key features:
- FSK pulse PCM modulation
- JeeLibs RF12 packet format
- Reports up to 4 current measurements (CT1-CT4)
- Optional temperature sensors (up to 6)
- Pulse counting for gas/water meters
- Battery voltage monitoring

Sources: [src/devices/emontx.c:1-169]()

### CurrentCost Energy Monitor

The CurrentCost monitors are popular home energy monitors that include transmitters connected to CT clamps and a display unit.

```mermaid
flowchart TD
    subgraph "CurrentCost Protocol"
        P["Preamble (0xCC 0xCC 0xCC 0xCE)"]
        S["Sync Word (0x91 0x5D)"]
        D["Device ID (4 bits)"]
        T["Data Valid Indicator (3 bits)"]
        W["Power Readings (3 channels)"]
        C["Counter (for impulse meters)"]
    end
    
    P --> S --> D --> T --> W
    T -- "If counter type" --> C
```

Key features:
- FSK pulse PCM modulation
- Manchester encoding
- Two distinct message types:
  - Power meter (3 channels)
  - Counter (for impulse meters like gas/water)
- EnviR model has different preamble but same data format

Sources: [src/devices/current_cost.c:1-136]()

### IKEA Sparsnäs Energy Monitor

The IKEA Sparsnäs consists of a display unit and a sender unit with an IR photo sensor that monitors the LED impulses from electricity meters.

```mermaid
flowchart TD
    subgraph "IKEA Sparsnäs Packet"
        P["Preamble (0xAA 0xAA 0xD2 0x01)"]
        L["Length (1 byte = 0x11)"]
        SL["Sender ID Low (1 byte)"]
        U["Unknown (1 byte)"]
        MV["Major Version (1 byte = 0x07)"]
        mv["Minor Version (1 byte = 0x0E)"]
        SID["Sender ID (4 bytes)"]
        SQ["Sequence Number (2 bytes)"]
        EF["Effect/Power (2 bytes)"]
        PC["Pulse Count (4 bytes)"]
        B["Battery Level (1 byte)"]
        CRC["CRC-16 (2 bytes)"]
    end
    
    P --> L --> SL --> U --> MV --> mv --> SID --> SQ --> EF --> PC --> B --> CRC
    
    EF -- "Conversion" --> Power["Power Calculation"]
    PC -- "Conversion" --> Energy["Energy Calculation\n(pulses / pulses_per_kwh)"]
```

Key features:
- FSK pulse PCM modulation
- 160-bit messages
- Encrypted payload requiring sensor ID for decryption
- Reports both instantaneous power and cumulative energy

Sources: [src/devices/ikea_sparsnas.c:1-294]()

### GEO Minim+ Energy Monitor

The GEO minim+ is an energy monitor comprising a sensor unit with a current transformer and a display unit.

```mermaid
flowchart TD
    subgraph "GEO Minim+ CT Sensor Protocol"
        P["Preamble & Sync (0x7B 0xB9)"]
        H["Header (3 bytes)"]
        L["Length (1 byte = 0x05)"]
        D["Data (5 bytes)"]
        CRC["CRC-16 (2 bytes)"]
    end
    
    P --> H --> L --> D --> CRC
    
    subgraph "GEO Minim+ Display Protocol"
        PD["Preamble & Sync (0x7B 0xB9)"]
        HD["Header (3 bytes)"]
        LD["Length (1 byte = 0x2A)"]
        DD["Data (42 bytes)"]
        CRCD["CRC-16 (2 bytes)"]
    end
    
    DD --> PWR["Power (W)"]
    DD --> WH["Energy (Wh)"]
    DD --> TM["Timestamp"]
```

Key features:
- FSK pulse PCM modulation
- Two distinct devices (sensor and display) with different protocols
- Sensor reports instantaneous power
- Display reports power, energy, and timestamp

Sources: [src/devices/geo_minim.c:1-368]()

## Utility Meters and Sensors

### Danfoss CFR Thermostat

The Danfoss CFR Thermostat is a wireless heating control system that transmits temperature and setpoint information.

```mermaid
flowchart TD
    subgraph "Danfoss CFR Protocol"
        P["Preamble (0xAA pattern)"]
        D["Encoded Data (21 nibbles)"]
        D1["Device ID (2 bytes)"]
        D2["Message Count (1 nibble)"]
        D3["Switch Setting (1 nibble)"]
        D4["Temperature (2 bytes)"]
        D5["Setpoint (2 bytes)"]
        CRC["CRC-16 (2 bytes)"]
    end
    
    P --> D
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> D5
    D --> CRC
```

Key features:
- FSK pulse PCM modulation
- 6b/4b encoding of nibbles
- Reports current temperature and setpoint
- Switch mode indicator (Day/Timer/Night)

Sources: [src/devices/danfoss.c:1-169]()

### Bresser 5-in-1 Weather Station

The Bresser Weather Center is a multifunction outdoor sensor that measures temperature, humidity, wind speed/direction, and rainfall.

```mermaid
flowchart TD
    subgraph "Bresser 5-in-1 Protocol"
        P["Preamble (0xAA 0xAA 0xAA 0x2D 0xD4)"]
        HDR["Header & Checksum (13 bytes)"]
        ID["Sensor ID (1 byte)"]
        STD["Startup Indicator (1 bit)"]
        STP["Sensor Type (7 bits)"]
        DATA["Measurement Data"]
        DATA1["Temperature (10 bits)"]
        DATA2["Humidity (8 bits)"]
        DATA3["Wind Speed/Direction (16 bits)"]
        DATA4["Rain (16 bits)"]
        BAT["Battery (1 bit)"]
    end
    
    P --> HDR
    HDR --> ID
    HDR --> STD
    HDR --> STP
    HDR --> DATA
    DATA --> DATA1
    DATA --> DATA2
    DATA --> DATA3
    DATA --> DATA4
    HDR --> BAT
```

Key features:
- FSK pulse PCM modulation
- Self-contained checksum validation
- Comprehensive weather data in a single transmission
- Also supports Professional Rain Gauge variant with different scaling

Sources: [src/devices/bresser_5in1.c:1-194]()

### LaCrosse WS7000 Weather Sensors

The LaCrosse WS7000/WS2500 weather sensors include a range of specialized measurement devices for temperature, humidity, rainfall, wind, and brightness.

```mermaid
flowchart TD
    subgraph "LaCrosse WS7000 Protocol"
        P["Preamble (10 bits '0', 1 bit '1')"]
        ST["Sensor Type (4 bits)"]
        A["Address (4 bits)"]
        D["Data (Variable length)"]
        X["XOR Checksum (4 bits)"]
        C["Additive Checksum (4 bits)"]
    end
    
    P --> ST --> A --> D --> X --> C
    
    ST -- "Type 0" --> T["Temperature Sensor"]
    ST -- "Type 1" --> TH["Temperature/Humidity Sensor"]
    ST -- "Type 2" --> R["Rain Sensor"]
    ST -- "Type 3" --> W["Wind Sensor"]
    ST -- "Type 4" --> M["Meteo Sensor (Temp/Humid/Press)"]
    ST -- "Type 5" --> B["Brightness Sensor"]
```

Key features:
- OOK pulse PWM modulation
- Different sensor types all using same basic protocol
- 4-bit nibble encoding with separators
- Simple checksum validations

Sources: [src/devices/lacrosse_ws7000.c:1-242]()

## Flexible Decoder Support

For energy and utility meters with simpler protocols, the flexible decoder system can be used to create custom decoders without modifying the codebase.

```mermaid
flowchart TD
    subgraph "Flex Decoder System"
        C["Command Line Parameters"]
        F["Flex Decoder Framework"]
        P["Protocol Definition"]
        D["Data Extraction"]
        O["Output Formatting"]
    end
    
    C --> F
    F --> P
    P --> D
    D --> O
    
    P --> M["Modulation Type"]
    P --> T["Timing Parameters"]
    P --> MT["Message Template"]
    
    D --> G["Data Getters"]
    D --> MP["Data Mapping"]
    
    subgraph "Example Command"
        CMD["rtl_433 -X 'n=energy_meter,m=OOK_PWM,s=400,l=800,g=1000,r=7000'"]
    end
    
    CMD --> C
```

The flex decoder system allows for defining:
- Custom modulation parameters
- Message structure and validation
- Data extraction rules
- Value mapping and formatting

Sources: [src/devices/flex.c:1-820]()

## Data Extraction and Processing

Energy and utility meters often require specialized data extraction techniques due to their complex encoding schemes.

### Common Processing Patterns

1. **Pulse Counting to Energy**:
   ```
   Energy (kWh) = Pulse Count / Pulses per kWh
   ```

2. **Power Calculation from Pulse Interval**:
   ```
   Power (W) = (3600 / Gap Time in seconds) * Meter Constant
   ```

3. **Bit Manipulation**:
   Many utility meters use non-standard bit layouts requiring bit extraction, reflection, or mathematical transformations.

## Output Fields

The energy and utility meters typically output the following fields:

| Field | Description | Units | Devices |
|-------|-------------|-------|---------|
| `power_W` | Instantaneous power | Watts | emonTx, CurrentCost, IKEA Sparsnäs, GEO minim+ |
| `energy_kWh` | Accumulated energy | kWh | Efergy, IKEA Sparsnäs, GEO minim+ |
| `temperature_C` | Temperature | °C | emonTx, Danfoss, Bresser, LaCrosse |
| `humidity` | Relative humidity | % | Bresser, LaCrosse |
| `battery_ok` | Battery status | Boolean | Multiple devices |
| `pulse` | Pulse counter | Count | emonTx, Efergy |
| `pressure_hPa` | Atmospheric pressure | hPa | Bresser, LaCrosse |
| `rain_mm` | Rainfall | mm | Bresser, LaCrosse |
| `wind_avg_m_s` | Average wind speed | m/s | Bresser |
| `wind_dir_deg` | Wind direction | Degrees | Bresser, LaCrosse |

Sources: [src/devices/efergy_optical.c:119-125](), [src/devices/emontx.c:141-158](), [src/devices/current_cost.c:117-126](), [src/devices/bresser_5in1.c:172-184](), [src/devices/lacrosse_ws7000.c:216-231]()

## Implementing New Energy Meter Decoders

To implement a new energy meter decoder:

1. Create a new device file in `src/devices/`
2. Implement the decoder callback function
3. Define the device structure with appropriate modulation parameters
4. Define the output fields
5. Add the device to the device registry

For simpler protocols, consider using the flex decoder framework instead of writing a custom decoder.

Example device structure for an energy meter:

```c
r_device const my_energy_meter = {
    .name        = "My Energy Meter",
    .modulation  = FSK_PULSE_PCM,
    .short_width = 400,
    .long_width  = 800,
    .reset_limit = 2000,
    .decode_fn   = &my_energy_meter_decode,
    .fields      = output_fields,
};
```

Sources: [src/devices/efergy_optical.c:127-136](), [src/devices/emontx.c:160-168](), [src/devices/current_cost.c:128-136]()

---

# Page: Security and Remote Controls

# Security and Remote Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/devices/blueline.c](src/devices/blueline.c)
- [src/devices/bresser_5in1.c](src/devices/bresser_5in1.c)
- [src/devices/cardin.c](src/devices/cardin.c)
- [src/devices/companion_wtr001.c](src/devices/companion_wtr001.c)
- [src/devices/directv.c](src/devices/directv.c)
- [src/devices/elv.c](src/devices/elv.c)
- [src/devices/geo_minim.c](src/devices/geo_minim.c)
- [src/devices/gt_tmbbq05.c](src/devices/gt_tmbbq05.c)
- [src/devices/honeywell_wdb.c](src/devices/honeywell_wdb.c)
- [src/devices/ikea_sparsnas.c](src/devices/ikea_sparsnas.c)
- [src/devices/insteon.c](src/devices/insteon.c)
- [src/devices/lacrosse_ws7000.c](src/devices/lacrosse_ws7000.c)
- [src/devices/lacrossews.c](src/devices/lacrossews.c)
- [src/devices/m_bus.c](src/devices/m_bus.c)
- [src/devices/oregon_scientific_v1.c](src/devices/oregon_scientific_v1.c)
- [src/devices/secplus_v1.c](src/devices/secplus_v1.c)
- [src/devices/secplus_v2.c](src/devices/secplus_v2.c)
- [src/devices/springfield.c](src/devices/springfield.c)
- [src/devices/x10_rf.c](src/devices/x10_rf.c)

</details>



This page documents the security systems and remote control devices supported by rtl_433. This includes various wireless protocols used by garage door openers, home security systems, doorbells, TV remote controls, and other command-and-control RF devices operating primarily in the 300-900 MHz range.

For information about weather sensors and meteorological devices, see [Weather Sensors](#4.2). For information about energy monitoring devices, see [Energy and Utility Meters](#4.3).

## Protocol Categories

The security and remote control protocols in rtl_433 can be broadly categorized as follows:

```mermaid
flowchart TD
    subgraph "Security & Remote Controls"
        RollingCode["Rolling Code Protocols"]
        FixedCode["Fixed Code Protocols"]
        HomeAuto["Home Automation"]
        Security["Security Systems"]
        Entertainment["Entertainment Systems"]
    end
    
    RollingCode --> |"Changing codes"| SecurityPlus["Security+ v1/v2"]
    FixedCode --> |"Static codes"| Cardin["Cardin S466-TX2"]
    FixedCode --> |"Static codes"| X10["X10 RF"]
    HomeAuto --> Insteon["Insteon"]
    HomeAuto --> X10
    Security --> |"Motion/Door"| Honeywell["Honeywell ActivLink"]
    Security --> |"Weather with security"| Springfield["Springfield Soil"]
    Entertainment --> DirecTV["DirecTV Remote"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [src/devices/secplus_v1.c](), [src/devices/secplus_v2.c](), [src/devices/cardin.c](), [src/devices/x10_rf.c](), [src/devices/insteon.c](), [src/devices/honeywell_wdb.c](), [src/devices/springfield.c](), [src/devices/directv.c]()

## Modulation and Signal Processing

Security and remote control devices use various modulation techniques to transmit their data. The most common types encountered in this device category are:

| Modulation Type | Description | Example Devices |
|-----------------|-------------|-----------------|
| OOK_PULSE_PWM   | On-off keying with pulse-width modulation | Cardin S466-TX2, X10 RF |
| OOK_PULSE_PPM   | On-off keying with pulse-position modulation | Springfield, X10 RF |
| FSK_PULSE_PCM   | Frequency-shift keying with pulse-code modulation | Insteon, DirecTV RC66RX, Security+ v2 |
| FSK_PCM         | Frequency-shift keying with pulse-code modulation (no pulse discrimination) | Honeywell ActivLink |
| OOK_PULSE_MANCHESTER_ZEROBIT | On-off keying with Manchester encoding (zero bit variant) | Oregon Scientific v1 |

```mermaid
graph LR
    RF[("RF Signal\n300-900 MHz")] --> Demod["Signal\nDemodulation"]
    Demod --> OOK["OOK Processing"]
    Demod --> FSK["FSK Processing"]
    
    OOK --> PWM["Pulse Width\nModulation"]
    OOK --> PPM["Pulse Position\nModulation"]
    OOK --> MANCH["Manchester\nEncoding"]
    
    FSK --> PCM["Pulse Code\nModulation"]
    
    PWM --> FIXED["Fixed Code\nDecoding"]
    PPM --> FIXED
    MANCH --> FIXED
    
    PWM --> ROLLING["Rolling Code\nDecoding"]
    PCM --> ROLLING
    
    FIXED --> DATA["Decoded\nData"]
    ROLLING --> DATA
```

Sources: [src/devices/cardin.c](), [src/devices/x10_rf.c](), [src/devices/insteon.c](), [src/devices/directv.c](), [src/devices/secplus_v2.c](), [src/devices/honeywell_wdb.c](), [src/devices/oregon_scientific_v1.c]()

## Rolling Code vs. Fixed Code

Security and remote control systems typically use either fixed codes or rolling codes:

### Fixed Code Systems

Fixed code systems transmit the same code every time a button is pressed. These are simpler but less secure as they can be more easily intercepted and replayed by an attacker.

Examples include:
- Cardin S466-TX2 garage door openers
- X10 RF home automation
- Many older garage door openers and alarm systems

### Rolling Code Systems

Rolling code (or hopping code) systems use a different code each time a button is pressed, making them more resistant to replay attacks. This is achieved through cryptographic algorithms.

Examples include:
- Security+ v1 and v2 (used in many modern garage door openers)
- Most modern car key fobs
- Newer security systems

```mermaid
sequenceDiagram
    participant T as Transmitter
    participant R as Receiver
    
    Note over T,R: Fixed Code System
    T->>R: Fixed Code (Button Press 1)
    R->>R: Verify Code
    T->>R: Same Fixed Code (Button Press 2)
    R->>R: Verify Code
    
    Note over T,R: Rolling Code System
    T->>R: Code1 (Button Press 1)
    R->>R: Verify Code1 & Store
    T->>T: Generate Next Code
    T->>R: Code2 (Button Press 2)
    R->>R: Verify Code2 is Next & Store
```

Sources: [src/devices/secplus_v1.c](), [src/devices/secplus_v2.c](), [src/devices/cardin.c](), [src/devices/x10_rf.c]()

## Key Protocol Implementations

### Security+ 1.0 and 2.0

The Security+ protocols (v1 and v2) are rolling code systems used in garage door openers.

- Security+ 1.0:
  - Time-dependent decoder that caches partial messages
  - Uses differential pulse width modulation
  - Operates on 310, 315, and 390 MHz

- Security+ 2.0:
  - Uses FSK_PCM modulation
  - Trinary encoding scheme (values 0,1,2)
  - 40-bit fixed code combined with 28-bit rolling code

```mermaid
graph TD
    subgraph "Security+ v2 Decoding"
        RF[("RF Signal\n310/315/390 MHz")] --> DEMOD["Demodulate FSK_PCM"]
        DEMOD --> MANCH["Manchester Decode"]
        MANCH --> SPLIT["Split Message Halves"]
        SPLIT --> H1["First Half"]
        SPLIT --> H2["Second Half"]
        H1 --> DECODE1["Decode Half 1"]
        H2 --> DECODE2["Decode Half 2"]
        DECODE1 --> COMB["Combine Results"]
        DECODE2 --> COMB
        COMB --> FINAL["Extract fixed_total\nand rolling_total"]
    end
```

Sources: [src/devices/secplus_v1.c](), [src/devices/secplus_v2.c]()

### X10 RF

X10 RF is a protocol used for home automation and simple remote controls:

- 32-bit message length
- OOK_PULSE_PPM modulation
- Each packet starts with a sync pulse
- Message includes house code, device code, and command
- Can control on/off and dimming functions

```mermaid
graph LR
    subgraph "X10 RF Message Format"
        SYNC["Sync Pulse\n9000μs"] --> GAP["Gap\n4500μs"]
        GAP --> DATA["32-bit Data"]
        DATA --> |"Decode"| HC["House Code\nA-P"]
        DATA --> |"Decode"| DC["Device Code\n1-16"]
        DATA --> |"Decode"| CMD["Command\nON/OFF/DIM/etc."]
    end
```

Sources: [src/devices/x10_rf.c]()

### Insteon

Insteon is a home automation technology that can communicate through power lines and RF:

- FSK_PCM modulation at 915 MHz
- Messages include from_id, to_id, command data
- 24-bit source and destination addresses
- Command and data fields with a checksum

```mermaid
graph TD
    subgraph "Insteon RF Protocol"
        PREAMBLE["Preamble\n0xCE 0xAA"] --> BLOCK1["Block 1\nFlags + Addresses"]
        BLOCK1 --> |"Standard Msg"| CMD["Command\nBytes"]
        BLOCK1 --> |"Extended Msg"| EXTDATA["Extended\nData"]
        CMD --> CRC["CRC Checksum"]
        EXTDATA --> EXTCRC["Extended\nCRC Checksum"]
    end
```

Sources: [src/devices/insteon.c]()

### DirecTV Remote

The DirecTV RC66RX Remote Control decoder:

- FSK_PCM modulation
- Uses differential pulse width modulation (DPWM)
- Decodes button presses with 40-bit data
- Reports button name, ID, and event type

```mermaid
graph LR
    subgraph "DirecTV RC66RX Decoding"
        RF["RF Signal"] --> DEMOD["Demodulate FSK_PCM"]
        DEMOD --> SYNC["Find Sync Pattern"]
        SYNC --> DPWM["DPWM Decode"]
        DPWM --> EXTRACT["Extract 40-bit Data"]
        EXTRACT --> VALIDATE["Validate Checksum"]
        VALIDATE --> DECODE["Decode Button ID"]
    end
```

Sources: [src/devices/directv.c]()

## Implementation Structure

Each device protocol in rtl_433 follows a similar implementation pattern. The following diagram shows the relationship between device implementations and the core decoder system:

```mermaid
classDiagram
    class r_device {
        +char* name
        +modulation_t modulation
        +int short_width
        +int long_width
        +int reset_limit
        +int(*decode_fn)()
        +output_fields
    }
    
    class decoder {
        +decode_fn()
        +bitbuffer_t* bitbuffer
        +data_t* data
        +output_data()
    }
    
    class security_device {
        +name
        +device_specific_fields
    }
    
    r_device <|-- cardin : implements
    r_device <|-- secplus_v1 : implements
    r_device <|-- secplus_v2 : implements
    r_device <|-- X10_RF : implements
    r_device <|-- insteon : implements
    r_device <|-- directv : implements
    r_device <|-- honeywell_wdb : implements
    
    decoder --> r_device : uses
    security_device --> decoder : outputs to
```

Sources: [src/devices/cardin.c](), [src/devices/secplus_v1.c](), [src/devices/secplus_v2.c](), [src/devices/x10_rf.c](), [src/devices/insteon.c](), [src/devices/directv.c](), [src/devices/honeywell_wdb.c]()

## Common Implementation Pattern

Most security and remote control device decoders follow this implementation pattern:

1. Define a decoder callback function (e.g., `cardin_decode`, `x10_rf_callback`)
2. Validate message length and structure
3. Perform integrity checks (parity, checksum, etc.)
4. Extract device-specific data fields
5. Create a data structure with decoded values
6. Output the data

Example from Cardin S466-TX2 implementation [src/devices/cardin.c:26-110]():

```
static int cardin_decode(r_device *decoder, bitbuffer_t *bitbuffer)
{
    // Validate message length
    if (bitbuffer->bits_per_row[0] != 24)
        return DECODE_ABORT_LENGTH;

    // Validate message structure
    if ((b[2] & 0x30) != 0 ||
            ((b[2] & 0x0f) != 0x03 &&
                    (b[2] & 0x0f) != 0x09 &&
                    (b[2] & 0x0f) != 0x0c &&
                    (b[2] & 0x0f) != 0x06)) {
        return DECODE_ABORT_EARLY;
    }

    // Extract device-specific data (dipswitch settings)
    char dip[10] = {'-','-','-','-','-','-','-','-','-', '\0'};
    char const *const rbutton[4] = { "11R", "10R", "01R", "00L?" };
    
    // [dipswitch decoding logic]

    // Create data structure
    data_t *data = data_make(
            "model",      "",                       DATA_STRING, "Cardin-S466",
            "dipswitch",  "dipswitch",              DATA_STRING, dip,
            "rbutton",    "right button switches",  DATA_STRING, rbutton[((b[2] & 15) / 3)-1],
            NULL);

    // Output data
    decoder_output_data(decoder, data);
    return 1;
}
```

## M-Bus Protocol for Security Devices

The M-Bus (Wireless Meter-Bus) protocol is used by some security and home automation devices. RTL_433 includes a comprehensive decoder for this protocol.

```mermaid
graph TD
    subgraph "M-Bus Protocol Structure"
        FORMAT["Format A/B"] --> BLOCK1["Block 1:\nL, C, M, ID, Ver, Type"]
        BLOCK1 --> CRC1["CRC Check"]
        CRC1 --> BLOCK2["Block 2:\nControl Info, Access Number"]
        BLOCK2 --> PAYLOAD["Payload Data"]
        PAYLOAD --> CRC2["Final CRC"]
    end
```

The M-Bus decoder can handle various security-related device types, including:
- Smoke detectors (device type 0x1A)
- Room sensors (device type 0x1B)
- Gas detectors (device type 0x1C)
- Alarm systems (breakers, valves, etc.)

Sources: [src/devices/m_bus.c:124-139]()

## Adding New Security Devices

To add support for a new security device or remote control:

1. Determine the modulation type (OOK, FSK, etc.)
2. Analyze the packet structure and encoding
3. Create a new file in the src/devices/ directory
4. Implement a decoder function that follows the common pattern
5. Define the r_device structure with appropriate parameters
6. Register the device in the devices array

Example r_device structure from Cardin [src/devices/cardin.c:119-129]():

```
r_device const cardin = {
        .name        = "Cardin S466-TX2",
        .modulation  = OOK_PULSE_PWM,
        .short_width = 730,
        .long_width  = 1400,
        .sync_width  = 6150,
        .gap_limit   = 1600,
        .reset_limit = 32000,
        .decode_fn   = &cardin_decode,
        .fields      = output_fields,
};
```

## Troubleshooting

Common issues when working with security and remote control devices:

1. **Signal Interference**: These devices often operate in crowded RF bands. Try to position the receiver away from other RF sources.

2. **Missed Packets**: Many security devices use short transmissions. Ensure your sample rate is high enough to capture these brief signals.

3. **Decoding Failures**: Rolling code systems may require multiple captures to successfully decode. For Security+ v1, you might need to capture multiple button presses in quick succession.

4. **Frequency Precision**: Some security devices use very specific frequencies. Use `-f` option to specify the exact frequency (e.g., `-f 315M` for many Security+ devices).

5. **False Positives**: Some protocols can trigger false positives. Use device-specific parameters and filters to reduce this.

## Conclusion

The rtl_433 project supports a wide range of security and remote control devices, from simple fixed-code remotes to complex rolling code systems. The modular architecture allows for easy addition of new device types as they are discovered and analyzed.

---

# Page: Data Handling

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bitbuffer.h](include/bitbuffer.h)
- [include/data.h](include/data.h)
- [include/r_api.h](include/r_api.h)
- [src/bitbuffer.c](src/bitbuffer.c)
- [src/data.c](src/data.c)
- [src/data_tag.c](src/data_tag.c)
- [src/devices/honeywell_cm921.c](src/devices/honeywell_cm921.c)
- [src/devices/tpms_abarth124.c](src/devices/tpms_abarth124.c)
- [src/r_api.c](src/r_api.c)
- [tests/data-test.c](tests/data-test.c)

</details>



This page describes how rtl_433 handles and processes data internally, from low-level bit manipulations to structured data representations for output. It covers the central data structures, data flow, and manipulation functions that bridge the gap between raw RF signal bits and meaningful decoded information.

For information about specific device decoders that generate the data, see [Device Decoders](#4). For details about outputting the processed data, see [Output Systems](#7).

## Core Data Structures

The rtl_433 project uses two main data structures for handling information:

1. **Bitbuffer**: A two-dimensional bit buffer for storing and manipulating raw bits decoded from RF signals
2. **Data**: A hierarchical structure for representing structured data (typically key-value pairs)

```mermaid
classDiagram
    class bitbuffer_t {
        +uint16_t num_rows
        +uint16_t free_row
        +uint16_t bits_per_row[BITBUF_ROWS]
        +uint16_t syncs_before_row[BITBUF_ROWS]
        +bitarray_t bb
    }
    
    class data_t {
        +struct data* next
        +char* key
        +char* pretty_key
        +char* format
        +data_value_t value
        +data_type_t type
        +unsigned retain
    }
    
    class data_value_t {
        +int v_int
        +double v_dbl
        +void* v_ptr
    }
    
    class data_array_t {
        +int num_values
        +data_type_t type
        +void* values
    }
    
    data_t --> data_t: next
    data_t *-- data_value_t: value
    data_value_t --> data_array_t: v_ptr (if type is DATA_ARRAY)
    data_value_t --> data_t: v_ptr (if type is DATA_DATA)
```

Sources: [include/bitbuffer.h:32-39](), [include/data.h:32-78]()

### Bitbuffer System

The bitbuffer system (`bitbuffer_t`) is designed to store and manipulate binary data extracted from RF signals. For more details, see [Bitbuffer System](#5.1).

```mermaid
classDiagram
    class bitbuffer_t {
        +uint16_t num_rows
        +uint16_t free_row
        +uint16_t bits_per_row[BITBUF_ROWS]
        +uint16_t syncs_before_row[BITBUF_ROWS]
        +bitarray_t bb
        +bitbuffer_clear()
        +bitbuffer_add_bit()
        +bitbuffer_add_row()
        +bitbuffer_extract_bytes()
        +bitbuffer_manchester_decode()
    }
```

Key features of the bitbuffer:
- Organized as rows of bits (multiple messages or parts)
- Each row can hold up to `BITBUF_MAX_ROW_BITS` bits
- Contains functions for bit-level manipulation
- Supports specialized decoding like Manchester encoding

Sources: [include/bitbuffer.h:12-168](), [src/bitbuffer.c:17-516]()

### Data Structure System

The data structure system (`data_t`) provides a flexible way to represent hierarchical data extracted from RF signals in a format ready for output. For more details, see [Data Structures and APIs](#5.2).

```mermaid
classDiagram
    class data_t {
        +struct data* next
        +char* key
        +char* pretty_key
        +char* format
        +data_value_t value
        +data_type_t type
        +unsigned retain
    }
    
    class data_type_t {
        <<enumeration>>
        DATA_DATA
        DATA_INT
        DATA_DOUBLE
        DATA_STRING
        DATA_ARRAY
        DATA_COUNT
        DATA_FORMAT
        DATA_COND
    }
    
    class data_value_t {
        +int v_int
        +double v_dbl
        +void* v_ptr
    }
    
    data_t --> data_type_t: type
    data_t *-- data_value_t: value
```

Key features of the data structure:
- Linked list of key-value pairs
- Support for various data types: int, double, string, array, nested data
- Formatting information for output
- Reference counting for memory management

Sources: [include/data.h:44-78](), [src/data.c:33-78]()

## Data Flow

The following diagram illustrates the data flow from RF signals to output:

```mermaid
flowchart LR
    subgraph "RF Signal Processing"
        RF["RF Signal"] --> IQ["I/Q Samples"]
        IQ --> Demod["Demodulation"]
        Demod --> Pulse["Pulse Detection"]
    end
    
    subgraph "Bit Handling"
        Pulse --> BitBuf["bitbuffer_t"]
        BitBuf --> ManchDec["Manchester Decoding"]
        BitBuf --> BitSearch["Pattern Search"]
        BitBuf --> BitExtract["Byte Extraction"]
    end
    
    subgraph "Data Handling"
        BitBuf --> DevDec["Device Decoder"]
        DevDec --> DataStruct["data_t Structure"]
        DataStruct --> DataProc["Data Processing"]
        DataProc --> DataOut["Data Output"]
    end
    
    DataOut --> Out["JSON/CSV/KV/etc."]
```

Sources: [src/r_api.c:686-884](), [src/data.c:119-389]()

### From Bitbuffer to Data Structure

When a device decoder processes a detected signal:

1. The signal is first stored in a bitbuffer
2. The device-specific decoder examines the bits for patterns
3. When a valid signal is found, the decoder extracts meaningful information
4. The decoder creates a data structure with appropriate key-value pairs
5. The data structure is passed to the output system

```mermaid
sequenceDiagram
    participant PD as PulseDetector
    participant Buf as Bitbuffer
    participant Dec as DeviceDecoder
    participant DS as DataStructure
    participant Out as OutputSystem
    
    PD->>Buf: bitbuffer_add_bit()
    Note over Buf: Raw bits stored
    Dec->>Buf: bitbuffer_search()
    Note over Dec: Find pattern
    Dec->>Buf: bitbuffer_extract_bytes()
    Note over Dec: Extract data
    Dec->>DS: data_make()
    Note over DS: Create structured data
    Dec->>DS: data_append()
    Note over DS: Add more fields
    Dec->>Out: data_acquired_handler()
    Note over Out: Process and output data
```

Sources: [src/r_api.c:686-884](), [src/devices/tpms_abarth124.c:39-104]()

## Data Manipulation

### Bitbuffer Operations

The bitbuffer supports various operations for manipulating binary data:

| Function | Description |
| --- | --- |
| `bitbuffer_clear(bits)` | Clear the content of the bitbuffer |
| `bitbuffer_add_bit(bits, bit)` | Add a single bit at the end |
| `bitbuffer_add_row(bits)` | Add a new row to the bitbuffer |
| `bitbuffer_extract_bytes(bits, row, pos, out, len)` | Extract bytes from specific position |
| `bitbuffer_search(bits, row, start, pattern, len)` | Search for a bit pattern |
| `bitbuffer_manchester_decode(inbuf, row, start, outbuf, max)` | Decode Manchester encoded bits |
| `bitbuffer_compare_rows(bits, row_a, row_b, max_bits)` | Compare two rows of bits |

Sources: [src/bitbuffer.c:17-516]()

### Data Structure Manipulation

The data structure API provides functions for creating and manipulating structured data:

| Function | Description |
| --- | --- |
| `data_make(key, pretty_key, ...)` | Create a new data structure with multiple fields |
| `data_prepend(tail, head)` | Prepend data to an existing structure |
| `data_int(first, key, pretty_key, format, val)` | Add an integer field |
| `data_dbl(first, key, pretty_key, format, val)` | Add a double field |
| `data_str(first, key, pretty_key, format, val)` | Add a string field |
| `data_array(num_values, type, ptr)` | Create a data array |
| `data_free(data)` | Release a data structure |

Sources: [src/data.c:159-334]()

## Creating and Using Data Structures

The following example shows how to create a data structure for a decoded device:

```mermaid
flowchart TD
    start["Start Decoding"] --> validate["Validate Signal Pattern"]
    validate -->|"Valid"| extract["Extract Values (ID, Temperature, etc.)"]
    extract --> create["Create Data Structure"]
    create --> output["Output Data"]
    validate -->|"Invalid"| failure["Return 0 (Failure)"]
    
    subgraph "data_make()"
        create --> key1["Set 'model' = 'Device Model'"]
        key1 --> key2["Set 'id' = Device ID"]
        key2 --> key3["Set 'temperature_C' = Temperature Value"]
        key3 --> key4["Set additional fields"]
        key4 --> key5["Set 'mic' = 'Integrity Check'"]
    end
```

A real-world example from the `tpms_abarth124.c` decoder:

```c
data_t *data = data_make(
        "model",            "",             DATA_STRING, "Abarth-124Spider",
        "type",             "",             DATA_STRING, "TPMS",
        "id",               "",             DATA_STRING, id_str,
        "flags",            "",             DATA_STRING, flags,
        "pressure_kPa",     "Pressure",     DATA_FORMAT, "%.0f kPa", DATA_DOUBLE, (float)pressure * 1.38,
        "temperature_C",    "Temperature",  DATA_FORMAT, "%.0f C", DATA_DOUBLE, (float)temperature - 50.0,
        "status",           "",             DATA_INT, status,
        "mic",              "Integrity",    DATA_STRING, "CHECKSUM",
        NULL);
```

Sources: [src/devices/tpms_abarth124.c:69-78]()

## Unit Conversions

The rtl_433 system automatically handles unit conversions based on configuration settings. When a data structure is passed to the output handling system, fields can be automatically converted between different unit systems:

| From | To | Conversion Function |
| --- | --- | --- |
| Fahrenheit | Celsius | `fahrenheit2celsius()` |
| MPH | km/h | `mph2kmph()` |
| Inches | Millimeters | `inch2mm()` |
| inHg | hPa | `inhg2hpa()` |
| PSI | kPa | `psi2kpa()` |

These conversions are handled automatically by the `data_acquired_handler()` function based on the `conversion_mode` setting.

Sources: [src/r_api.c:706-835]()

## Data Output Process

When data is ready to be output, it goes through several processing steps:

```mermaid
flowchart TD
    Data["Device Data"] --> Event["data_acquired_handler()"]
    Event --> Convert["Apply Unit Conversions"]
    Convert --> AddDesc["Add Description/Protocol (if requested)"]
    Convert --> AddMeta["Add Metadata (if requested)"]
    AddDesc --> AddTime["Add Timestamp (if requested)"]
    AddMeta --> AddTime
    AddTime --> ApplyTags["Apply Data Tags"]
    ApplyTags --> Output["Output to Configured Handlers"]
    Output --> JSON["JSON Output"]
    Output --> CSV["CSV Output"]
    Output --> MQTT["MQTT Output"]
    Output --> Other["Other Output Formats"]
```

Sources: [src/r_api.c:686-884]()

## Printing Data

The `data_output_print()` function is responsible for sending data to the appropriate output handler. Each output handler implements specific functions to format the data according to its format:

```mermaid
classDiagram
    class data_output_t {
        +print_data()
        +print_array()
        +print_string()
        +print_double()
        +print_int()
        +output_start()
        +output_print()
        +output_free()
        +log_level
    }
    
    class json_output {
        +format_json_array()
        +format_json_object()
        +format_json_string()
        +format_json_double()
        +format_json_int()
    }
    
    class csv_output {
        +csv_data()
        +csv_array()
        +csv_string()
        +csv_double()
        +csv_int()
    }
    
    data_output_t <|-- json_output
    data_output_t <|-- csv_output
```

Sources: [include/data.h:179-191](), [src/data.c:464-606]()

## Example: Data Flow Through the System

The following diagram shows how data flows through a complete decode process:

```mermaid
sequenceDiagram
    participant RF as RF Signal
    participant BBuf as Bitbuffer
    participant Dec as Decoder
    participant DS as Data Structure
    participant API as R_API
    participant Out as Output Handlers
    
    RF->>BBuf: Signal converted to bits
    BBuf->>Dec: Decoder examines bits
    Dec->>BBuf: Extract specific bits/bytes
    Dec->>DS: Create data structure with fields
    DS->>API: Pass data to data_acquired_handler()
    API->>DS: Apply unit conversions
    API->>DS: Add metadata (time, etc.)
    API->>Out: Pass data to all output handlers
    Out->>Out: Format data according to output type
```

Sources: [src/r_api.c:686-884](), [src/data.c:395-447]()

## Working with Bitbuffers in Device Decoders

The following pattern is common in device decoders:

1. Search for a known preamble pattern
2. Extract bytes or decode Manchester encoding
3. Validate the data (checksum, etc.)
4. Create a data structure with the extracted information
5. Return the result

An example from the `tpms_abarth124` decoder:

```mermaid
flowchart TD
    start["tpms_abarth124_callback()"] --> inv["bitbuffer_invert()"]
    inv --> search["bitbuffer_search() - find preamble"]
    search --> decode["tpms_abarth124_decode()"]
    decode --> manchester["bitbuffer_manchester_decode()"]
    manchester --> validate["Validate checksum"]
    validate -->|"Valid"| extract["Extract values"]
    extract --> make["data_make() - Create data structure"]
    make --> output["decoder_output_data()"]
    validate -->|"Invalid"| fail["Return 0 (Failure)"]
```

Sources: [src/devices/tpms_abarth124.c:39-103]()

## Best Practices for Data Handling

When working with rtl_433's data handling:

1. **Use provided functions:** Leverage existing bitbuffer and data structure functions for manipulation
2. **Memory management:** Remember that `data_free()` should be called to release memory (usually handled by the output system)
3. **Consistent field naming:** Follow project conventions for field names (e.g., `temperature_C`)
4. **Include metadata:** Include important metadata like signal quality, checksums, etc.
5. **Use correct data types:** Choose appropriate data types (int, double, string) for values

---

# Page: Bitbuffer System

# Bitbuffer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bitbuffer.h](include/bitbuffer.h)
- [src/bitbuffer.c](src/bitbuffer.c)
- [src/devices/acurite.c](src/devices/acurite.c)
- [src/devices/alecto.c](src/devices/alecto.c)
- [src/devices/ambient_weather.c](src/devices/ambient_weather.c)
- [src/devices/fineoffset.c](src/devices/fineoffset.c)
- [src/devices/fineoffset_wh1050.c](src/devices/fineoffset_wh1050.c)
- [src/devices/fineoffset_wh1080.c](src/devices/fineoffset_wh1080.c)
- [src/devices/honeywell_cm921.c](src/devices/honeywell_cm921.c)
- [src/devices/oregon_scientific.c](src/devices/oregon_scientific.c)
- [src/devices/tpms_abarth124.c](src/devices/tpms_abarth124.c)

</details>



The Bitbuffer System is a core component of rtl_433 that provides a structured way to store, manipulate, and extract bit-level data from received RF signals. It serves as the primary interface between the raw signal processing and the higher-level protocol decoders. For information about the actual data structures used after decoding, see [Data Structures and APIs](#5.2).

## Overview

The Bitbuffer System provides a two-dimensional buffer for storing bits, organized into rows and columns. This structure is particularly well-suited for RF protocols that transmit data in packets or frames. The system includes functions for adding bits to the buffer, searching for patterns, extracting bytes, and decoding various encoding schemes such as Manchester and Non-Return-to-Zero.

```mermaid
graph TD
    subgraph "Signal Processing Pipeline"
        A["RF Signal"] --> B["Baseband Processing"]
        B --> C["Pulse Detection"]
        C --> D["Bitbuffer System"]
        D --> E["Protocol Decoders"]
        E --> F["Data Structures"]
        F --> G["Output Formatting"]
    end
    
    subgraph "Bitbuffer Operations"
        D --> H["Add Bits"]
        D --> I["Search Patterns"]
        D --> J["Extract Bytes"]
        D --> K["Decode Encodings"]
        D --> L["Compare & Verify"]
    end
```

Sources: [src/bitbuffer.c:1-21](), [include/bitbuffer.h:1-13]()

## Bitbuffer Structure

The Bitbuffer is implemented as a struct `bitbuffer_t` that contains a two-dimensional array of bits along with metadata about the rows and their lengths.

```mermaid
classDiagram
    class bitbuffer_t {
        +uint16_t num_rows
        +uint16_t free_row
        +uint16_t bits_per_row[BITBUF_ROWS]
        +uint16_t syncs_before_row[BITBUF_ROWS]
        +bitarray_t bb
    }
    
    class bitarray_t {
        +bitrow_t[BITBUF_ROWS]
    }
    
    class bitrow_t {
        +uint8_t[BITBUF_COLS]
    }
    
    bitbuffer_t --> bitarray_t : contains
    bitarray_t --> bitrow_t : contains
```

The structure components:
- `num_rows`: The number of active rows in the buffer
- `free_row`: The index of the next free row for adding data
- `bits_per_row`: Array storing the number of active bits in each row
- `syncs_before_row`: Array storing the number of sync pulses before each row
- `bb`: The actual two-dimensional bit buffer

By default, the buffer can store up to `BITBUF_ROWS` rows (50) with each row containing up to `BITBUF_COLS` 8-bit bytes (128). These values can be reduced when compiled with `RTL_433_REDUCE_STACK_USE` defined.

Sources: [include/bitbuffer.h:19-39](), [src/bitbuffer.c:17-20]()

## Core Functions

### Initialization and Basic Operations

- `bitbuffer_clear(bitbuffer_t *bits)`: Clears the content of the bitbuffer
- `bitbuffer_add_bit(bitbuffer_t *bits, int bit)`: Adds a single bit to the end of the current row
- `bitbuffer_add_row(bitbuffer_t *bits)`: Adds a new row to the bitbuffer
- `bitbuffer_add_sync(bitbuffer_t *bits)`: Increments sync counter, adds new row if not empty

### Data Extraction and Manipulation

- `bitbuffer_extract_bytes(bitbuffer_t *bitbuffer, unsigned row, unsigned pos, uint8_t *out, unsigned len)`: Extracts bytes from the bit buffer at a specific position
- `bitbuffer_invert(bitbuffer_t *bits)`: Inverts all bits in the bitbuffer (does not invert empty bits)
- `bitbuffer_nrzs_decode(bitbuffer_t *bits)`: Decodes Non-Return-to-Zero Space encoded data
- `bitbuffer_nrzm_decode(bitbuffer_t *bits)`: Decodes Non-Return-to-Zero Mark encoded data

### Pattern Searching and Decoding

- `bitbuffer_search(bitbuffer_t *bitbuffer, unsigned row, unsigned start, const uint8_t *pattern, unsigned pattern_bits_len)`: Searches for a pattern in the specified row
- `bitbuffer_manchester_decode(bitbuffer_t *inbuf, unsigned row, unsigned start, bitbuffer_t *outbuf, unsigned max)`: Decodes Manchester encoded data
- `bitbuffer_differential_manchester_decode(bitbuffer_t *inbuf, unsigned row, unsigned start, bitbuffer_t *outbuf, unsigned max)`: Decodes Differential Manchester encoded data

### Comparison and Analysis

- `bitbuffer_compare_rows(bitbuffer_t *bits, unsigned row_a, unsigned row_b, unsigned max_bits)`: Compares two rows in the bitbuffer
- `bitbuffer_count_repeats(bitbuffer_t *bits, unsigned row, unsigned max_bits)`: Counts the number of rows that match the specified row
- `bitbuffer_find_repeated_row(bitbuffer_t *bits, unsigned min_repeats, unsigned min_bits)`: Finds a row repeated at least min_repeats times
- `bitbuffer_find_repeated_prefix(bitbuffer_t *bits, unsigned min_repeats, unsigned min_bits)`: Finds a row with a repeated prefix

Sources: [include/bitbuffer.h:42-154](), [src/bitbuffer.c:22-505]()

## Common Decoding Patterns

The Bitbuffer System is typically used in device decoders following these common patterns:

### 1. Basic Pattern Searching and Extraction

```mermaid
flowchart TD
    A["Find Preamble Pattern"] --> B["Extract Bytes at Position"]
    B --> C["Validate Checksum"]
    C --> D["Decode Data Fields"]
```

This is the most common approach, where a known preamble pattern is used to locate the data within the bitbuffer, then the data is extracted and processed.

Example usage:
```
uint8_t const preamble[] = {0xAA, 0x2D, 0xD4};
unsigned bit_offset = bitbuffer_search(bitbuffer, 0, 0, preamble, sizeof(preamble) * 8);
bitbuffer_extract_bytes(bitbuffer, 0, bit_offset, data_bytes, data_len);
```

Sources: [src/devices/fineoffset.c:191-222](), [src/devices/ambient_weather.c:118-146]()

### 2. Manchester Decoding

```mermaid
flowchart TD
    A["Find Sync/Preamble"] --> B["Manchester Decode"]
    B --> C["Process Decoded Data"]
```

Many protocols use Manchester encoding, where a bitbuffer is first filled with the raw signal, then decoded using `bitbuffer_manchester_decode()`.

Example usage:
```
bitbuffer_t decoded = {0};
bitbuffer_manchester_decode(bitbuffer, 0, bit_offset, &decoded, max_bits);
```

Sources: [src/devices/tpms_abarth124.c:36-46](), [src/devices/honeywell_cm921.c:195-236]()

### 3. Repeated Message Detection

```mermaid
flowchart TD
    A["Collect Multiple Rows"] --> B["Find Repeated Row"]
    B --> C["Process Validated Data"]
```

Many RF protocols send the same message multiple times for reliability. The bitbuffer system can identify repeated messages to improve decoding accuracy.

Example usage:
```
int row = bitbuffer_find_repeated_row(bitbuffer, min_repeats, min_bits);
if (row >= 0) {
    // Process the repeated row
}
```

Sources: [src/devices/acurite.c:146-179](), [src/devices/alecto.c:99-115]()

## Bit Operations Example

Let's look at how bits are typically processed within the Bitbuffer System. Here's an illustration of adding bits to a buffer and then extracting bytes:

| Operation | Bit Buffer State | Description |
|-----------|------------------|-------------|
| Initialize | `[]` | Empty buffer |
| Add bit 1 | `[1]` | Add first bit to first row |
| Add bits 0,1,0 | `[1010]` | Add more bits to first row |
| Add row | `[1010]`<br>`[]` | Add a new empty row |
| Add bits 1,1,0,1 | `[1010]`<br>`[1101]` | Add bits to second row |
| Extract bytes | `BB[0][0]=0xA`<br>`BB[1][0]=0xD` | Extract as bytes |

The bitbuffer is particularly useful for processing protocols with complex bit patterns, as it provides a consistent interface for all device decoders.

Sources: [src/bitbuffer.c:22-72](), [src/bitbuffer.c:187-213]()

## Bitbuffer Usage in Device Decoders

Device decoders rely heavily on the Bitbuffer System to extract and process data from RF signals. The typical workflow is:

```mermaid
flowchart LR
    A["RF Signal"] --> B["Baseband Processing"]
    B --> C["Pulse Detection"]
    C --> D["Fill Bitbuffer"]
    D --> E["Search for Pattern"]
    E --> F["Extract Data Bytes"]
    F --> G["Validate Checksum"]
    G --> H["Decode Values"]
    H --> I["Output Data"]
```

Sources: [src/devices/acurite.c:146-180](), [src/devices/fineoffset_wh1080.c:123-179]()

### Example: Fine Offset Weather Station Decoding

```mermaid
sequenceDiagram
    participant RF as "RF Signal"
    participant BB as "Bitbuffer"
    participant Dec as "Decoder"
    participant Out as "Output"
    
    RF->>BB: Fill bitbuffer with signal data
    BB->>BB: Search for preamble (0xAA, 0x2D, 0xD4)
    BB->>Dec: Extract bytes from position
    Dec->>Dec: Validate checksum
    Dec->>Dec: Parse temperature, humidity, wind data
    Dec->>Out: Format and output data
```

Fine Offset weather station protocol uses the Bitbuffer System to locate the preamble pattern, extract the data bytes, validate the checksum, and decode the sensor values.

Sources: [src/devices/fineoffset_wh1050.c:108-195](), [src/devices/fineoffset.c:191-307]()

## Integration with Device Decoders

Device decoders typically implement a callback function that receives a filled bitbuffer from the system. The callback then uses the Bitbuffer API to process the data:

```mermaid
classDiagram
    class r_device {
        +name
        +modulation
        +short_width
        +long_width
        +decode_fn
    }
    
    class device_decoder {
        +decode(bitbuffer)
    }
    
    class bitbuffer_t {
        +add_bit()
        +search()
        +extract_bytes()
        +manchester_decode()
    }
    
    r_device --> device_decoder : implements
    device_decoder --> bitbuffer_t : uses
```

Device decoders are registered with the system and their decode callback is invoked when data is received that might match their protocol. The decoder is responsible for validating the data and extracting meaningful information from the bitbuffer.

Sources: [src/devices/acurite.c:97-180](), [src/devices/fineoffset.c:64-150](), [src/devices/ambient_weather.c:118-152]()

## Conclusion

The Bitbuffer System is a foundational component of rtl_433 that provides a consistent interface for device decoders to access and manipulate bit-level data. It handles the complexities of bit manipulation, pattern searching, and decoding, allowing device decoders to focus on protocol-specific logic. Its flexibility enables support for a wide range of RF protocols, from simple On-Off Keying to complex Manchester-encoded data with checksums.

---

# Page: Data Structures and APIs

# Data Structures and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/data.h](include/data.h)
- [include/decoder.h](include/decoder.h)
- [include/r_api.h](include/r_api.h)
- [include/rtl_433.h](include/rtl_433.h)
- [src/data.c](src/data.c)
- [src/data_tag.c](src/data_tag.c)
- [src/r_api.c](src/r_api.c)
- [src/rtl_433.c](src/rtl_433.c)
- [tests/data-test.c](tests/data-test.c)

</details>



This page documents the core data structures and APIs used in rtl_433 for handling device data and creating flexible output formats. The data system provides a hierarchical key-value representation of device readings that can be formatted in various ways (JSON, CSV, KV pairs) for output handling and integration with other systems.

For information about the bitbuffer system that processes binary data from RF signals, see [Bitbuffer System](#5.1).

## Core Data Structures

The rtl_433 codebase uses a flexible hierarchical data representation system that supports various data types and formats. The core data structures are defined in the data.h file.

```mermaid
classDiagram
    class data_t {
        +data_t* next
        +char* key
        +char* pretty_key
        +char* format
        +data_value_t value
        +data_type_t type
        +unsigned retain
    }
    
    class data_value_t {
        +int v_int
        +double v_dbl
        +void* v_ptr
    }
    
    class data_array_t {
        +int num_values
        +data_type_t type
        +void* values
    }
    
    class data_type_t {
        <<enumeration>>
        DATA_DATA
        DATA_INT
        DATA_DOUBLE
        DATA_STRING
        DATA_ARRAY
        DATA_COUNT
        DATA_FORMAT
        DATA_COND
    }
    
    class data_output_t {
        +print_data()
        +print_array()
        +print_string()
        +print_double()
        +print_int()
        +output_start()
        +output_print()
        +output_free()
        +int log_level
    }
    
    data_t --> data_t: linked list
    data_t --> data_value_t: contains
    data_t --> data_type_t: typed as
    data_value_t ..> data_t: may point to
    data_value_t ..> data_array_t: may point to
    data_array_t --> data_type_t: typed as
    data_output_t ..> data_t: formats
```

### Key Data Structure Components

1. **data_t**: A linked list node representing a key-value pair. Forms the foundation of the data representation system.
   - `key`: The identifier for the data field
   - `pretty_key`: A human-readable name for the field
   - `format`: Optional formatting string for output
   - `value`: The actual data value
   - `type`: The type of data stored
   - `retain`: Reference counter for memory management

2. **data_value_t**: A union that can store different data types.
   - `v_int`: Integer value
   - `v_dbl`: Double precision floating point value
   - `v_ptr`: Pointer to string, array, or nested data structure

3. **data_array_t**: Structure for representing arrays of homogeneous data.
   - `num_values`: The number of elements in the array
   - `type`: The data type of the array elements
   - `values`: Pointer to the array data

4. **data_type_t**: Enumeration defining the supported data types.
   - `DATA_DATA`: Pointer to another data structure
   - `DATA_INT`: Integer value
   - `DATA_DOUBLE`: Double precision floating point value
   - `DATA_STRING`: String value
   - `DATA_ARRAY`: Array of values

5. **data_output_t**: Interface for output handlers with function pointers.
   - Function pointers for printing different data types
   - Functions for starting and ending output
   - Log level filter

Sources: [include/data.h:20-215](), [src/data.c:20-92]()

## Data Flow and Integration

The following diagram illustrates how data flows through the system, from RF signal reception to structured output:

```mermaid
flowchart TD
    RF["RF Signal"] --> SDR["SDR Device"]
    SDR --> PD["Pulse Detection"]
    PD --> BD["Bitbuffer Decoding"]
    BD --> DD["Device Decoder"]
    
    subgraph "Data Creation & Handling"
        DD --> DM["data_make()"]
        DM --> DS["data_str()"]
        DM --> DI["data_int()"]
        DM --> DD1["data_dbl()"]
        DM --> DA["data_array()"]
    end
    
    subgraph "Data Output"
        DS --> DO["data_output_t Interface"]
        DI --> DO
        DD1 --> DO
        DA --> DO
        DO --> JSON["JSON Format"]
        DO --> CSV["CSV Format"]
        DO --> KV["Key-Value Format"]
        DO --> MQTT["MQTT Output"]
        DO --> INFLUX["InfluxDB Output"]
    end
    
    JSON --> EXT["External Systems"]
    CSV --> EXT
    KV --> EXT
    MQTT --> EXT
    INFLUX --> EXT
```

The data structure acts as the interface between device decoders and output mechanisms. Decoders create data structures with device readings, which are then passed to the output subsystem for formatting and delivery.

Sources: [src/rtl_433.c:400-783](), [src/r_api.c:606-683]()

## Data APIs

The data system provides a comprehensive set of APIs for creating, manipulating, and outputting data structures.

### Data Creation and Manipulation

The primary API for creating data structures is `data_make()`, which constructs a hierarchical data object from a variable number of arguments.

```c
data_t *data_make(const char *key, const char *pretty_key, ...);
```

This function takes variable arguments in groups of (key, pretty_key, type, value). The type parameter is a `data_type_t` enum value that determines how to interpret the value parameter.

For convenience, there are also type-specific creation functions:

| Function | Purpose |
|----------|---------|
| `data_int()` | Add an integer value |
| `data_dbl()` | Add a double value |
| `data_str()` | Add a string value |
| `data_ary()` | Add an array value |
| `data_dat()` | Add a nested data structure |
| `data_hex()` | Add a hex-encoded string |

Arrays are created using the `data_array()` function:

```c
data_array_t *data_array(int num_values, data_type_t type, void const *ptr);
```

Existing data structures can be combined using:

```c
data_t *data_prepend(data_t *tail, data_t *head);
```

Sources: [src/data.c:119-348](), [include/data.h:111-157]()

### Memory Management

Data structures use reference counting for memory management with the following functions:

```c
data_t *data_retain(data_t *data);
void data_free(data_t *data);
void data_array_free(data_array_t *array);
```

The `data_retain()` function increments the reference count, and `data_free()` decrements it, freeing the memory when the count reaches zero.

Sources: [src/data.c:350-389]()

### Output APIs

Data structures can be output in various formats through the `data_output_t` interface:

```mermaid
classDiagram
    class data_output_t {
        <<interface>>
        +print_data()
        +print_array()
        +print_string()
        +print_double()
        +print_int()
        +output_start()
        +output_print()
        +output_free()
    }
    
    class json_output {
        -implementation
    }
    
    class csv_output {
        -implementation
    }
    
    class kv_output {
        -implementation
    }
    
    class mqtt_output {
        -implementation
    }
    
    class influx_output {
        -implementation
    }
    
    data_output_t <|.. json_output
    data_output_t <|.. csv_output
    data_output_t <|.. kv_output
    data_output_t <|.. mqtt_output
    data_output_t <|.. influx_output
```

The main functions for outputting data:

```c
void data_output_print(data_output_t *output, data_t *data);
void data_output_start(data_output_t *output, char const *const *fields, int num_fields);
void data_output_free(data_output_t *output);
```

Output formatters handle printing different data types through callback functions in the `data_output_t` structure. This design allows for a consistent API while supporting various output formats.

The standard process for using an output format:

1. Create an output handler with a format-specific creator function
2. Optionally call `data_output_start()` with a list of fields (for CSV output)
3. Call `data_output_print()` to output the data
4. Free the output handler with `data_output_free()`

Sources: [src/data.c:393-462](), [include/data.h:179-215]()

## Integration with Device Decoders

Device decoders use the data API to create structured representations of the decoded signals. Here's how a typical device decoder creates data:

```mermaid
sequenceDiagram
    participant Device as r_device
    participant Runner as Runner
    participant Data as data_t
    participant Output as data_output_t
    
    Device->>Data: Create data with data_make()
    Device->>Device: Populate device readings
    Device->>Runner: Return data via output_fn callback
    Runner->>Output: Pass data to data_output_print()
    Output->>Output: Format data according to output type
    Runner->>Data: Free data with data_free()
```

The primary integration point is the `data_acquired_handler()` function, which receives data from device decoders and passes it to all active output handlers.

The data flow:

1. Device decoder creates a `data_t` structure with sensor readings
2. Decoder calls its `output_fn` callback (set to `data_acquired_handler`)
3. `data_acquired_handler` applies any necessary transformations (e.g., unit conversions)
4. For each registered output handler, `data_output_print()` is called
5. Each output format converts the data to its specific format and outputs it

Sources: [src/r_api.c:686-783]()

## JSON Output Example

The system provides a utility function `data_print_jsons()` that converts a data structure to a JSON string:

```c
size_t data_print_jsons(data_t *data, char *dst, size_t len);
```

This function is used internally by the JSON output handler but can also be used directly for simple JSON formatting needs.

Sources: [src/data.c:464-606]()

## Data Tags System

The data tags system (`data_tag_t`) allows for adding additional metadata to every output line, such as file paths, GPS coordinates, or custom tags. This is particularly useful for attaching context to the data.

```mermaid
classDiagram
    class data_tag_t {
        +char* key
        +char* val
        +char const** includes
        +void* gpsd_client
    }
    
    class data_t {
        +data_t* next
        +char* key
        +char* pretty_key
        +char* format
        +data_value_t value
        +data_type_t type
        +unsigned retain
    }
    
    data_tag_t --> data_t: applies to
```

Tags are applied to data structures before they are passed to output handlers, enriching the data with context information.

Sources: [src/data_tag.c:1-326]()

## Practical Usage Example

Here's a simplified example of how to use the data API from a device decoder:

1. Create a data structure with measurements:
```c
data_t *data = data_make(
    "model",        "",             DATA_STRING, "example-sensor",
    "id",           "",             DATA_INT,    id,
    "temperature_C", "Temperature", DATA_DOUBLE, temp_c,
    "humidity",     "Humidity",     DATA_INT,    humidity,
    "battery_ok",   "Battery",      DATA_INT,    battery_ok,
    NULL);
```

2. The decoder's output function is called with this data, which passes it to all registered output handlers.

3. Output handlers format the data and output it according to their configuration.

A real world example can be found in the test code:

Sources: [tests/data-test.c:1-57]()

## Summary

The data structures and APIs in rtl_433 provide a flexible system for representing hierarchical device data and outputting it in various formats. This system acts as the bridge between device decoders and output mechanisms, allowing for uniform handling of data regardless of its source or destination.

The key components of this system are:
- The `data_t` structure for representing key-value data
- The `data_array_t` structure for array data
- The creation and manipulation APIs (e.g., `data_make()`, `data_append()`)
- The memory management functions (`data_retain()`, `data_free()`)
- The output interface (`data_output_t`) for formatting data

These components work together to provide a robust data handling system that supports the diverse needs of RF device decoding and integration with external systems.

---

# Page: Input Sources

# Input Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/CMakeLists.txt](conf/CMakeLists.txt)
- [include/CMakeLists.txt](include/CMakeLists.txt)
- [include/decoder.h](include/decoder.h)
- [include/rtl_433.h](include/rtl_433.h)
- [include/sdr.h](include/sdr.h)
- [src/rtl_433.c](src/rtl_433.c)
- [src/sdr.c](src/sdr.c)

</details>



This page documents the various input sources available in rtl_433 for receiving RF signals. Input sources provide the raw data that is subsequently processed by the signal processing pipeline and protocol decoders. For information about configuring SDR devices after selection, see [SDR Configuration](#6.1).

## Overview of Input Sources

rtl_433 supports multiple input sources, allowing flexibility in how RF signals are captured. The available input sources include:

1. **RTL-SDR USB dongles** - Direct connection to RTL2832U-based DVB-T USB dongles
2. **SoapySDR devices** - Various SDR hardware supported through the SoapySDR interface
3. **RTL_TCP network client** - Remote connection to an rtl_tcp server
4. **File input** - Reading previously captured signal data from files

```mermaid
flowchart TD
    subgraph "Input Sources"
        rtl_sdr["RTL-SDR USB Dongles"]
        soapy["SoapySDR Devices"]
        rtl_tcp["RTL_TCP Network Client"]
        file["File Input"]
    end
    
    subgraph "rtl_433 Core"
        sdr_handler["sdr_dev_t Interface"]
        callback["sdr_callback()"]
        processor["Signal Processing Pipeline"]
    end
    
    rtl_sdr --> sdr_handler
    soapy --> sdr_handler
    rtl_tcp --> sdr_handler
    file --> sdr_handler
    
    sdr_handler --> callback
    callback --> processor
```

Sources: [src/sdr.c:80-121](), [include/sdr.h:20-41](), [src/rtl_433.c:400-454]()

## Input Source Selection

Input sources are selected using the `-d` command-line option, with each source having its own format for device specification.

### RTL-SDR Devices

RTL-SDR devices can be selected by index or serial number:

- By index: `-d 0` (selects the first RTL-SDR device)
- By serial: `-d :00000001` (selects the device with the specified serial number)

### SoapySDR Devices

SoapySDR devices are selected using a query string:

- Default device: `-d ""`
- Specific driver: `-d driver=rtlsdr`
- With parameters: `-d driver=hackrf,serial=0000000000000000`

### RTL_TCP Connection

Connect to an rtl_tcp server using:

- Default: `-d rtl_tcp` (connects to localhost:1234)
- Specific host/port: `-d rtl_tcp:192.168.1.10:1234`

### File Input

Read from a signal file using the `-r` option:

```
rtl_433 -r filename.cu8
```

The file format is detected from the extension or can be specified explicitly:
```
rtl_433 -r cu8:filename.data
```

```mermaid
flowchart LR
    subgraph "Command Line"
        d["-d option"]
        r["-r option"]
    end
    
    subgraph "Device Selection"
        rtlsdr["sdr_open_rtl()"]
        soapy["sdr_open_soapy()"]
        tcp["rtltcp_open()"]
        file["open_file_input()"]
    end
    
    d -- "RTL-SDR index/serial" --> rtlsdr
    d -- "SoapySDR query string" --> soapy
    d -- "rtl_tcp:[//]host[:port]" --> tcp
    r -- "filename" --> file
    
    rtlsdr --> sdr["sdr_dev_t"]
    soapy --> sdr
    tcp --> sdr
    file --> input["Load signal data"]
```

Sources: [src/sdr.c:360-444](), [src/sdr.c:864-946](), [src/sdr.c:133-232](), [src/rtl_433.c:361-379]()

## RTL-SDR Devices

RTL-SDR devices are USB dongles based on the RTL2832U chipset, originally designed for DVB-T television reception but repurposed for general software-defined radio use.

### Features and Capabilities:
- Frequency range: ~24 MHz to 1766 MHz (depending on tuner)
- Sample rate: Up to 3.2 MSPS (typically used at 2.4 MSPS or less)
- Resolution: 8 bits
- Interface: USB 2.0
- Data format: Complex unsigned 8-bit samples (CU8)

### Available Tuners:
- R820T/R820T2 (most common)
- E4000
- FC0012
- FC0013
- FC2580
- R828D

The RTL-SDR support is implemented through the rtlsdr library, which provides functions for device enumeration, configuration, and data reception.

Sources: [src/sdr.c:359-576](), [src/rtl_433.c:225-245]()

## SoapySDR Devices

SoapySDR provides a vendor-neutral SDR support library that allows rtl_433 to interface with a wide variety of SDR hardware beyond just RTL-SDR devices.

### Supported Devices (via SoapySDR):
- HackRF
- LimeSDR
- SDRplay
- ADALM-Pluto
- BladeRF
- UHD (USRP)
- And many others with SoapySDR drivers

### Features:
- Support for different sample formats (CU8, CS8, CS16, CF32)
- Advanced device configuration options
- Consistent API across different hardware platforms

SoapySDR devices expose more configuration options compared to RTL-SDR devices, including gain element controls, antenna selection, and bandwidth settings.

Sources: [src/sdr.c:581-1945](), [src/rtl_433.c:233-245]()

## RTL_TCP Network Client

RTL_TCP provides a networked interface to RTL-SDR devices, allowing rtl_433 to receive data from a remote RTL-SDR connected to another computer.

### Features:
- Remote access to RTL-SDR devices
- Support for all RTL-SDR commands
- Default connection to localhost:1234
- Data format: Complex unsigned 8-bit samples (CU8)

The RTL_TCP client connects to an rtl_tcp server and receives I/Q samples over the network. Commands for tuning frequency, setting gain, etc., are sent to the server and applied to the remote RTL-SDR device.

```mermaid
sequenceDiagram
    participant "rtl_433" as client
    participant "rtl_tcp server" as server
    participant "RTL-SDR" as dongle
    
    client->>server: Connect to server
    server->>client: Send device info
    client->>server: Send command (e.g., set frequency)
    server->>dongle: Apply command
    loop Data Stream
        dongle->>server: Stream I/Q data
        server->>client: Forward I/Q data
        client->>client: Process data
    end
```

Sources: [src/sdr.c:133-354](), [src/rtl_433.c:243-245]()

## File Input

File input allows rtl_433 to process previously captured signal data, which is useful for testing, analysis, and debugging without requiring a physical SDR device.

### Supported Formats:
- **cu8**: Complex unsigned 8-bit (RTL-SDR native format)
- **cs16**: Complex signed 16-bit
- **cf32**: Complex float 32-bit
- **am.s16**: AM demodulated signed 16-bit
- **fm.s16**: FM demodulated signed 16-bit

### Format Detection:
The format can be detected from the file name/extension or specified explicitly. Parameters like center frequency and sample rate can also be embedded in the file name or specified on the command line.

Example file naming with embedded parameters:
```
capture_433.92M_250k_cu8.data
```
This indicates a center frequency of 433.92 MHz, sample rate of 250 kHz, and cu8 format.

Sources: [src/rtl_433.c:361-379]()

## Input Format Specifications

Different input sources provide data in different formats. rtl_433 handles these formats internally to provide a consistent interface to the signal processing pipeline.

| Input Source | Default Format | Available Formats | Description |
|--------------|----------------|-------------------|-------------|
| RTL-SDR      | CU8            | CU8               | Complex unsigned 8-bit (I/Q interleaved) |
| SoapySDR     | CS16           | CU8, CS8, CS16, CF32 | Depends on device capabilities |
| RTL_TCP      | CU8            | CU8               | Complex unsigned 8-bit (I/Q interleaved) |
| File         | Depends on extension | CU8, CS16, CF32, AM.S16, FM.S16 | Detected from file name or explicitly specified |

The sample format affects how the data is processed in the signal processing pipeline. The internal code handles the necessary conversions between formats.

Sources: [src/sdr.c:228-229](), [src/sdr.c:424-426](), [src/sdr.c:889-902](), [src/rtl_433.c:400-476]()

## Data Flow from Input Sources

Once data is received from an input source, it flows through the rtl_433 processing pipeline. The following diagram illustrates this flow:

```mermaid
flowchart LR
    subgraph "Input Sources"
        sdr["SDR Device (RTL-SDR/SoapySDR)"]
        tcp["RTL_TCP Connection"]
        file["File Input"]
    end
    
    subgraph "Data Processing"
        callback["sdr_callback()"]
        raw["Raw Output Handlers"]
        demod["Demodulation"]
        pulse["Pulse Detection"]
        decode["Protocol Decoders"]
    end
    
    sdr --> callback
    tcp --> callback
    file --> callback
    callback --> raw
    callback --> demod
    demod --> pulse
    pulse --> decode
```

The `sdr_callback` function is the entry point for data from all input sources. It receives buffers of I/Q samples and passes them to the signal processing pipeline.

Sources: [src/rtl_433.c:400-783]()

## Command-Line Reference

Here's a summary of the command-line options related to input sources:

| Option | Description | Example |
|--------|-------------|---------|
| `-d <arg>` | Select RTL-SDR device by index or serial, SoapySDR device by query string, or RTL_TCP connection | `-d 0`, `-d :00000001`, `-d driver=rtlsdr`, `-d rtl_tcp:localhost:1234` |
| `-r <filename>` | Read signal data from file | `-r capture.cu8` |
| `-f <frequency>` | Set receiver center frequency | `-f 433.92M` |
| `-s <sample_rate>` | Set sample rate | `-s 250k` |
| `-g <gain>` | Set gain (can be device-specific format) | `-g 40`, `-g LNA=40,VGA=20` |
| `-p <ppm>` | Set frequency correction in PPM | `-p 50` |
| `-t <settings>` | Apply device-specific settings | `-t offset_tune=true` |

For detailed help on any option, run `rtl_433` with the option followed by "help", e.g., `rtl_433 -d help`.

Sources: [src/rtl_433.c:138-198](), [src/rtl_433.c:224-271]()

## Internal Implementation

Internally, rtl_433 uses a unified interface for handling different input sources through the `sdr_dev_t` structure and associated functions defined in the `sdr.h` header.

```mermaid
classDiagram
    class "sdr_dev_t" {
        +SOCKET rtl_tcp
        +SoapySDRDevice* soapy_dev
        +SoapySDRStream* soapy_stream
        +rtlsdr_dev_t* rtlsdr_dev
        +char* dev_info
        +uint8_t* buffer
        +size_t buffer_size
        +size_t buffer_pos
        +int sample_size
        +int sample_signed
        +uint32_t sample_rate
        +uint32_t center_frequency
        +pthread_t thread
        +sdr_event_cb_t async_cb
    }
    
    class "sdr.h API" {
        +sdr_open()
        +sdr_close()
        +sdr_set_center_freq()
        +sdr_set_sample_rate()
        +sdr_set_tuner_gain()
        +sdr_start()
        +sdr_stop()
    }
    
    "sdr.h API" --> "sdr_dev_t" : operates on
```

The `sdr_dev_t` structure encapsulates the different types of input sources, providing a consistent interface regardless of the underlying hardware or data source.

Sources: [include/sdr.h:12-213](), [src/sdr.c:80-121]()

## Troubleshooting Input Sources

If you encounter issues with input sources, here are some common problems and solutions:

### RTL-SDR Issues:
- **Device not found**: Ensure the device is properly connected and that you have the correct permissions.
- **USB errors**: Try a different USB port or USB cable. Some RTL-SDR dongles need more power than certain USB ports can provide.
- **Frequency errors**: Use the `-p` option to set PPM correction if your device's frequency is inaccurate.

### SoapySDR Issues:
- **Driver not found**: Ensure you have the correct SoapySDR drivers installed for your hardware.
- **Configuration problems**: Use device-specific settings with the `-t` option.

### RTL_TCP Issues:
- **Connection failures**: Check that the rtl_tcp server is running and accessible from your network.
- **Data interruptions**: Network issues can cause data loss; consider increasing buffer size.

### File Input Issues:
- **Format detection fails**: Explicitly specify the format using the format:filename syntax.
- **Sample rate mismatches**: Ensure the correct sample rate is specified or detected from the file name.

Sources: [src/sdr.c:558-575](), [src/rtl_433.c:750-766]()

---

# Page: SDR Configuration

# SDR Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/CMakeLists.txt](conf/CMakeLists.txt)
- [include/CMakeLists.txt](include/CMakeLists.txt)
- [include/sdr.h](include/sdr.h)
- [src/sdr.c](src/sdr.c)

</details>



This document explains how to configure Software Defined Radio (SDR) devices for use with rtl_433. It covers device selection, configuration parameters, supported device types, and optimal settings for various scenarios. For information about signal processing after acquisition, see [Signal Processing Pipeline](#2.1).

## Supported SDR Backends

rtl_433 supports multiple SDR backends to accommodate different hardware and connection methods. The implementation is modular, with a common interface abstracting the specifics of each backend.

```mermaid
graph TD
    A["sdr_dev_t Structure"]
    B["RTL-SDR Devices"]
    C["SoapySDR Devices"]
    D["RTL_TCP Remote"]
    
    A --- B
    A --- C
    A --- D
    
    B --> B1["Direct USB Connection"]
    C --> C1["Various SDR Hardware"]
    C --> C2["HackRF, LimeSDR, etc."]
    D --> D1["Network Connection"]
    D --> D2["Remote RTL-SDR"]
```

Sources: [include/sdr.h:20-20](), [src/sdr.c:80-121]()

### Backend Selection

rtl_433 automatically selects the appropriate backend based on the device specification format:

| Device Specification | Backend | Description |
|---------------------|---------|-------------|
| `rtl_tcp:host:port` | RTL_TCP | Remote RTL-SDR over network |
| `:serial_number` | RTL-SDR | Local RTL-SDR with specific serial number |
| `1` or numerical index | RTL-SDR | Local RTL-SDR by index (starting from 0) |
| No specification | RTL-SDR | First available RTL-SDR device |
| SoapySDR query string | SoapySDR | Any device supported by SoapySDR |

The device selection algorithm is implemented in the `sdr_open` function:

```mermaid
flowchart TD
    A["sdr_open()"] --> B{"dev_query starts with 'rtl_tcp'?"}
    B -->|"Yes"| C["Use RTL_TCP backend"]
    B -->|"No"| D{"dev_query is empty, starts with ':' or is numeric?"}
    D -->|"Yes"| E["Use RTL-SDR backend"]
    D -->|"No"| F["Use SoapySDR backend"]
    
    C --> G["rtltcp_open()"]
    E --> H["sdr_open_rtl()"]
    F --> I["sdr_open_soapy()"]
```

Sources: [src/sdr.c:1066-1098]()

## Device Specification Format

### RTL-SDR Devices

RTL-SDR devices can be specified in several ways:

1. **By index** (e.g., `0`, `1`, `2`): Selects an RTL-SDR device by its order of enumeration
2. **By serial number** (e.g., `:00000001`): Selects a specific RTL-SDR device by its serial number
3. **Default (empty string)**: Selects the first available RTL-SDR device

Example usage:
```
rtl_433 -d 0              # Use first RTL-SDR device
rtl_433 -d :00000001      # Use RTL-SDR with serial number 00000001
```

Sources: [src/sdr.c:360-445]()

### SoapySDR Devices

SoapySDR provides a vendor-neutral way to access many types of SDR hardware. The device specification follows SoapySDR's query format:

```
driver=drivername,serial=serialnum
```

Example usage:
```
rtl_433 -d driver=rtlsdr     # Use first RTL-SDR via SoapySDR
rtl_433 -d driver=hackrf      # Use HackRF device
rtl_433 -d driver=lime,serial=12345  # Use LimeSDR with specific serial
```

Sources: [src/sdr.c:864-957]()

### RTL_TCP Remote Devices

RTL_TCP allows using a remote RTL-SDR device over a network connection:

```
rtl_tcp:[host]:[port]
```

If host is omitted, `localhost` is used. If port is omitted, the default port `1234` is used.

Example usage:
```
rtl_433 -d rtl_tcp:192.168.1.5:1234  # Connect to RTL-SDR server at 192.168.1.5:1234
rtl_433 -d rtl_tcp                   # Connect to RTL-SDR server on localhost:1234
```

Sources: [src/sdr.c:133-253]()

## Basic Configuration Parameters

The following parameters can be configured for any SDR device:

### Center Frequency

Sets the center frequency of the SDR device in Hz:

```
rtl_433 -f 433.92M  # Set center frequency to 433.92 MHz
```

Implemented in: [src/sdr.c:1154-1203]()

### Sample Rate

Sets the sample rate of the SDR device in samples per second:

```
rtl_433 -s 1024k  # Set sample rate to 1.024 Msps
```

Implemented in: [src/sdr.c:1407-1452]()

### Frequency Correction

Compensates for frequency offset in parts per million (ppm):

```
rtl_433 -p 50  # Apply +50 ppm correction
```

Implemented in: [src/sdr.c:1226-1263]()

### Gain Settings

Controls the gain of the SDR receiver, either automatically or manually:

```
rtl_433 -g auto   # Use automatic gain
rtl_433 -g 40.2   # Set gain to 40.2 dB
```

For SoapySDR devices, gain can be set per component:

```
rtl_433 -g LNA=20,VGA=20   # Set LNA gain to 20 and VGA gain to 20
```

Implemented in: [src/sdr.c:1265-1371]()

## SDR Device Structure

The internal representation of an SDR device is the `sdr_dev_t` structure, which abstracts the different backend implementations:

```mermaid
classDiagram
    class sdr_dev_t {
        +SOCKET rtl_tcp
        +SoapySDRDevice* soapy_dev
        +SoapySDRStream* soapy_stream
        +rtlsdr_dev_t* rtlsdr_dev
        +char* dev_info
        +uint8_t* buffer
        +size_t buffer_size
        +size_t buffer_pos
        +int sample_size
        +int sample_signed
        +uint32_t sample_rate
        +uint32_t center_frequency
        +int running
    }
```

Sources: [src/sdr.c:80-121]()

## Advanced Configuration

### RTL-SDR Specific Options

These options are available for RTL-SDR devices:

| Option | Description | Command Line | API Function |
|--------|-------------|-------------|--------------|
| Direct Sampling | Enable direct I/Q sampling | `-S` | `rtlsdr_set_direct_sampling()` |
| Offset Tuning | Enable offset tuning | `-E` | `rtlsdr_set_offset_tuning()` |
| Bias-T | Enable bias tee power | `-b` | `rtlsdr_set_bias_tee()` |

Example:
```
rtl_433 -d 0 -S 2 -E -b  # Enable direct sampling on input 2, offset tuning, and bias tee
```

Sources: [src/sdr.c:1475-1584]()

### SoapySDR Advanced Settings

SoapySDR devices have additional configuration options available through the `-M` parameter:

```
rtl_433 -d driver=lime -M bandwidth=1.536M,antenna=LNAH
```

Some common SoapySDR settings:

| Setting | Description | Example |
|---------|-------------|---------|
| `bandwidth` | Set RF bandwidth | `bandwidth=2.5M` |
| `antenna` | Select antenna input | `antenna=RX` |
| `gain_mode` | Set gain mode | `gain_mode=overall` |
| `buffers` | Set buffer count | `buffers=32` |
| `buflen` | Set buffer size | `buflen=32768` |

Sources: [src/sdr.c:583-765]()

## Data Flow Architecture

The following diagram shows how data flows from the SDR device to the signal processing pipeline:

```mermaid
sequenceDiagram
    participant S as "SDR Hardware"
    participant D as "sdr_dev_t"
    participant C as "callback"
    participant P as "Pulse Detection"
    
    Note over S,P: Synchronous Mode (sdr_start_sync)
    S->>D: raw I/Q samples
    D->>D: buffer samples
    D->>C: sdr_event_t
    C->>P: process samples
    
    Note over S,P: Asynchronous Mode (sdr_start)
    S->>D: raw I/Q samples
    D->>D: buffer samples in thread
    D->>C: sdr_event_t (in thread)
    C->>P: process samples
```

Sources: [include/sdr.h:195-196](), [src/sdr.c:531-575](), [src/sdr.c:964-1058]()

## Buffer Configuration

The SDR subsystem uses a buffer system to store I/Q samples. Two parameters control this behavior:

1. **Buffer Number** (`buf_num`): Number of buffers to allocate
2. **Buffer Length** (`buf_len`): Size of each buffer in bytes

Default values:
- Buffer Number: 15 (defined as `SDR_DEFAULT_BUF_NUMBER`)
- Buffer Length: 0x40000 (262,144 bytes, defined as `SDR_DEFAULT_BUF_LENGTH`)

Increasing these values can help with performance on systems with limited processing power, but at the cost of increased latency and memory usage.

```
rtl_433 -n 32 -b 131072  # Use 32 buffers of 131,072 bytes each
```

Sources: [include/sdr.h:17-18](), [src/sdr.c:534-543](), [src/sdr.c:966-976]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| "No supported devices found" | No RTL-SDR connected, or driver not installed | Connect device, install drivers |
| "Failed to open rtlsdr device" | Permission issues, device in use | Run with sudo, stop other applications using the device |
| Device not found by serial | Incorrect serial number | Use `-d 0` to verify device is detected, then check serial with `rtl_test` |
| Overflow errors | System too slow to process data | Reduce sample rate, increase buffer size |
| "Failed to set center freq" | Frequency outside device range | Use frequency within supported range |

### Getting Device Information

To view detailed information about available SDR devices:

```
rtl_433 -d "driver=rtlsdr" -v
```

This shows information such as:
- Available gains
- Frequency ranges
- Sample rate ranges
- Bandwidth ranges
- Stream formats

Sources: [src/sdr.c:767-862]()

## SDR Configuration Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Open: sdr_open()
    Open --> Configured: sdr_set_center_freq()
    Configured --> Configured: sdr_set_sample_rate()
    Configured --> Configured: sdr_set_tuner_gain()
    Configured --> Configured: sdr_apply_settings()
    Configured --> Active: sdr_activate()
    Active --> Running: sdr_start()
    Running --> Active: sdr_stop()
    Active --> Configured: sdr_deactivate()
    Configured --> Closed: sdr_close()
    Closed --> [*]
```

Sources: [include/sdr.h:50-206]()

## Summary

rtl_433 provides a flexible abstraction layer for working with various SDR devices. The configuration options allow fine-tuning the radio parameters for optimal reception of different signals. Most common use cases only require setting the center frequency, sample rate, and gain, but advanced options are available for specific scenarios and specialized hardware.

When starting with a new setup, it's recommended to begin with default settings and gradually adjust parameters as needed for your specific devices and environment.

---

# Page: Output Systems

# Output Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conf/rtl_433.example.conf](conf/rtl_433.example.conf)
- [include/data.h](include/data.h)
- [include/r_api.h](include/r_api.h)
- [include/rtl_433_devices.h](include/rtl_433_devices.h)
- [man/man1/rtl_433.1](man/man1/rtl_433.1)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/data.c](src/data.c)
- [src/data_tag.c](src/data_tag.c)
- [src/http_server.c](src/http_server.c)
- [src/output_file.c](src/output_file.c)
- [src/output_influx.c](src/output_influx.c)
- [src/output_mqtt.c](src/output_mqtt.c)
- [src/output_rtltcp.c](src/output_rtltcp.c)
- [src/output_trigger.c](src/output_trigger.c)
- [src/output_udp.c](src/output_udp.c)
- [src/r_api.c](src/r_api.c)
- [tests/data-test.c](tests/data-test.c)

</details>



## Purpose and Overview

This document describes the output systems in rtl_433, which are responsible for formatting and transmitting decoded device data to various destinations. Output systems receive data from device decoders and convert it into specific formats such as JSON, CSV, MQTT, and others before sending it to destinations like files, network services, or other applications.

For information about device decoders that provide data to the output systems, see [Device Decoders](#4). For input sources that feed data to the decoders, see [Input Sources](#6).

## Data Structure Overview

Before discussing output formats, it's important to understand how rtl_433 structures its data internally. All decoder outputs are represented using a flexible hierarchical data structure defined in the data.h file.

### Core Data Structures

The key data structures that form the foundation of the output system are:

```
data_t           - Represents a linked list of key-value pairs
data_array_t     - Represents an array of values of the same type
data_output_t    - Abstract interface for all output formatters
```

The `data_t` structure is the primary container for device data. It consists of keys, values, and metadata about the formatting:

```
typedef struct data {
    struct data *next;       /* linked list pointer */
    char        *key;        /* field name */
    char        *pretty_key; /* display name */
    char        *format;     /* special formatting string */
    data_value_t value;      /* actual value */
    data_type_t type;        /* type of value */
    unsigned    retain;      /* reference counting */
} data_t;
```

The `data_output_t` structure defines the interface that all output formatters must implement:

```
typedef struct data_output {
    void (*print_data)(struct data_output *output, data_t *data, char const *format);
    void (*print_array)(struct data_output *output, data_array_t *data, char const *format);
    void (*print_string)(struct data_output *output, const char *data, char const *format);
    void (*print_double)(struct data_output *output, double data, char const *format);
    void (*print_int)(struct data_output *output, int data, char const *format);
    void (*output_start)(struct data_output *output, char const *const *fields, int num_fields);
    void (*output_print)(struct data_output *output, data_t *data);
    void (*output_free)(struct data_output *output);
    int log_level;
} data_output_t;
```

Sources: [include/data.h:56-170](). [src/data.c:33-78]()

## Data Flow Architecture

The following diagram illustrates how data flows through the rtl_433 system from signal acquisition to output:

```mermaid
flowchart LR
    subgraph "Signal Processing"
        RF["RF Signal"] --> SDR["SDR Device"]
        SDR --> DEC["Device Decoders"]
    end
    
    subgraph "Data Handling"
        DEC --> DATA["data_t Structure"]
        DATA --> FMT["Output Formatters"]
    end
    
    subgraph "Output System"
        FMT --> DEST["Output Destinations"]
        DEST --> STDOUT["stdout"]
        DEST --> FILES["Files"]
        DEST --> NETWORK["Network Services"]
    end
```

Sources: [src/r_api.c:346-446](), [src/data.c:395-406]()

### Output System Architecture

This diagram shows the architectural components of the output system:

```mermaid
classDiagram
    class data_output_t {
        +print_data()
        +print_array()
        +print_string()
        +print_double()
        +print_int()
        +output_start()
        +output_print()
        +output_free()
    }
    
    class data_output_json_t {
        +FILE* file
    }
    
    class data_output_csv_t {
        +FILE* file
        +char** fields
        +int num_fields
    }
    
    class data_output_kv_t {
        +FILE* file
    }
    
    class data_output_mqtt_t {
        +mqtt_client_t* mqc
        +char topic[256]
        +char* availability
        +char* devices
        +char* events
        +char* states
    }
    
    class data_output_influx_t {
        +influx_client_t* ctx
        +char measurement[64]
        +char timestamp_field[64]
    }
    
    class data_output_http_t {
        +http_server_t* server
    }
    
    class data_output_trigger_t {
        +FILE* file
    }
    
    class data_output_rtltcp_t {
        +rtltcp_server_t* server
    }
    
    data_output_t <|-- data_output_json_t
    data_output_t <|-- data_output_csv_t
    data_output_t <|-- data_output_kv_t
    data_output_t <|-- data_output_mqtt_t
    data_output_t <|-- data_output_influx_t
    data_output_t <|-- data_output_http_t
    data_output_t <|-- data_output_trigger_t
    data_output_t <|-- data_output_rtltcp_t
```

Sources: [src/output_file.c:26-131](), [src/output_mqtt.c:250-261](), [src/output_influx.c:29-45](), [src/output_trigger.c:23-27](), [src/http_server.c:95-135](), [src/output_rtltcp.c:103-119]()

## Output Format Types

rtl_433 supports multiple output formats to suit different applications and integration needs. Each format processes the received data in a specific way.

| Format    | Description                                                  | Common Use Cases                                        |
|-----------|--------------------------------------------------------------|--------------------------------------------------------|
| `log`     | Human-readable logs with device information                  | Interactive usage, debugging                           |
| `kv`      | Key-value pairs format                                       | Simple parsing, shell scripts                          |
| `json`    | JSON format with full hierarchical data                      | Application integration, data processing               |
| `csv`     | Comma-separated values format with headers                   | Spreadsheet analysis, tabular data storage             |
| `mqtt`    | Message Queuing Telemetry Transport network protocol        | IoT integration, Home Assistant, automation systems    |
| `influx`  | InfluxDB line protocol for time-series database             | Data visualization, time-series analysis (Grafana)     |
| `syslog`  | System logging format                                        | Central log management, server monitoring              |
| `trigger` | Simple trigger mechanism writing "1" on event detection      | Hardware GPIO triggering, simple event notifications    |
| `rtl_tcp` | RTL-TCP compatible server format                            | Networking RTL-SDR data to other applications          |
| `http`    | HTTP API and web interface                                  | Web-based monitoring, RESTful API integration          |
| `null`    | Discards output                                             | Suppressing default output when using other formats    |

### JSON Format

The JSON format produces structured data that preserves the hierarchical nature of decoded information. It's suitable for machine-to-machine communication and application integration.

Example of JSON output:
```json
{"time":"2023-10-19 12:34:56","model":"LaCrosse-TX","id":123,"temperature_C":23.7,"humidity":65,"battery_ok":1}
```

Sources: [src/output_file.c:32-125]()

### CSV Format

CSV format generates tabular data with a header row, suitable for import into spreadsheets and databases. Column ordering is determined by the fields specified, with a default set if none are provided.

Sources: [src/output_file.c:257-372]()

### MQTT Format

MQTT is a lightweight messaging protocol designed for IoT devices. The MQTT output publishes decoded device data to topics on an MQTT broker, allowing integration with systems like Home Assistant and other automation platforms.

```mermaid
flowchart TD
    subgraph "MQTT Output Formats"
        EVENTS["events"] --> TOPIC1["base/events"]
        STATES["states"] --> TOPIC2["base/states"]
        DEVICES["devices"] --> TOPIC3["base/devices/model/id"]
    end
    
    subgraph "External Systems"
        TOPIC1 --> AUTOMATION["Automation Systems"]
        TOPIC2 --> HASS["Home Assistant"]
        TOPIC3 --> DASHBOARD["Dashboards"]
    end
```

Sources: [src/output_mqtt.c:250-407]()

### InfluxDB Format

The InfluxDB output formats data according to the InfluxDB line protocol, enabling direct insertion into an InfluxDB time-series database. It's particularly useful for time-series analysis and visualization through tools like Grafana.

Sources: [src/output_influx.c:29-45](), [src/output_influx.c:323-462]()

### HTTP Server

The HTTP server output provides both an API and a web interface. It supports multiple endpoints:

- `/`: Main web interface
- `/jsonrpc`: JSON-RPC API
- `/cmd`: Simple JSON command API
- `/events`: HTTP streaming API for JSON events
- `/stream`: HTTP streaming API for plain events
- `/api`: RESTful API
- WebSockets: Real-time bidirectional communication

```mermaid
flowchart LR
    subgraph "HTTP Server"
        WEB["Web Interface"] --> UI["/"]
        API["APIs"] --> JSONRPC["/jsonrpc"]
        API --> CMD["/cmd"]
        API --> REST["/api"]
        STREAM["Streaming"] --> SSE["/events"]
        STREAM --> PLAIN["/stream"]
        STREAM --> WS["WebSockets"]
    end
    
    CLIENTS["Client Applications"] --> HTTP["HTTP Server"]
```

Sources: [src/http_server.c:11-94](), [src/http_server.c:131-140]()

## Command Line Configuration

Output formats and destinations are specified using the `-F` command line option. Multiple outputs can be configured simultaneously.

```
-F <format>[:<file>] - Specify output format and destination
```

Common output format specifications:

```
-F json               # JSON to stdout
-F csv:data.csv       # CSV to file data.csv
-F mqtt://localhost   # MQTT to localhost broker
-F influx://db:8086   # InfluxDB to server
-F http               # Start HTTP server
-F null               # Discard output
```

Additional metadata can be added to output using the `-M` option:

```
-M time       # Add timestamp
-M protocol   # Add protocol number
-M level      # Add signal metrics
-M stats      # Add statistics
```

Sources: [README.md:80-91](), [conf/rtl_433.example.conf:182-216]()

## Output Destinations

rtl_433 supports multiple destination types for output data:

### Standard Output and Files

The simplest destination is standard output (stdout), which is the default for most formats. Data can also be redirected to files by appending a colon and filename to the format specifier.

Example:
```
-F json:data.json     # Write JSON data to data.json
-F csv:measurements.csv  # Write CSV data to measurements.csv
```

Sources: [src/output_file.c:406-429]()

### MQTT Broker

The MQTT output connects to an MQTT broker and publishes data to topics. The topic structure is configurable, and the output supports various options including username/password authentication, TLS encryption, and QoS settings.

Example:
```
-F mqtt://localhost:1883,user=user1,pass=password,retain=1
```

Topic structure:
- `<base>/events`: JSON event data
- `<base>/states`: JSON state data
- `<base>/devices/[type]/[model]/[id]`: Nested topic hierarchy

Sources: [src/output_mqtt.c:146-234](), [README.md:454-473]()

### InfluxDB Server

The InfluxDB output connects to an InfluxDB server and writes data in the InfluxDB line protocol format. It supports both InfluxDB 1.x and 2.0 servers.

Examples:
```
# InfluxDB 1.x
-F "influx://localhost:8086/write?db=rtl_433&u=user&p=pass"

# InfluxDB 2.0
-F "influx://localhost:9999/api/v2/write?org=myorg&bucket=rtl_433,token=authtoken"
```

Sources: [src/output_influx.c:123-181](), [README.md:202-205]()

### Syslog Server

The syslog output sends data to a syslog server, useful for central log management.

Example:
```
-F syslog:192.168.1.10:514
```

Sources: [src/output_udp.c:87-120](), [README.md:206-208]()

### HTTP Server

The HTTP server output starts a local web server that provides both a web interface and various API endpoints.

Example:
```
-F http:0.0.0.0:8433
```

Sources: [src/http_server.c:229-250](), [README.md:211-214]()

### RTL-TCP Server

The RTL-TCP output starts a server that emulates an RTL-TCP server, allowing other applications to connect to rtl_433 as if it were an RTL-SDR device.

Example:
```
-F rtl_tcp:localhost:1234
```

Sources: [src/output_rtltcp.c:101-145](), [README.md:209-210]()

## Data Processing Architecture

The following diagram illustrates how data flows through the output system:

```mermaid
flowchart TB
    subgraph "Device Decoders"
        D1["Device Decoder 1"]
        D2["Device Decoder 2"]
        D3["Device Decoder N"]
    end
    
    subgraph "Data Processing"
        DATA["data_t Structure Creation"]
        META["Metadata Addition"]
        CONVERT["Unit Conversion"]
    end
    
    subgraph "Output Handling"
        DISPATCH["Output Dispatch"]
        FMT1["Formatter 1"]
        FMT2["Formatter 2"]
        FMT3["Formatter N"]
    end
    
    subgraph "Destinations"
        DEST1["stdout/files"]
        DEST2["Network Services"]
        DEST3["Databases"]
        DEST4["Web Interfaces"]
    end
    
    D1 --> DATA
    D2 --> DATA
    D3 --> DATA
    DATA --> META
    META --> CONVERT
    CONVERT --> DISPATCH
    DISPATCH --> FMT1
    DISPATCH --> FMT2
    DISPATCH --> FMT3
    FMT1 --> DEST1
    FMT2 --> DEST2
    FMT3 --> DEST3
    FMT3 --> DEST4
```

Sources: [src/r_api.c:58-69](), [src/data.c:395-447]() 

## Integration with External Systems

The output systems enable rtl_433 to integrate with various external systems:

### Home Automation Integration

MQTT output is particularly suited for integration with home automation systems:

```mermaid
flowchart LR
    RTL["rtl_433"] -->|MQTT| BROKER["MQTT Broker"]
    BROKER --> HASS["Home Assistant"]
    BROKER --> NODE["Node-RED"]
    BROKER --> CUSTOM["Custom Scripts"]
```

Sources: [README.md:558-559](), [src/output_mqtt.c:189-214]()

### Monitoring and Visualization

InfluxDB output integrates with time-series databases and visualization tools:

```mermaid
flowchart LR
    RTL["rtl_433"] -->|InfluxDB| DB["InfluxDB"]
    DB --> GRAFANA["Grafana"]
    DB --> CHRONOGRAF["Chronograf"]
    DB --> ALERTS["Alert Systems"]
```

Sources: [src/output_influx.c:323-380](), [README.md:205]()

## Extending the Output System

Creating a new output format requires implementing the `data_output_t` interface. The process typically involves:

1. Creating a new struct that embeds `data_output_t`
2. Implementing all required callback functions
3. Creating an initialization function
4. Adding the new format to the command-line options

For example, to create a new output format:

```c
typedef struct {
    struct data_output output;
    // Format-specific fields
} data_output_new_t;

// Implement required callbacks
static void print_new_data(data_output_t *output, data_t *data, char const *format);
static void print_new_array(data_output_t *output, data_array_t *array, char const *format);
// etc.

// Create constructor
struct data_output *data_output_new_create(/* params */)
{
    data_output_new_t *new = calloc(1, sizeof(data_output_new_t));
    // Initialize and return
}
```

Sources: [src/output_file.c:394-429](), [src/output_trigger.c:45-58]()

## Conclusion

The output systems in rtl_433 provide a flexible framework for formatting and transmitting decoded device data to a wide range of destinations. The modular architecture allows for easy extension and customization, making rtl_433 suitable for various applications from simple logging to complex IoT integration.

For more information on integrating rtl_433 with other systems, see [Integration Examples](#8).

---

# Page: MQTT and HTTP Outputs

# MQTT and HTTP Outputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mqtt_rtl_433_test_client.py](examples/mqtt_rtl_433_test_client.py)
- [examples/rtl_433_collectd_pipe.py](examples/rtl_433_collectd_pipe.py)
- [examples/rtl_433_graphite_relay.py](examples/rtl_433_graphite_relay.py)
- [examples/rtl_433_json_to_rtlwmbus.py](examples/rtl_433_json_to_rtlwmbus.py)
- [examples/rtl_433_mqtt_hass.py](examples/rtl_433_mqtt_hass.py)
- [examples/rtl_433_mqtt_relay.py](examples/rtl_433_mqtt_relay.py)
- [examples/rtl_433_statsd_pipe.py](examples/rtl_433_statsd_pipe.py)
- [examples/rtl_433_statsd_relay.py](examples/rtl_433_statsd_relay.py)
- [src/http_server.c](src/http_server.c)
- [src/output_file.c](src/output_file.c)
- [src/output_influx.c](src/output_influx.c)
- [src/output_mqtt.c](src/output_mqtt.c)
- [src/output_rtltcp.c](src/output_rtltcp.c)
- [src/output_trigger.c](src/output_trigger.c)
- [src/output_udp.c](src/output_udp.c)
- [tests/symbolizer.py](tests/symbolizer.py)

</details>



rtl_433 provides powerful network output capabilities through MQTT and HTTP interfaces. These outputs allow you to integrate wireless sensor data with home automation systems, databases, visualization tools, and custom applications. This page describes how to configure and use these network output mechanisms. For information about file-based outputs, see [File and Database Outputs](#7.2).

## Data Flow Overview

The following diagram illustrates how data flows from rtl_433 through MQTT and HTTP outputs to various consumers:

```mermaid
graph TD
    rtl433["rtl_433 Core"]
    
    subgraph "Output Systems"
        mqtt["MQTT Output"]
        http["HTTP Server"]
    end
    
    subgraph "Network Transport"
        broker["MQTT Broker"]
        api["HTTP APIs"]
    end
    
    subgraph "Consumers"
        hass["Home Assistant"]
        mqtt_clients["MQTT Clients"]
        browsers["Web Browsers"]
        apps["Custom Applications"]
    end
    
    rtl433 --> mqtt
    rtl433 --> http
    
    mqtt --> broker
    http --> api
    
    broker --> hass
    broker --> mqtt_clients
    api --> browsers
    api --> apps
```

Sources: [src/output_mqtt.c]()', [src/http_server.c](), [examples/rtl_433_mqtt_hass.py]()

## MQTT Output

The MQTT output allows rtl_433 to publish device data to an MQTT broker, which can then be consumed by various clients, including home automation systems like Home Assistant.

### Configuration

MQTT output is enabled with the `-F mqtt` option followed by connection parameters:

```
rtl_433 -F mqtt[://host:port][,options]
```

Where options can include:

| Option | Description |
|--------|-------------|
| `u=USERNAME` | MQTT username |
| `p=PASSWORD` | MQTT password |
| `r=1` | MQTT retain flag (default: 0) |
| `q=QOS` | MQTT QoS level (default: 0) |
| `b=BASE_TOPIC` | Base topic (default: rtl_433/HOSTNAME) |
| `d=DEVICES_TOPIC` | Devices topic format (see below) |
| `e=EVENTS_TOPIC` | Events topic format |
| `s=STATES_TOPIC` | States topic format |
| `tls_cert=CERT` | TLS certificate file |
| `tls_ca_cert=CA_CERT` | TLS CA certificate file |
| ... | Other TLS options |

Sources: [src/output_mqtt.c:536-654]()

### Topic Structure

rtl_433 can publish to three different topic types:

1. **Devices Topics**: Individual device readings (one topic per value)
2. **Events Topic**: All events in JSON format (single topic)
3. **States Topic**: Latest state of all devices in JSON format (single topic)

The default configuration publishes to all three types. The devices topic can be customized with placeholders:

```
devices[/type][/model][/subtype][/channel][/id]
```

For example, the default devices topic format `devices[/type][/model][/subtype][/channel][/id]` might result in topics like:
- `rtl_433/hostname/devices/temperature/Acurite-Tower/52/temperature_C`
- `rtl_433/hostname/devices/weather/Oregon-THGR122N/5/humidity`

Sources: [src/output_mqtt.c:514-535](), [src/output_mqtt.c:292-390]()

### Topic Expansion and Formatting

```mermaid
graph TD
    data["Device Data"]
    expand["expand_topic()"]
    format["Format Data Values"]
    publish["mqtt_client_publish()"]
    
    data --> expand
    expand --> format
    format --> publish
    
    subgraph "Topic Placeholders"
        type["[type]"]
        model["[model]"]
        id["[id]"]
        channel["[channel]"]
        subtype["[subtype]"]
        hostname["[hostname]"]
    end
```

The MQTT output uses a sophisticated topic expansion system that replaces placeholders with actual values from the decoded device data. This allows for flexible and hierarchical topic organization.

Sources: [src/output_mqtt.c:276-390]()

### Connection Management

The MQTT client manages persistent connections to the broker with automatic reconnection in case of connection loss. It implements exponential backoff for reconnection attempts (0, 1, 3, 6, 10, 16, 25, 39, 60 seconds).

The client also supports Last Will and Testament for availability tracking. When connected, it publishes "online" to the availability topic, and the broker will publish "offline" if the client disconnects unexpectedly.

Sources: [src/output_mqtt.c:41-144]()

## HTTP Server

rtl_433 can act as an HTTP server, providing various endpoints for data access and control. The HTTP server is enabled with:

```
rtl_433 -F http[:port]
```

### Available Endpoints

The HTTP server provides the following endpoints:

```mermaid
graph LR
    srv["HTTP Server"]
    
    srv --> root["/: User Interface"]
    srv --> jsonrpc["/jsonrpc: JSON-RPC API"]
    srv --> cmd["/cmd: Simple JSON Command API"]
    srv --> events["/events: Chunked Streaming API"]
    srv --> stream["/stream: Plain Streaming API"]
    srv --> ws["ws:: WebSocket API"]
```

Sources: [src/http_server.c:12-94]()

### JSON-RPC API

The `/jsonrpc` endpoint provides a JSON-RPC 2.0 compatible API for controlling rtl_433 and querying its state. Example request:

```json
{"jsonrpc": "2.0", "method": "sample_rate", "params": [1024000], "id": 0}
```

Example response:
```json
{"jsonrpc": "2.0", "result": "Ok", "id": 0}
```

Sources: [src/http_server.c:25-37]()

### Command API

The `/cmd` endpoint provides a simplified JSON command interface:

```json
{"cmd": "sample_rate", "val": 1024000}
```

Example response:
```json
{"result": "Ok"}
```

Sources: [src/http_server.c:38-44]()

### Streaming APIs

The `/events` and `/stream` endpoints provide streaming updates of device data in JSON format. The difference is that `/events` uses HTTP chunked encoding, while `/stream` uses plain HTTP. Both send a keep-alive CRLF every 60 seconds.

Example stream output:
```
{"time":"2023-08-21 15:32:10","model":"Acurite-Tower","id":52,"channel":"A","temperature_C":25.4,"humidity":43,"battery_ok":1}
```

Sources: [src/http_server.c:45-51](), [src/http_server.c:673-898]()

### Server Implementation

The HTTP server is built on the Mongoose library, which provides event-based HTTP handling. The server maintains a ring buffer of recent events to send to new connections, and it handles command processing for various rtl_433 settings.

```mermaid
classDiagram
    class http_server_context {
        +mg_connection* conn
        +mg_serve_http_opts server_opts
        +r_cfg_t* cfg
        +data_output* output
        +ring_list_t* history
    }
    
    class rpc {
        +mg_connection* nc
        +response()
        +method
        +arg
        +val
        +id
    }
    
    http_server_context --> rpc
```

Sources: [src/http_server.c:673-898](), [src/http_server.c:327-672]()

## Home Assistant Integration

Home Assistant is a popular open-source home automation platform that can integrate with rtl_433 via MQTT. The integration is facilitated by the `rtl_433_mqtt_hass.py` script, which creates MQTT auto-discovery topics for Home Assistant.

### Auto-Discovery Process

```mermaid
sequenceDiagram
    participant rtl433 as rtl_433
    participant mqtt as MQTT Broker
    participant bridge as rtl_433_mqtt_hass.py
    participant hass as Home Assistant
    
    rtl433->>mqtt: Publish device data
    mqtt->>bridge: Forward device data
    bridge->>bridge: Process device info
    bridge->>mqtt: Publish auto-discovery config
    mqtt->>hass: Forward auto-discovery config
    hass->>hass: Create entity
    rtl433->>mqtt: New device reading
    mqtt->>broker: Publish update
    mqtt->>hass: Forward updated values
    hass->>hass: Update entity state
```

Sources: [examples/rtl_433_mqtt_hass.py:857-1016]()

### Usage

The script is set up to connect to an MQTT broker and listen for rtl_433 events. It then creates Home Assistant auto-discovery topics for each sensor:

```
python3 rtl_433_mqtt_hass.py [-h] [-u USERNAME] [-P PASSWORD] [-H HOST] [-p PORT] [-R RTL_TOPIC] [-D DISCOVERY_PREFIX]
```

The script maps rtl_433 device fields to appropriate Home Assistant entities, including:
- Temperature sensors
- Humidity sensors
- Battery status
- Pressure
- Wind speed and direction
- Rain measurements
- And many others

Sources: [examples/rtl_433_mqtt_hass.py:118-823]()

### Field Mappings

The script includes a comprehensive mapping of rtl_433 field names to Home Assistant entity configurations. For example:

```python
"temperature_C": {
    "device_type": "sensor",
    "object_suffix": "T",
    "config": {
        "device_class": "temperature",
        "name": "Temperature",
        "unit_of_measurement": "°C",
        "value_template": "{{ value|float|round(1) }}",
        "state_class": "measurement"
    }
}
```

This creates a properly configured temperature sensor entity in Home Assistant with the appropriate device class, unit of measurement, and formatting.

Sources: [examples/rtl_433_mqtt_hass.py:118-283]()

## Example Configurations

### Basic MQTT Output

```
rtl_433 -F mqtt://localhost:1883
```

This connects to an MQTT broker on localhost and publishes to the default topics.

### MQTT with Authentication and TLS

```
rtl_433 -F "mqtt://broker.example.com:8883,u=username,p=password,tls_ca_cert=/path/to/ca.crt"
```

This connects to a secure MQTT broker with username/password authentication and TLS.

### Custom Topic Structure

```
rtl_433 -F "mqtt://localhost:1883,d=sensors/rtl_433/[model]/[id]"
```

This customizes the devices topic format to `sensors/rtl_433/[model]/[id]/[key]`.

### HTTP Server with Specific Port

```
rtl_433 -F http:8080
```

This starts the HTTP server on port 8080.

### Complete Example with MQTT and HTTP

```
rtl_433 -F "mqtt://localhost:1883,u=rtl_433,p=password" -F http:8080
```

This outputs to both MQTT and HTTP simultaneously.

Sources: [src/output_mqtt.c](), [src/http_server.c]()

## Other Integration Examples

Several example scripts are provided for integrating rtl_433 with other systems:

- **rtl_433_mqtt_relay.py**: Forwards rtl_433 data to MQTT with customizable topic formats
- **rtl_433_graphite_relay.py**: Sends rtl_433 data to Graphite for time-series storage
- **rtl_433_statsd_relay.py**: Sends rtl_433 metrics to StatsD
- **rtl_433_influx_relay.py**: Writes rtl_433 data to InfluxDB

These can be used as starting points for custom integrations with other systems.

Sources: [examples/rtl_433_mqtt_relay.py](), [examples/rtl_433_graphite_relay.py](), [examples/rtl_433_statsd_relay.py]()

## Implementation Details

Both the MQTT and HTTP outputs are built on the Mongoose library, which provides a lightweight, event-driven networking stack. They share a similar architecture of non-blocking I/O with callbacks for various events (connect, message, etc.).

The outputs are implemented using a flexible data_output interface, which allows for consistent formatting across all output types:

```mermaid
classDiagram
    class data_output {
        +print_data()
        +print_array()
        +print_string()
        +print_double()
        +print_int()
        +output_print()
        +output_free()
    }
    
    class data_output_mqtt {
        -mqtt_client_t* mqc
        -char topic[256]
        -char* devices
        -char* events
        -char* states
    }
    
    class data_output_influx {
        -influx_client_t* client
        -char hostname[64]
        -char url[400]
    }
    
    data_output <|-- data_output_mqtt
    data_output <|-- data_output_influx
```

This architecture allows rtl_433 to output to multiple destinations simultaneously with a consistent format.

Sources: [src/output_mqtt.c:248-262](), [src/output_influx.c:28-45]()

---

# Page: File and Database Outputs

# File and Database Outputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/data.h](include/data.h)
- [include/r_api.h](include/r_api.h)
- [src/data.c](src/data.c)
- [src/data_tag.c](src/data_tag.c)
- [src/http_server.c](src/http_server.c)
- [src/output_file.c](src/output_file.c)
- [src/output_influx.c](src/output_influx.c)
- [src/output_mqtt.c](src/output_mqtt.c)
- [src/output_rtltcp.c](src/output_rtltcp.c)
- [src/output_trigger.c](src/output_trigger.c)
- [src/output_udp.c](src/output_udp.c)
- [src/r_api.c](src/r_api.c)
- [tests/data-test.c](tests/data-test.c)

</details>



This page documents the file and database output systems in rtl_433. These output formats allow decoded data to be saved to files, databases, and other persistence systems. For network-based output systems like MQTT and HTTP, see [MQTT and HTTP Outputs](#7.1).

## Output System Architecture

rtl_433 uses a modular output system where each output format implements a common interface. This design allows new output formats to be added easily while ensuring consistent behavior across all outputs.

```mermaid
classDiagram
    class data_output {
        +print_data(data_output, data_t, format)
        +print_array(data_output, data_array_t, format)
        +print_string(data_output, string, format)
        +print_double(data_output, double, format)
        +print_int(data_output, int, format)
        +output_start(data_output, fields, num_fields)
        +output_print(data_output, data_t)
        +output_free(data_output)
        +log_level
    }
    
    class data_output_json {
        +file
    }
    
    class data_output_kv {
        +file
        +term
        +color
        +term_width
    }
    
    class data_output_csv {
        +file
        +fields
        +separator
    }
    
    class data_output_influx {
        +mgr
        +conn
        +url
        +hostname
        +databufs
    }
    
    class data_output_syslog {
        +client
        +pri
        +hostname
    }
    
    class data_output_trigger {
        +file
    }
    
    data_output <|-- data_output_json
    data_output <|-- data_output_kv
    data_output <|-- data_output_csv
    data_output <|-- data_output_influx
    data_output <|-- data_output_syslog
    data_output <|-- data_output_trigger
```

Sources: [include/data.h:179-191](), [src/output_file.c:27-31](), [src/output_file.c:191-198](), [src/output_file.c:432-438](), [src/output_influx.c:30-44](), [src/output_udp.c:159-164](), [src/output_trigger.c:23-26]()

## Data Flow

Data follows a specific path from being decoded to ultimately reaching the configured outputs:

```mermaid
flowchart LR
    input["RF Signal"] --> rtl_433["rtl_433 Decoder"]
    rtl_433 --> data_acquired["data_acquired_handler()"]
    data_acquired --> event_occurred["event_occurred_handler()"]
    event_occurred --> data_output["data_output_print()"]
    
    subgraph "Output Formats"
        data_output --> json["JSON File"]
        data_output --> csv["CSV File"]
        data_output --> kv["Key-Value File"]
        data_output --> influx["InfluxDB"]
        data_output --> syslog["Syslog/UDP"]
        data_output --> trigger["Trigger File"]
    end
```

Sources: [src/r_api.c:646-661](), [src/r_api.c:686-884](), [src/data.c:395-405]()

## File Outputs

### JSON Output

The JSON output produces clean, structured JSON objects representing each event. This is ideal for machine-readable data and integration with other systems.

Example usage: `-F json:path/to/output.json`

```
{"time":"2023-10-22 15:30:45","model":"Oregon-THC238","id":158,"channel":1,"temperature_C":23.5,"humidity":48}
```

Sources: [src/output_file.c:26-152]()

### Key-Value (KV) Output

The KV output produces human-readable output with key-value pairs, designed for easy reading. It supports terminal coloring and formatted output.

Example usage: `-F kv:path/to/output.txt`

```
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
time       : 2023-10-22 15:30:45         
model      : Oregon-THC238               id         : 158           
channel    : 1                           
temperature_C: 23.5                      humidity   : 48            
```

Sources: [src/output_file.c:156-428]()

### CSV Output

The CSV output produces comma-separated values with a header row, suitable for importing into spreadsheets or databases.

Example usage: `-F csv:path/to/output.csv`

```
time,model,id,channel,temperature_C,humidity
"2023-10-22 15:30:45","Oregon-THC238",158,1,23.5,48
```

The CSV output automatically handles fields with special characters by surrounding them with quotes.

Sources: [src/output_file.c:432-828]()

## Database Outputs

### InfluxDB Output

The InfluxDB output sends data directly to an InfluxDB time-series database using the InfluxDB line protocol.

Example usage: `-F influx://hostname:8086/write?org=myorg&bucket=mybucket,token=mytoken`

```
Oregon-THC238,id=158,channel=1 temperature_C=23.5,humidity=48 1697985045000000000
```

The InfluxDB output automatically:
- Uses model names as measurements
- Converts identification fields (id, channel, etc.) to InfluxDB tags
- Converts measurement fields to InfluxDB fields
- Correctly formats timestamps for InfluxDB

Sources: [src/output_influx.c:1-566]()

### Syslog/UDP Output

The Syslog output sends data to a syslog server or any UDP endpoint using syslog protocol format.

Example usage: `-F syslog:hostname:514`

```
<165>1 2023-10-22T15:30:45Z hostname rtl_433 - - - {"time":"2023-10-22 15:30:45","model":"Oregon-THC238","id":158,"channel":1,"temperature_C":23.5,"humidity":48}
```

The output follows RFC 5424 (IETF-syslog protocol) format with severity 5 "Notice" and facility 20 "local use 4".

Sources: [src/output_udp.c:1-247]()

## Other File Outputs

### Trigger Output

The trigger output is a simple mechanism that outputs a "1" character whenever data is received. This can be used to trigger external scripts or processes.

Example usage: `-F trigger:path/to/trigger.txt`

The trigger output is useful for alerting or starting external processes when specific devices are detected.

Sources: [src/output_trigger.c:1-58]()

## Configuration

All file and database outputs are configured through command-line arguments using the `-F` flag. Multiple outputs can be specified by using multiple `-F` flags.

```
rtl_433 -F json:data.json -F csv:data.csv -F influx://localhost:8086/write?org=myorg&bucket=mybucket,token=mytoken
```

### Common Output Format Options

You can modify the behavior of outputs with these parameters:

- `level=N` - Set the log level for this output (0=normal, 1=verbose, 2=very verbose)
- `UTC` - Use UTC timestamps instead of local time
- `newmodel` - Use new model keys

### File Output Options

- `*` - Print to stdout (default for first output)
- `-` - Print to stdout (explicit)
- `=` - Print to stderr
- `@[+]FILE` - Append to FILE (or create)
- `FILE` - Overwrite FILE

Sources: [src/r_api.h:74-94]()

## Data Structure

All outputs use the same underlying data structure, which represents a linked list of key-value pairs:

```mermaid
classDiagram
    class data_t {
        +next: data_t*
        +key: char*
        +pretty_key: char*
        +format: char*
        +value: data_value_t
        +type: data_type_t
        +retain: unsigned
    }
    
    class data_array_t {
        +num_values: int
        +type: data_type_t
        +values: void*
    }
    
    class data_value_t {
        +v_int: int
        +v_dbl: double
        +v_ptr: void*
    }
    
    data_t --> data_t : next
    data_t --> data_value_t : value
    data_t --> data_array_t : if type is DATA_ARRAY
```

This common data structure ensures consistent representation across all output formats.

Sources: [include/data.h:44-78]()

## Implementation Details

The output system is implemented through a series of function pointers in the `data_output_t` structure that each output format implements. When data is ready to be output, the system calls the appropriate functions for the registered output formats.

```mermaid
flowchart TD
    data_acquired["data_acquired_handler()"] --> pre_process["Prepare data (add time, tags, etc.)"]
    pre_process --> data_output["data_output_print()"]
    data_output --> format_specific["Format-specific print functions"]
    format_specific --> file_or_network["Write to file or send to network"]
```

The core of the output system is in [src/data.c:394-419](), which defines the `data_output_print()` function that routes data to the correct output format handler.

Sources: [src/data.c:394-419](), [src/r_api.c:686-884]()

---

# Page: Integration Examples

# Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mqtt_rtl_433_test_client.py](examples/mqtt_rtl_433_test_client.py)
- [examples/rtl_433_collectd_pipe.py](examples/rtl_433_collectd_pipe.py)
- [examples/rtl_433_graphite_relay.py](examples/rtl_433_graphite_relay.py)
- [examples/rtl_433_json_to_rtlwmbus.py](examples/rtl_433_json_to_rtlwmbus.py)
- [examples/rtl_433_mqtt_hass.py](examples/rtl_433_mqtt_hass.py)
- [examples/rtl_433_mqtt_relay.py](examples/rtl_433_mqtt_relay.py)
- [examples/rtl_433_statsd_pipe.py](examples/rtl_433_statsd_pipe.py)
- [examples/rtl_433_statsd_relay.py](examples/rtl_433_statsd_relay.py)
- [src/http_server.c](src/http_server.c)
- [src/output_file.c](src/output_file.c)
- [src/output_influx.c](src/output_influx.c)
- [src/output_mqtt.c](src/output_mqtt.c)
- [src/output_rtltcp.c](src/output_rtltcp.c)
- [src/output_trigger.c](src/output_trigger.c)
- [src/output_udp.c](src/output_udp.c)
- [tests/symbolizer.py](tests/symbolizer.py)

</details>



This page documents the various ways to integrate rtl_433 with other systems for data storage, visualization, automation, and analysis. rtl_433 provides both built-in output methods and example integration scripts for connecting with a wide range of external systems.

For specific details on integrating rtl_433 with Home Assistant, see [Home Assistant Integration](#8.1).

## Built-in Output Systems

rtl_433 includes several built-in output methods that can be activated using the `-F` command-line option. These allow data to be sent directly to various destinations without additional scripts.

### MQTT Output

The MQTT output publishes decoded data to an MQTT broker using a configurable topic structure. This is particularly useful for home automation systems and IoT applications.

**Example Commands:**
```
rtl_433 -F mqtt://localhost:1883
rtl_433 -F "mqtt://username:password@localhost:1883,retain=1,devices=rtl_433/[/model]/[channel:0]/[id]"
```

**Features:**
- Device-specific topics
- Event and state topics
- TLS encryption
- Username/password authentication
- Availability tracking via Last Will and Testament (LWT)

Sources: [src/output_mqtt.c:251-267](), [src/output_mqtt.c:536-556]()

### HTTP Server

rtl_433 can run an embedded HTTP server to expose data via various APIs and allow control of the application through REST-like endpoints.

**Example Command:**
```
rtl_433 -F http
```

**Endpoints:**
- `/events`: HTTP chunked streaming of JSON events
- `/stream`: HTTP plain streaming of JSON events
- `/jsonrpc`: JSON-RPC API
- `/cmd`: Simple JSON command API
- WebSocket API for bidirectional communication

Sources: [src/http_server.c:12-94](), [src/http_server.c:690-715]()

### InfluxDB Output

The InfluxDB output writes data directly to an InfluxDB database, which is ideal for time-series data storage and visualization with tools like Grafana.

**Example Command:**
```
rtl_433 -F "influx://localhost:8086/write?org=myorg&bucket=mybucket,token=mytoken"
```

**Features:**
- Direct write to InfluxDB HTTP API
- TLS encryption
- Authentication via token
- Automatic conversion of rtl_433 data to InfluxDB line protocol

Sources: [src/output_influx.c:123-182](), [src/output_influx.c:473-557]()

### UDP Output

rtl_433 can send data as UDP syslog messages, which can be received by syslog collectors or custom scripts.

**Example Command:**
```
rtl_433 -F syslog:127.0.0.1:1433
```

**Features:**
- Syslog format (RFC 5424)
- Custom UDP port
- Broadcast messages

Sources: [src/output_udp.c:87-155](), [src/output_udp.c:209-247]()

### File Outputs

rtl_433 can write data to files in various formats, including JSON and key-value pairs.

**Example Commands:**
```
rtl_433 -F json:data.json
rtl_433 -F kv:data.txt
```

**Formats:**
- JSON format
- Key-value format
- CSV format

Sources: [src/output_file.c:133-152](), [src/output_file.c:347-391]()

### RTL TCP Output

rtl_433 can act as an rtl_tcp server, allowing other applications to connect to it and receive raw IQ samples.

**Example Command:**
```
rtl_433 -F rtltcp:1234
```

**Features:**
- Acting as an rtl_tcp server
- Multiple client connections
- Client control of SDR parameters (optional)

Sources: [src/output_rtltcp.c:95-120](), [src/output_rtltcp.c:519-552]()

## Integration Scripts

rtl_433 includes several example scripts that demonstrate how to integrate with various systems. These scripts can be found in the `examples` directory of the project.

### MQTT Integration

#### Home Assistant MQTT Auto-Discovery

The `rtl_433_mqtt_hass.py` script facilitates integration with Home Assistant by publishing MQTT auto-discovery topics. For full details, see [Home Assistant Integration](#8.1).

#### General MQTT Relay

The `rtl_433_mqtt_relay.py` script demonstrates a general MQTT integration pattern. It listens for rtl_433 data on a UDP socket and republishes it to MQTT topics.

**Setup:**
1. Run rtl_433 with UDP output: `rtl_433 -F syslog:127.0.0.1:1433`
2. Run the relay script: `python rtl_433_mqtt_relay.py`

**Features:**
- Receiving rtl_433 data via UDP syslog
- Publishing to MQTT topics based on device model and ID/channel
- Deduplication of repeated messages
- Publishing individual data points to separate topics
- Publishing the raw JSON to a single topic

Sources: [examples/rtl_433_mqtt_relay.py:167-228]()

#### MQTT Test Client

The `mqtt_rtl_433_test_client.py` script demonstrates how to consume rtl_433 data from MQTT and display it in a console application.

**Features:**
- Subscribing to rtl_433 MQTT topics
- Parsing and displaying device data
- Tracking device state over time
- Marking new and stale data

Sources: [examples/mqtt_rtl_433_test_client.py:33-97]()

### Monitoring System Integration

Several scripts demonstrate how to integrate rtl_433 with monitoring and metrics systems:

#### StatsD Integration

**Pipe Method:**
The `rtl_433_statsd_pipe.py` script receives rtl_433 JSON data via stdin pipe and forwards metrics to StatsD.

**Setup:**
```
rtl_433 -F json | python rtl_433_statsd_pipe.py
```

Sources: [examples/rtl_433_statsd_pipe.py:15-56]()

**Relay Method:**
The `rtl_433_statsd_relay.py` script receives rtl_433 data via UDP syslog and forwards metrics to StatsD.

**Setup:**
1. Run rtl_433 with UDP output: `rtl_433 -F syslog:127.0.0.1:1433`
2. Run the relay script: `python rtl_433_statsd_relay.py`

Sources: [examples/rtl_433_statsd_relay.py:17-74]()

#### Graphite Integration

The `rtl_433_graphite_relay.py` script receives rtl_433 data via UDP syslog and forwards metrics to Graphite.

**Setup:**
1. Run rtl_433 with UDP output: `rtl_433 -F syslog:127.0.0.1:1433`
2. Run the relay script: `python rtl_433_graphite_relay.py`

Sources: [examples/rtl_433_graphite_relay.py:25-49](), [examples/rtl_433_graphite_relay.py:68-94]()

## Integration Architecture

### Output System Overview

The following diagram illustrates the various output systems and integration paths available with rtl_433:

```mermaid
graph TD
    rtl433["rtl_433"]
    
    subgraph "Built-in Output Methods"
        mqtt["MQTT Output\n(output_mqtt.c)"]
        http["HTTP Server\n(http_server.c)"]
        influx["InfluxDB Output\n(output_influx.c)"]
        udp["UDP Output\n(output_udp.c)"]
        file["File Output\n(output_file.c)"]
        rtltcp["RTL_TCP Server\n(output_rtltcp.c)"]
        trigger["Trigger Output\n(output_trigger.c)"]
    end
    
    subgraph "Integration Scripts"
        hass_mqtt["Home Assistant MQTT\n(rtl_433_mqtt_hass.py)"]
        mqtt_relay["MQTT Relay\n(rtl_433_mqtt_relay.py)"]
        statsd_pipe["StatsD Pipe\n(rtl_433_statsd_pipe.py)"]
        statsd_relay["StatsD Relay\n(rtl_433_statsd_relay.py)"]
        graphite_relay["Graphite Relay\n(rtl_433_graphite_relay.py)"]
        collectd_pipe["Collectd Pipe\n(rtl_433_collectd_pipe.py)"]
        rtlwmbus["rtlwmbus Converter\n(rtl_433_json_to_rtlwmbus.py)"]
    end
    
    subgraph "External Systems"
        mqtt_broker["MQTT Broker"]
        hass["Home Assistant"]
        grafana["Grafana"]
        db["Databases"]
        statsd["StatsD"]
        graphite["Graphite"]
        collectd["Collectd"]
        wmbus["Wireless M-Bus"]
    end
    
    rtl433 --> mqtt
    rtl433 --> http
    rtl433 --> influx
    rtl433 --> udp
    rtl433 --> file
    rtl433 --> rtltcp
    rtl433 --> trigger
    
    mqtt --> mqtt_broker
    mqtt_broker --> hass_mqtt
    hass_mqtt --> mqtt_broker
    mqtt_broker --> hass
    
    udp --> mqtt_relay
    mqtt_relay --> mqtt_broker
    
    udp --> statsd_relay
    statsd_relay --> statsd
    
    udp --> graphite_relay
    graphite_relay --> graphite
    
    file --> statsd_pipe
    statsd_pipe --> statsd
    
    file --> collectd_pipe
    collectd_pipe --> collectd
    
    file --> rtlwmbus
    rtlwmbus --> wmbus
    
    influx --> db
    db --> grafana
    statsd --> grafana
    graphite --> grafana
```

Sources: [src/output_mqtt.c](), [src/http_server.c](), [src/output_influx.c](), [src/output_udp.c](), [examples/rtl_433_mqtt_hass.py](), [examples/rtl_433_graphite_relay.py]()

### Data Flow Patterns

The following diagram shows the common data flow patterns when integrating rtl_433 with other systems:

```mermaid
flowchart LR
    rtl433["rtl_433"]
    
    subgraph "Direct Output"
        direct_mqtt["MQTT\nOutput"]
        direct_http["HTTP\nServer"]
        direct_influx["InfluxDB\nOutput"]
        direct_udp["UDP\nOutput"]
        direct_file["File\nOutput"]
    end
    
    subgraph "Script Processing"
        pipe["Pipe to\nScript"]
        relay["Network\nRelay Script"]
    end
    
    subgraph "Storage & Visualization"
        mqtt_broker["MQTT\nBroker"]
        influx_db["InfluxDB"]
        statsd["StatsD"]
        graphite["Graphite"]
        file_storage["File\nStorage"]
    end
    
    subgraph "Applications"
        automation["Home\nAutomation"]
        dashboards["Dashboards"]
        alerts["Alerts &\nNotifications"]
        analysis["Data\nAnalysis"]
    end
    
    rtl433 --> direct_mqtt
    rtl433 --> direct_http
    rtl433 --> direct_influx
    rtl433 --> direct_udp
    rtl433 --> direct_file
    
    rtl433 --"| (stdout)"--> pipe
    direct_udp --> relay
    
    direct_mqtt --> mqtt_broker
    direct_influx --> influx_db
    pipe --> statsd
    pipe --> graphite
    relay --> statsd
    relay --> graphite
    relay --> mqtt_broker
    direct_file --> file_storage
    
    mqtt_broker --> automation
    influx_db --> dashboards
    statsd --> dashboards
    graphite --> dashboards
    mqtt_broker --> alerts
    file_storage --> analysis
```

Sources: [examples/rtl_433_statsd_pipe.py](), [examples/rtl_433_graphite_relay.py](), [examples/rtl_433_mqtt_relay.py]()

### Home Assistant Integration Flow

The following sequence diagram illustrates the data flow when using the MQTT auto-discovery with Home Assistant:

```mermaid
sequenceDiagram
    participant rtl433 as "rtl_433"
    participant mqtt as "MQTT Broker"
    participant hass_script as "rtl_433_mqtt_hass.py"
    participant hass as "Home Assistant"
    
    rtl433->>mqtt: Publish device data to rtl_433/events
    mqtt->>hass_script: Forward device data
    
    Note over hass_script: Create auto-discovery config
    Note over hass_script: Map rtl_433 fields to HA entities
    
    hass_script->>mqtt: Publish discovery topics to homeassistant/...
    mqtt->>hass: Forward discovery topics
    
    Note over hass: Auto-configure entities
    
    hass->>mqtt: Subscribe to device data topics
    mqtt->>hass: Forward device data
    
    Note over hass: Update entity states
```

Sources: [examples/rtl_433_mqtt_hass.py:857-886](), [examples/rtl_433_mqtt_hass.py:970-1010]()

## Common Integration Techniques

### Piping Data to Scripts

One of the simplest integration methods is to pipe rtl_433's output to a script:

```
rtl_433 -F json | python my_script.py
```

This pattern is used by several of the example scripts, such as `rtl_433_statsd_pipe.py` and `rtl_433_collectd_pipe.py`. It's simple to set up but requires rtl_433 and the script to run on the same machine.

### Using Network Protocols

Another common pattern is to use network protocols (MQTT, UDP, HTTP) to send data from rtl_433 to other systems:

```
rtl_433 -F mqtt://localhost:1883
rtl_433 -F syslog:127.0.0.1:1433
rtl_433 -F http
```

This pattern allows rtl_433 to run on one machine and send data to another. It's more flexible but requires network configuration.

### Database Storage

For long-term data storage and analysis, rtl_433 can send data directly to a database or to a system that will store the data:

```
rtl_433 -F "influx://localhost:8086/write?org=myorg&bucket=mybucket,token=mytoken"
```

This pattern is useful for creating historical records and visualizations with tools like Grafana.

## Advanced Integration Techniques

### Combining Multiple Output Methods

rtl_433 supports using multiple output methods simultaneously. For example, you can send data to both MQTT and InfluxDB:

```
rtl_433 -F mqtt://localhost:1883 -F "influx://localhost:8086/write?org=myorg&bucket=mybucket,token=mytoken"
```

This allows for flexible integration with multiple systems without duplicating the RF signal processing.

### Custom Data Processing

For more complex integration needs, you can create custom scripts that process rtl_433 data before sending it to other systems. This allows for:

- Filtering unwanted devices
- Transforming data formats
- Enriching data with additional information
- Conditional routing to different systems

The integration scripts in the examples directory demonstrate various data processing techniques:

| Script | Processing Technique | Example |
|--------|---------------------|---------|
| rtl_433_mqtt_hass.py | Field mapping | Maps `temperature_C` to temperature sensors |
| rtl_433_mqtt_relay.py | Deduplication | Skips repeated messages within a time window |
| rtl_433_graphite_relay.py | Data sanitization | Converts spaces and special characters in metric names |

### Integration-Specific Field Mapping 

Different integration systems have different requirements for field names and data formats. The rtl_433 integration scripts provide field mappings to facilitate this conversion:

```python
# Example from rtl_433_mqtt_hass.py
mappings = {
    "temperature_C": {
        "device_type": "sensor",
        "object_suffix": "T",
        "config": {
            "device_class": "temperature",
            "name": "Temperature",
            "unit_of_measurement": "°C",
            "value_template": "{{ value|float|round(1) }}",
            "state_class": "measurement"
        }
    },
    # ... more mappings ...
}
```

Sources: [examples/rtl_433_mqtt_hass.py:118-173]()

## Summary

rtl_433 provides a wide range of integration options, from built-in output methods to example scripts for common systems. By understanding these options and the common integration patterns, you can effectively incorporate rtl_433 into your monitoring, automation, or analysis system.

For specific instructions on integrating with Home Assistant, see [Home Assistant Integration](#8.1).

---

# Page: Home Assistant Integration

# Home Assistant Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conf/rtl_433.example.conf](conf/rtl_433.example.conf)
- [examples/mqtt_rtl_433_test_client.py](examples/mqtt_rtl_433_test_client.py)
- [examples/rtl_433_collectd_pipe.py](examples/rtl_433_collectd_pipe.py)
- [examples/rtl_433_graphite_relay.py](examples/rtl_433_graphite_relay.py)
- [examples/rtl_433_json_to_rtlwmbus.py](examples/rtl_433_json_to_rtlwmbus.py)
- [examples/rtl_433_mqtt_hass.py](examples/rtl_433_mqtt_hass.py)
- [examples/rtl_433_mqtt_relay.py](examples/rtl_433_mqtt_relay.py)
- [examples/rtl_433_statsd_pipe.py](examples/rtl_433_statsd_pipe.py)
- [examples/rtl_433_statsd_relay.py](examples/rtl_433_statsd_relay.py)
- [include/rtl_433_devices.h](include/rtl_433_devices.h)
- [man/man1/rtl_433.1](man/man1/rtl_433.1)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [tests/symbolizer.py](tests/symbolizer.py)

</details>



This page describes how to integrate rtl_433 with Home Assistant, a popular open-source home automation platform. The integration allows Home Assistant to automatically discover and configure devices detected by rtl_433. For information about other output systems like MQTT and HTTP in general, see [Output Systems](#7).

## Overview

The rtl_433 project provides comprehensive integration with Home Assistant through MQTT, enabling automatic device discovery. This is done through a dedicated Python bridge script that translates rtl_433's outputs into a format that Home Assistant can use for automatic discovery and configuration.

The integration consists of two main components:
1. rtl_433 with MQTT output capabilities
2. A Python script (`rtl_433_mqtt_hass.py`) that implements Home Assistant's MQTT Auto Discovery protocol

System Architecture Diagram

```mermaid
graph LR
    RF["RF Signals"] --> RTL["rtl_433"]
    RTL --> |"MQTT Output (-F mqtt)"| MQTT["MQTT Broker"]
    MQTT --> |"rtl_433/# topics"| BRIDGE["rtl_433_mqtt_hass.py"]
    BRIDGE --> |"homeassistant/# topics"| MQTT
    MQTT --> |"homeassistant/# topics"| HASS["Home Assistant"]
    MQTT --> |"rtl_433/# topics"| HASS
```

Sources: [README.md:1-100](), [examples/rtl_433_mqtt_hass.py:1-50]()

## MQTT Topic Structure

The integration uses a specific MQTT topic structure to facilitate communication between rtl_433, the bridge script, and Home Assistant.

MQTT Topic Structure Diagram

```mermaid
graph TD
    RTL_433["rtl_433"] --> |"Publishes to"| EVENTS["rtl_433/HOSTNAME/events"]
    RTL_433 --> |"Publishes to"| STATES["rtl_433/HOSTNAME/states"]
    RTL_433 --> |"Publishes to"| DEVICES["rtl_433/HOSTNAME/devices/..."]
    
    EVENTS --> |"Subscribes to"| BRIDGE["rtl_433_mqtt_hass.py"]
    STATES --> |"Subscribes to"| BRIDGE
    DEVICES --> |"Subscribes to"| BRIDGE
    
    BRIDGE --> |"Publishes to"| HA_SENSORS["homeassistant/sensor/..."]
    BRIDGE --> |"Publishes to"| HA_BINARY["homeassistant/binary_sensor/..."]
    
    HA_SENSORS --> |"Subscribes to"| HA["Home Assistant"]
    HA_BINARY --> |"Subscribes to"| HA
    EVENTS --> |"Subscribes to"| HA
    STATES --> |"Subscribes to"| HA
    DEVICES --> |"Subscribes to"| HA
```

rtl_433 publishes to the following MQTT topics:
- `rtl_433/HOSTNAME/events`: JSON event data for all detected RF signals
- `rtl_433/HOSTNAME/states`: JSON state data for persistent device states
- `rtl_433/HOSTNAME/devices/[type]/[model]/[subtype]/[channel]/[id]`: Device and sensor info in nested topics

The `rtl_433_mqtt_hass.py` script subscribes to these topics and generates Home Assistant auto-discovery topics:
- `homeassistant/sensor/rtl_433_DEVICEID_TYPE/config`: Configuration for sensors
- `homeassistant/binary_sensor/rtl_433_DEVICEID_TYPE/config`: Configuration for binary sensors

Sources: [examples/rtl_433_mqtt_hass.py:450-500](), [README.md:450-480]()

## Setup Instructions

### 1. Configure rtl_433 to publish to MQTT

Run rtl_433 with the MQTT output option:

```
rtl_433 -F mqtt -C si
```

This publishes data to an MQTT broker on localhost:1883 using SI units. For a different MQTT broker:

```
rtl_433 -F "mqtt://hostname:port" -C si
```

For additional MQTT options:

```
rtl_433 -F "mqtt://localhost:1883,user=USERNAME,pass=PASSWORD,retain=0,devices=rtl_433[/id]" -C si
```

The full MQTT options are described in the README:

```
  [-F mqtt[:[//]host[:port][,<options>]] (default: localhost:1883)
	Specify MQTT server with e.g. -F mqtt://localhost:1883
	Default user and password are read from MQTT_USERNAME and MQTT_PASSWORD env vars.
	Add MQTT options with e.g. -F "mqtt://host:1883,opt=arg"
	MQTT options are: user=foo, pass=bar, retain[=0|1], <format>[=topic]
	Supported MQTT formats: (default is all)
	  events: posts JSON event data, default "<base>/events"
	  states: posts JSON state data, default "<base>/states"
	  devices: posts device and sensor info in nested topics,
	           default "<base>/devices[/type][/model][/subtype][/channel][/id]"
	A base topic can be set with base=<topic>, default is "rtl_433/HOSTNAME".
	Any topic string overrides the base topic and will expand keys like [/model]
```

### 2. Run the MQTT to Home Assistant auto-discovery bridge

Install the required Python package:

```
pip install paho-mqtt
```

Run the bridge script:

```
python examples/rtl_433_mqtt_hass.py
```

With custom options:

```
python examples/rtl_433_mqtt_hass.py -H localhost -P 1883 -u USERNAME -p PASSWORD -R -f
```

The script can run continuously as a daemon, publishing configuration topics every 10 minutes, or it can be run once with the MQTT retain flag to make configuration topics persistent.

### 3. Configure Home Assistant

Add the following to your Home Assistant `configuration.yaml`:

```yaml
mqtt:
  broker: localhost
  port: 1883
  username: YOUR_USERNAME
  password: YOUR_PASSWORD
  discovery: true
  discovery_prefix: homeassistant
```

Sources: [README.md:450-560](), [examples/rtl_433_mqtt_hass.py:40-90](), [conf/rtl_433.example.conf:450-480]()

## Sensor Type Mappings

The `rtl_433_mqtt_hass.py` script contains extensive mappings from rtl_433 field names to Home Assistant entities. Below are some key mappings:

| rtl_433 Field | HA Entity Type | Device Class | Unit | Description |
|---------------|----------------|--------------|------|-------------|
| temperature_C | sensor | temperature | °C | Temperature in Celsius |
| temperature_F | sensor | temperature | °F | Temperature in Fahrenheit |
| humidity | sensor | humidity | % | Relative humidity |
| pressure_hPa | sensor | pressure | hPa | Pressure in hectopascals |
| wind_speed_km_h | sensor | wind_speed | km/h | Wind speed |
| wind_avg_km_h | sensor | wind_speed | km/h | Average wind speed |
| rain_mm | sensor | precipitation | mm | Total rainfall |
| rain_rate_mm_h | sensor | precipitation_intensity | mm/h | Rainfall rate |
| battery_ok | sensor | battery | % | Battery status |
| moisture | sensor | moisture | % | Soil moisture level |
| detect_wet | binary_sensor | moisture | - | Water detection (on/off) |
| power_W | sensor | power | W | Power consumption |
| energy_kWh | sensor | energy | kWh | Energy consumption |
| depth_cm | sensor | - | cm | Depth measurement |
| light_lux | sensor | illuminance | lx | Light level |
| uv | sensor | - | UV Index | Ultraviolet index |

This mapping system allows rtl_433 to integrate with Home Assistant's device classes, providing appropriate icons, units, and functionality in the UI.

Sources: [examples/rtl_433_mqtt_hass.py:118-676]()

## Configuration Options

The `rtl_433_mqtt_hass.py` script accepts several command-line options:

| Option | Description | Default |
|--------|-------------|---------|
| -h, --help | Show help message | |
| -v, --verbose | Enable verbose output | |
| -d, --debug | Enable debug mode | |
| -H HOST, --host HOST | MQTT broker hostname | localhost |
| -P PORT, --port PORT | MQTT broker port | 1883 |
| -u USERNAME, --username USERNAME | MQTT username | |
| -p PASSWORD, --password PASSWORD | MQTT password | |
| -R, --retain | Set MQTT retain flag | False |
| -T PREFIX, --discovery-prefix PREFIX | Home Assistant MQTT discovery prefix | homeassistant |
| -f, --force-update | Force updates even when values haven't changed | False |
| -D TOPIC, --device-topic TOPIC | Topic to subscribe for device messages | rtl_433/+/devices[/+][/+][/+][/+][/#] |
| -E TOPIC, --event-topic TOPIC | Topic to subscribe for event messages | rtl_433/+/events |
| -I ID, --ignore ID | Ignore device with this ID | |

The environment variables `MQTT_USERNAME` and `MQTT_PASSWORD` can also be used to set the MQTT credentials.

Sources: [examples/rtl_433_mqtt_hass.py:90-130]()

## Troubleshooting

### MQTT Connection Issues

If you have problems with MQTT connectivity:

1. Verify the MQTT broker is running:
   ```
   mosquitto_pub -h localhost -p 1883 -t test -m "Hello"
   ```

2. Check if rtl_433 is publishing to MQTT:
   ```
   mosquitto_sub -h localhost -p 1883 -t "rtl_433/#" -v
   ```

3. Make sure credentials are correct:
   ```
   mosquitto_pub -h localhost -p 1883 -u USERNAME -P PASSWORD -t test -m "Hello"
   ```

### Device Discovery Issues

If devices aren't appearing in Home Assistant:

1. Confirm the `rtl_433_mqtt_hass.py` script is running and successfully connected to MQTT.

2. Check if Home Assistant is receiving discovery messages:
   ```
   mosquitto_sub -h localhost -p 1883 -t "homeassistant/#" -v
   ```

3. Verify Home Assistant's MQTT integration is configured with discovery enabled.

4. Check if the device ID is being ignored by the bridge script.

### Device Data Issues

If device data isn't updating in Home Assistant:

1. Verify rtl_433 is detecting the device:
   ```
   rtl_433
   ```

2. Check if the device field names match those in the bridge script's mappings.

3. Try the `-f` option with the bridge script to force updates.

### Debug Mode

For detailed diagnostics, run the bridge script in debug mode:

```
python examples/rtl_433_mqtt_hass.py -d
```

Sources: [README.md:578-593](), [examples/rtl_433_mqtt_hass.py:40-100](), [examples/mqtt_rtl_433_test_client.py:55-91]()

## Example Use Cases

### Weather Station Integration

Many rtl_433-compatible weather stations (like Fine Offset, Acurite, and Oregon Scientific models) can be automatically integrated into Home Assistant, providing:

- Temperature readings
- Humidity readings
- Barometric pressure
- Wind speed and direction
- Rainfall measurements

### Security Sensors

rtl_433 can detect various security sensors and integrate them with Home Assistant:

- Door/window contact sensors
- Motion detectors
- Smoke and CO detectors
- Water leak sensors

### Power Monitoring

Some power monitoring devices are compatible with rtl_433 and can be integrated into Home Assistant's energy dashboard:

- Current consumption sensors
- Energy meters
- Smart plugs with power monitoring

Sources: [README.md:92-275](), [include/rtl_433_devices.h:10-290]()

## Additional Resources

- The MQTT relay script: [examples/rtl_433_mqtt_relay.py]() - a simpler alternative without Home Assistant auto-discovery
- Test client for MQTT messages: [examples/mqtt_rtl_433_test_client.py]() - useful for debugging
- An example rtl_433 configuration file with MQTT settings: [conf/rtl_433.example.conf:450-480]()

Sources: [examples/rtl_433_mqtt_relay.py:1-50](), [examples/mqtt_rtl_433_test_client.py:1-54]()

---

# Page: Extending RTL_433

# Extending RTL_433

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/decoder_util.h](include/decoder_util.h)
- [maintainer_update.py](maintainer_update.py)
- [src/decoder_util.c](src/decoder_util.c)
- [src/devices/acurite.c](src/devices/acurite.c)
- [src/devices/alecto.c](src/devices/alecto.c)
- [src/devices/ambient_weather.c](src/devices/ambient_weather.c)
- [src/devices/bresser_st1005h.c](src/devices/bresser_st1005h.c)
- [src/devices/digitech_xc0324.c](src/devices/digitech_xc0324.c)
- [src/devices/fineoffset.c](src/devices/fineoffset.c)
- [src/devices/fineoffset_wh1050.c](src/devices/fineoffset_wh1050.c)
- [src/devices/fineoffset_wh1080.c](src/devices/fineoffset_wh1080.c)
- [src/devices/flex.c](src/devices/flex.c)
- [src/devices/ge_coloreffects.c](src/devices/ge_coloreffects.c)
- [src/devices/generic_motion.c](src/devices/generic_motion.c)
- [src/devices/govee.c](src/devices/govee.c)
- [src/devices/oregon_scientific.c](src/devices/oregon_scientific.c)
- [src/devices/rubicson_pool_48942.c](src/devices/rubicson_pool_48942.c)
- [src/devices/schou_72543_rain.c](src/devices/schou_72543_rain.c)
- [src/devices/ttx201.c](src/devices/ttx201.c)

</details>



This document is a guide for developers who want to extend rtl_433 by adding new device decoders or enhancing the system with other capabilities. It covers the decoder architecture, implementation patterns, and best practices for contributing to the project.

For information about using rtl_433 with existing decoders, see the [Overview](#1) and [Building and Installation](#3) pages. For details on integrating rtl_433 with other systems, see the [Integration Examples](#8) page.

## Decoder Architecture Overview

The rtl_433 system uses a plugin-like architecture for device decoders, making it relatively straightforward to add support for new RF devices. Each device decoder is implemented as an `r_device` structure that contains:

1. Device metadata (name, modulation parameters)
2. Decoding callback function
3. List of output fields

```mermaid
classDiagram
    class r_device {
        +char *name
        +enum modulation_t modulation
        +int short_width
        +int long_width
        +int reset_limit
        +int(*decode_fn)(r_device *decoder, bitbuffer_t *bitbuffer)
        +char const *const *fields
    }
    
    class bitbuffer_t {
        +uint8_t bb[BITBUF_ROWS][BITBUF_COLS]
        +uint16_t bits_per_row[BITBUF_ROWS]
        +uint16_t num_rows
    }
    
    class data_t {
        +struct data_s *next
        +char *key
        +char *pretty_key
        +enum data_type type
        +union data_value value
    }
    
    r_device --> "1" decode_fn: "calls with"
    decode_fn --> bitbuffer_t: "processes"
    decode_fn --> data_t: "creates"
```

Sources: [src/devices/acurite.c:1-34](), [include/decoder_util.h:31-39]()

## Creating a New Device Decoder

### Step 1: Analyze the RF Signal

Before writing a decoder, you need to understand the protocol:

1. Capture and analyze the RF signal using rtl_433 with debug options:
   ```
   rtl_433 -A -f <frequency> -g 40
   ```
2. Identify the modulation type (OOK, FSK, etc.)
3. Determine bit encoding (Manchester, PWM, PPM, etc.)  
4. Map out the data structure (IDs, values, checksum)

### Step 2: Create a Basic Decoder Structure

Start with this template:

```mermaid
graph TD
    A["1. Create header comment"] --> B["2. Include decoder.h"]
    B --> C["3. Define protocol constants"]
    C --> D["4. Implement decode function"]
    D --> E["5. Define output fields"]
    E --> F["6. Create r_device structure"]
```

Sources: [src/devices/digitech_xc0324.c:1-195](), [src/devices/ambient_weather.c:1-174]()

### Step 3: Implement the Main Decode Function

The decode function is the heart of your decoder:

```mermaid
flowchart TD
    A["decode_fn(decoder, bitbuffer)"] --> B{"Check message length\nand structure"}
    B -->|"Invalid"| C["Return DECODE_ABORT_LENGTH\nor DECODE_FAIL_SANITY"]
    B -->|"Valid"| D["Extract data fields"]
    D --> E["Validate checksum"]
    E -->|"Invalid"| F["Return DECODE_FAIL_MIC"]
    E -->|"Valid"| G["Create data_t structure\nwith decoded values"]
    G --> H["Call decoder_output_data()"]
    H --> I["Return 1 for success"]
```

Sources: [src/devices/alecto.c:99-209](), [src/devices/digitech_xc0324.c:33-131]()

## Bitbuffer Manipulation

The `bitbuffer_t` structure holds the received bits. Common operations include:

- `bitbuffer_extract_bytes()`: Extract bits to a byte array
- `bitbuffer_parse()`: Parse a string representation into a bitbuffer
- `bitbuffer_search()`: Find a pattern in the bitbuffer
- `bitbuffer_manchester_decode()`: Decode Manchester-encoded data
- `bitbuffer_invert()`: Invert all bits in a buffer

```mermaid
graph LR
    A["Raw RF Signal"] --> B["Pulse Detector"]
    B --> C["bitbuffer_t\n(Raw Bits)"]
    C --> D1["Extract\nRelevant Bits"]
    C --> D2["Pattern\nMatching"]
    C --> D3["Bit\nDecoding"]
    D1 --> E["Field\nExtraction"]
    D2 --> E
    D3 --> E
    E --> F["Data\nValidation"]
    F --> G["data_t\nstructure"]
```

Sources: [src/devices/ttx201.c:105-310](), [src/devices/flex.c:17-59]()

## Data Structure Creation and Output

After successful decoding, create a `data_t` structure with the decoded values:

```mermaid
graph TD
    A["Extract values from\nbit buffer"] --> B["data_make(...)\nto create data structure"]
    B --> C["Add values with data_int(),\ndata_double(), data_string()"]
    C --> D["decoder_output_data(decoder, data)"]
```

Example:

```
data_t *data = data_make(
    "model",         "",             DATA_STRING, "MyDeviceName",
    "id",            "ID",           DATA_INT,    device_id,
    "temperature_C", "Temperature",  DATA_FORMAT, "%.1f C", DATA_DOUBLE, temperature,
    "humidity",      "Humidity",     DATA_FORMAT, "%u %%", DATA_INT, humidity,
    "mic",           "Integrity",    DATA_STRING, "CRC",
    NULL);
decoder_output_data(decoder, data);
```

Sources: [src/devices/ambient_weather.c:99-111](), [src/devices/fineoffset.c:134-149]()

## Common Decoding Patterns

### Pulse Modulation Handling

Different devices use different modulation schemes:

- **OOK (On-Off Keying)**: Simple on/off pulses
- **FSK (Frequency Shift Keying)**: Frequency changes represent bits
- **PWM (Pulse Width Modulation)**: Varying pulse widths encode bits
- **PPM (Pulse Position Modulation)**: Bit value determined by pulse position
- **Manchester**: State transitions encode bits

```mermaid
graph TD
    subgraph "Modulation Types"
        A1["OOK_PULSE_PCM\n(Pulse Code)"] 
        A2["OOK_PULSE_PPM\n(Pulse Position)"]
        A3["OOK_PULSE_PWM\n(Pulse Width)"]
        A4["OOK_PULSE_MANCHESTER_ZEROBIT"]
        A5["FSK_PULSE_PCM"]
    end
    
    subgraph "Signal Processing"
        B1["Detect Preamble"]
        B2["Decode Bits"]
        B3["Check Message Integrity"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    A4 --> B1
    A5 --> B1
    
    B1 --> B2
    B2 --> B3
```

Sources: [src/devices/flex.c:467-499](), [src/devices/ge_coloreffects.c:28-59]()

### Error Handling and Validation

Always validate your decoded data:

1. Check for valid message length
2. Verify checksums/CRC
3. Perform sanity checks on values
4. Return appropriate decode status codes:
   - `DECODE_ABORT_LENGTH`: Message too short
   - `DECODE_ABORT_EARLY`: Message doesn't match expected format
   - `DECODE_FAIL_MIC`: Message checksum failed
   - `DECODE_FAIL_SANITY`: Message fails logical checks

Sources: [src/devices/ambient_weather.c:86-95](), [src/devices/alecto.c:208]()

## Registration and Integration

To integrate your decoder with rtl_433:

1. Add your source file to `src/devices/`
2. Declare your device in `src/devices/device_entry.c`:
   ```c
   DECL(my_device);
   ```
3. Add the constructor to the table of devices in the same file:
   ```c
   { &my_device, "My device name" },
   ```

Sources: [src/devices/fineoffset.c:16-33]()

## Flexible Decoders

The `flex` decoder provides a way to define decoders without writing C code, using command-line parameters:

```mermaid
graph TD
    A["flex decoder"] --> B["Parse specifications"]
    B --> C["Set up modulation parameters"]
    C --> D["Define field extractors"]
    D --> E["Process incoming signals"]
```

Example:
```
-X "n=doorbell,m=OOK_PWM,s=400,l=800,r=7000,g=1000,match={24}0xa9878c,repeats>=3"
```

Sources: [src/devices/flex.c:138-336](), [src/devices/flex.c:357-416]()

## Best Practices for Device Decoders

1. **Documentation**: Always include detailed comments explaining the protocol
2. **Robustness**: Handle edge cases and invalid data gracefully 
3. **Readability**: Use meaningful variable names and clear structure
4. **Efficiency**: Minimize memory allocations and complex operations
5. **Compatibility**: Ensure your decoder works with all output formats

### Example Decoder Structure

Here's how most device decoders are structured:

```mermaid
graph TD
    A["Header Documentation"] --> B["Include Statements"]
    B --> C["Constants and Helpers"]
    C --> D["Static Decoder Functions"]
    D --> E["Main Callback Function"]
    E --> F["Output Fields Definition"]
    F --> G["r_device Structure Definition"]
```

Sources: [src/devices/acurite.c:1-916](), [src/devices/oregon_scientific.c:1-575]()

## Example Implementation Walkthrough

Let's examine how the Digitech XC0324 temperature sensor decoder works as a learning example:

1. **Documentation**: Explains the protocol, signal structure, and debugging levels
2. **Constants**: Defines message sizes and bit positions
3. **Message Decoder**: Extracts and validates the individual messages
4. **Main Callback**: Searches for preamble and handles multiple messages
5. **Output**: Defines fields and creates data structure

This decoder is designed to be educational and includes detailed comments about the decoding process.

Sources: [src/devices/digitech_xc0324.c:1-195]()

## Testing Your Decoder

1. Use `-M time:raw:level` to capture raw signals for testing
2. Test with `-r` to replay captured signals
3. Use `-A` to analyze unknown signals
4. Test with different output formats (`-F json`, `-F csv`, etc.)
5. Check for memory leaks with tools like Valgrind

Sources: [src/devices/schou_72543_rain.c:15-32]()

## Contributing Your Decoder

When submitting a decoder:

1. Follow the existing code style
2. Include comprehensive documentation
3. Add example signal captures if possible
4. Ensure error handling is robust
5. Submit a pull request to the rtl_433 repository

For more details, see the project's contributing guidelines on GitHub.

Sources: [src/devices/bresser_st1005h.c:1-60]()

## Conclusion

Creating a new device decoder for rtl_433 involves understanding the RF protocol, implementing a decoder function, and integrating it with the system. By following the patterns established in existing decoders and leveraging the utility functions provided by the framework, you can efficiently add support for new devices.

The flexible architecture of rtl_433 makes it an excellent platform for RF signal decoding, and contributions from the community help expand its capabilities to support a wide range of wireless devices.
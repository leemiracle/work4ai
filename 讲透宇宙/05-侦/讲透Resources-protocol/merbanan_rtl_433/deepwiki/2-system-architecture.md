<!-- source: DeepWiki mcp.deepwiki.com · repo merbanan/rtl_433 · page 2 System Architecture · fetched 2026-11-16 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo merbanan/rtl_433 · page 6 Input Sources · fetched 2026-11-16 -->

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


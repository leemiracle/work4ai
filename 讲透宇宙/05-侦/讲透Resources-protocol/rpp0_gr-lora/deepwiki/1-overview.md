<!-- source: DeepWiki mcp.deepwiki.com · repo rpp0/gr-lora · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [MANIFEST.md](MANIFEST.md)
- [README.md](README.md)
- [apps/CMakeLists.txt](apps/CMakeLists.txt)
- [cmake/Modules/CMakeParseArgumentsCopy.cmake](cmake/Modules/CMakeParseArgumentsCopy.cmake)
- [cmake/Modules/loraConfig.cmake](cmake/Modules/loraConfig.cmake)
- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/doxygen/CMakeLists.txt](docs/doxygen/CMakeLists.txt)
- [docs/doxygen/Doxyfile.in](docs/doxygen/Doxyfile.in)
- [lib/controller_impl.cc](lib/controller_impl.cc)
- [lib/message_file_sink_impl.cc](lib/message_file_sink_impl.cc)

</details>



## Purpose and Scope

This document provides a high-level overview of **gr-lora**, a GNU Radio Out-Of-Tree (OOT) module that enables software-defined radio (SDR) reception and decoding of LoRa modulated signals. The project implements the LoRa physical layer (PHY) specification, allowing users to capture and decode LoRa transmissions using commodity SDR hardware.

This overview covers the project's architecture, core components, key features, and deployment options. For detailed installation instructions, see [Installation](#2.1). For in-depth technical details on signal processing algorithms, see [Signal Processing Details](#4). For information about the Python interface, see [Python Interface](#5).

**Sources:** [README.md:1-126](), [MANIFEST.md:1-22]()

## What is LoRa?

LoRa (Long Range) is a proprietary spread spectrum modulation technique designed for long-range, low-power wireless communication. It uses chirp spread spectrum (CSS) modulation with configurable parameters:

| Parameter | Description | Supported Values |
|-----------|-------------|------------------|
| **Spreading Factor (SF)** | Number of chirp symbols per bit | 7, 8, 9, 10, 11, 12 |
| **Coding Rate (CR)** | Forward error correction rate | 4/5, 4/6, 4/7, 4/8 |
| **Bandwidth (BW)** | Signal bandwidth | 125 kHz, 250 kHz, 500 kHz (experimental: arbitrary) |
| **Preamble Length** | Synchronization preamble length | Configurable (typically 8) |

The `gr-lora` project reverse-engineers the LoRa PHY through analysis and testing, providing near 100% decoding accuracy for clear signals across all spreading factors.

**Sources:** [README.md:4-20]()

## High-Level Architecture

The following diagram illustrates the complete signal processing pipeline from SDR hardware to decoded output:

```mermaid
graph TB
    subgraph InputLayer["Input Layer"]
        SDR["SDR Hardware<br/>(osmosdr_source)"]
        FileSource["file_source<br/>(SigMF files)"]
        UDPSource["message_socket_source"]
    end
    
    subgraph CoreProcessing["Core Processing Pipeline (C++)"]
        Channelizer["lora::channelizer<br/>(channelizer_impl.cc)<br/>Frequency isolation<br/>Decimation<br/>CFO correction"]
        Decoder["lora::decoder<br/>(decoder_impl.cc)<br/>State machine<br/>Demodulation<br/>FEC decoding"]
        Controller["lora::controller<br/>(controller_impl.cc)<br/>Control messages"]
    end
    
    subgraph OutputLayer["Output Layer"]
        SocketSink["message_socket_sink<br/>(message_socket_sink_impl.cc)<br/>UDP port 40868"]
        FileSink["message_file_sink<br/>(message_file_sink_impl.cc)<br/>Binary output"]
        MongoSink["message_mongodb_sink<br/>(conditional)"]
    end
    
    subgraph PythonLayer["Python Application Layer"]
        LoraReceiver["lora_receiver.py<br/>Hierarchical block"]
        Apps["lora_receive_file_nogui.py<br/>lora_receive_realtime.py"]
    end
    
    SDR --> Channelizer
    FileSource --> Channelizer
    UDPSource --> Channelizer
    
    Channelizer -->|"Complex samples"| Decoder
    Decoder -->|"CFO feedback"| Controller
    Controller -->|"Frequency adjustment"| Channelizer
    
    Decoder -->|"PMT messages"| SocketSink
    Decoder --> FileSink
    Decoder --> MongoSink
    
    LoraReceiver -.wraps.-> Channelizer
    LoraReceiver -.wraps.-> Decoder
    LoraReceiver -.wraps.-> Controller
    Apps -.uses.-> LoraReceiver
```

**Sources:** [README.md:1-126](), [lib/decoder_impl.cc](), [lib/channelizer_impl.cc](), [lib/controller_impl.cc]()

## Core Components

### C++ Signal Processing Blocks

The core signal processing is implemented in C++ for performance. The following table maps system components to their implementations:

| Component | Implementation Class | Primary Responsibility | Location |
|-----------|---------------------|------------------------|----------|
| **Decoder** | `decoder_impl` | Preamble detection, synchronization, symbol demodulation, FEC decoding | [lib/decoder_impl.cc]() |
| **Channelizer** | `channelizer_impl` | Frequency isolation, decimation, CFO correction | [lib/channelizer_impl.cc]() |
| **Controller** | `controller_impl` | Process control messages from decoder to channelizer | [lib/controller_impl.cc:42-64]() |
| **Message Socket Sink** | `message_socket_sink_impl` | UDP output on port 40868 | [lib/message_socket_sink_impl.cc]() |
| **Message File Sink** | `message_file_sink_impl` | Binary file output | [lib/message_file_sink_impl.cc]() |
| **Message Socket Source** | `message_socket_source_impl` | UDP input | [lib/message_socket_source_impl.cc]() |

### Supporting Infrastructure

```mermaid
graph LR
    subgraph Utilities["Utilities Library"]
        Utilities_h["utilities.h"]
        Utilities_cc["utilities.cc<br/>Hamming FEC<br/>Gray mapping<br/>Bit operations"]
    end
    
    subgraph Whitening["Whitening System"]
        Tables_h["tables.h"]
        Tables_cc["tables.cc<br/>PRNG sequences<br/>Header whitening<br/>Payload whitening"]
    end
    
    subgraph Python["Python Modules"]
        LoraConfig["loraconfig.py<br/>LoRaConfig class<br/>Parameter validation"]
        LoraSocket["lorasocket.py<br/>LoRaUDPServer<br/>Payload collection"]
        LoraReceiver["lora_receiver.py<br/>Hierarchical block<br/>Wraps C++ blocks"]
    end
    
    Decoder["decoder_impl"] -.uses.-> Utilities_cc
    Decoder -.uses.-> Tables_cc
    LoraReceiver -.configures.-> Decoder
    LoraConfig -.validates.-> LoraReceiver
```

**Sources:** [lib/utilities.h](), [lib/utilities.cc](), [lib/tables.h](), [lib/tables.cc](), [python/lora_receiver.py](), [python/loraconfig.py](), [python/lorasocket.py]()

## Key Features

### Supported LoRa Parameters

The implementation supports the following LoRa configuration options:

- **Spreading Factors:** SF7 through SF12 (all tested and validated)
- **Coding Rates:** CR 4/5, 4/6, 4/7, 4/8
- **Bandwidth:** 125 kHz standard (experimental support for arbitrary bandwidths)
- **Header Modes:** Explicit header (CRC optional) and implicit header (experimental)
- **Downlink Support:** Version 0.7+ includes downlink signal reception

### Current Limitations

- CRC validation is not implemented (CRC is decoded but not checked)
- Single-channel reception only (no simultaneous multi-channel decoding)

**Sources:** [README.md:8-14](), [README.md:109-120]()

### Hardware Compatibility

The following hardware has been tested and verified:

| Role | Devices |
|------|---------|
| **Transmitters** | Pycom LoPy, Dragino LoRa Raspberry Pi HAT, Adafruit Feather 32u4, Microchip RN2483, SX1276 custom boards |
| **Receivers (SDR)** | USRP B201, HackRF One, RTL-SDR, LimeSDR (LMS7002M) |

**Sources:** [README.md:101-107]()

## Project Structure

The project follows the standard GNU Radio OOT module layout:

```mermaid
graph TB
    Root["gr-lora/"]
    
    Root --> Lib["lib/<br/>C++ implementations<br/>decoder_impl.cc<br/>channelizer_impl.cc<br/>utilities.cc<br/>tables.cc"]
    Root --> Include["include/lora/<br/>Public C++ headers<br/>decoder.h<br/>channelizer.h<br/>api.h"]
    Root --> Python["python/<br/>Python modules<br/>lora_receiver.py<br/>loraconfig.py<br/>lorasocket.py"]
    Root --> GRC["grc/<br/>GRC block definitions<br/>*.block.yml"]
    Root --> Apps["apps/<br/>Example applications<br/>lora_receive_file_nogui.py<br/>lora_receive_realtime.py<br/>grlora_analyze.py"]
    Root --> Examples["examples/<br/>GRC flowgraphs<br/>lora_receive_file.grc<br/>lora_receive_realtime.grc"]
    Root --> Cmake["cmake/<br/>CMake modules<br/>Build configuration"]
    Root --> Docs["docs/<br/>Documentation<br/>test-results/<br/>doxygen/"]
    Root --> Docker["docker/<br/>Docker container<br/>docker_run_grlora.sh"]
    Root --> Tests["tests/<br/>Test infrastructure<br/>test_suites/<br/>qa_testsuite.py"]
```

**Sources:** [README.md:30-64](), [CMakeLists.txt]()

## Build System and Dependencies

### Build Configuration

The project uses CMake with the following key configuration options:

| CMake Option | Purpose | Default |
|--------------|---------|---------|
| `GRLORA_DEBUG` | Enable debug logging and assertions | OFF |
| `HAS_MONGODB` | Enable MongoDB output sink support | Conditional |
| `CMAKE_INSTALL_PREFIX` | Installation directory | System-dependent |

### Dependencies

```mermaid
graph TB
    GrLora["gr-lora"]
    
    GrLora --> GnuRadio["GNU Radio 3.8+<br/>gr-blocks<br/>gr-filter<br/>gr-fft"]
    GrLora --> LiquidDSP["liquid-dsp<br/>FFT operations<br/>FEC primitives"]
    GrLora --> VOLK["VOLK<br/>SIMD optimization"]
    GrLora --> Log4cpp["log4cpp<br/>Logging"]
    GrLora --> Boost["Boost<br/>System utilities"]
    GrLora --> Python["Python 2/3<br/>numpy<br/>scipy"]
    GrLora --> Optional["Optional:<br/>MongoDB driver<br/>wxPython (GUI)"]
```

**Sources:** [README.md:52-54](), [.travis.yml:20-46](), [CMakeLists.txt]()

## Deployment Options

The project can be deployed in multiple configurations:

### 1. Docker Container

The recommended deployment method is using the pre-built Docker container:

```bash
cd docker/
./docker_run_grlora.sh
```

This provides a complete environment with all dependencies pre-installed.

### 2. Manual Installation

Standard GNU Radio OOT module installation:

```bash
mkdir build && cd build
cmake ../
make && sudo make install
```

### 3. Application Modes

| Mode | Script | Use Case |
|------|--------|----------|
| **File-based** | `lora_receive_file_nogui.py` | Offline analysis of captured signals |
| **Real-time** | `lora_receive_realtime.py` | Live SDR reception |
| **GRC Flowgraph** | `lora_receive_file.grc` | Visual development and testing |
| **Signal Analysis** | `grlora_analyze.py` | Real-time debugging and visualization |

**Sources:** [README.md:30-50](), [README.md:66-93](), [apps/]()

## Testing and Validation

The project maintains comprehensive test infrastructure using the SigMF format for ground-truth test cases. Test results demonstrate high decoding accuracy:

| Platform | SF7-SF10 (short) | SF7-SF10 (long) | SF11-SF12 |
|----------|------------------|-----------------|-----------|
| **USRP B201** | ~99% | 100% | 100% |
| **HackRF One** | ~99% | ~99% | ~99% |
| **RTL-SDR** | ~99% | 83% | Lower performance |

Platform-specific limitations exist, particularly for RTL-SDR with SF12 and long payloads, due to hardware constraints.

**Sources:** [README.md:18-20](), [docs/test-results/]()

## Version History

Key milestones in project development:

| Version | Key Features |
|---------|-------------|
| **0.7** | Downlink support, implicit header mode, arbitrary bandwidths |
| **0.6** | Major accuracy improvements, enhanced clock drift correction |
| **0.5** | Complete preamble detection and synchronization overhaul |
| **0.4** | Support for all spreading factors (SF7-SF12) |
| **0.3** | Support for all coding rates |
| **0.2** | C++ real-time decoder, CFO fine-tuning |
| **0.1** | Initial Python prototype (SF7, CR4/8, file-based) |

**Sources:** [README.md:109-121]()

## License and Attribution

The project is licensed under **GNU General Public License Version 3**. When using this software in research or publications, please cite:

> Pieter Robyns, Peter Quax, Wim Lamotte, William Thenaers. (2017). gr-lora: An efficient LoRa decoder for GNU Radio. Zenodo. 10.5281/zenodo.853201

**Sources:** [README.md:23-28](), [README.md:123-125](), [MANIFEST.md:13]()

## Next Steps

- To install and run your first decoder, see [Getting Started](#2)
- For detailed architecture of the decoder state machine, see [LoRa Decoder](#3.1)
- For signal processing algorithms, see [Demodulation Pipeline](#4.1)
- For Python API usage, see [lora_receiver Hierarchical Block](#5.1)
- For testing methodology, see [Testing and Validation](#7)

---


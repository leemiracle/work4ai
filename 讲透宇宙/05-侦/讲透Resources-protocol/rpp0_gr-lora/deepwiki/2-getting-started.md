<!-- source: DeepWiki mcp.deepwiki.com · repo rpp0/gr-lora · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker_build_image.sh](docker/docker_build_image.sh)
- [docker/docker_run_grlora.sh](docker/docker_run_grlora.sh)
- [docker/mkimage-arch-pacman.conf](docker/mkimage-arch-pacman.conf)
- [docker/mkimage-arch.sh](docker/mkimage-arch.sh)
- [examples/screenshot.png](examples/screenshot.png)
- [include/lora/CMakeLists.txt](include/lora/CMakeLists.txt)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/controller_impl.cc](lib/controller_impl.cc)
- [lib/message_file_sink_impl.cc](lib/message_file_sink_impl.cc)

</details>



This page provides an overview of how to install and begin using gr-lora for LoRa signal reception and decoding. It covers the available installation methods, system prerequisites, and initial verification steps to ensure your setup is working correctly.

For detailed installation instructions including troubleshooting, see [Installation](#2.1). For step-by-step usage examples with SDR hardware or recorded signals, see [Quick Start Examples](#2.2).

## Overview

The gr-lora project provides a GNU Radio Out-Of-Tree (OOT) module for receiving and decoding LoRa modulated signals using Software Defined Radio (SDR) hardware. Getting started involves three main steps:

1. **Installation**: Either using Docker (recommended) or manual compilation
2. **Verification**: Running a test decoder on sample data
3. **Usage**: Decoding live signals or recorded traces

## Installation Approaches

Two installation methods are available, each with different tradeoffs:

| Method | Advantages | Best For |
|--------|-----------|----------|
| **Docker** | Pre-configured environment, no dependency conflicts, quick setup | First-time users, testing, avoiding system changes |
| **Manual Build** | Native performance, development flexibility, system integration | Production deployments, development work, performance-critical applications |

### Docker Installation (Recommended)

The Docker approach uses a pre-built container with all dependencies included. The container is built using [docker/Dockerfile:1-35]() and provides an Arch Linux environment with GNU Radio 3.8 and all required libraries.

```mermaid
graph LR
    User["User"] -->|"./docker_run_grlora.sh"| Script["docker_run_grlora.sh"]
    Script -->|"docker run"| Container["rpp0/gr-lora:latest<br/>Docker Container"]
    Container -->|"Provides"| Env["Complete Environment<br/>- GNU Radio 3.8<br/>- liquid-dsp<br/>- gr-lora blocks"]
    Container -->|"--privileged"| USB["USB SDR Access<br/>/dev/bus/usb"]
    Container -->|"X11 forwarding"| Display["GUI Support<br/>DISPLAY, XAUTHORITY"]
    
    Build["docker_build_image.sh"] -.->|"Builds"| Container
```

**Docker Workflow:**

```mermaid
sequenceDiagram
    participant U as User
    participant S as docker_run_grlora.sh
    participant D as Docker Engine
    participant C as Container Shell
    
    U->>S: Execute script
    S->>S: Configure X11 auth<br/>/tmp/.docker.xauth
    S->>D: docker run --privileged
    D->>C: Start container
    C->>U: [root@container apps]#
    U->>C: Run gr-lora applications
```

**Key files:**
- [docker/docker_run_grlora.sh:1-7]() - Container launcher with USB and X11 passthrough
- [docker/Dockerfile:1-35]() - Image build definition
- [docker/docker_build_image.sh:1-6]() - Image builder script

Sources: [docker/docker_run_grlora.sh:1-7](), [docker/Dockerfile:1-35](), [README.md:34-50]()

### Manual Installation

Manual installation compiles gr-lora from source on your system. This requires installing dependencies and building using CMake.

```mermaid
graph TB
    subgraph "System Dependencies"
        GR["gnuradio 3.8+<br/>gnuradio-dev"]
        LIQUID["liquid-dsp<br/>Custom build required"]
        SYS["System Libraries<br/>- fftw<br/>- libvolk<br/>- log4cpp<br/>- boost"]
        PYTHON["Python 2/3<br/>- numpy<br/>- scipy"]
    end
    
    subgraph "Build Process"
        CLONE["git clone<br/>gr-lora repository"]
        CMAKE["cmake ../<br/>Configure build"]
        MAKE["make<br/>Compile C++"]
        INSTALL["make install<br/>Install to system"]
    end
    
    subgraph "Build Artifacts"
        SHARED["libgnuradio-lora.so<br/>Shared library"]
        PYMOD["Python bindings<br/>gr-lora module"]
        GRC_BLOCKS["GRC block definitions<br/>.block.yml files"]
    end
    
    GR --> CMAKE
    LIQUID --> CMAKE
    SYS --> CMAKE
    PYTHON --> CMAKE
    
    CLONE --> CMAKE
    CMAKE --> MAKE
    MAKE --> INSTALL
    
    INSTALL --> SHARED
    INSTALL --> PYMOD
    INSTALL --> GRC_BLOCKS
```

**CMake Configuration:**
- [CMakeLists.txt]() - Root build configuration
- [lib/CMakeLists.txt:25-42]() - Compiles C++ sources into `libgnuradio-lora.so`
- [python/CMakeLists.txt]() - Installs Python modules
- [grc/CMakeLists.txt]() - Installs GRC block definitions

Sources: [README.md:52-64](), [lib/CMakeLists.txt:25-48](), [.travis.yml:14-56]()

## System Requirements

### Core Dependencies

```mermaid
graph TD
    GRLORA["gr-lora"] --> GR["GNU Radio 3.8+<br/>Core framework"]
    GRLORA --> LIQUID["liquid-dsp<br/>FFT, FEC algorithms"]
    
    GR --> VOLK["VOLK<br/>SIMD optimization"]
    GR --> FFT["FFTW3<br/>FFT library"]
    GR --> BOOST["Boost C++<br/>System libraries"]
    
    GRLORA --> LOG["log4cpp<br/>Logging"]
    GRLORA --> PYTHON["Python 2/3<br/>numpy, scipy"]
    
    LIQUID -.->|"Manual build<br/>Not in repos"| LIQUID_SRC["github.com/jgaeddert/<br/>liquid-dsp"]
```

### Hardware Support

The following SDR platforms have been tested and verified:

| SDR Hardware | Status | Notes |
|-------------|--------|-------|
| USRP B201 | ✓ Tested | Primary development platform, 100% decode rate |
| HackRF One | ✓ Tested | 99.74% decode rate (383/384 tests) |
| RTL-SDR | ✓ Tested | 98.96% decode rate, SF12 limited |
| LimeSDR | ✓ Tested | Full support |

Sources: [README.md:102-107](), [docs/test-results/]()

## Verification Steps

After installation, verify the setup by running the test application on sample data:

```mermaid
sequenceDiagram
    participant U as User
    participant APP as lora_receive_file_nogui.py
    participant DL as Download Manager
    participant DEC as gr-lora Decoder
    participant OUT as Console Output
    
    U->>APP: ./lora_receive_file_nogui.py
    APP->>U: Download test signal? [y/N]
    U->>APP: y
    APP->>DL: Fetch .sigmf-data and .sigmf-meta
    DL->>APP: example-trace files
    APP->>APP: Parse LoRa configuration<br/>SF7, CR4/8, BW125kHz
    APP->>DEC: Decode signal
    DEC->>DEC: Process: DETECT→SYNC→<br/>FIND_SFD→DECODE_HEADER→<br/>DECODE_PAYLOAD
    DEC->>OUT: Decoded frames
    OUT->>U: 5x "de ad be ef" payloads
```

**Expected Output:**

```
$ ./lora_receive_file_nogui.py
[?] Download test LoRa signal to decode? [y/N] y
[+] Downloading ... example-trace.sigmf-data
[+] Downloading ... example-trace.sigmf-meta
[+] Configuration: 868.1 MHz, SF 7, CR 4/8, BW 125 kHz
[+] Decoding...
Bits (nominal) per symbol:  3.5
Bins per symbol:  128
Samples per symbol:  1024
Decimation:  8
 04 90 40 de ad be ef 70 0d
 04 90 40 de ad be ef 70 0d
 04 90 40 de ad be ef 70 0d
 04 90 40 de ad be ef 70 0d
 04 90 40 de ad be ef 70 0d
[+] Done
```

**Verification Application:**
- [apps/lora_receive_file_nogui.py]() - Automated test script
- Downloads sample trace from `research.edm.uhasselt.be`
- Decodes using `lora_receiver` hierarchical block
- Outputs decoded payloads to console

Sources: [README.md:66-87](), [apps/lora_receive_file_nogui.py]()

## Key Components Involved

The verification process exercises the core gr-lora components:

```mermaid
graph LR
    subgraph "Python Layer"
        APP["lora_receive_file_nogui.py"]
        RECV["lora_receiver.py<br/>Hierarchical Block"]
    end
    
    subgraph "GNU Radio Blocks"
        FILE["File Source<br/>Read .sigmf-data"]
        CHAN["lora_channelizer<br/>Frequency isolation"]
        DEC["lora_decoder<br/>Demodulation & FEC"]
        CTRL["lora_controller<br/>CFO feedback"]
        SINK["Message Sink<br/>Console output"]
    end
    
    APP --> RECV
    RECV --> FILE
    FILE -->|"Complex IQ"| CHAN
    CHAN -->|"Decimated samples"| DEC
    DEC -->|"Decoded frames"| SINK
    DEC -->|"CFO correction"| CTRL
    CTRL -->|"Frequency adjust"| CHAN
```

**Block Implementations:**
- `lora_decoder`: [lib/decoder_impl.cc]() - Core demodulation state machine
- `lora_channelizer`: [lib/channelizer_impl.cc]() - Frequency selection and decimation
- `lora_controller`: [lib/controller_impl.cc:52-57]() - CFO correction handler
- `lora_receiver`: [python/lora_receiver.py]() - Hierarchical block wrapper

Sources: [lib/decoder_impl.cc](), [lib/channelizer_impl.cc](), [lib/controller_impl.cc](), [python/lora_receiver.py]()

## Next Steps

After successful verification:

1. **For file-based decoding**: See [File-Based Reception](#6.1) for processing recorded LoRa signals
2. **For real-time reception**: See [Real-Time SDR Reception](#6.2) for live signal decoding with your SDR
3. **For development**: See [Build System](#8.1) for compilation options and debugging tools
4. **For configuration details**: See [LoRa Parameters and Configuration](#4.3) for spreading factors, coding rates, and bandwidth settings

## Troubleshooting Quick Reference

| Issue | Solution |
|-------|----------|
| Docker container won't start | Ensure Docker service is running: `systemctl start docker` |
| USB SDR not accessible in Docker | Container needs `--privileged` flag (included in `docker_run_grlora.sh`) |
| `liquid-dsp` not found during build | Must build liquid-dsp manually from source (not in package repos) |
| GNU Radio version mismatch | gr-lora requires GNU Radio 3.8+. Check: `gnuradio-config-info --version` |
| No decoded output | Verify signal file exists and LoRa parameters match transmission settings |

For detailed troubleshooting, see [Installation](#2.1) and [Debugging and Profiling](#8.2).

Sources: [README.md:1-126](), [.travis.yml:1-59](), [docker/Dockerfile:1-35]()

---


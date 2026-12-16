<!-- source: DeepWiki mcp.deepwiki.com · repo rpp0/gr-lora · page 6 Applications and Examples · fetched 2026-11-16 -->

# Applications and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [apps/lora_receive_file.grc](apps/lora_receive_file.grc)
- [apps/lora_receive_file_nogui.py](apps/lora_receive_file_nogui.py)
- [apps/lora_receive_realtime.grc](apps/lora_receive_realtime.grc)
- [grc/lora_message_socket_sink.block.yml](grc/lora_message_socket_sink.block.yml)
- [lib/controller_impl.cc](lib/controller_impl.cc)
- [lib/message_file_sink_impl.cc](lib/message_file_sink_impl.cc)
- [python/loraconfig.py](python/loraconfig.py)

</details>



## Purpose and Scope

This document demonstrates practical usage of gr-lora through command-line applications and GNU Radio Companion (GRC) flowgraphs. It covers the available application interfaces, their configuration, and typical workflows for decoding LoRa signals from various sources.

For detailed information about specific application types, see:
- File-based reception: [File-Based Reception](#6.1)
- Real-time SDR usage: [Real-Time SDR Reception](#6.2)
- Debugging tools: [Signal Analysis Tools](#6.3)

For information about the underlying Python modules and interfaces, see [Python Interface](#5).

## Application Types

The gr-lora project provides three categories of applications for LoRa signal reception and analysis:

| Application Type | Files | Purpose | GUI |
|-----------------|-------|---------|-----|
| **File-based decoder** | `apps/lora_receive_file_nogui.py`<br/>`apps/lora_receive_file.grc` | Decode pre-recorded IQ samples from files | Optional |
| **Real-time receiver** | `apps/lora_receive_realtime.grc` | Live reception from SDR hardware | Yes |
| **Analysis tool** | `apps/grlora_analyze.py` | Signal debugging and visualization | Yes |

All applications share common components: the `lora.lora_receiver` hierarchical block for signal processing and `lora.message_socket_sink` for output.

**Sources:** [README.md:66-93](), [apps/lora_receive_file_nogui.py:1-104](), [apps/lora_receive_realtime.grc:1-691]()

## Application Architecture

The following diagram illustrates how applications interface with gr-lora components:

### Application Layer Architecture

```mermaid
graph TB
    subgraph "Python Applications"
        NOGUI[lora_receive_file_nogui.py<br/>Python Script]
    end
    
    subgraph "GRC Flowgraphs"
        GRC_FILE[lora_receive_file.grc<br/>Qt GUI Application]
        GRC_RT[lora_receive_realtime.grc<br/>Qt GUI Application]
    end
    
    subgraph "Input Sources"
        FILE_SRC[blocks.file_source<br/>Complex IQ Samples]
        USRP_SRC[uhd_usrp_source<br/>USRP Hardware]
        THROTTLE[blocks.throttle<br/>Rate Control]
    end
    
    subgraph "Core Processing"
        RECEIVER[lora.lora_receiver<br/>Hierarchical Block]
        CHANNELIZER[lora.channelizer]
        DECODER[lora.decoder]
        CONTROLLER[lora.controller]
        
        RECEIVER --> CHANNELIZER
        RECEIVER --> DECODER
        RECEIVER --> CONTROLLER
    end
    
    subgraph "Output Interfaces"
        MSG_SINK[lora.message_socket_sink<br/>UDP Port 40868]
        FREQ_SINK[qtgui_freq_sink_x<br/>Frequency Display]
    end
    
    subgraph "Configuration"
        LORACONFIG[LoRaConfig<br/>Parameter Container]
    end
    
    NOGUI --> FILE_SRC
    NOGUI --> LORACONFIG
    
    GRC_FILE --> FILE_SRC
    GRC_RT --> USRP_SRC
    
    FILE_SRC --> THROTTLE
    USRP_SRC --> THROTTLE
    
    THROTTLE --> RECEIVER
    THROTTLE --> FREQ_SINK
    
    LORACONFIG --> RECEIVER
    
    RECEIVER -.frames.-> MSG_SINK
    
    style RECEIVER fill:#f9f9f9
    style LORACONFIG fill:#f9f9f9
```

**Sources:** [apps/lora_receive_file_nogui.py:19-40](), [apps/lora_receive_realtime.grc:138-187](), [apps/lora_receive_file.grc:160-187]()

## Configuration Management

### LoRaConfig Class

The `LoRaConfig` class in [python/loraconfig.py:1-31]() provides a unified interface for managing LoRa modulation parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `freq` | float | Target frequency in Hz | Required |
| `sf` | int | Spreading factor (7-12) | Required |
| `cr` | string | Coding rate (e.g., "4/5") | Required |
| `bw` | float | Bandwidth in Hz | 125000 |
| `prlen` | int | Preamble length | 8 |
| `crc` | bool | CRC enabled | True |
| `implicit` | bool | Implicit header mode | False |

The class automatically converts coding rate strings to numeric format via `cr_num = int(cr.rpartition('/')[2])-4` at [python/loraconfig.py:6]().

**Example configuration parsing from SigMF metadata:**

```python
# From apps/lora_receive_file_nogui.py:74-89
sample_rate = meta_global["core:sample_rate"]
capture_freq = meta_capture["core:frequency"]
transmit_freq = meta_capture["lora:frequency"]
sf = meta_capture["lora:sf"]
cr = meta_capture["lora:cr"]
bw = int(meta_capture["lora:bw"])
prlen = meta_capture["lora:prlen"]
crc = meta_capture["lora:crc"]
implicit = meta_capture["lora:implicit"]
lora_config = LoRaConfig(transmit_freq, sf, cr, bw, prlen, crc, implicit)
```

**Sources:** [python/loraconfig.py:1-31](), [apps/lora_receive_file_nogui.py:74-96]()

## Application Parameters

### Common GNU Radio Variables

All GRC flowgraphs define standard parameters for signal processing:

```mermaid
graph LR
    subgraph "GRC Variables"
        SAMP_RATE[samp_rate<br/>10e6 Hz]
        CAPTURE_FREQ[capture_freq<br/>SDR Center Freq]
        TARGET_FREQ[target_freq<br/>LoRa Signal Freq]
        SF[sf<br/>Spreading Factor]
        BW[bw<br/>125000 Hz]
        BITRATE[bitrate<br/>Calculated]
        SYMBOLS_SEC[symbols_per_sec<br/>Calculated]
    end
    
    SF --> BITRATE
    BW --> BITRATE
    BW --> SYMBOLS_SEC
    SF --> SYMBOLS_SEC
    
    BITRATE -.formula.-> BITRATE_CALC["sf * (1 / (2^sf / bw))"]
    SYMBOLS_SEC -.formula.-> SYM_CALC["bw / (2^sf)"]
```

These variables are defined in [apps/lora_receive_realtime.grc:71-106]() and [apps/lora_receive_file.grc:71-106]().

### lora_receiver Block Parameters

The `lora_lora_receiver` block accepts the following configuration:

| Parameter | Variable | Description |
|-----------|----------|-------------|
| `samp_rate` | `samp_rate` | Input sample rate |
| `center_freq` | `capture_freq` | SDR center frequency |
| `channel_list` | `[target_freq]` | List of frequencies to decode |
| `bandwidth` | `bw` | LoRa bandwidth |
| `sf` | `sf` | Spreading factor |
| `cr` | `'4'` | Coding rate (numeric) |
| `crc` | `True` | CRC checking |
| `implicit` | `False` | Implicit header mode |
| `decimation` | `'10'` | Decimation factor |
| `reduced_rate` | `False` | Reduced rate mode |
| `disable_channelization` | `False` | Bypass channelizer |
| `disable_drift_correction` | `False` | Bypass CFO correction |

**Sources:** [apps/lora_receive_realtime.grc:138-165](), [apps/lora_receive_file.grc:160-187]()

## Input Sources and Flowgraphs

### File-Based Input Flow

```mermaid
sequenceDiagram
    participant User
    participant Script as lora_receive_file_nogui.py
    participant Download as HTTP Download
    participant SigMF as SigMF Metadata Parser
    participant FileSource as blocks.file_source
    participant Throttle as blocks.throttle
    participant Receiver as lora.lora_receiver
    participant Socket as message_socket_sink
    
    User->>Script: Execute with --file example-trace
    Script->>User: Prompt download? [y/N]
    User->>Script: y
    Script->>Download: GET .sigmf-data file
    Download-->>Script: Binary IQ samples
    Script->>Download: GET .sigmf-meta file
    Download-->>Script: JSON metadata
    
    Script->>SigMF: Parse metadata
    SigMF-->>Script: LoRaConfig object
    
    Script->>FileSource: Create with .sigmf-data path
    Script->>Throttle: Create with sample_rate
    Script->>Receiver: Create with LoRaConfig
    Script->>Socket: Create on port 40868
    
    Script->>FileSource: Connect to Throttle
    Script->>Throttle: Connect to Receiver
    Script->>Receiver: Connect frames to Socket
    
    Script->>Script: tb.start()
    FileSource->>Throttle: Complex samples
    Throttle->>Receiver: Rate-limited samples
    Receiver->>Socket: Decoded frames (PMT)
    Socket->>Socket: Print to console
    
    Script->>Script: tb.wait()
    Script->>User: [+] Done
```

The script implements automatic test trace download from [apps/lora_receive_file_nogui.py:42-72]():

```python
# Download function
def download_file(source, destination):
    response = requests.get(source, stream=True)
    with open(destination, 'wb') as f:
        for chunk in response.iter_content(1000*1000):
            f.write(chunk)
```

Default trace URL: `https://research.edm.uhasselt.be/probyns/lora/usrp-868.1-sf7-cr4-bw125-crc-0.sigmf-data`

**Sources:** [apps/lora_receive_file_nogui.py:19-104](), [README.md:66-87]()

### Real-Time SDR Input Flow

```mermaid
graph TB
    subgraph "Hardware Interface"
        USRP[uhd_usrp_source<br/>Device Args: empty<br/>Sample Rate: samp_rate<br/>Center Freq: 0]
    end
    
    subgraph "Signal Path"
        THROTTLE[blocks_throttle<br/>samples_per_second: samp_rate]
        RECEIVER[lora_lora_receiver<br/>decimation: 10<br/>sf: 7<br/>bw: 125000]
    end
    
    subgraph "Visualization"
        FFT[qtgui_freq_sink_x<br/>FFT Size: 1024<br/>Update Rate: 0.10s]
    end
    
    subgraph "Output"
        CONSOLE[Console Output<br/>Decoded Payloads]
    end
    
    USRP -->|Complex fc32| THROTTLE
    THROTTLE -->|Complex samples| RECEIVER
    THROTTLE -->|Complex samples| FFT
    RECEIVER -.frames messages.-> CONSOLE
```

The GRC flowgraph connects hardware via `uhd_usrp_source` at [apps/lora_receive_realtime.grc:247-682](). Key USRP parameters:
- `samp_rate`: 10 MHz (typically)
- `ant0`: "RX2" antenna port
- `gain0`: 0 (default, user-adjustable)
- `nchan`: 1 (single channel)

**Sources:** [apps/lora_receive_realtime.grc:119-246](), [apps/lora_receive_realtime.grc:247-682]()

## Output Mechanisms

### Message Socket Sink

The `message_socket_sink` block transmits decoded frames over UDP:

**Block Configuration:**
- **IP Address**: `127.0.0.1` (localhost by default)
- **Port**: `40868`
- **Layer**: Three options per [grc/lora_message_socket_sink.block.yml:18-20]()
  - `0`: LoRa TAP (complete frame)
  - `1`: LoRa PHY (physical layer)
  - `2`: LoRa MAC (MAC layer)

**Message Format:**

```mermaid
graph LR
    PMT[PMT Message<br/>from decoder] -->|UDP Socket| SINK[message_socket_sink]
    SINK -->|Datagram| UDP[UDP 127.0.0.1:40868]
    UDP --> APP1[Python Application]
    UDP --> APP2[External Monitor]
    UDP --> CONSOLE[Console Display]
```

The sink is instantiated in [apps/lora_receive_file_nogui.py:30]():
```python
self.message_socket_sink = lora.message_socket_sink('127.0.0.1', 40868, 1)
```

And connected via message passing at [apps/lora_receive_file_nogui.py:38]():
```python
self.msg_connect((self.lora_receiver, 'frames'), (self.message_socket_sink, 'in'))
```

**Sources:** [apps/lora_receive_file_nogui.py:30-38](), [grc/lora_message_socket_sink.block.yml:1-31](), [README.md:93]()

### Console Output

Decoded payloads are printed as hexadecimal byte sequences:

```
 04 90 40 de ad be ef 70 0d
 04 90 40 de ad be ef 70 0d
```

Format breakdown:
- Byte 0-2: Header bytes
- Remaining: Payload and CRC

Example output from [README.md:81-85]() shows the expected payload "deadbeef" repeated 5 times.

**Sources:** [README.md:66-87]()

## Typical Usage Workflows

### Workflow 1: Decoding a Test File

```mermaid
stateDiagram-v2
    [*] --> Download: Execute lora_receive_file_nogui.py
    Download --> ParseMeta: Download complete
    ParseMeta --> Configure: Extract LoRaConfig
    Configure --> BuildGraph: Create GNU Radio blocks
    BuildGraph --> Execute: tb.start()
    Execute --> Decode: Process samples
    Decode --> Output: Frames to UDP socket
    Output --> Display: Print to console
    Display --> Complete: tb.wait()
    Complete --> [*]
    
    note right of Download
        Downloads .sigmf-data
        and .sigmf-meta files
    end note
    
    note right of Configure
        Parses: freq, sf, cr,
        bw, prlen, crc, implicit
    end note
    
    note right of Decode
        lora_receiver processes
        via channelizer + decoder
    end note
```

**Command:**
```bash
./lora_receive_file_nogui.py
# Or with custom file:
./lora_receive_file_nogui.py --file my-trace
# Skip download if files exist:
./lora_receive_file_nogui.py --skip-download
```

**Sources:** [apps/lora_receive_file_nogui.py:56-104](), [README.md:68-87]()

### Workflow 2: Real-Time Reception

```mermaid
graph TB
    START[Launch GRC Flowgraph] --> INIT[Initialize USRP]
    INIT --> CONFIG[Configure Parameters<br/>SF, BW, Frequencies]
    CONFIG --> TUNE[Tune USRP to capture_freq]
    TUNE --> STREAM[Stream IQ Samples<br/>10 MHz sample rate]
    STREAM --> THROTTLE[Apply Throttle<br/>Rate Control]
    THROTTLE --> SPLIT{Split Stream}
    SPLIT -->|Path 1| FFT[Display FFT<br/>qtgui_freq_sink_x]
    SPLIT -->|Path 2| RECEIVER[lora_receiver<br/>Decode Frames]
    RECEIVER --> MSGS{Decoded Frames?}
    MSGS -->|Yes| CONSOLE[Print to Console]
    MSGS -->|No| RECEIVER
    FFT --> MONITOR[User Monitors<br/>Signal Strength]
    CONSOLE --> MONITOR
    MONITOR --> ADJUST{Adjust Params?}
    ADJUST -->|Yes| CONFIG
    ADJUST -->|No| MONITOR
    
    style RECEIVER fill:#f9f9f9
    style FFT fill:#f9f9f9
```

**Key steps:**
1. Open `lora_receive_realtime.grc` in GNU Radio Companion
2. Modify variables: `capture_freq`, `target_freq`, `sf`, `bw`
3. Execute flowgraph (generates Python code and runs)
4. Monitor FFT display for signal presence
5. Observe decoded frames in terminal output

**Sources:** [apps/lora_receive_realtime.grc:1-691](), [README.md:91-93]()

### Workflow 3: Processing Multiple Files

```mermaid
sequenceDiagram
    participant User
    participant Script as Custom Script
    participant LRFN as lora_receive_file_nogui
    participant Files as SigMF Files
    participant Results as Results Collection
    
    User->>Script: for file in test-suites/*
    loop Each file
        Script->>Files: Read .sigmf-meta
        Files-->>Script: LoRa parameters
        Script->>LRFN: Execute with --file
        LRFN->>LRFN: Build flowgraph
        LRFN->>LRFN: Process samples
        LRFN-->>Script: Decoded frames
        Script->>Results: Store success/failure
    end
    Script->>Results: Generate report
    Results-->>User: Test summary
```

This workflow is implemented by the test infrastructure (see [Testing and Validation](#7)) which uses multiple SigMF test files to validate decoder performance.

**Sources:** [README.md:89](), [.gitignore:8-10]()

## Hardware Support

### Supported SDR Platforms

| Platform | Status | Notes | Sample Rate |
|----------|--------|-------|-------------|
| **USRP B201** | Fully tested | Primary development platform | Up to 56 MHz |
| **RTL-SDR** | Working | Limited to SF7-SF10 reliably | 2.4 MHz typical |
| **HackRF One** | Working | Good performance across all SF | 20 MHz |
| **LimeSDR** | Working | LMS7002M chipset support | Variable |

### Supported Transmitters

| Transmitter | Interface | Notes |
|-------------|-----------|-------|
| Microchip RN2483 | Custom board | Reference implementation |
| Pycom LoPy | Python | Works with python-loranode |
| Dragino LoRa HAT | Raspberry Pi | Direct compatibility |
| Adafruit Feather 32u4 | Arduino | Standard LoRa library |
| SX1276 Custom | STM32 | Generic SX1276 support |

**Sources:** [README.md:103-107]()

## Example Output Format

### Successful Decode

```
[+] Configuration: 868.1 MHz, SF 7, CR 4/8, BW 125 kHz, prlen 8, crc on, implicit off
[+] Decoding. You should see a header, followed by 'deadbeef' and a CRC 5 times.
Bits (nominal) per symbol: 	3.5
Bins per symbol: 	128
Samples per symbol: 	1024
Decimation: 		8
 04 90 40 de ad be ef 70 0d
 04 90 40 de ad be ef 70 0d
 04 90 40 de ad be ef 70 0d
 04 90 40 de ad be ef 70 0d
 04 90 40 de ad be ef 70 0d
[+] Done
```

The output includes:
- **Header (04 90 40)**: LoRa header containing configuration
- **Payload (de ad be ef)**: Actual message data
- **CRC (70 0d)**: Error detection bytes

**Sources:** [README.md:76-86]()

### Configuration Display

The `LoRaConfig.string_repr()` method generates human-readable configuration strings:

```python
# From python/loraconfig.py:20-30
def string_repr(self):
    format_string = "{:n} MHz, SF {:n}, CR {:s}, BW {:n} kHz, prlen {:n}, crc {:s}, implicit {:s}".format(
        self.freq/1000000.0,
        self.sf,
        self.cr,
        self.bw/1000.0,
        self.prlen,
        "on" if self.crc else "off",
        "on" if self.implicit else "off"
    )
    return format_string
```

**Sources:** [python/loraconfig.py:20-30](), [apps/lora_receive_file_nogui.py:90]()

## Integration with External Tools

### UDP Socket Interface

Applications can receive decoded frames by listening on UDP port 40868:

```python
# Example external receiver (not in repository)
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(('127.0.0.1', 40868))

while True:
    data, addr = sock.recvfrom(1024)
    # Process decoded frame
```

The message format depends on the layer parameter (0-2) configured in `message_socket_sink`.

### Python LoRa Transmitter

The `python-loranode` library (external) can control hardware transmitters:

```python
# Example transmitter usage (referenced in README)
from loranode import RN2483Controller

# Send test payload
controller = RN2483Controller("/dev/ttyUSB0")
controller.send_p2p("deadbeef")
```

**Sources:** [README.md:91-93]()

## Common Configuration Patterns

### Pattern 1: Standard 868 MHz EU Band

```
capture_freq = 866.0e6    # SDR center frequency
target_freq = 868.1e6     # LoRa signal frequency
sf = 7                    # Spreading factor
bw = 125000               # 125 kHz bandwidth
cr = 4                    # Coding rate 4/8
```

### Pattern 2: Long Range (High SF)

```
capture_freq = 866.0e6
target_freq = 868.1e6
sf = 12                   # Maximum spreading factor
bw = 125000
cr = 4
decimation = 1            # Reduce decimation for SF12
```

### Pattern 3: High Throughput (Low SF)

```
capture_freq = 866.0e6
target_freq = 868.1e6
sf = 7                    # Minimum spreading factor
bw = 500000               # Wide bandwidth
cr = 1                    # Coding rate 4/5 (minimal FEC)
```

**Sources:** [apps/lora_receive_realtime.grc:47-118](), [README.md:75]()

## File Formats

### SigMF Format Structure

The Signal Metadata Format (SigMF) consists of two files:

**Data File (.sigmf-data):**
- Binary complex float32 IQ samples
- Interleaved I/Q pairs
- Native byte order

**Metadata File (.sigmf-meta):**
```json
{
  "global": {
    "core:sample_rate": 10000000
  },
  "captures": [
    {
      "core:frequency": 866000000,
      "lora:frequency": 868100000,
      "lora:sf": 7,
      "lora:cr": "4/8",
      "lora:bw": 125000,
      "lora:prlen": 8,
      "lora:crc": true,
      "lora:implicit": false,
      "test:expected": "deadbeef",
      "test:times": 5
    }
  ]
}
```

The parser extracts these fields at [apps/lora_receive_file_nogui.py:74-89]().

**Sources:** [apps/lora_receive_file_nogui.py:74-96](), [.gitignore:9-10]()

## Debugging and Monitoring

### Log Output

The decoder produces diagnostic information:

```
Bits (nominal) per symbol: 	3.5
Bins per symbol: 	128
Samples per symbol: 	1024
Decimation: 		8
```

These values are calculated based on:
- **Bits per symbol**: `SF * CR_effective`
- **Bins per symbol**: `2^SF`
- **Samples per symbol**: `bins_per_symbol * decimation`
- **Decimation**: Configured reduction factor

### Frequency Display

The `qtgui_freq_sink_x` block provides real-time FFT visualization:

**Parameters from [apps/lora_receive_realtime.grc:166-246]():**
- FFT size: 1024
- Update rate: 0.10 seconds
- Frequency center: `capture_freq`
- Bandwidth: `samp_rate`
- Y-axis range: -140 dB to 10 dB

This display helps identify:
- Signal presence and strength
- Frequency offset (CFO)
- Interference sources
- Channel quality

**Sources:** [README.md:77-80](), [apps/lora_receive_realtime.grc:166-246]()

## Summary

The gr-lora application layer provides flexible interfaces for LoRa signal processing:

1. **Command-line tools** for batch processing and testing
2. **GRC flowgraphs** for interactive development and monitoring
3. **UDP socket output** for integration with external systems
4. **SigMF format support** for standardized test data

All applications leverage the same core components (`lora_receiver`, `lora_decoder`, `lora_channelizer`) while providing different user interfaces and workflows suitable for various use cases.

**Sources:** [README.md:1-126](), [apps/lora_receive_file_nogui.py:1-104](), [apps/lora_receive_realtime.grc:1-691]()

---


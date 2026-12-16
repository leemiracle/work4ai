<!-- source: DeepWiki mcp.deepwiki.com · repo rpp0/gr-lora · page 7 Testing and Validation · fetched 2026-11-16 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/generate_test_suites.py](apps/generate_test_suites.py)
- [docs/test-results/decode_long_usrp.md](docs/test-results/decode_long_usrp.md)
- [docs/test-results/short_hackrf.md](docs/test-results/short_hackrf.md)
- [docs/test-results/short_rtl-sdr.md](docs/test-results/short_rtl-sdr.md)
- [docs/test-results/short_usrp.md](docs/test-results/short_usrp.md)
- [include/lora/utilities.h](include/lora/utilities.h)
- [python/qa_testsuite.py](python/qa_testsuite.py)

</details>



This section provides an overview of the comprehensive testing infrastructure used to validate the gr-lora decoder implementation. The testing system employs a closed-loop methodology that captures real LoRa transmissions from hardware devices and validates decoder output against known ground truth.

For detailed information about the test infrastructure components, see [Test Infrastructure](#7.1). For platform-specific test results and performance metrics, see [Platform Test Results](#7.2). For analysis of decoder limitations and recommendations, see [Performance Analysis](#7.3).

---

## Testing Methodology

The gr-lora testing system implements a hardware-in-the-loop approach that ensures decoder validation against real-world LoRa signals rather than synthetic test vectors. This methodology provides higher confidence in decoder performance under actual operating conditions.

### Ground Truth Generation Process

```mermaid
graph TB
    subgraph "Test Generation Phase"
        TX[RN2483 LoRa Module<br/>Hardware Transmitter]
        CTRL[RN2483Controller<br/>Python Interface]
        SDR[osmosdr_source<br/>SDR Capture]
        
        CTRL -->|Configure| TX
        CTRL -->|"set_sf(), set_cr(), set_bw()"| TX
        TX -->|RF Signal @ 868.1 MHz| SDR
    end
    
    subgraph "Test Storage"
        SIGMF_DATA[".sigmf-data<br/>Complex IQ Samples<br/>cf32_le format"]
        SIGMF_META[".sigmf-meta<br/>LoRa Config + Expected Payload<br/>JSON metadata"]
        
        SDR --> SIGMF_DATA
        CTRL --> SIGMF_META
    end
    
    subgraph "Test Validation Phase"
        RUNNER[qa_testsuite.py<br/>TestSummary class]
        REPLAY[file_source + lora_receiver<br/>Flowgraph Replay]
        UDP[LoRaUDPServer<br/>Port 40868]
        
        SIGMF_DATA --> REPLAY
        SIGMF_META --> RUNNER
        REPLAY -->|Decoded frames| UDP
        UDP -->|get_payloads()| RUNNER
        RUNNER -->|Compare expected vs actual| RUNNER
    end
    
    subgraph "Test Reports"
        MD[Markdown Reports<br/>Pass/Fail Statistics]
        RUNNER --> MD
    end
```

**Diagram: Test Generation and Validation Pipeline**

The test generation process captures real RF transmissions from an RN2483 hardware LoRa module, controlled via serial interface. The captured IQ samples are stored alongside metadata containing the exact LoRa configuration parameters and expected payload values. During validation, these captures are replayed through the decoder and results are compared against ground truth.

**Sources:** [apps/generate_test_suites.py:1-204](), [python/qa_testsuite.py:1-266]()

---

## Test Suite Architecture

The testing infrastructure consists of several coordinated components:

| Component | File | Purpose |
|-----------|------|---------|
| Test Generator | `generate_test_suites.py` | Orchestrates hardware transmission and SDR capture |
| Test Runner | `qa_testsuite.py` | Executes test suites and validates decoder output |
| LoRa Controller | `RN2483Controller` (loranode) | Interfaces with RN2483 hardware module |
| UDP Server | `LoRaUDPServer` | Collects decoded payloads from decoder |
| Test Summary | `TestSummary` class | Aggregates results and generates reports |

### Test Suite Components

```mermaid
graph LR
    subgraph "Test Generation - generate_test_suites.py"
        TS[TestSuite]
        LC[RN2483Controller<br/>"/dev/lora"]
        OSM[osmosdr_source]
        FS[file_sink]
        
        TS -->|"_run_test()"| LC
        TS -->|Build flowgraph| OSM
        OSM --> FS
        LC -->|"send_p2p()"| ANTENNA[Antenna]
    end
    
    subgraph "Test Validation - qa_testsuite.py"
        QA[qa_testsuite]
        SUMMARY[TestSummary]
        SERVER[LoRaUDPServer<br/>"127.0.0.1:40868"]
        
        QA -->|"run()"| SUMMARY
        SUMMARY -->|"add(TestResult)"| SUMMARY
        SERVER -->|"get_payloads()"| SUMMARY
    end
    
    subgraph "Test Data"
        SUITE_DIR["test-suites/<br/>short_usrp/<br/>decode_long_usrp/"]
        SIGMF["*.sigmf-data<br/>*.sigmf-meta"]
        
        TS --> SIGMF
        SIGMF --> SUITE_DIR
        QA --> SUITE_DIR
    end
    
    subgraph "Output"
        REPORTS["docs/test-results/<br/>*.md reports"]
        SUMMARY --> REPORTS
    end
```

**Diagram: Test Suite Components and Data Flow**

The `TestSuite` class manages test generation, while `qa_testsuite` handles validation. The `TestSummary` class aggregates results across multiple test configurations and produces markdown reports.

**Sources:** [apps/generate_test_suites.py:21-140](), [python/qa_testsuite.py:39-148](), [python/qa_testsuite.py:151-248]()

---

## Test Data Format: SigMF

All test captures are stored in Signal Metadata Format (SigMF), providing standardized metadata alongside raw IQ samples.

### SigMF Metadata Structure

```python
# Global metadata (identical for all captures in suite)
{
    "core:datatype": "cf32_le",              # Complex float32 little-endian
    "core:sample_rate": 1000000,             # 1 MHz
    "core:hw": "usrp|rtl-sdr|hackrf",       # SDR platform
    "core:author": "Pieter Robyns"
}

# Per-capture metadata
{
    "core:sample_start": 0,
    "core:frequency": 868000000,             # SDR center frequency
    "core:datetime": "2021-12-01 01:19:57",
    
    # LoRa configuration
    "lora:frequency": 868100000,             # Target LoRa frequency
    "lora:frequency_offset": 0,              # Frequency correction
    "lora:sf": 7,                            # Spreading factor
    "lora:cr": "4/8",                        # Coding rate
    "lora:bw": 125000,                       # Bandwidth in Hz
    "lora:prlen": 8,                         # Preamble length
    "lora:crc": true,                        # CRC enabled
    "lora:implicit": false,                  # Explicit header mode
    
    # Test validation data
    "test:expected": "deadbeef",             # Expected payload (hex)
    "test:times": 5                          # Number of repetitions
}
```

The SigMF format enables reproducible testing by capturing both the signal data and all configuration parameters needed to decode it correctly.

**Sources:** [apps/generate_test_suites.py:38-82](), [python/qa_testsuite.py:193-223]()

---

## Test Categories

Two primary test suite types provide complementary coverage:

### Short Payload Test Suite

| Configuration | Description |
|---------------|-------------|
| **Configurations** | 24 combinations (SF 7-12 × CR 4/5, 4/6, 4/7, 4/8) |
| **Payloads** | `deadbeef` (×5), `88` (×1), `ffff` (×10) |
| **Total Tests** | 384 payload transmissions per platform |
| **Purpose** | Validate synchronization and decoding across all parameter combinations |

```python
# Short test configuration from generate_test_suites.py
short_test_set = [
    Test(payload="deadbeef", times=5),
    Test(payload="88", times=1),
    Test(payload="ffff", times=10),
]
```

### Long Payload Test Suite

| Configuration | Description |
|---------------|-------------|
| **Configurations** | 6 configurations (SF 7-12 with CR 4/8) |
| **Payload Size** | 255 bytes (maximum LoRa payload) |
| **Total Tests** | 6 payload transmissions per platform |
| **Purpose** | Validate demodulation and FEC for maximum-length frames |

The long payload test uses a sequential byte pattern `0x00, 0x01, 0x02, ... 0xFE` to test all byte values and detect bit errors.

**Sources:** [apps/generate_test_suites.py:156-203](), [python/qa_testsuite.py:22-23]()

---

## Platform Coverage

The test suite validates decoder performance across three popular SDR platforms:

| Platform | Sample Rate | Gain Settings | Test Suites |
|----------|-------------|---------------|-------------|
| **USRP** | 1 MHz | Gain: 10 dB, IF: 20 dB, BB: 20 dB | short_usrp, decode_long_usrp |
| **RTL-SDR** | 1 MHz | Gain: 10 dB, IF: 20 dB, BB: 20 dB | short_rtl-sdr, decode_long_rtl-sdr |
| **HackRF** | 1 MHz | Gain: 10 dB, IF: 20 dB, BB: 20 dB | short_hackrf, decode_long_hackrf |

All platforms capture at the same center frequency (868 MHz) with target LoRa signals at 868.1 MHz.

**Sources:** [apps/generate_test_suites.py:99-112]()

---

## Test Execution Workflow

### Running Test Validation

```mermaid
graph TB
    START[qa_testsuite.py] --> INIT[Initialize LoRaUDPServer<br/>Port 40868]
    INIT --> DISCOVER[Discover test suites<br/>in test-suites/ dir]
    DISCOVER --> LOOP{For each<br/>test suite}
    
    LOOP -->|Yes| META[Load .sigmf-meta file]
    META --> PARSE[Parse LoRaConfig<br/>and expected payload]
    PARSE --> BUILD[Build GNU Radio flowgraph<br/>file_source + lora_receiver]
    BUILD --> CONNECT[Connect to message_socket_sink]
    CONNECT --> RUN[tb.start()<br/>tb.wait()]
    RUN --> COLLECT[server.get_payloads()]
    COLLECT --> COMPARE[Compare actual vs expected]
    COMPARE --> RESULT[Add TestResult to TestSummary]
    RESULT --> LOOP
    
    LOOP -->|No more tests| EXPORT[Export markdown report<br/>to docs/test-results/]
    EXPORT --> END[Done]
```

**Diagram: Test Validation Execution Flow**

The validation process iterates through all `.sigmf-meta` files in a test suite directory, reconstructing the decoder configuration from metadata and comparing decoded output against expected payloads.

### Command-Line Usage

```bash
# Run all test suites
python3 qa_testsuite.py

# Run specific test suites
python3 qa_testsuite.py short_usrp decode_long_usrp

# Pause on errors for debugging
python3 qa_testsuite.py --pause

# Specify custom test suite path
python3 qa_testsuite.py --path /path/to/test-suites
```

**Sources:** [python/qa_testsuite.py:176-247](), [python/qa_testsuite.py:249-265]()

---

## Test Results Summary

### Overall Performance Metrics

| Test Suite | Platform | Payloads Passed | Total Payloads | Success Rate |
|------------|----------|-----------------|----------------|--------------|
| short | USRP | 384 | 384 | **100.00%** |
| short | HackRF | 383 | 384 | **99.74%** |
| short | RTL-SDR | 380 | 384 | **98.96%** |
| decode_long | USRP | 6 | 6 | **100.00%** |

The decoder achieves excellent performance across all tested SDR platforms, with success rates between 98.96% and 100%.

### Test Report Format

Each test suite generates a markdown report containing:

```markdown
### 868.1 MHz, SF 7, CR 4/8, BW 125 kHz, prlen 8, crc on, implicit off

Transmitted payload | ✓ | # | %
--- | --- | --- | ---
`deadbeef` | 5 | 5 | 100.00%
`88` | 1 | 1 | 100.00%
`ffff` | 10 | 10 | 100.00%
```

Reports group results by LoRa configuration and display per-payload statistics showing successful decodes, total transmissions, and success rate.

**Sources:** [docs/test-results/short_usrp.md:1-200](), [docs/test-results/decode_long_usrp.md:1-45](), [python/qa_testsuite.py:84-148]()

---

## Test Infrastructure Code Structure

### Key Classes and Methods

```mermaid
classDiagram
    class qa_testsuite {
        +test_suites_directory
        +reports_directory
        +server: LoRaUDPServer
        +__init__(path)
        +run(suites_to_run, pause, write_output)
    }
    
    class TestSummary {
        +suite: str
        +_summary: list
        +_num_total_correct_payloads
        +_num_total_payloads
        +add(test_result)
        +export_summary(path)
        -_evaluate_result(test_result)
    }
    
    class LoRaUDPServer {
        +ip: str
        +port: int
        +get_payloads(count)
    }
    
    class TestResult {
        <<namedtuple>>
        +decoded_data
        +lora_config
        +test
    }
    
    class Test {
        <<namedtuple>>
        +payload: str
        +times: int
    }
    
    qa_testsuite --> TestSummary: creates
    qa_testsuite --> LoRaUDPServer: uses
    TestSummary --> TestResult: processes
    TestResult --> Test: contains
```

**Diagram: Test Infrastructure Class Relationships**

The `qa_testsuite` class orchestrates test execution by discovering test suite directories, loading SigMF metadata, building GNU Radio flowgraphs, and collecting results via the UDP server. The `TestSummary` class aggregates results and generates reports.

**Sources:** [python/qa_testsuite.py:22-23](), [python/qa_testsuite.py:39-83](), [python/qa_testsuite.py:151-175]()

---

## Integration with Decoder Components

The test infrastructure integrates with core decoder components to validate end-to-end functionality:

```mermaid
graph LR
    subgraph "Test Infrastructure"
        QA[qa_testsuite]
        FILE[file_source]
        FILTER[freq_xlating_fir_filter]
        THROTTLE[throttle]
    end
    
    subgraph "gr-lora Components"
        RECV[lora_receiver<br/>Hierarchical Block]
        CHAN[lora.channelizer]
        DEC[lora.decoder]
        SOCK[message_socket_sink]
    end
    
    subgraph "Output Validation"
        UDP[LoRaUDPServer<br/>127.0.0.1:40868]
        COMPARE[Payload Comparison]
    end
    
    FILE -->|IQ samples| THROTTLE
    THROTTLE --> FILTER
    FILTER -->|Frequency corrected| RECV
    RECV -->|Complex samples| CHAN
    CHAN --> DEC
    DEC -->|Decoded frame<br/>PMT message| SOCK
    SOCK -->|UDP packet| UDP
    UDP --> COMPARE
    QA --> COMPARE
```

**Diagram: Test Infrastructure Integration with Decoder**

During test execution, the flowgraph reads pre-recorded IQ samples from disk, applies frequency correction, and feeds them through the complete decoder pipeline. Decoded messages are sent via UDP to the test server for validation.

**Sources:** [python/qa_testsuite.py:226-244]()

---

## Next Steps

- For implementation details of the test generation and validation infrastructure, see [Test Infrastructure](#7.1)
- For detailed platform-specific results and configuration matrices, see [Platform Test Results](#7.2)
- For analysis of failure cases and performance limitations, see [Performance Analysis](#7.3)

The testing infrastructure provides automated, reproducible validation of decoder functionality across multiple SDR platforms and LoRa parameter configurations, ensuring reliable performance in real-world deployment scenarios.

**Sources:** [python/qa_testsuite.py:1-266](), [apps/generate_test_suites.py:1-204](), [docs/test-results/short_usrp.md:1-200](), [docs/test-results/decode_long_usrp.md:1-45]()

---


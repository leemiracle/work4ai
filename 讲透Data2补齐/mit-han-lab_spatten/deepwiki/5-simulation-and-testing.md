<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/spatten · page 5 Simulation and Testing · fetched 2026-11-22 -->

# Simulation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_spatten_hardware.py](run_spatten_hardware.py)
- [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala](spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala)

</details>



This section describes the hardware simulation infrastructure for SpAtten, which enables cycle-accurate performance evaluation of the RTL design. The simulation system bridges software-generated workloads to hardware execution, validating the accelerator design and measuring performance metrics like latency, bandwidth utilization, and buffer access patterns.

For software-level LLM inference testing (without hardware simulation), see [Running SpAtten Llama Chatbot](#2.2). For workload generation from LLM inference, see [Workload Generation](#5.3). For interpreting simulation results, see [Performance Analysis](#5.4).

**Sources:** [README.md:58-89](), [run_spatten_hardware.py:1-62](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:1-271]()

---

## Overview

The SpAtten simulation infrastructure uses a three-layer architecture that separates concerns between workload orchestration, hardware description, and cycle-accurate execution:

```mermaid
graph TB
    subgraph Layer1["Python Orchestration Layer"]
        PYDRIVER["run_spatten_hardware.py<br/>SpAtten class"]
        COMPILE_CHECK["Dependency checks:<br/>java, sbt, verilator"]
        SBT_BUILD["SBT assembly build"]
        SYMLINKS["Symlink resources:<br/>ramulator_config.yaml,<br/>dpi/, third_party/"]
    end
    
    subgraph Layer2["Scala Test Harness Layer"]
        TESTMAIN["TestSpAtten.main()"]
        CSV_PARSE["CSV workload parsing<br/>CSVReader"]
        REQ_TRANSFORM["Request transformation:<br/>quantization adjustments,<br/>pruning constraints"]
        SPINAL_CONFIG["SpinalHDL compile config:<br/>SimConfig.withFstWave"]
        DUT_INST["SpAttenSim DUT instantiation"]
    end
    
    subgraph Layer3["Execution Environment"]
        VERILATOR["Verilator RTL simulator<br/>cycle-accurate"]
        DPI_BRIDGE["DRAMSimDPIDriver.sv<br/>DPI-C interface"]
        RAMULATOR["Ramulator2<br/>HBM2 timing model"]
        STIMULUS["Request stimulus generation"]
        RESPONSE["Response collection"]
    end
    
    subgraph Outputs["Simulation Outputs"]
        SUMMARY["summary.txt<br/>total cycles, config"]
        SRAMSTATS["sram-stats.txt<br/>buffer access stats"]
        WAVEFORM["FST waveform<br/>(optional)"]
    end
    
    PYDRIVER --> COMPILE_CHECK
    COMPILE_CHECK --> SBT_BUILD
    SBT_BUILD --> SYMLINKS
    SYMLINKS --> TESTMAIN
    
    TESTMAIN --> CSV_PARSE
    CSV_PARSE --> REQ_TRANSFORM
    REQ_TRANSFORM --> SPINAL_CONFIG
    SPINAL_CONFIG --> DUT_INST
    
    DUT_INST --> VERILATOR
    VERILATOR --> DPI_BRIDGE
    DPI_BRIDGE --> RAMULATOR
    
    DUT_INST --> STIMULUS
    STIMULUS --> VERILATOR
    VERILATOR --> RESPONSE
    
    RESPONSE --> SUMMARY
    RESPONSE --> SRAMSTATS
    VERILATOR -.optional.-> WAVEFORM
```

**Diagram: Three-Layer Simulation Architecture**

The architecture enables:
- **Easy workload modification** at the Python/CSV level without recompiling hardware
- **Hardware design iteration** in Scala with SpinalHDL's type-safe abstractions
- **Accurate performance measurement** with cycle-accurate RTL simulation and realistic DRAM timing

**Sources:** [run_spatten_hardware.py:4-46](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:16-150]()

---

## Key Components

### Python Orchestrator: SpAtten Class

The `SpAtten` class in [run_spatten_hardware.py:4-46]() manages the build process and simulation execution:

```mermaid
graph LR
    INIT["SpAtten.__init__()"]
    CHECK["__check():<br/>verify java, sbt, verilator"]
    COMPILE["__compile():<br/>sbt assembly"]
    JAR["Copy JAR to workdir"]
    SYMLINK["Symlink dpi/, ramulator_config.yaml"]
    SIMULATE["simulate():<br/>run java command"]
    
    INIT --> CHECK
    CHECK --> COMPILE
    COMPILE --> JAR
    JAR --> SYMLINK
    SYMLINK --> SIMULATE
```

**Diagram: SpAtten Class Build Flow**

| Method | Purpose |
|--------|---------|
| `__init__(workdir)` | Initialize working directory (default: `spatten.workdir/`) |
| `__check()` | Verify dependencies: `java`, `sbt`, `verilator` |
| `__compile()` | Run `sbt assembly` to build JAR, symlink resources |
| `simulate(taskfile, ...)` | Execute simulation with configuration parameters |

**Sources:** [run_spatten_hardware.py:4-46]()

### Scala Test Harness: TestSpAtten

The `TestSpAtten` object in [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:16-271]() is the main entry point for hardware simulation. It performs several critical functions:

1. **Configuration parsing** from command-line arguments [TestSpAtten.scala:34-42]()
2. **CSV workload loading** and request transformation [TestSpAtten.scala:54-100]()
3. **DUT compilation** with SpinalHDL [TestSpAtten.scala:122-149]()
4. **Stimulus generation** and response collection [TestSpAtten.scala:166-266]()

```mermaid
graph TB
    ARGS["Command line args:<br/>taskfile, numBufferLines,<br/>topKParallelism, numMultipliers"]
    CSV["Load CSV workload"]
    TRANSFORM["Transform requests"]
    
    subgraph Transformations
        QUANT_ADJ["Quantization adjustment:<br/>10/12-bit → 8-bit + requant"]
        PRUNE_ADJ["Pruning adjustment:<br/>force options"]
        ALIGN["Alignment:<br/>fetch_num rounded to 8"]
    end
    
    CONFIG["Create SpAttenConfig"]
    COMPILE["Compile DUT with SimConfig"]
    SIM["Run doSimUntilVoid"]
    
    ARGS --> CSV
    CSV --> TRANSFORM
    TRANSFORM --> QUANT_ADJ
    TRANSFORM --> PRUNE_ADJ
    TRANSFORM --> ALIGN
    QUANT_ADJ --> CONFIG
    PRUNE_ADJ --> CONFIG
    ALIGN --> CONFIG
    CONFIG --> COMPILE
    COMPILE --> SIM
```

**Diagram: TestSpAtten Request Transformation Flow**

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:19-100]()

### Request Transformation Logic

The test harness applies several transformations to CSV workload data before simulation [TestSpAtten.scala:58-99]():

| Transformation | Purpose | Logic |
|----------------|---------|-------|
| Quantization mapping | Map 10/12-bit to 8-bit | If `quant_key_bit` ∈ {10, 12}, set to 8 and enable `if_requant` |
| Pruning enforcement | Testing modes | `FORCE_NO_PRUNING`: use full sentence length; `FORCE_LOCAL_PRUNING`: align key/val fetch counts |
| Fetch alignment | Hardware constraint | Round `key_fetch_num` and `val_fetch_num` to multiples of 8 |
| Requantization threshold | Progressive quantization | Set `thres_requantize` to max (enable) or min (disable) based on `if_requant` flag |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:63-99]()

### Verilator and Ramulator2 Integration

The execution layer uses Verilator for RTL simulation and Ramulator2 for DRAM timing via DPI-C:

```mermaid
graph TB
    SPINALHDL["SpinalHDL generates Verilog"]
    SIMCONFIG["SimConfig compilation flags"]
    
    subgraph VerilatorSetup["Verilator Compilation"]
        VERILOG["Generated Verilog files"]
        DPI_SV["DRAMSimDPIDriver.sv"]
        DPI_SO["DRAMSimDPIDriverRamulator2.so"]
        CPP["Verilator C++ model"]
    end
    
    subgraph RuntimeExecution["Runtime Execution"]
        JAVA["Java VM executes simulation"]
        VERILATOR_SIM["Verilator simulation loop"]
        DPI_CALL["DPI-C function calls"]
        RAMULATOR_SIM["Ramulator2 memory simulation"]
    end
    
    SPINALHDL --> VERILOG
    SIMCONFIG --> DPI_SV
    SIMCONFIG --> DPI_SO
    
    VERILOG --> CPP
    DPI_SV --> CPP
    CPP --> VERILATOR_SIM
    
    JAVA --> VERILATOR_SIM
    VERILATOR_SIM --> DPI_CALL
    DPI_CALL --> RAMULATOR_SIM
    DPI_CALL --> DPI_SO
```

**Diagram: Verilator and Ramulator2 Integration**

The DPI bridge is compiled separately [README.md:79-83]() and linked during Verilator compilation [TestSpAtten.scala:132-133]().

**Sources:** [README.md:62-83](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:122-149]()

---

## Simulation Configuration

### Command-Line Parameters

The `run_spatten_hardware.py` script accepts the following parameters [run_spatten_hardware.py:50-59]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `taskfile` | str | *required* | Path to CSV workload file |
| `--num_bufline` | int | 2048 | Number of buffer lines for key/value buffers |
| `--topk_parallelism` | int | 16 | Parallelism of TopK selection engine |
| `--num_multipliers` | int | 64 | Number of parallel multipliers in BMR units |
| `--bandwidth_downsample` | int | 8 | DRAM bandwidth downsampling factor (for scaled experiments) |
| `--select_iteration` | int | -1 | Select specific iteration from CSV (-1 = all) |
| `--with_waveform` | flag | false | Enable FST waveform generation for debugging |

**Sources:** [run_spatten_hardware.py:50-59]()

### Java System Properties

Additional configuration via Java system properties [TestSpAtten.scala:44-52]():

| Property | Type | Purpose |
|----------|------|---------|
| `spatten.requestLimit` | int | Limit total number of requests processed (for debugging) |
| `spatten.selectIteration` | int | Filter to specific iteration_id from CSV |
| `spatten.withWaveform` | boolean | Enable waveform generation (set to "1") |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:44-52]()

### SpinalHDL SimConfig

The test harness configures SpinalHDL compilation [TestSpAtten.scala:122-149]():

```mermaid
graph LR
    BASE["SimConfig"]
    WAVE{"with_waveform?"}
    FST["SimConfig.withFstWave"]
    SPINAL["SpinalConfig:<br/>bitVectorWidthMax=32768,<br/>SYNC reset"]
    OPT["allOptimisation"]
    FLAGS["Simulator flags:<br/>-Wno-UNSIGNED,<br/>--threads 8"]
    DPI["Add DRAMSimDPIDriver.sv<br/>Link ramulator SO"]
    COMPILE["compile(SpAttenSim)"]
    
    BASE --> WAVE
    WAVE -->|yes| FST
    WAVE -->|no| SPINAL
    FST --> SPINAL
    SPINAL --> OPT
    OPT --> FLAGS
    FLAGS --> DPI
    DPI --> COMPILE
```

**Diagram: SimConfig Build Pipeline**

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:122-149]()

---

## Simulation Execution Workflow

### Request Stimulus Generation

The test harness generates request stimulus from CSV data [TestSpAtten.scala:166-203]():

```mermaid
graph TB
    CSVDATA["CSV request data"]
    METADATA["Build request metadata"]
    
    subgraph MetadataFields["Request Metadata Fields"]
        PROFILE["profile_key.bit_count<br/>profile_val.bit_count"]
        SIZE["size_d = 64"]
        FETCH["key_fetch_num (aligned to 8)<br/>val_fetch_num (aligned to 8)"]
        ADDR["key_base_addr<br/>key_requant_base_addr<br/>val_base_addr"]
        UNIV["universal_id (request ID)"]
        REQUANT["thres_requantize"]
        TOPK["topk_latency (calculated)"]
    end
    
    QUERY["Randomize query vector"]
    VALID["Set io.req.valid"]
    LAST["Set io.req.last"]
    WAIT["Wait for io.req.ready"]
    
    CSVDATA --> METADATA
    METADATA --> PROFILE
    METADATA --> SIZE
    METADATA --> FETCH
    METADATA --> ADDR
    METADATA --> UNIV
    METADATA --> REQUANT
    METADATA --> TOPK
    
    PROFILE --> QUERY
    SIZE --> QUERY
    FETCH --> QUERY
    ADDR --> QUERY
    UNIV --> QUERY
    REQUANT --> QUERY
    TOPK --> QUERY
    
    QUERY --> VALID
    VALID --> LAST
    LAST --> WAIT
```

**Diagram: Request Stimulus Generation**

Key addressing scheme [TestSpAtten.scala:182-184]():
- `key_base_addr = 0xAB10000 + 0x10000 * request_id`
- `key_requant_base_addr = 0xAB20000 + 0x10000 * request_id`
- `val_base_addr = 0xCD10000 + 0x10000 * request_id`

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:166-203]()

### Response Collection

A parallel thread monitors response output [TestSpAtten.scala:208-252]():

```mermaid
graph TB
    FORK["fork response collection thread"]
    WAIT["Wait for io.resp.valid"]
    CHECK{"Response received?"}
    COUNT["Increment response counter"]
    LOG["Log: universal_id, count"]
    DONE{"All responses?"}
    WRITE_SUMMARY["Write summary.txt"]
    WRITE_SRAM["Write sram-stats.txt"]
    SUCCESS["simSuccess()"]
    
    FORK --> WAIT
    WAIT --> CHECK
    CHECK -->|no| WAIT
    CHECK -->|yes| COUNT
    COUNT --> LOG
    LOG --> DONE
    DONE -->|no| WAIT
    DONE -->|yes| WRITE_SUMMARY
    WRITE_SUMMARY --> WRITE_SRAM
    WRITE_SRAM --> SUCCESS
```

**Diagram: Response Collection Flow**

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:208-252]()

### SRAM Access Statistics

The test harness instruments SRAM instances to track access patterns [TestSpAtten.scala:136-147]():

```mermaid
graph TB
    KEYBUF["Key Buffer MultiBankRAM"]
    VALBUF["Value Buffer MultiBankRAM"]
    RESPFIFO["Response FIFOs in MatrixFetcher"]
    
    subgraph Instrumentation["Instrumentation via simPublic()"]
        READ_CNT["count_read counter"]
        WRITE_CNT["count_write counter"]
        PARAMS["depth, width parameters"]
    end
    
    KEYBUF --> READ_CNT
    KEYBUF --> WRITE_CNT
    VALBUF --> READ_CNT
    VALBUF --> WRITE_CNT
    RESPFIFO --> READ_CNT
    RESPFIFO --> WRITE_CNT
    
    READ_CNT --> PARAMS
    WRITE_CNT --> PARAMS
    PARAMS --> SRAMSTATS["Write to sram-stats.txt"]
```

**Diagram: SRAM Instrumentation**

The counters track accesses for:
- **Key buffer** (`buffer_key.data_ram_insts`) [TestSpAtten.scala:136-139]()
- **Value buffer** (`buffer_val.data_ram_insts`) [TestSpAtten.scala:140-143]()
- **Response FIFOs** (`mat_fetcher_inst.stageLoadData.subareaRespFifoCounters`) [TestSpAtten.scala:144-147]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:136-147, 224-249]()

---

## Workload CSV Format

### CSV Structure

The CSV workload file contains per-request statistics extracted from LLM inference. Each row represents one attention computation. Required columns [TestSpAtten.scala:54-72]():

| Column | Type | Description |
|--------|------|-------------|
| `iteration_id` | int | Generation iteration number (filters requests) |
| `sentence_length_L` | int | Total sequence length |
| `key_fetch_num` | int | Number of keys to fetch (after pruning) |
| `value_fetch_num` | int | Number of values to fetch (after pruning) |
| `quant_key_bit` | int | Key quantization bitwidth (-1, 6, 8, 10, 12, 32) |
| `quant_value_bit` | int | Value quantization bitwidth (-1, 6, 8, 10, 12, 32) |
| `if_requant` | bool | Whether to enable progressive quantization |

### Example CSV Entry

```csv
iteration_id,sentence_length_L,key_fetch_num,value_fetch_num,quant_key_bit,quant_value_bit,if_requant
0,512,128,96,8,8,false
1,513,130,98,10,8,true
```

**Sources:** [README.md:67](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:54-72]()

### Request Filtering

The test harness filters CSV rows [TestSpAtten.scala:54-57]():

```mermaid
graph LR
    CSV["All CSV rows"]
    VALID{"iteration_id<br/>is integer?"}
    SELECT{"selectIteration<br/>matches?"}
    LIMIT{"Within<br/>requestLimit?"}
    USE["Use in simulation"]
    
    CSV --> VALID
    VALID -->|yes| SELECT
    VALID -->|no| DISCARD1[Discard]
    SELECT -->|yes| LIMIT
    SELECT -->|no| DISCARD2[Discard]
    LIMIT -->|yes| USE
    LIMIT -->|no| DISCARD3[Discard]
```

**Diagram: CSV Request Filtering**

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:54-56]()

---

## Simulation Outputs

### summary.txt

The primary performance metric file, written on simulation completion [TestSpAtten.scala:217-222]():

**Format:**
```
<taskfile>,<total_cycles>,<num_buffer_lines>,<topk_parallelism>
```

**Example:**
```
hardware/workloads/summary-gpt2-small-wikitext2-per8.csv,1234567,2048,16
```

This file is **appended** to allow accumulation of results from multiple runs.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:217-222]()

### sram-stats.txt

Buffer access statistics for each SRAM instance [TestSpAtten.scala:224-249]():

**Format:**
```
<buffer_type> 0 0 <width> <total_bits> 1 <read_bandwidth_bps> <write_bandwidth_bps>
```

**Example:**
```
KEYBUF 0 0 256 524288 1 125000000 83333333
VALBUF 0 0 256 524288 1 110000000 75000000
RESPFIFO 0 0 512 16384 1 250000000 250000000
```

Bandwidth calculation [TestSpAtten.scala:231]():
```
bandwidth_bps = access_count * width * 1e9 / simulation_cycles
```

The file tracks three buffer types:
- **KEYBUF**: Key buffer banks [TestSpAtten.scala:226-232]()
- **VALBUF**: Value buffer banks [TestSpAtten.scala:233-239]()
- **RESPFIFO**: MatrixFetcher response FIFOs [TestSpAtten.scala:240-246]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:224-249]()

### FST Waveform (Optional)

When `--with_waveform` is enabled, Verilator generates an FST (Fast Signal Trace) waveform file in the working directory [TestSpAtten.scala:116-122]():

```mermaid
graph LR
    FLAG["--with_waveform flag"]
    SIMCONFIG["SimConfig.withFstWave"]
    VERILATOR["Verilator --trace"]
    FST["dump.fst file"]
    GTKWAVE["View with GTKWave"]
    
    FLAG --> SIMCONFIG
    SIMCONFIG --> VERILATOR
    VERILATOR --> FST
    FST --> GTKWAVE
```

**Diagram: Waveform Generation Flow**

**Warning:** Waveform generation significantly slows simulation (10-100x) and produces large files. Use only for debugging specific issues.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:116-122]()

---

## Complete Simulation Flow

Putting it all together, here is the end-to-end simulation execution flow:

```mermaid
graph TB
    START["User invokes:<br/>python run_spatten_hardware.py workload.csv"]
    
    subgraph PythonLayer["Python Layer (run_spatten_hardware.py)"]
        CHECK["Check dependencies"]
        SBT["Run sbt assembly"]
        JAR["Copy JAR to workdir"]
        LINK["Symlink dpi/, ramulator_config.yaml"]
        JAVA["Execute java command"]
    end
    
    subgraph ScalaLayer["Scala Layer (TestSpAtten.scala)"]
        PARSE["Parse command args"]
        CSV["Load CSV workload"]
        TRANSFORM["Transform requests"]
        COMPILE_DUT["Compile SpAttenSim with SpinalHDL"]
        INSTRUMENT["Instrument SRAM counters"]
    end
    
    subgraph SimLayer["Simulation Layer"]
        FORK_RESP["Fork response collection thread"]
        STIMULUS["Generate request stimulus"]
        VERILATOR["Verilator RTL simulation"]
        DPI["DPI-C calls to Ramulator2"]
        COLLECT["Collect responses"]
    end
    
    subgraph OutputLayer["Output Layer"]
        CHECK_DONE{"All responses<br/>collected?"}
        SUMMARY["Write summary.txt"]
        SRAM["Write sram-stats.txt"]
        WAVE["Write dump.fst (optional)"]
        SUCCESS["simSuccess()"]
    end
    
    START --> CHECK
    CHECK --> SBT
    SBT --> JAR
    JAR --> LINK
    LINK --> JAVA
    
    JAVA --> PARSE
    PARSE --> CSV
    CSV --> TRANSFORM
    TRANSFORM --> COMPILE_DUT
    COMPILE_DUT --> INSTRUMENT
    
    INSTRUMENT --> FORK_RESP
    INSTRUMENT --> STIMULUS
    STIMULUS --> VERILATOR
    VERILATOR --> DPI
    VERILATOR --> COLLECT
    
    FORK_RESP --> COLLECT
    COLLECT --> CHECK_DONE
    CHECK_DONE -->|no| COLLECT
    CHECK_DONE -->|yes| SUMMARY
    SUMMARY --> SRAM
    SRAM --> WAVE
    WAVE --> SUCCESS
```

**Diagram: Complete End-to-End Simulation Flow**

**Sources:** [run_spatten_hardware.py:4-62](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:16-271]()

---

## Common Simulation Scenarios

### Basic Simulation Run

```bash
python3 run_spatten_hardware.py hardware/workloads/summary-gpt2-small-wikitext2-per8.csv
```

This uses default parameters: 2048 buffer lines, parallelism 16, 64 multipliers.

**Sources:** [README.md:85-89]()

### Custom Hardware Configuration

```bash
python3 run_spatten_hardware.py workload.csv \
    --num_bufline 4096 \
    --topk_parallelism 32 \
    --num_multipliers 128
```

Tests larger buffer and increased parallelism for performance scaling studies.

**Sources:** [run_spatten_hardware.py:53-56]()

### Bandwidth Scaling Study

```bash
python3 run_spatten_hardware.py workload.csv --bandwidth_downsample 4
```

Reduces DRAM bandwidth by 4x to study memory-bound behavior.

**Sources:** [run_spatten_hardware.py:56]()

### Debug Specific Iteration

```bash
python3 run_spatten_hardware.py workload.csv \
    --select_iteration 5 \
    --with_waveform
```

Simulates only iteration 5 from CSV and generates waveform for debugging.

**Sources:** [run_spatten_hardware.py:57-58]()

### Request Limit for Quick Testing

```bash
python3 run_spatten_hardware.py workload.csv
# In Java properties:
env -Dspatten.requestLimit=10 java ...
```

Limits to first 10 requests for rapid iteration during development.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:44-47]()

---

## Troubleshooting

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Missing dependencies | `RuntimeError: Dependency X is not available` | Install required tools: `java`, `sbt`, `verilator` [run_spatten_hardware.py:24-28]() |
| Verilator assertion failure | Random crash on startup | Use Verilator v4.218 (known issue with latest versions) [README.md:62-64]() |
| Ramulator not found | `cannot open shared object file` | Build ramulator2 in `third_party/ramulator2/build` [README.md:70-78]() |
| DPI library missing | Link error during simulation | Run `make` in `hardware/dpi/` [README.md:79-83]() |
| CSV parse error | `CSVReader` exception | Verify CSV has header row and all required columns [TestSpAtten.scala:54-57]() |
| Simulation hangs | No output, high CPU | Check waveform with `--with_waveform` to debug stalls |

**Sources:** [README.md:61-83](), [run_spatten_hardware.py:24-28]()

### Debug Workflow

```mermaid
graph TB
    ISSUE["Simulation issue"]
    CHECK_DEPS{"Dependencies<br/>installed?"}
    INSTALL["Install missing tools"]
    CHECK_BUILD{"DPI/Ramulator<br/>built?"}
    BUILD["Build third-party libs"]
    LIMIT["Add --requestLimit=1"]
    WAVE["Enable --with_waveform"]
    GTKWAVE["Inspect waveform in GTKWave"]
    FIX["Identify and fix issue"]
    
    ISSUE --> CHECK_DEPS
    CHECK_DEPS -->|no| INSTALL
    CHECK_DEPS -->|yes| CHECK_BUILD
    INSTALL --> CHECK_BUILD
    CHECK_BUILD -->|no| BUILD
    CHECK_BUILD -->|yes| LIMIT
    BUILD --> LIMIT
    LIMIT --> WAVE
    WAVE --> GTKWAVE
    GTKWAVE --> FIX
```

**Diagram: Debug Workflow**

**Sources:** [README.md:61-89](), [run_spatten_hardware.py:24-28]()

---

## Performance Metrics

### Interpreting Results

The simulation produces several key performance metrics:

| Metric | Source | Calculation | Interpretation |
|--------|--------|-------------|----------------|
| **Total Latency** | summary.txt | Total simulation cycles | End-to-end execution time for workload |
| **Throughput** | summary.txt | requests / total_cycles | Requests processed per cycle |
| **Buffer Bandwidth** | sram-stats.txt | access_count × width × 1e9 / cycles | Read/write bandwidth in bits/sec |
| **Buffer Utilization** | sram-stats.txt | Compare to peak bandwidth | Percentage of available bandwidth used |
| **DRAM Bandwidth** | Ramulator2 logs | Via DPI-C callbacks | Memory subsystem bottleneck analysis |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:217-249]()

### Example Analysis

Given `summary.txt`:
```
workload.csv,1000000,2048,16
```

- **Latency**: 1,000,000 cycles at 1 GHz = 1 ms
- **Throughput**: If 100 requests, then 0.1 requests/cycle = 100M requests/sec

Given `sram-stats.txt`:
```
KEYBUF 0 0 256 524288 1 128000000 64000000
```

- **Key buffer**: 256-bit width, 524288 total bits = 2048 entries
- **Read bandwidth**: 128 Mb/s
- **Write bandwidth**: 64 Mb/s (2:1 read/write ratio is expected for attention)

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:217-249]()

---


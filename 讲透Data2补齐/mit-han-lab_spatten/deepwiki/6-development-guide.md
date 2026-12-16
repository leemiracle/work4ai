<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/spatten · page 6 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [spatten_hardware/hardware/build.sbt](spatten_hardware/hardware/build.sbt)

</details>



## Purpose and Scope

This guide provides resources for developers extending or modifying the SpAtten codebase. It covers the multi-language build system (Python, Scala, C++), the configuration management approach, and best practices for adding new hardware components. For information about running existing simulations, see [Simulation and Testing](#5). For details on existing hardware components, see [Hardware Architecture](#4).

---

## Build System Overview

SpAtten uses a multi-layer build system reflecting its software-hardware co-design architecture. The system coordinates three independent build processes: Python packaging for the LLM software, Scala/SBT compilation for hardware description, and C++ compilation for the DPI bridge.

### Build System Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        SETUPPY["setup.py"]
        FINDPKG["find_packages()"]
        PIPDIST["pip install -e ."]
        SPATTENPKG["spatten_llm package"]
    end
    
    subgraph "Scala/SpinalHDL Layer"
        BUILDSBT["build.sbt"]
        SBTPROPS["project/build.properties"]
        SBTCOMPILE["sbt compile"]
        SBTASSEMBLY["sbt assembly"]
        JARFILE["spatten.jar"]
        VERILOG["Generated Verilog"]
    end
    
    subgraph "C++ DPI Layer"
        MAKEFILE["dpi/Makefile"]
        DPISRC["DRAMSimDPIDriver.cpp"]
        RAMULATOR["Ramulator2 library"]
        DPISO["libDRAMSimDPIDriver.so"]
    end
    
    SETUPPY --> FINDPKG
    FINDPKG --> PIPDIST
    PIPDIST --> SPATTENPKG
    
    BUILDSBT --> SBTCOMPILE
    BUILDSBT --> SBTASSEMBLY
    SBTPROPS --> BUILDSBT
    SBTCOMPILE --> VERILOG
    SBTASSEMBLY --> JARFILE
    
    MAKEFILE --> DPISRC
    MAKEFILE --> RAMULATOR
    DPISRC --> DPISO
    RAMULATOR --> DPISO
```

**Sources**: [setup.py:1-6](), [spatten_hardware/hardware/build.sbt:1-21](), README.md build instructions

### Python Package Build

The Python software layer is packaged using standard setuptools. The package definition is minimal, relying on automatic package discovery.

**Package Structure**:
| Component | Purpose |
|-----------|---------|
| `setup.py` | Package metadata and dependencies |
| `find_packages()` | Auto-discovers `spatten_llm/` directory |
| `spatten_llm/` | Main package containing KV cache optimization code |

**Build Commands**:
```bash
# Development installation (editable mode)
pip install -e .

# This allows modification of spatten_llm code without reinstallation
```

The package name is `spatten_llm` with version `0.0.1` [setup.py:3-4](). The editable installation mode (`-e`) is recommended for development as it creates a symbolic link rather than copying files, allowing real-time code changes without reinstallation.

**Sources**: [setup.py:1-6]()

### Scala/SBT Build System

The hardware description layer uses SBT (Scala Build Tool) with SpinalHDL for HDL generation. The build configuration specifies dependencies and compilation settings.

**Build Configuration**:

| Setting | Value | Purpose |
|---------|-------|---------|
| `name` | `"spatten"` | Project identifier |
| `scalaVersion` | `"2.13.12"` | Scala language version |
| `spinalVersion` | `"1.9.3"` | SpinalHDL framework version |
| `fork` | `true` | Run in separate JVM for memory isolation |

**Key Dependencies** [spatten_hardware/hardware/build.sbt:8-14]():

```mermaid
graph LR
    SPATTEN["SpAtten Project"]
    SPINALCORE["spinalhdl-core_2.13"]
    SPINALLIB["spinalhdl-lib_2.13"]
    SPINALPLUGIN["spinalhdl-idsl-plugin_2.13"]
    SCALACSV["scala-csv_2.13"]
    SCALATEST["scalatest_2.13"]
    
    SPATTEN --> SPINALCORE
    SPATTEN --> SPINALLIB
    SPATTEN --> SPINALPLUGIN
    SPATTEN --> SCALACSV
    SPATTEN --> SCALATEST
```

- **spinalhdl-core**: Core HDL generation framework
- **spinalhdl-lib**: Standard library components (Stream, Flow, AXI4)
- **spinalhdl-idsl-plugin**: Compiler plugin enabling SpinalHDL syntax
- **scala-csv**: CSV parsing for workload files
- **scalatest**: Unit testing framework

**Build Commands**:
```bash
cd spatten_hardware/hardware

# Compile Scala code
sbt compile

# Generate JAR with dependencies (for simulation)
sbt assembly

# Run tests
sbt test

# Clean build artifacts
sbt clean
```

**Assembly Strategy**: The build uses a custom merge strategy [spatten_hardware/hardware/build.sbt:16-19]() to handle duplicate META-INF files from dependencies. Files in META-INF are discarded, while other conflicts use the first occurrence.

**Sources**: [spatten_hardware/hardware/build.sbt:1-21](), project/build.properties

### DPI Library Build

The DPI (Direct Programming Interface) layer bridges Verilator simulations to Ramulator2 memory simulator. This C++ library must be compiled separately.

**Build Process**:
```bash
cd spatten_hardware/hardware/dpi

# Build DPI shared library
make

# Output: libDRAMSimDPIDriver.so
```

**Key Components**:
| File | Purpose |
|------|---------|
| `Makefile` | Build instructions for DPI library |
| `DRAMSimDPIDriver.cpp` | C++ implementation of DPI callbacks |
| `DRAMSimDPIDriver.sv` | SystemVerilog DPI imports |
| Ramulator2 headers | Memory simulator interface |

The DPI library provides functions callable from Verilog simulation that interact with Ramulator2's memory timing model. It is loaded dynamically by Verilator during simulation.

**Sources**: dpi/Makefile, dpi/DRAMSimDPIDriver.cpp, dpi/DRAMSimDPIDriver.sv

---

## Configuration System

SpAtten uses a hierarchical configuration system where a master `SpAttenConfig` object is passed implicitly throughout the Scala hardware design. This ensures consistent parameterization across all components.

### Configuration Hierarchy

```mermaid
graph TD
    MASTER["SpAttenConfig"]
    AXI4["axi4Config<br/>Axi4Config"]
    BUFFER["bufferConfig<br/>Buffer.Config"]
    BMR["bmrConfig<br/>BMR.Config"]
    TOPK["topKConfig<br/>TopK.Config"]
    
    MATFETCH["MatrixFetcher"]
    DOTPROD["DotProduct"]
    MULTVAL["MultiplyValue"]
    TOPKENGINE["TopK Engine"]
    KEYBUF["Key Buffer"]
    VALBUF["Value Buffer"]
    CONTROLLER["SpAttenController"]
    
    MASTER --> AXI4
    MASTER --> BUFFER
    MASTER --> BMR
    MASTER --> TOPK
    
    AXI4 --> MATFETCH
    BUFFER --> KEYBUF
    BUFFER --> VALBUF
    BMR --> DOTPROD
    BMR --> MULTVAL
    TOPK --> TOPKENGINE
    
    MASTER -.implicit.-> CONTROLLER
    CONTROLLER --> MATFETCH
    CONTROLLER --> DOTPROD
    CONTROLLER --> MULTVAL
    CONTROLLER --> TOPKENGINE
    CONTROLLER --> KEYBUF
    CONTROLLER --> VALBUF
```

**Sources**: SpAttenController.scala, SpAttenConfig.scala, Diagram 6 from overview

### SpAttenConfig Structure

The master configuration object contains sub-configurations and global parameters. It is typically passed as an implicit parameter in SpinalHDL component constructors.

**Typical Configuration Parameters**:

| Category | Parameter | Type | Purpose |
|----------|-----------|------|---------|
| **Dimensions** | `d_model` | Int | Model dimension (e.g., 4096) |
| | `d_k` | Int | Key/query dimension per head |
| | `d_v` | Int | Value dimension per head |
| | `n_heads` | Int | Number of attention heads |
| **Quantization** | `kv_bitwidth` | Int | Bits for K/V storage (e.g., 8) |
| | `score_bitwidth` | Int | Bits for attention scores |
| **Pruning** | `max_k_tokens` | Int | Maximum tokens to select |
| | `max_k_heads` | Int | Maximum heads to compute |
| **Memory** | `key_buffer_size` | Int | Key buffer capacity (bytes) |
| | `value_buffer_size` | Int | Value buffer capacity (bytes) |
| **AXI4** | `data_width` | Int | AXI4 bus width (bits) |
| | `address_width` | Int | AXI4 address width |

### Component-Specific Configurations

Each major component has its own configuration case class:

**Buffer.Config**:
- Buffer size parameters
- Number of banks for parallel access
- Read/write port configuration

**BMR.Config**:
- Number of ALU array elements
- Reduction tree depth
- Arithmetic precision settings

**TopK.Config**:
- QuickSelect partition size
- PrefixSum parameters
- Comparison bitwidth

**Usage Pattern**:
```scala
// Configuration is typically passed implicitly
class MyComponent(implicit config: SpAttenConfig) extends Component {
  // Access sub-configurations
  val axi4Config = config.axi4Config
  val bufferConfig = config.bufferConfig
  
  // Instantiate sub-components with implicit config
  val matrixFetcher = new MatrixFetcher()  // Receives config implicitly
}
```

This pattern ensures that all components receive consistent configuration without explicit parameter passing at each level of the hierarchy.

**Sources**: SpAttenConfig.scala, component definition files

### Simulation Configuration

Simulation parameters are configured separately from hardware parameters:

**Ramulator2 Configuration** (`ramulator_config.yaml`):
- Memory type (HBM2, DDR4, etc.)
- Channel/rank/bank organization
- Timing parameters (tCL, tRCD, tRP, etc.)
- Bandwidth specifications

**SimConfig** (Scala, in test harness):
- Waveform generation (enable/disable FST output)
- Optimization flags (compilation speed vs. runtime speed)
- Clock frequency for simulation

These configurations are loaded at simulation time and do not affect the hardware generation itself.

**Sources**: ramulator_config.yaml, TestSpAtten.scala SimConfig usage

---

## Adding New Components

This section provides a tutorial for implementing new hardware components using SpinalHDL, following established patterns in the SpAtten codebase.

### Component Structure Template

SpinalHDL components follow a consistent structure. Here's the typical organization:

```mermaid
graph TB
    subgraph "Component Definition Pattern"
        COMPANION["Companion Object<br/>IO bundles and Config"]
        CONFIGCASE["case class Config<br/>Component parameters"]
        IOBUNDLE["case class IO extends Bundle<br/>Input/output ports"]
        COMPONENT["class MyComponent extends Component<br/>Implementation"]
        LOGIC["Hardware Logic<br/>Combinational/Sequential"]
    end
    
    COMPANION --> CONFIGCASE
    COMPANION --> IOBUNDLE
    COMPONENT --> CONFIGCASE
    COMPONENT --> IOBUNDLE
    COMPONENT --> LOGIC
```

**Example Component Structure**:

```scala
// File: MyComponent.scala

import spinal.core._
import spinal.lib._
import spinal.lib.bus.amba4.axi._

// Companion object with nested definitions
object MyComponent {
  // Configuration case class
  case class Config(
    dataWidth: Int,
    bufferDepth: Int
  )
  
  // IO bundle definition
  case class IO(config: Config) extends Bundle with IMasterSlave {
    val input = Stream(Bits(config.dataWidth bits))
    val output = Stream(Bits(config.dataWidth bits))
    
    override def asMaster(): Unit = {
      master(output)
      slave(input)
    }
  }
}

// Component implementation
class MyComponent(config: MyComponent.Config)(implicit spAttenConfig: SpAttenConfig) 
  extends Component {
  
  val io = MyComponent.IO(config)
  
  // Hardware implementation
  // ...
}
```

**Sources**: Example derived from DotProduct.scala, MultiplyValue.scala, TopK.scala patterns

### Stream Interface Conventions

SpAtten components communicate using SpinalHDL's `Stream` interface for handshaking. Understanding Stream semantics is crucial for adding components.

**Stream Protocol**:

| Signal | Direction | Purpose |
|--------|-----------|---------|
| `valid` | Source → Sink | Data is available |
| `ready` | Sink → Source | Sink can accept data |
| `payload` | Source → Sink | Data to transfer |

**Transfer occurs when**: `valid && ready` in the same cycle.

```mermaid
sequenceDiagram
    participant Source
    participant Stream
    participant Sink
    
    Source->>Stream: Set valid=1, payload=data
    Note over Stream: Wait for ready
    Sink->>Stream: Set ready=1
    Note over Stream: Transfer occurs<br/>(valid && ready)
    Source->>Stream: May set valid=0 or new data
```

**Common Stream Operations**:

```scala
// Queue/buffer a stream (adds FIFO)
val buffered = input.queue(depth = 8)

// Conditional routing
val (streamA, streamB) = input.fork2()
when(condition) {
  streamA.ready := True
  streamB.ready := False
}

// Stream transformation
val transformed = input.map(x => x + 1)

// Stream combiner
val combined = StreamArbiter(Seq(streamA, streamB))
```

**Best Practices**:
- Never assign to both `valid` and `ready` of the same stream in one component
- Use `.valid` and `.ready` instead of `.fire` for clock-enable logic
- Pipeline long combinational paths with `.stage()` or `.s2mPipe()`

**Sources**: SpinalHDL documentation, Stream usage in MatrixFetcher.scala, TopK.scala

### Register-Transfer Level (RTL) Patterns

SpAtten components use common RTL patterns that should be followed for consistency:

**Pattern 1: Pipelined Computation**

Many components use area declarations for sub-stages:

```scala
val stage1 = new Area {
  val input = inputStream
  val result = /* computation */
  val output = Stream(ResultType)
  output.payload := result
  output.valid := input.valid
  input.ready := output.ready
}

val stage2 = new Area {
  val input = stage1.output.stage()  // Pipeline register
  // Next stage computation
}
```

**Pattern 2: State Machine with Stream Control**

Components with complex control flow use `StateMachine`:

```scala
val fsm = new StateMachine {
  val IDLE: State = new State with EntryPoint
  val PROCESS: State = new State
  val DONE: State = new State
  
  IDLE.whenIsActive {
    when(inputStream.valid) {
      goto(PROCESS)
    }
  }
  
  PROCESS.whenIsActive {
    // Processing logic
    when(finished) {
      goto(DONE)
    }
  }
  
  DONE.whenIsActive {
    outputStream.valid := True
    when(outputStream.ready) {
      goto(IDLE)
    }
  }
}
```

**Pattern 3: Resource Allocation/Deallocation**

Buffer management uses explicit allocation tracking:

```scala
val allocator = new Area {
  val freeList = Vec(Reg(Bool()) init True, numBuffers)
  val allocRequest = Stream(UInt(log2Up(numBuffers) bits))
  
  allocRequest.valid := freeList.orR  // Any free buffer
  allocRequest.payload := OHToUInt(freeList)
  
  when(allocRequest.fire) {
    freeList(allocRequest.payload) := False
  }
  
  when(deallocRequest.fire) {
    freeList(deallocRequest.payload) := True
  }
}
```

**Sources**: BufferManager.scala patterns, TopK.scala state machines, SpAttenController.scala pipeline structure

### Testing New Components

Each component should have a corresponding test in the test suite:

**Test Structure**:

```scala
// File: src/test/scala/spatten/MyComponentTest.scala

import org.scalatest.funsuite.AnyFunSuite
import spinal.core._
import spinal.core.sim._

class MyComponentTest extends AnyFunSuite {
  test("MyComponent basic functionality") {
    SimConfig
      .withWave  // Generate waveform for debugging
      .compile(new MyComponent(MyComponent.Config(dataWidth = 32)))
      .doSim { dut =>
        // Initialize
        dut.clockDomain.forkStimulus(period = 10)
        dut.io.input.valid #= false
        dut.io.output.ready #= true
        dut.clockDomain.waitSampling()
        
        // Test case 1: Send data
        dut.io.input.valid #= true
        dut.io.input.payload #= 0x12345678
        dut.clockDomain.waitSampling()
        
        // Verify output
        assert(dut.io.output.valid.toBoolean)
        val result = dut.io.output.payload.toLong
        assert(result == expectedValue)
      }
  }
}
```

**Running Tests**:
```bash
sbt test                    # Run all tests
sbt "testOnly *MyComponentTest"  # Run specific test
```

**Sources**: src/test/scala/spatten/ test files, TestSpAtten.scala integration test patterns

### Integration into SpAttenController

After creating a component, integrate it into the pipeline:

**Integration Steps**:

1. **Add to SpAttenConfig**: Include component-specific configuration

2. **Instantiate in SpAttenController**:
```scala
val myComponent = new MyComponent(MyComponent.Config(...))
```

3. **Connect to pipeline**: Link input/output streams to adjacent stages

4. **Update control logic**: Modify FSM to incorporate new component in request processing

5. **Buffer allocation**: If component needs memory, integrate with BufferManager

6. **Test integration**: Run full-system simulation with component enabled

**Example Connection Pattern**:
```scala
// In SpAttenController
val stage_N = new Area {
  val input = previousStage.output
  val component = new MyComponent(config)
  component.io.input << input
  val output = component.io.output
}

val stage_N_plus_1 = new Area {
  val input = stage_N.output.stage()  // Pipeline register
  // Next stage
}
```

**Sources**: [SpAttenController.scala:75-538]() pipeline organization

---

## Code Organization

Understanding the codebase structure is essential for navigation and contribution.

### Directory Structure

```mermaid
graph TB
    ROOT["spatten/"]
    
    HWROOT["spatten_hardware/hardware/"]
    SRC["src/main/scala/spatten/"]
    TEST["src/test/scala/spatten/"]
    DPI["dpi/"]
    
    SWROOT["spatten_llm/"]
    
    DATA["data/"]
    SCRIPTS["scripts/"]
    
    ROOT --> HWROOT
    ROOT --> SWROOT
    ROOT --> DATA
    ROOT --> SCRIPTS
    
    HWROOT --> SRC
    HWROOT --> TEST
    HWROOT --> DPI
    
    SRC --> CONTROLLER["SpAttenController.scala<br/>Pipeline orchestration"]
    SRC --> TOPK["TopK.scala<br/>Selection engine"]
    SRC --> MATFETCH["MatrixFetcher.scala<br/>DRAM interface"]
    SRC --> COMPUTE["DotProduct.scala<br/>MultiplyValue.scala<br/>BMR.scala"]
    SRC --> BUFFER["Buffer.scala<br/>BufferManager.scala"]
    SRC --> UTILS["Util components"]
    
    SWROOT --> KVCACHE["KV cache optimization"]
    SWROOT --> HOOKS["Model modification hooks"]
    
    DATA --> MTBENCH["mt_bench.jsonl"]
    DATA --> WORKLOADS["Workload CSVs"]
```

**Key Directories**:

| Path | Contents |
|------|----------|
| `spatten_hardware/hardware/` | All hardware-related code |
| `spatten_hardware/hardware/src/main/scala/spatten/` | Hardware component implementations |
| `spatten_hardware/hardware/src/test/scala/spatten/` | Unit and integration tests |
| `spatten_hardware/hardware/dpi/` | DPI bridge C++ code |
| `spatten_llm/` | Python software for LLM optimization |
| `data/` | Datasets and workload definitions |
| `scripts/` | Helper scripts for building and running |

**Sources**: Repository root directory structure

### File Naming Conventions

SpAtten follows consistent naming patterns:

**Hardware Files (Scala)**:
- Component definitions: `ComponentName.scala` (PascalCase)
- Test files: `ComponentNameTest.scala`
- Utility collections: `Utils.scala`, `Helpers.scala`

**Software Files (Python)**:
- Modules: `module_name.py` (snake_case)
- Scripts: `run_*.py` or `generate_*.py`

**Configuration Files**:
- Build: `build.sbt`, `setup.py`, `Makefile`
- Simulation: `ramulator_config.yaml`
- Data: `workload_*.csv`, `*.jsonl`

### Component Dependency Graph

Understanding component dependencies helps identify which files need modification when changing interfaces:

```mermaid
graph LR
    CONFIG["SpAttenConfig"]
    CONTROLLER["SpAttenController"]
    
    TOPK["TopK"]
    QUICKSELECT["QuickSelect"]
    PREFIXSUM["PrefixSum"]
    ZEROELIM["ZeroEliminator"]
    
    MATFETCH["MatrixFetcher"]
    AXILOADER["AXIDataLoader"]
    
    DOTPROD["DotProduct"]
    MULTVAL["MultiplyValue"]
    BMR["BMR"]
    BROADCAST["Broadcast"]
    ALUARRAY["ALUArray"]
    REDTREE["ReductionTree"]
    
    BUFMGR["BufferManager"]
    BUFFER["Buffer"]
    MULTIBANKRAM["MultiBankRAM"]
    
    CONFIG --> CONTROLLER
    
    CONTROLLER --> TOPK
    CONTROLLER --> MATFETCH
    CONTROLLER --> DOTPROD
    CONTROLLER --> MULTVAL
    CONTROLLER --> BUFMGR
    CONTROLLER --> BUFFER
    
    TOPK --> QUICKSELECT
    TOPK --> PREFIXSUM
    TOPK --> ZEROELIM
    
    MATFETCH --> AXILOADER
    
    DOTPROD --> BMR
    MULTVAL --> BMR
    BMR --> BROADCAST
    BMR --> ALUARRAY
    BMR --> REDTREE
    
    BUFMGR --> BUFFER
    BUFFER --> MULTIBANKRAM
```

**Dependency Rules**:
- Low-level utilities (BMR, MultiBankRAM) have no dependencies on other SpAtten components
- Mid-level components (TopK, MatrixFetcher) depend only on utilities
- SpAttenController depends on all components but no component depends on it
- Configuration flows top-down via implicit parameters

**Sources**: Inferred from import statements across component files

---

## Development Workflow

### Typical Development Cycle

```mermaid
graph LR
    MODIFY["Modify Component<br/>in Scala"]
    UNITTEST["Run Unit Tests<br/>sbt test"]
    COMPILE["Compile to Verilog<br/>sbt compile"]
    INTSIM["Run Integration Sim<br/>run_spatten_hardware.py"]
    DEBUG["Debug with Waveforms<br/>.fst viewer"]
    COMMIT["Commit Changes"]
    
    MODIFY --> UNITTEST
    UNITTEST -->|Tests Pass| COMPILE
    UNITTEST -->|Tests Fail| MODIFY
    COMPILE --> INTSIM
    INTSIM -->|Issues Found| DEBUG
    DEBUG --> MODIFY
    INTSIM -->|Success| COMMIT
```

**Recommended Steps**:

1. **Modify code**: Edit component in `src/main/scala/spatten/`

2. **Unit test**: Run component-specific tests with `sbt "testOnly *ComponentTest"`
   - Fast feedback loop
   - Isolates component behavior

3. **Compile check**: Run `sbt compile` to verify Scala compilation
   - Catches syntax/type errors
   - Faster than full simulation

4. **Integration test**: Run full pipeline simulation
   ```bash
   python scripts/run_spatten_hardware.py \
     --csv data/workload.csv \
     --config custom_config.yaml
   ```

5. **Debug issues**: If simulation fails or produces incorrect results:
   - Enable waveform generation in SimConfig
   - Open `.fst` file in GTKWave or similar viewer
   - Trace signal values through pipeline stages

6. **Performance validation**: Check `summary.txt` and `sram-stats.txt`
   - Verify throughput and latency metrics
   - Ensure buffer utilization is reasonable

7. **Commit**: Once tests pass and results are validated

**Sources**: Development practice inferred from test infrastructure

### Common Development Tasks

**Task: Change a configuration parameter**

1. Modify parameter in `SpAttenConfig` definition
2. Update dependent component logic if parameter affects behavior
3. Recompile: `sbt compile`
4. Run tests to verify backward compatibility

**Task: Add a new pipeline stage**

1. Create new component file (see Component Structure Template)
2. Write unit test in `src/test/scala/spatten/`
3. Add instantiation in `SpAttenController`
4. Connect input/output streams
5. Update FSM if stage introduces new states
6. Run integration simulation

**Task: Optimize an existing component**

1. Profile current performance using `sram-stats.txt` and `summary.txt`
2. Identify bottleneck (memory bandwidth, computation latency, etc.)
3. Modify component implementation
4. Run regression tests to ensure correctness
5. Compare performance metrics before/after

**Task: Debug a simulation failure**

1. Enable waveform: Set `withWave` in SimConfig
2. Run simulation to generate `.fst` file
3. Open waveform viewer
4. Search for component name to find signals
5. Trace backward from incorrect output to find error source
6. Add assertions or debug prints if needed

**Sources**: Common practices in hardware development

### Debugging Tips

**Enable Verbose Output**:
- Add `.report(SimSpinalConfig)` to SpinalHDL compilation
- Use `println()` in Scala simulation code (appears in Java console)
- Instrument components with debug signals visible in waveforms

**Common Issues**:

| Symptom | Likely Cause | Solution |
|---------|--------------|----------|
| Deadlock (simulation hangs) | Stream handshaking error | Check `ready`/`valid` connections; ensure no circular dependencies |
| Incorrect output | Logic error or timing | Use waveforms to trace data through pipeline |
| Compilation error | Type mismatch or import issue | Check implicit parameter passing; verify imports |
| Simulation crash | Out-of-bounds access | Add bounds checking; verify buffer sizes |
| Low throughput | Pipeline stalls or buffer full | Check buffer sizes; verify backpressure handling |

**Waveform Analysis**:
- Focus on `valid` and `ready` signals to understand pipeline flow
- Look for `fire` signals (valid && ready) to confirm transfers
- Check FSM states to verify control flow
- Examine buffer allocation/deallocation to detect memory leaks

**Sources**: Debugging practices from simulation infrastructure

---

## Contributing Guidelines

### Code Style

**Scala Style**:
- Use 4-space indentation
- PascalCase for class names, camelCase for variables/methods
- Prefer `val` over `var` for immutability
- Use meaningful names that reflect hardware function

**Python Style**:
- Follow PEP 8 guidelines
- Use type hints for function signatures
- Document functions with docstrings

### Documentation

When adding components, include:
- Inline comments for complex logic
- Scaladoc/docstrings for public interfaces
- ASCII art diagrams for complex FSMs or dataflow
- Update relevant wiki pages

### Version Control

**Commit Message Format**:
```
[Component] Brief description

Detailed explanation of changes:
- What was changed
- Why it was changed
- Impact on other components
```

**Example**:
```
[TopK] Optimize QuickSelect partition algorithm

- Reduce comparison count by using median-of-three pivot
- Add early exit for small arrays
- Improves TopK latency by 15% on average workloads
```

**Sources**: Standard software engineering practices

---

This guide provides the foundation for extending SpAtten. For specific implementation details, refer to existing components as examples and consult the [Hardware Architecture](#4) section for component-level documentation. For questions about simulation setup, see [Simulation and Testing](#5).

---


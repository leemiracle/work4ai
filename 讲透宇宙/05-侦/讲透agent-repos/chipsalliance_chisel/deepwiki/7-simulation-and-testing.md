<!-- source: DeepWiki mcp.deepwiki.com · repo chipsalliance/chisel · page 7 Simulation and Testing · fetched 2026-11-19 -->

# Simulation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/chisel3/simulator/ControlAPI.scala](src/main/scala/chisel3/simulator/ControlAPI.scala)
- [src/main/scala/chisel3/simulator/EphemeralSimulator.scala](src/main/scala/chisel3/simulator/EphemeralSimulator.scala)
- [src/main/scala/chisel3/simulator/PeekPokeAPI.scala](src/main/scala/chisel3/simulator/PeekPokeAPI.scala)
- [src/main/scala/chisel3/simulator/Simulator.scala](src/main/scala/chisel3/simulator/Simulator.scala)
- [src/main/scala/chisel3/simulator/SimulatorAPI.scala](src/main/scala/chisel3/simulator/SimulatorAPI.scala)
- [src/main/scala/chisel3/simulator/package.scala](src/main/scala/chisel3/simulator/package.scala)
- [src/main/scala/chisel3/simulator/scalatest/package.scala](src/main/scala/chisel3/simulator/scalatest/package.scala)
- [src/test/resources/chisel3/simulator/Baz.sv](src/test/resources/chisel3/simulator/Baz.sv)
- [src/test/resources/chisel3/simulator/Qux.sv](src/test/resources/chisel3/simulator/Qux.sv)
- [src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala](src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala)
- [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala](src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala)
- [src/test/scala-2/chiselTests/testing/scalatest/HasConfigMapSpec.scala](src/test/scala-2/chiselTests/testing/scalatest/HasConfigMapSpec.scala)

</details>



This section covers Chisel's simulation and testing infrastructure, which enables users to verify hardware designs by running behavioral simulations. The simulation system compiles Chisel designs to SystemVerilog and executes them using industry-standard simulators like Verilator or VCS, providing APIs to interact with signals during simulation.

For detailed information on specific subsystems, see:
- [Simulation Framework](#7.1) - APIs for controlling simulations and interacting with signals
- [Simulation Backends](#7.2) - Backend simulator integration and workspace management  
- [Testing Utilities](#7.3) - ScalaTest integration and testing best practices

For information on the earlier stages of the compilation pipeline that produce the SystemVerilog used by simulation, see [Compilation Pipeline](#6).

## Overview

Chisel's simulation system bridges hardware description and behavioral verification by:

1. **Elaborating** Chisel modules into an internal representation
2. **Generating** SystemVerilog using CIRCT/firtool
3. **Compiling** SystemVerilog with a simulator backend (Verilator or VCS)
4. **Executing** the compiled simulation with user-provided stimulus
5. **Interacting** with the design through peek/poke and control APIs

The system is designed around pluggable simulator backends and provides both low-level control (direct port access) and high-level convenience (peek/poke on Chisel types).

```mermaid
graph TB
    subgraph "User Code"
        TestCode["Test Code<br/>(ScalaTest spec)"]
        DUT["Chisel Module<br/>(hardware design)"]
    end
    
    subgraph "Simulation APIs"
        ChiselSim["ChiselSim trait<br/>(combines all APIs)"]
        SimAPI["SimulatorAPI<br/>simulate(), simulateRaw()"]
        PeekPokeAPI["PeekPokeAPI<br/>peek(), poke(), expect()"]
        ControlAPI["ControlAPI<br/>enableWaves()"]
    end
    
    subgraph "Simulation Core"
        Simulator["Simulator[T] trait<br/>(backend wrapper)"]
        Workspace["Workspace<br/>(file management)"]
        ElaboratedModule["ElaboratedModule[T]<br/>(elaborated design + ports)"]
        SimulatedModule["SimulatedModule[T]<br/>(runtime controller)"]
    end
    
    subgraph "Backend"
        Backend["Backend trait<br/>(pluggable simulator)"]
        Verilator["verilator.Backend"]
        VCS["vcs.Backend"]
    end
    
    subgraph "Artifacts"
        SV["SystemVerilog .sv"]
        Testbench["testbench.sv<br/>(generated wrapper)"]
        Binary["Simulation executable"]
    end
    
    TestCode --> ChiselSim
    ChiselSim --> SimAPI
    ChiselSim --> PeekPokeAPI
    ChiselSim --> ControlAPI
    
    SimAPI --> Simulator
    Simulator --> Workspace
    Simulator --> Backend
    
    DUT --> Workspace
    Workspace --> ElaboratedModule
    Workspace --> SV
    Workspace --> Testbench
    
    Backend --> Verilator
    Backend --> VCS
    Backend --> Binary
    
    Binary --> SimulatedModule
    ElaboratedModule --> SimulatedModule
    
    PeekPokeAPI --> SimulatedModule
    ControlAPI --> SimulatedModule
    
    style ChiselSim fill:#f9f9f9
    style Simulator fill:#f9f9f9
    style SimulatedModule fill:#f9f9f9
```

**Simulation System Architecture**

Sources: [src/main/scala/chisel3/simulator/Simulator.scala:1-361](), [src/main/scala/chisel3/simulator/package.scala:1-288](), [src/main/scala/chisel3/simulator/SimulatorAPI.scala:1-158]()

## Core Components

### ChiselSim Trait

The `ChiselSim` trait is the primary user-facing interface that combines three API traits:

| API Trait | Purpose | Key Methods |
|-----------|---------|-------------|
| `SimulatorAPI` | Lifecycle management | `simulate()`, `simulateRaw()`, `simulateTests()` |
| `PeekPokeAPI` | Signal interaction | `peek()`, `poke()`, `expect()` |
| `ControlAPI` | Simulation control | `enableWaves()`, `disableWaves()` |

Users typically extend `ChiselSim` in their test classes to gain access to all simulation functionality. The ScalaTest-integrated version (`chisel3.simulator.scalatest.ChiselSim`) adds test framework integration.

Sources: [src/main/scala/chisel3/simulator/package.scala:28-28](), [src/main/scala/chisel3/simulator/scalatest/package.scala:25-34]()

### Module Lifecycle

```mermaid
graph LR
    subgraph "Elaboration Phase"
        ChiselModule["T extends Module"]
        Builder["Builder.build()"]
        Circuit["Circuit + IR"]
        FIRRTL["FIRRTL generation"]
        Firtool["firtool compilation"]
        SV["SystemVerilog files"]
    end
    
    subgraph "Workspace Management"
        Workspace["Workspace<br/>generateWorkspaceSources()"]
        Ports["getModuleInfoPorts()"]
        ModuleInfo["ModuleInfo<br/>(port metadata)"]
    end
    
    subgraph "Simulation Phase"
        ElabMod["ElaboratedModule[T]<br/>(wrapped: T, ports, layers)"]
        Backend["Backend.compile()"]
        Simulation["Simulation executable"]
        Controller["Simulation.Controller<br/>(DPI-C bridge)"]
        SimMod["SimulatedModule[T]<br/>(runtime access)"]
    end
    
    ChiselModule --> Builder
    Builder --> Circuit
    Circuit --> FIRRTL
    FIRRTL --> Firtool
    Firtool --> SV
    
    SV --> Workspace
    ChiselModule --> Workspace
    Workspace --> Ports
    Ports --> ModuleInfo
    
    Workspace --> ElabMod
    ModuleInfo --> ElabMod
    
    ElabMod --> Backend
    Backend --> Simulation
    Simulation --> Controller
    ElabMod --> SimMod
    Controller --> SimMod
    
    style ElabMod fill:#f9f9f9
    style SimMod fill:#f9f9f9
```

**Module Transformation from Elaboration to Simulation**

The key wrapper types are:

- **`ElaboratedModule[T]`**: Contains the original Chisel module (`wrapped: T`), extracted port mappings (`ports: Seq[(Data, ModuleInfo.Port)]`), and layer information. Created during workspace setup.

- **`SimulatedModule[T]`**: Wraps an `ElaboratedModule[T]` with a `Simulation.Controller`, providing runtime access to ports and control functions. Used during simulation execution.

Sources: [src/main/scala/chisel3/simulator/package.scala:33-51](), [src/main/scala/chisel3/simulator/package.scala:131-162]()

### Simulator Trait

The `Simulator[T <: Backend]` trait is the core abstraction that manages the simulation lifecycle:

```mermaid
graph TB
    subgraph "Simulator Trait Contract"
        Methods["simulate[Module, Result]<br/>• module: => T<br/>• chiselOpts: Array[String]<br/>• firtoolOpts: Array[String]<br/>• settings: Settings[T]<br/>• body: SimulatedModule[T] => Result"]
        Backend["backend: T<br/>(pluggable simulator)"]
        Config["Configuration<br/>• tag: String<br/>• workspacePath: String<br/>• commonCompilationSettings<br/>• backendSpecificSettings"]
    end
    
    subgraph "Workflow"
        W1["1. Create Workspace"]
        W2["2. Elaborate module"]
        W3["3. Generate SystemVerilog"]
        W4["4. Compile with backend"]
        W5["5. Execute simulation body"]
        W6["6. Post-process logs"]
    end
    
    Methods --> W1
    Backend --> W4
    Config --> W1
    
    W1 --> W2
    W2 --> W3
    W3 --> W4
    W4 --> W5
    W5 --> W6
    
    style Methods fill:#f9f9f9
```

**Simulator Trait Workflow**

Concrete implementations provide the backend instance and configuration. Example from tests:

```scala
class VerilatorSimulator(val workspacePath: String) extends Simulator[verilator.Backend] {
  val backend = verilator.Backend.initializeFromProcessEnvironment()
  val tag = "verilator"
  val commonCompilationSettings = CommonCompilationSettings()
  val backendSpecificCompilationSettings = verilator.Backend.CompilationSettings.default
}
```

Sources: [src/main/scala/chisel3/simulator/Simulator.scala:94-361](), [src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala:11-16]()

### Workspace Management

The `Workspace` class handles file organization and artifact generation. Key responsibilities:

| Method | Purpose |
|--------|---------|
| `elaborateGeneratedModule()` | Elaborates a Chisel module and extracts port information |
| `generateWorkspaceSources()` | Invokes ChiselStage to produce SystemVerilog files |
| `getModuleInfoPorts()` | Recursively flattens aggregate ports into leaf elements |
| `generateAdditionalSources()` | Creates testbench wrapper with DPI-C interface |
| `compile()` | Invokes backend to compile SystemVerilog to executable |

The workspace uses a defined directory structure:

```
workspacePath/
├── primary-sources/      # Generated SystemVerilog from firtool
├── generated-sources/    # testbench.sv wrapper
├── support-artifacts/    # Intermediate build files
└── workdir-{tag}/        # Backend-specific build directory
    ├── Makefile
    ├── simulation-log.txt
    └── simulation executable
```

Sources: [src/main/scala/chisel3/simulator/package.scala:130-286]()

## Simulation Workflow

### Basic Simulation

The most common simulation pattern uses `simulate()` with a `Module` (includes implicit clock/reset):

```scala
simulate(new MyModule) { dut =>
  // Implicit reset procedure runs first
  dut.io.input.poke(42.U)
  dut.clock.step()
  dut.io.output.expect(84.U)
}
```

This internally:
1. Calls `simulateRaw()` with the module
2. Applies `ResetProcedure.module()` to properly initialize reset
3. Executes the user stimulus
4. Completes in-flight commands and checks for assertion failures

Sources: [src/main/scala/chisel3/simulator/SimulatorAPI.scala:81-104](), [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:23-47]()

### Raw Simulation

For `RawModule` designs without implicit clock/reset, use `simulateRaw()`:

```scala
simulateRaw(new MyRawModule) { dut =>
  // No reset procedure - user has full control
  dut.io.input.poke(42.U)
  // Must manually control clocks if present
}
```

This provides direct access without any initialization, useful for designs with custom clock/reset schemes or asynchronous logic.

Sources: [src/main/scala/chisel3/simulator/SimulatorAPI.scala:34-60]()

### Peek/Poke API

The peek/poke API provides high-level interaction with Chisel types:

```mermaid
graph TB
    subgraph "Type Support"
        Element["Element Types<br/>UInt, SInt, Bool, Reset, EnumType"]
        Aggregate["Aggregate Types<br/>Bundle (Record), Vec"]
    end
    
    subgraph "Operations"
        Peek["peek(): T<br/>• Returns literal value<br/>• Triggers evaluation if needed"]
        Poke["poke(literal: T): Unit<br/>• Sets port value<br/>• Requires literal argument"]
        Expect["expect(expected: T): Unit<br/>• Compares current value<br/>• Throws on mismatch"]
        ExpectPartial["expectPartial(expected: T): Unit<br/>• Skips DontCare elements<br/>• For aggregates only"]
    end
    
    subgraph "Internal Mechanism"
        SimPort["Simulation.Port<br/>(svsim port handle)"]
        DPIC["DPI-C calls<br/>(C++ ↔ SystemVerilog)"]
        Testbench["testbench.sv<br/>(generated wrapper)"]
    end
    
    Element --> Peek
    Aggregate --> Peek
    Element --> Poke
    Aggregate --> Poke
    Element --> Expect
    Aggregate --> Expect
    Aggregate --> ExpectPartial
    
    Peek --> SimPort
    Poke --> SimPort
    Expect --> SimPort
    
    SimPort --> DPIC
    DPIC --> Testbench
    
    style Peek fill:#f9f9f9
    style Poke fill:#f9f9f9
    style Expect fill:#f9f9f9
```

**Peek/Poke API Architecture**

Key features:
- Implicit conversions enable `dut.io.port.poke(value)` syntax
- Supports all Chisel types including `Record`, `Vec`, `EnumType`
- `expectPartial()` allows testing with `DontCare` placeholders in aggregates
- Automatic evaluation between poke and peek operations
- Detailed error messages with source location for failures

Sources: [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:1-573]()

### Settings and Configuration

The `Settings[T]` class configures simulation behavior:

| Setting | Purpose | Example |
|---------|---------|---------|
| `verilogLayers` | Control which layers to compile | `LayerControl.DisableAll` |
| `preprocessorDefines` | SystemVerilog macros | `ASSERT_VERBOSE_COND=signal` |
| `plusArgs` | Simulator plusargs | `PlusArg("value", Some("42"))` |
| `randomization` | Initial register/memory values | `Randomization.random` |
| `enableWavesAtTimeZero` | Waveform capture from start | `true` |

Example usage:

```scala
simulate(
  new MyModule,
  settings = Settings.default[MyModule].copy(
    enableWavesAtTimeZero = true,
    randomization = Randomization.uninitialized
  )
) { dut => ... }
```

Sources: [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:118-147](), [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:364-426]()

## Advanced Features

### Clock Control

The `TestableClock` implicit class extends clock manipulation:

```scala
// Step N cycles with specified period (in timesteps)
dut.clock.step(cycles = 10, period = 10)

// Step until sentinel condition
dut.clock.stepUntil(
  sentinelPort = dut.io.done,
  sentinelValue = 1,
  maxCycles = 100,
  period = 10
)
```

The `period` parameter specifies the total clock period in simulation timesteps, with half-period high and half-period low phases.

Sources: [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:286-328]()

### Waveform Dumping

Waveforms require two steps:

1. **Compilation**: Configure backend with trace support
```scala
implicit val simulator = HasSimulator.simulators.verilator(
  verilatorSettings = verilator.Backend.CompilationSettings.default
    .withTraceStyle(Some(TraceStyle(TraceKind.Vcd, ...)))
)
```

2. **Runtime**: Enable tracing during simulation
```scala
simulate(new MyModule) { dut =>
  enableWaves()  // From ControlAPI
  dut.clock.step(10)
}
```

Or enable from time zero via settings:
```scala
simulate(
  new MyModule,
  settings = Settings.default.copy(enableWavesAtTimeZero = true)
) { dut => ... }
```

Sources: [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:246-313](), [src/main/scala/chisel3/simulator/ControlAPI.scala:1-38]()

### Assertion Handling

The simulator automatically detects and reports assertion failures:

1. **Simulation execution** logs to `simulation-log.txt`
2. **Post-processing** scans for backend-specific assertion patterns (via `backend.assertionFailed` regex)
3. **Exception** thrown if assertions found, with extracted failure messages

This works for:
- `chisel3.assert()` statements
- `ltl.AssertProperty()` temporal assertions
- SystemVerilog assertions in external modules

Sources: [src/main/scala/chisel3/simulator/Simulator.scala:109-133](), [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:68-116]()

### External Module Integration

Chisel supports including external SystemVerilog through multiple mechanisms:

| Method | API | Usage |
|--------|-----|-------|
| Inline | `setInline(filename, content)` | Small snippets |
| Resource | `addResource(path)` | Files in resources directory |
| Path | `addPath(path)` | Absolute or relative file paths |

Example:
```scala
class ExternalModule extends ExtModule {
  val a = IO(Output(Bool()))
  setInline("ExternalModule.sv", """
    |module ExternalModule(output a);
    |  assign a = 1'b1;
    |endmodule
  """.stripMargin)
}
```

The workspace automatically includes these files in the compilation.

Sources: [src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala:100-140]()

### Layer-Based Verification

Chisel's layer system allows conditional compilation of debug/verification logic:

```scala
object DebugLayer extends Layer(LayerConfig.Extract())

class MyModule extends Module {
  block(DebugLayer) {
    chisel3.assert(condition, "debug assertion")
  }
}

// Disable layer to avoid compilation issues
simulate(
  new MyModule,
  settings = Settings.default.copy(
    verilogLayers = LayerControl.Disable(DebugLayer)
  )
) { dut => ... }
```

This is useful when verification constructs are unsupported by the backend (e.g., SVA temporal operators in Verilator).

Sources: [src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala:298-335]()

## Type Classes and Implicits

The simulation system uses several implicit type classes for configuration and dependency injection:

| Type Class | Purpose |
|------------|---------|
| `HasSimulator` | Provides simulator instance (Verilator, VCS, or custom) |
| `HasTestingDirectory` | Configures output directory for artifacts |
| `ChiselOptionsModifications` | Modifies Chisel elaboration options |
| `FirtoolOptionsModifications` | Modifies firtool compilation options |
| `CommonSettingsModifications` | Modifies shared compilation settings |
| `BackendSettingsModifications` | Modifies backend-specific settings |

These enable customization without modifying method signatures. Example:

```scala
// Override simulator selection
implicit val customSimulator = HasSimulator.simulators.verilator(...)

// Override output directory
implicit val customDir = HasTestingDirectory.custom(Paths.get("/tmp/tests"))

simulate(new MyModule) { dut => ... }
// Uses implicit type class instances
```

Sources: [src/main/scala/chisel3/simulator/SimulatorAPI.scala:34-104](), [src/main/scala/chisel3/simulator/Simulator.scala:150-171]()

## Error Handling

### Exception Hierarchy

```mermaid
graph TB
    RuntimeException["RuntimeException"]
    
    PeekPokeException["PeekPokeApiException<br/>(NoStackTrace)"]
    SimException["Simulator Exceptions<br/>(NoStackTrace)"]
    
    FailedExpectation["FailedExpectationException[T]<br/>• observed: T<br/>• expected: T"]
    Uninitialized["UninitializedElementException<br/>• DontCare in expected value"]
    
    AssertionFailed["AssertionFailed<br/>• simulatorOutput: String"]
    Timeout["Timeout<br/>• timesteps: BigInt"]
    TestFailed["TestFailed<br/>• signaled failure"]
    TestsFailed["TestsFailed<br/>• results: Seq[SimulatedTest]"]
    
    RuntimeException --> PeekPokeException
    RuntimeException --> SimException
    
    PeekPokeException --> FailedExpectation
    PeekPokeException --> Uninitialized
    
    SimException --> AssertionFailed
    SimException --> Timeout
    SimException --> TestFailed
    SimException --> TestsFailed
    
    style FailedExpectation fill:#f9f9f9
    style AssertionFailed fill:#f9f9f9
```

**Simulation Exception Hierarchy**

All simulation exceptions include:
- Dramatic formatted messages with headers
- Source location information (file, line, column)
- Contextual code snippets showing the failure point
- `NoStackTrace` to reduce noise in test output

Sources: [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:75-133](), [src/main/scala/chisel3/simulator/Simulator.scala:34-73]()

### Error Messages

Error messages are designed for clarity:

```
Failed Expectation
---
Observed value: '12'
Expected value: '5'
Expectation failed: observed value 12.U(4.W) != 5.U(3.W)
 @[SimulatorSpec.scala:88:18]
---

        gcd.io.result.expect(5)
                      ^
```

Sources: [src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala:74-98]()

## Integration with ScalaTest

The `chisel3.simulator.scalatest.ChiselSim` trait combines simulation APIs with ScalaTest features:

```scala
import chisel3.simulator.scalatest.ChiselSim
import org.scalatest.funspec.AnyFunSpec

class MySpec extends AnyFunSpec with ChiselSim {
  describe("MyModule") {
    it("should compute correctly") {
      simulate(new MyModule) { dut =>
        dut.io.input.poke(42.U)
        dut.clock.step()
        dut.io.output.expect(84.U)
      }
    }
  }
}
```

This integration provides:
- Automatic test directory management based on test name
- Configuration via command-line options (see `HasCliOptions`)
- Test isolation with separate workspaces per test

Sources: [src/main/scala/chisel3/simulator/scalatest/package.scala:10-36](), [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:19-608]()

## Ephemeral Simulations

For quick, throwaway simulations, use `EphemeralSimulator`:

```scala
import chisel3.simulator.EphemeralSimulator._

simulate(new MyModule) { dut =>
  dut.io.input.poke(42.U)
  // Artifacts automatically deleted on JVM exit
}
```

This is useful for REPL experimentation or simple verification scripts where artifact management is unimportant.

Sources: [src/main/scala/chisel3/simulator/EphemeralSimulator.scala:1-35]()

---


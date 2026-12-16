<!-- source: DeepWiki mcp.deepwiki.com · repo HyperDbg/HyperDbg · page 9 Hardware Debugger (hwdbg) · fetched 2026-11-16 -->

# Hardware Debugger (hwdbg)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwdbg/sim/hwdbg/DebuggerModuleTestingBRAM/bram_instance_info.txt](hwdbg/sim/hwdbg/DebuggerModuleTestingBRAM/bram_instance_info.txt)
- [hwdbg/sim/hwdbg/DebuggerModuleTestingBRAM/script_buffer_response.txt](hwdbg/sim/hwdbg/DebuggerModuleTestingBRAM/script_buffer_response.txt)
- [hwdbg/sim/hwdbg/DebuggerModuleTestingBRAM/test_DebuggerModuleTestingBRAM.py](hwdbg/sim/hwdbg/DebuggerModuleTestingBRAM/test_DebuggerModuleTestingBRAM.py)
- [hwdbg/src/main/scala/hwdbg/communication/interpreter.scala](hwdbg/src/main/scala/hwdbg/communication/interpreter.scala)
- [hwdbg/src/main/scala/hwdbg/communication/interpreter/instance_info.scala](hwdbg/src/main/scala/hwdbg/communication/interpreter/instance_info.scala)
- [hwdbg/src/main/scala/hwdbg/communication/interpreter/script_buffer_handler.scala](hwdbg/src/main/scala/hwdbg/communication/interpreter/script_buffer_handler.scala)
- [hwdbg/src/main/scala/hwdbg/configs/configs.scala](hwdbg/src/main/scala/hwdbg/configs/configs.scala)
- [hwdbg/src/main/scala/hwdbg/configs/test_configs.scala](hwdbg/src/main/scala/hwdbg/configs/test_configs.scala)
- [hwdbg/src/main/scala/hwdbg/main.scala](hwdbg/src/main/scala/hwdbg/main.scala)
- [hwdbg/src/main/scala/hwdbg/script/eval.scala](hwdbg/src/main/scala/hwdbg/script/eval.scala)
- [hwdbg/src/main/scala/hwdbg/script/exec.scala](hwdbg/src/main/scala/hwdbg/script/exec.scala)
- [hwdbg/src/main/scala/hwdbg/script/get_value.scala](hwdbg/src/main/scala/hwdbg/script/get_value.scala)
- [hwdbg/src/main/scala/hwdbg/script/set_value.scala](hwdbg/src/main/scala/hwdbg/script/set_value.scala)
- [hwdbg/src/main/scala/hwdbg/types/stage.scala](hwdbg/src/main/scala/hwdbg/types/stage.scala)
- [hwdbg/src/main/scala/top.scala](hwdbg/src/main/scala/top.scala)
- [hwdbg/src/main/scala/top_test.scala](hwdbg/src/main/scala/top_test.scala)
- [hwdbg/src/test/bram/instance_info.hex.txt](hwdbg/src/test/bram/instance_info.hex.txt)
- [hwdbg/src/test/bram/script_buffer.hex.txt](hwdbg/src/test/bram/script_buffer.hex.txt)

</details>



The hardware debugger (hwdbg) is an FPGA-based debugging system that provides ultra-low latency debugging capabilities for embedded systems and hardware validation. Implemented in Chisel HDL, hwdbg executes HyperDbg scripts directly in hardware, manipulating physical pins and ports in real-time without software overhead.

This page provides an overview of hwdbg's architecture, core components, and integration with HyperDbg. For detailed information on specific subsystems, see:
- **FPGA Architecture and Implementation**: [9.1](#9.1)
- **BRAM Communication Protocol**: [9.2](#9.2)
- **Hardware Script Execution**: [9.3](#9.3)

## System Architecture

hwdbg operates as an independent FPGA module that receives compiled scripts from the host HyperDbg system via Block RAM (BRAM), executes them in hardware, and returns results. The system consists of three primary layers: communication, interpretation, and execution.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "Host System (HyperDbg)"
        HostCLI["hyperdbg-cli<br/>Command Interface"]
        ScriptCompiler["Script Engine<br/>Compilation to SYMBOL_BUFFER"]
        HwdbgCommands["hwdbg Commands<br/>Configuration"]
    end
    
    subgraph "BRAM Interface"
        PSToPL["PS to PL Memory<br/>debuggerAreaOffset = 0x0"]
        PLToPS["PL to PS Memory<br/>debuggeeAreaOffset = 0x400"]
    end
    
    subgraph "FPGA hwdbg Modules"
        DebuggerModule["class DebuggerModule<br/>Top-Level Module"]
        DebuggerMain["class DebuggerMain<br/>Core Orchestrator"]
        SendReceiveSynchronizer["SendReceiveSynchronizer<br/>BRAM Read/Write State Machine"]
        DebuggerPacketInterpreter["class DebuggerPacketInterpreter<br/>Command Dispatch"]
        ScriptExecutionEngine["class ScriptExecutionEngine<br/>Stage Pipeline"]
        ScriptEngineEval["class ScriptEngineEval<br/>Operator Execution"]
    end
    
    subgraph "Hardware I/O"
        InputPins["io.inputPin<br/>Vec(numberOfPins, UInt(1.W))"]
        OutputPins["io.outputPin<br/>Vec(numberOfPins, UInt(1.W))"]
        Interrupts["io.psOutInterrupt: Bool<br/>PL to PS Signal"]
    end
    
    HostCLI --> ScriptCompiler
    HostCLI --> HwdbgCommands
    ScriptCompiler --> PSToPL
    HwdbgCommands --> PSToPL
    
    PSToPL --> SendReceiveSynchronizer
    SendReceiveSynchronizer --> PLToPS
    
    DebuggerModule --> DebuggerMain
    SendReceiveSynchronizer --> DebuggerPacketInterpreter
    DebuggerPacketInterpreter --> ScriptExecutionEngine
    ScriptExecutionEngine --> ScriptEngineEval
    
    DebuggerMain --> InputPins
    DebuggerMain --> OutputPins
    DebuggerMain --> Interrupts
    
    ScriptEngineEval -.-> OutputPins
    InputPins -.-> ScriptEngineEval
```

**Sources:** [hwdbg/src/main/scala/top.scala:24-103](), [hwdbg/src/main/scala/hwdbg/main.scala:28-245]()

### Core Module Structure

The `DebuggerMain` module serves as the central orchestrator, instantiating and connecting three primary subsystems:

| Module | Location | Purpose |
|--------|----------|---------|
| `DebuggerPacketInterpreter` | [hwdbg/src/main/scala/hwdbg/communication/interpreter.scala:32-418]() | Parses incoming packets and dispatches actions |
| `ScriptExecutionEngine` | [hwdbg/src/main/scala/hwdbg/script/exec.scala:30-330]() | Manages multi-stage script pipeline |
| `SendReceiveSynchronizer` | Communication module | Handles BRAM read/write synchronization |

**Sources:** [hwdbg/src/main/scala/hwdbg/main.scala:144-244]()

## Component Details

### DebuggerMain Module

The `DebuggerMain` class is the top-level hardware module that integrates all hwdbg functionality. It manages hardware I/O pins, BRAM communication, and coordinates between the interpreter and script execution subsystems.

```mermaid
graph LR
    subgraph "DebuggerMain I/O Bundle"
        EN["io.en<br/>Chip Enable"]
        InputPin["io.inputPin<br/>Vec(numberOfPins)"]
        OutputPin["io.outputPin<br/>Vec(numberOfPins)"]
        PLInSignal["io.plInSignal<br/>PS to PL Signal"]
        PSOutInterrupt["io.psOutInterrupt<br/>PL to PS Interrupt"]
        RdWrAddr["io.rdWrAddr<br/>BRAM Address"]
        RdData["io.rdData<br/>BRAM Read Data"]
        WrEna["io.wrEna<br/>BRAM Write Enable"]
        WrData["io.wrData<br/>BRAM Write Data"]
    end
    
    subgraph "Internal Wiring"
        RequestedAction["requestedActionOfThePacketOutput"]
        DataValid["dataValidOutput"]
        ReceivingData["receivingData"]
    end
    
    subgraph "Module Instantiation"
        InterpreterInst["DebuggerPacketInterpreter<br/>Instantiated via apply()"]
        ScriptEngineInst["ScriptExecutionEngine<br/>Instantiated via apply()"]
        SyncInst["SendReceiveSynchronizer<br/>Instantiated via apply()"]
    end
    
    EN --> InterpreterInst
    EN --> ScriptEngineInst
    EN --> SyncInst
    
    PLInSignal --> SyncInst
    RdData --> SyncInst
    SyncInst --> RequestedAction
    SyncInst --> DataValid
    SyncInst --> ReceivingData
    
    RequestedAction --> InterpreterInst
    DataValid --> InterpreterInst
    ReceivingData --> InterpreterInst
    
    InterpreterInst --> ScriptEngineInst
    InputPin --> ScriptEngineInst
    ScriptEngineInst --> OutputPin
    
    SyncInst --> RdWrAddr
    SyncInst --> WrEna
    SyncInst --> WrData
    SyncInst --> PSOutInterrupt
```

**Configuration Requirements:**

The module enforces several constraints at elaboration time:

1. **Pin/Port Sum Validation**: `portsConfiguration.sum == numberOfPins` [hwdbg/src/main/scala/hwdbg/main.scala:49-52]()
2. **Variable Length**: Script variable length must not exceed BRAM data width [hwdbg/src/main/scala/hwdbg/main.scala:57-60]()
3. **Stage Limits**: Maximum stages must fit within script variable length (< 2^scriptVariableLength) [hwdbg/src/main/scala/hwdbg/main.scala:68-71]()
4. **SET Operator Limit**: Only 1 SET operator supported to prevent simultaneous writes [hwdbg/src/main/scala/hwdbg/main.scala:88-91]()

**Sources:** [hwdbg/src/main/scala/hwdbg/main.scala:28-245]()

### Configuration System

The `HwdbgInstanceInformation` case class encapsulates all configuration parameters for a hwdbg instance. This structure is shared between the host HyperDbg system and the FPGA, ensuring version compatibility and capability negotiation.

#### Instance Information Structure

```mermaid
graph TD
    subgraph "HwdbgInstanceInformation"
        Version["version: Int<br/>Encoded as (MAJOR << 16) | (MINOR << 8) | PATCH"]
        MaxStages["maximumNumberOfStages: Int<br/>Script pipeline depth"]
        VarLength["scriptVariableLength: Int<br/>Variable width in bits"]
        LocalVars["numberOfSupportedLocalAndGlobalVariables: Int"]
        TempVars["numberOfSupportedTemporaryVariables: Int"]
        MaxGet["maximumNumberOfSupportedGetScriptOperators: Int"]
        MaxSet["maximumNumberOfSupportedSetScriptOperators: Int"]
        SharedMem["sharedMemorySize: Int<br/>Total BRAM size"]
        DebuggerOffset["debuggerAreaOffset: Int<br/>PS to PL base address"]
        DebuggeeOffset["debuggeeAreaOffset: Int<br/>PL to PS base address"]
        NumPins["numberOfPins: Int"]
        NumPorts["numberOfPorts: Int"]
        Capabilities["scriptCapabilities: Long<br/>Bitmask of supported operations"]
        BramAddrW["bramAddrWidth: Int"]
        BramDataW["bramDataWidth: Int"]
        PortsConfig["portsConfiguration: Array[Int]<br/>Bits per port"]
    end
    
    Version --> Creation["HwdbgInstanceInformation.createInstanceInformation()"]
    MaxStages --> Creation
    VarLength --> Creation
    LocalVars --> Creation
    TempVars --> Creation
    MaxGet --> Creation
    MaxSet --> Creation
    SharedMem --> Creation
    DebuggerOffset --> Creation
    DebuggeeOffset --> Creation
    NumPins --> Creation
    NumPorts --> Creation
    Capabilities --> Creation
    BramAddrW --> Creation
    BramDataW --> Creation
    PortsConfig --> Creation
```

**Default Configuration Values:**

| Parameter | Object | Default | Location |
|-----------|--------|---------|----------|
| `ENABLE_DEBUG` | `DebuggerConfigurations` | true | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:69]() |
| `NUMBER_OF_PINS` | `DebuggerConfigurations` | 32 | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:74]() |
| `PORT_PINS_MAP` | `DebuggerConfigurations` | Array(12, 20) | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:87]() |
| `MAXIMUM_NUMBER_OF_STAGES` | `ScriptEngineConfigurations` | 32 | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:99]() |
| `MAXIMUM_NUMBER_OF_SUPPORTED_GET_SCRIPT_OPERATORS` | `ScriptEngineConfigurations` | 2 | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:104]() |
| `MAXIMUM_NUMBER_OF_SUPPORTED_SET_SCRIPT_OPERATORS` | `ScriptEngineConfigurations` | 1 | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:109]() |
| `SCRIPT_VARIABLE_LENGTH` | `ScriptEngineConfigurations` | 8 | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:114]() |
| `NUMBER_OF_SUPPORTED_LOCAL_AND_GLOBAL_VARIABLES` | `ScriptEngineConfigurations` | 2 | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:119]() |
| `NUMBER_OF_SUPPORTED_TEMPORARY_VARIABLES` | `ScriptEngineConfigurations` | 2 | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:124]() |
| `BLOCK_RAM_ADDR_WIDTH` | `MemoryCommunicationConfigurations` | 13 | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:174]() |
| `BLOCK_RAM_DATA_WIDTH` | `MemoryCommunicationConfigurations` | 32 | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:179]() |
| `ENABLE_BLOCK_RAM_DELAY` | `MemoryCommunicationConfigurations` | true | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:184]() |
| `DEFAULT_CONFIGURATION_INITIALIZED_MEMORY_SIZE` | `MemoryCommunicationConfigurations` | 8192/8 = 1024 bytes | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:189]() |
| `BASE_ADDRESS_OF_PS_TO_PL_COMMUNICATION` | `MemoryCommunicationConfigurations` | 0 | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:194]() |
| `BASE_ADDRESS_OF_PL_TO_PS_COMMUNICATION` | `MemoryCommunicationConfigurations` | 512 (half of memory) | [hwdbg/src/main/scala/hwdbg/configs/configs.scala:199]() |

**Script Capabilities Bitmask:**

The `scriptCapabilities` field is a 64-bit bitmask indicating which script operations are supported in hardware:

```
Bit 0:  assign_local_global_var
Bit 1:  assign_registers
Bit 2:  assign_pseudo_registers
Bit 3:  conditional_statements_and_comparison_operators
Bit 4:  stack_assignments
Bit 5:  func_or
Bit 6:  func_xor
Bit 7:  func_and
Bit 8:  func_asr
Bit 9:  func_asl
Bit 10: func_add
Bit 11: func_sub
Bit 12: func_mul
Bit 13: func_div
Bit 14: func_mod
Bit 15: func_gt
Bit 16: func_lt
Bit 17: func_egt
Bit 18: func_elt
Bit 19: func_equal
Bit 20: func_neq
Bit 21: func_jmp
Bit 22: func_jz
Bit 23: func_jnz
Bit 24: func_mov
Bit 25: func_printf
```

**Sources:** [hwdbg/src/main/scala/hwdbg/configs/configs.scala:208-368](), [hwdbg/src/main/scala/hwdbg/configs/configs.scala:231-294]()

### Packet Interpreter

The `DebuggerPacketInterpreter` module implements a state machine that processes commands from BRAM, dispatches them to appropriate handlers, and generates responses.

#### Interpreter State Machine

```mermaid
stateDiagram-v2
    [*] --> sIdle
    sIdle --> sNewActionReceived: requestedActionOfThePacketInputValid
    
    sNewActionReceived --> sSendResponse: hwdbgActionSendInstanceInfo
    sNewActionReceived --> sNewActionReceived: hwdbgActionConfigureScriptBuffer<br/>(reading buffer)
    sNewActionReceived --> sSendResponse: hwdbgActionConfigureScriptBuffer<br/>(finished)
    sNewActionReceived --> sSendResponse: Invalid action
    
    sSendResponse --> sSendResponse: sendWaitForBuffer == false
    sSendResponse --> sDone: noNewDataSenderModule == true
    
    sDone --> sIdle
```

**Supported Actions:**

| Action ID | Enum | Handler Module | Response |
|-----------|------|----------------|----------|
| 0x1 | `hwdbgActionSendInstanceInfo` | `InterpreterInstanceInfo` | Instance configuration data |
| 0x2 | `hwdbgActionConfigureScriptBuffer` | `InterpreterScriptBufferHandler` | Success or error message |

**Handler Modules:**

1. **InterpreterInstanceInfo** [hwdbg/src/main/scala/hwdbg/communication/interpreter/instance_info.scala:34-462]()
   - Sends 18 fields of `HwdbgInstanceInformation` sequentially
   - Includes version, stage limits, memory layout, capabilities
   - Terminates with port configuration array

2. **InterpreterScriptBufferHandler** [hwdbg/src/main/scala/hwdbg/communication/interpreter/script_buffer_handler.scala:32-301]()
   - Reads script buffer size from BRAM
   - Iterates through symbols (Type, Value pairs)
   - Forwards operators to `ScriptExecutionEngine` via `configureStage` signal
   - Signals completion via `finishedScriptConfiguration`

**Sources:** [hwdbg/src/main/scala/hwdbg/communication/interpreter.scala:32-507]()

## Script Execution Pipeline

The script execution system implements a multi-stage pipeline where each stage can perform a single operation on the pin values. Scripts are loaded into stage registers during configuration, then executed continuously on incoming pin data.

### Stage Structure

Each stage in the pipeline is represented by the `Stage` Bundle class, which contains all data needed for execution:

| Field | Type | Width | Passed to Next Stage? | Purpose |
|-------|------|-------|----------------------|---------|
| `pinValues` | `Vec[UInt]` | `numberOfPins × 1.W` | Yes | Current pin values |
| `stageSymbol` | `HwdbgShortSymbol` | variable | No | Main operator for this stage |
| `getOperatorSymbol` | `Vec[HwdbgShortSymbol]` | `maximumNumberOfSupportedGetScriptOperators` | No | GET operand symbols |
| `setOperatorSymbol` | `Vec[HwdbgShortSymbol]` | `maximumNumberOfSupportedSetScriptOperators` | No | SET operand symbols |
| `targetStage` | `UInt` | `log2Ceil(max stages × operators)` | Yes | Index of next stage to execute |
| `tempVariables` | `Vec[UInt]` | `numberOfSupportedTemporaryVariables × scriptVariableLength.W` | Yes | Temporary variables for conditionals |
| `localGlobalVariables` | `Vec[UInt]` | `numberOfSupportedLocalAndGlobalVariables × scriptVariableLength.W` | Yes | Local/global variables |
| `stageIndex` | `UInt` | `log2Ceil(max stages × operators)` | No | This stage's fixed index |
| `stageEnable` | `Bool` | 1 bit | No | Whether this stage is configured |

The `HwdbgShortSymbol` class contains two fields:
- `Type`: Indicates symbol type (`symbolNumType`, `symbolRegisterType`, `symbolLocalIdType`, etc.)
- `Value`: The value or index associated with the symbol

**Sources:** [hwdbg/src/main/scala/hwdbg/types/stage.scala:24-71]()

### Execution Flow

```mermaid
graph TB
    subgraph "ScriptExecutionEngine"
        ConfigState["Configuration State Machine<br/>sConfigStageSymbol<br/>sConfigGetSymbol<br/>sConfigSetSymbol"]
        StageRegs["stageRegs<br/>Vec(maximumNumberOfStages, Stage)"]
        ConfigValid["stageConfigurationValid<br/>Bool"]
    end
    
    subgraph "Stage Pipeline (i=0 to maximumNumberOfStages)"
        Stage0["Stage 0<br/>Input from io.inputPin"]
        Stage1["Stage 1<br/>Check: stageIndex == targetStage?"]
        StageN["Stage i<br/>Evaluate or Pass-through"]
        StageLast["Stage (max-1)<br/>Output to io.outputPin"]
    end
    
    subgraph "Stage i Processing"
        CheckEnabled["stageEnable && stageIndex == targetStage?"]
        ScriptEngineEvalCall["ScriptEngineEval()<br/>Executes operation"]
        PassThrough["Pass all values<br/>to next stage"]
    end
    
    ConfigState -->|configureStage| StageRegs
    ConfigState -->|finishedScriptConfiguration| ConfigValid
    
    StageRegs --> Stage0
    Stage0 --> Stage1
    Stage1 --> StageN
    StageN --> StageLast
    
    StageN --> CheckEnabled
    CheckEnabled -->|Yes| ScriptEngineEvalCall
    CheckEnabled -->|No| PassThrough
    ScriptEngineEvalCall --> StageN
    PassThrough --> StageN
```

**Configuration Process:**

The `ScriptExecutionEngine` uses a configuration state machine to load script stages:

1. Host sends `hwdbgActionConfigureScriptBuffer` (action ID = 0x2) packet with total symbol count
2. `InterpreterScriptBufferHandler` reads symbols from BRAM, each consisting of Type and Value fields
3. `ScriptExecutionEngine` state machine processes each symbol:
   - `sConfigStageSymbol`: Stores main operator in `stageRegs(i).stageSymbol`
   - `sConfigGetSymbol`: Stores GET operands (loops `MAXIMUM_NUMBER_OF_SUPPORTED_GET_SCRIPT_OPERATORS` times)
   - `sConfigSetSymbol`: Stores SET operands (loops `MAXIMUM_NUMBER_OF_SUPPORTED_SET_SCRIPT_OPERATORS` times)
4. When `io.finishedScriptConfiguration` is true, `stageConfigurationValid` register is set
5. Pipeline begins executing: each clock cycle, pin values flow through enabled stages

**Registers Used:**
- `stageRegs`: `Vec(maximumNumberOfStages, Stage)` - all stage configurations
- `stageConfigurationValid`: `Bool` - indicates configuration complete
- `configState`: State enum register tracking current configuration phase
- `configStageNumber`: Current stage being configured
- `configGetSetOperatorNumber`: Current GET/SET operator index within stage

**Sources:** [hwdbg/src/main/scala/hwdbg/script/exec.scala:70-207]()

### ScriptEngineEval: Operator Execution

The `ScriptEngineEval` module implements the actual computation for each script operator. It receives a configured stage, executes the operation, and produces updated pin values and variables.

#### Operator Execution Diagram

```mermaid
graph LR
    subgraph "Input"
        StageConfig["stageConfig: Stage"]
        MainOp["stageSymbol.Value<br/>→ ScriptOperators enum"]
    end
    
    subgraph "ScriptEngineGetValue (×2)"
        GetOp0["getOperatorSymbol(0)"]
        GetOp1["getOperatorSymbol(1)"]
        GetValue0["ScriptEngineGetValue()<br/>→ srcVal(0)"]
        GetValue1["ScriptEngineGetValue()<br/>→ srcVal(1)"]
    end
    
    subgraph "Operator Switch"
        Switch["switch(mainOperatorValue)"]
        FuncOr["sFuncOr: srcVal(0) | srcVal(1)"]
        FuncXor["sFuncXor: srcVal(0) ^ srcVal(1)"]
        FuncAnd["sFuncAnd: srcVal(0) & srcVal(1)"]
        FuncAdd["sFuncAdd: srcVal(0) + srcVal(1)"]
        FuncMul["sFuncMul: srcVal(0) * srcVal(1)"]
        FuncJz["sFuncJz: conditional jump"]
        FuncMov["sFuncMov: srcVal(0) → desVal(0)"]
    end
    
    subgraph "ScriptEngineSetValue"
        SetOp0["setOperatorSymbol(0)"]
        SetValue["ScriptEngineSetValue()<br/>desVal(0) → target"]
    end
    
    subgraph "Output"
        NextStage["nextStage: UInt<br/>(stageIndex + N)"]
        OutputPin["outputPin: Vec[UInt]"]
        OutLocalVars["localGlobalVariables"]
        OutTempVars["tempVariables"]
    end
    
    StageConfig --> MainOp
    StageConfig --> GetOp0
    StageConfig --> GetOp1
    
    GetOp0 --> GetValue0
    GetOp1 --> GetValue1
    
    GetValue0 --> Switch
    GetValue1 --> Switch
    
    Switch --> FuncOr
    Switch --> FuncXor
    Switch --> FuncAnd
    Switch --> FuncAdd
    Switch --> FuncMul
    Switch --> FuncJz
    Switch --> FuncMov
    
    FuncOr --> SetValue
    FuncAdd --> SetValue
    FuncMov --> SetValue
    
    SetValue --> OutputPin
    SetValue --> OutLocalVars
    SetValue --> OutTempVars
    SetValue --> NextStage
    
    FuncJz --> NextStage
```

**Supported Operators:**

| Operator | Enum | GET Ops | SET Ops | Next Stage Calculation |
|----------|------|---------|---------|----------------------|
| OR | `sFuncOr` | 2 | 1 | stageIndex + 4 |
| XOR | `sFuncXor` | 2 | 1 | stageIndex + 4 |
| AND | `sFuncAnd` | 2 | 1 | stageIndex + 4 |
| ASL (<<) | `sFuncAsl` | 2 | 1 | stageIndex + 4 |
| ADD | `sFuncAdd` | 2 | 1 | stageIndex + 4 |
| SUB | `sFuncSub` | 2 | 1 | stageIndex + 4 |
| MUL | `sFuncMul` | 2 | 1 | stageIndex + 4 |
| GT (>) | `sFuncGt` | 2 | 1 | stageIndex + 4 |
| LT (<) | `sFuncLt` | 2 | 1 | stageIndex + 4 |
| EQ (==) | `sFuncEqual` | 2 | 1 | stageIndex + 4 |
| NEQ (!=) | `sFuncNeq` | 2 | 1 | stageIndex + 4 |
| JMP | `sFuncJmp` | 1 | 0 | srcVal(0) |
| JZ | `sFuncJz` | 2 | 0 | srcVal(0) if srcVal(1)==0, else +3 |
| JNZ | `sFuncJnz` | 2 | 0 | srcVal(0) if srcVal(1)!=0, else +3 |
| MOV | `sFuncMov` | 1 | 1 | stageIndex + 3 |

The "Next Stage Calculation" determines which stage will execute next based on the current operation's stage index.

**Sources:** [hwdbg/src/main/scala/hwdbg/script/eval.scala:25-507]()

### Pin and Port Manipulation

The `ScriptEngineGetValue` and `ScriptEngineSetValue` modules handle reading from and writing to hardware pins and ports.

#### Symbol Type Mapping

| Symbol Type | Enum | GET Behavior | SET Behavior |
|-------------|------|--------------|--------------|
| Global Variable | `symbolGlobalIdType` | Read from `localGlobalVariables(Value)` | Write to `localGlobalVariables(Value)` |
| Local Variable | `symbolLocalIdType` | Read from `localGlobalVariables(Value)` | Write to `localGlobalVariables(Value)` |
| Numeric Constant | `symbolNumType` | Return `Value` directly | N/A |
| Register (Pin) | `symbolRegisterType` | Read `inputPin(Value)` | Write bit to `outputPin(Value)` |
| Register (Port) | `symbolRegisterType` | Read `inputPin(start:end)` as port | Write value to `outputPin(start:end)` |
| Temporary Variable | `symbolTempType` | Read from `tempVariables(Value)` | Write to `tempVariables(Value)` |

**Pin Access** (when `Value < numberOfPins`):
- GET: Returns single bit from `io.inputPin(Value)`
- SET: Sets/clears bit using bitwise operations: `inputPin | (1 << Value)` or `inputPin & ~(1 << Value)`

**Port Access** (when `Value >= numberOfPins`):
- Port index = `Value - numberOfPins`
- Port size determined by `portsConfiguration(portIndex)`
- GET: Extracts contiguous bit range from `inputPin.asUInt`
- SET: Replaces bit range using `Cat()` operations to preserve surrounding bits

**Sources:** [hwdbg/src/main/scala/hwdbg/script/get_value.scala:25-238](), [hwdbg/src/main/scala/hwdbg/script/set_value.scala:25-389]()

## Testing and Simulation

### BRAM-Based Testing Module

The `DebuggerModuleTestingBRAM` class provides a complete test harness that initializes BRAM from a file, allowing simulation of full packet sequences.

```mermaid
graph LR
    subgraph "Test Module"
        TestTop["DebuggerModuleTestingBRAM"]
        BramInitFile["InitRegMemFromFileModule<br/>Loads hex file"]
        DebuggerMainInst["DebuggerMain Instance"]
    end
    
    subgraph "BRAM Signals"
        BramEn["bramEn"]
        BramWrite["bramWrite"]
        BramAddr["bramAddr"]
        BramDataIn["bramDataIn"]
        BramDataOut["bramDataOut"]
    end
    
    subgraph "Test I/O"
        TestInputPin["io.inputPin"]
        TestOutputPin["io.outputPin"]
        TestPlInSignal["io.plInSignal"]
        TestPsOutInterrupt["io.psOutInterrupt"]
    end
    
    BramInitFile -->|Reads from| InitFile["BRAM_INITIALIZATION_FILE_PATH<br/>e.g., script_buffer.hex.txt"]
    
    TestTop --> BramInitFile
    TestTop --> DebuggerMainInst
    
    DebuggerMainInst --> BramAddr
    DebuggerMainInst --> BramWrite
    DebuggerMainInst --> BramDataIn
    BramDataOut --> DebuggerMainInst
    
    BramEn --> BramInitFile
    BramWrite --> BramInitFile
    BramAddr --> BramInitFile
    BramDataIn --> BramInitFile
    BramInitFile --> BramDataOut
    
    TestInputPin --> DebuggerMainInst
    DebuggerMainInst --> TestOutputPin
    TestPlInSignal --> DebuggerMainInst
    DebuggerMainInst --> TestPsOutInterrupt
```

**Test BRAM Files:**

Test files are initialized via `BRAM_INITIALIZATION_FILE_PATH` constant in `TestingConfigurations` object:

1. **instance_info.hex.txt**: Requests instance information from hwdbg
   - Packet structure (PS-to-PL area):
     - `mem_0-1`: Checksum (0x0000005a, 0x00000000)
     - `mem_2-3`: Indicator ("GDBRHYPE" = 0x52444247, 0x48595045)
     - `mem_4`: TypeOfThePacket = 0x4 (`DEBUGGER_TO_DEBUGGEE_HARDWARE_LEVEL`)
     - `mem_5`: RequestedActionOfThePacket = 0x1 (`hwdbgActionSendInstanceInfo`)
   - Expected response (PL-to-PS area): 18 fields of `HwdbgInstanceInformation`
     - `mem_134`: version
     - `mem_135`: maximumNumberOfStages
     - `mem_136`: scriptVariableLength
     - ... (continues for all 18 fields)

2. **script_buffer.hex.txt**: Configures script stages with compiled script
   - Packet structure (PS-to-PL area):
     - `mem_0-1`: Checksum (0x000000b9, 0x00000000) - note: different from instance_info
     - `mem_2-3`: Indicator ("GDBRHYPE")
     - `mem_4`: TypeOfThePacket = 0x4
     - `mem_5`: RequestedActionOfThePacket = 0x2 (`hwdbgActionConfigureScriptBuffer`)
     - `mem_6`: Number of symbols = 0x7 (7 symbols)
     - `mem_7-8`: Symbol 0 (Type=0x6, Value=0xa) - first stage operator
     - `mem_9-10`: Symbol 1 (Type=0x3, Value=0x0) - first GET operand
     - ... (continues for all symbols)
   - Response: Success or error message in `mem_134` of PL-to-PS area

**File Selection:**

Controlled by modifying `TestingConfigurations.BRAM_INITIALIZATION_FILE_PATH`:
```scala
val BRAM_INITIALIZATION_FILE_PATH: String = "./src/test/bram/script_buffer.hex.txt"
// Alternatives:
// "./src/test/bram/instance_info.hex.txt"
// "./src/test/bram/script_conditional_statements_pins.hex.txt"
// "./src/test/bram/script_simple_pin_assignments.hex.txt"
```

**Sources:** [hwdbg/src/main/scala/hwdbg/configs/test_configs.scala:25-36](), [hwdbg/src/test/bram/script_buffer.hex.txt:1-7](), [hwdbg/src/test/bram/instance_info.hex.txt:1-6]()

### CocoTB Test Infrastructure

The Python test suite (`test_DebuggerModuleTestingBRAM.py`) validates hwdbg behavior through cycle-accurate simulation using the Icarus Verilog simulator:

```python
# Key test flow from test_DebuggerModuleTestingBRAM.py
@cocotb.test()
async def DebuggerModuleTestingBRAM_test(dut):
    # 1. Initialize and reset
    clock = Clock(dut.clock, 10, units="ns")
    cocotb.start_soon(clock.start(start_high=False))
    
    dut.reset.value = 1
    for _ in range(10):
        await Timer(10, units="ns")
    dut.reset.value = 0
    
    # 2. Enable chip and trigger BRAM read
    dut.io_en.value = 1
    dut.io_plInSignal.value = 1  # Rising edge triggers packet processing
    await Timer(10, units="ns")
    dut.io_plInSignal.value = 0
    
    # 3. Wait for interrupt (max 1000 cycles)
    clock_counter = 0
    while str(dut.io_psOutInterrupt) != "1":
        clock_counter += 1
        await Timer(10, units="ns")
        if clock_counter >= 1000:
            break
    
    # 4. Verify BRAM contents and stage configuration
    print_bram_content(dut)       # Dumps PS-to-PL and PL-to-PS areas
    extract_stage_details(dut)    # Reads internal stageRegs
```

**Test Utilities:**

The test suite provides functions to inspect internal hwdbg state:

| Function | Purpose | Accessed Signals |
|----------|---------|-----------------|
| `print_bram_content(dut)` | Dumps entire BRAM contents to file | `dut.dataOut_initRegMemFromFileModule.mem_N` (N=0 to 255) |
| `extract_stage_details(dut)` | Extracts stage register configuration | `dut.debuggerMainModule.outputPin_scriptExecutionEngineModule.stageRegs_N_*` |
| `get_symbol_value(dut, value)` | Reads symbol Value field | `stageRegs_N_stageSymbol_Value` |
| `get_symbol_type(dut, type)` | Reads symbol Type field | `stageRegs_N_stageSymbol_Type` |
| `get_stage_index(dut, index)` | Reads stage index | `stageRegs_N_stageIndex` |

**Extracted Signal Patterns:**
- `stageRegs_N_stageSymbol_Type`: Main operator type for stage N
- `stageRegs_N_stageSymbol_Value`: Main operator value for stage N
- `stageRegs_N_getOperatorSymbol_M_Type`: GET operator M type in stage N
- `stageRegs_N_getOperatorSymbol_M_Value`: GET operator M value in stage N
- `stageRegs_N_setOperatorSymbol_M_Type`: SET operator M type in stage N
- `stageRegs_N_setOperatorSymbol_M_Value`: SET operator M value in stage N
- `stageRegs_N_stageIndex`: Fixed index for stage N
- `stageRegs_N_stageEnable`: Whether stage N is configured

**Sources:** [hwdbg/sim/hwdbg/DebuggerModuleTestingBRAM/test_DebuggerModuleTestingBRAM.py:424-571]()

## Configuration Loading

hwdbg supports JSON-based configuration loading at build time, allowing customization without modifying Scala source:

```json
{
  "Version": {
    "VERSION_MAJOR": 0,
    "VERSION_MINOR": 1,
    "VERSION_PATCH": 0
  },
  "DebuggerConfigurations": {
    "ENABLE_DEBUG": true,
    "NUMBER_OF_PINS": 32,
    "PORT_PINS_MAP": [12, 20]
  },
  "ScriptEngineConfigurations": {
    "MAXIMUM_NUMBER_OF_STAGES": 32,
    "SCRIPT_VARIABLE_LENGTH": 8,
    "SCRIPT_ENGINE_EVAL_CAPABILITIES": [
      "assign_local_global_var",
      "func_or",
      "func_add",
      "func_jz"
    ]
  },
  "MemoryCommunicationConfigurations": {
    "BLOCK_RAM_ADDR_WIDTH": 13,
    "BLOCK_RAM_DATA_WIDTH": 32
  }
}
```

The `LoadConfiguration.loadFromJson()` function reads this file and updates global configuration objects before Chisel elaboration.

**Sources:** [hwdbg/src/main/scala/hwdbg/configs/configs.scala:425-499]()

## Build and Generation

### Verilog Generation

Two top-level modules generate synthesizable Verilog:

**1. DebuggerModule (Production)**
```scala
// In top.scala
object Main extends App {
  LoadConfiguration.loadFromJson("src/main/scala/hwdbg/configs/config.json")
  
  ChiselStage.emitSystemVerilog(
    new DebuggerModule(...),
    firtoolOpts = Array(
      "-disable-all-randomization",
      "--split-verilog",
      "-o", "generated/"
    )
  )
}
```
Exposes BRAM ports for external memory controller integration.

**2. DebuggerModuleTestingBRAM (Simulation)**
```scala
// In top_test.scala
object MainWithInitializedBRAM extends App {
  LoadConfiguration.loadFromJson("src/main/scala/hwdbg/configs/config.json")
  
  ChiselStage.emitSystemVerilog(
    new DebuggerModuleTestingBRAM(...),
    firtoolOpts = Array(
      "-disable-all-randomization",
      "--lowering-options=disallowLocalVariables",  // Icarus compatibility
      "--split-verilog",
      "-o", "generated/"
    )
  )
}
```
Embeds BRAM initialization for standalone simulation.

**Sources:** [hwdbg/src/main/scala/top.scala:105-143](), [hwdbg/src/main/scala/top_test.scala:137-176]()

## Integration with HyperDbg Host

The host system (HyperDbg) must:

1. **Query Capabilities**: Send `hwdbgActionSendInstanceInfo` packet
2. **Parse Instance Info**: Read 18 fields from PL-to-PS BRAM area
3. **Compile Scripts**: Convert HyperDbg script AST to symbol sequence
4. **Upload Script**: Send `hwdbgActionConfigureScriptBuffer` with symbols
5. **Monitor Execution**: Poll `psOutInterrupt` or read results from BRAM

The BRAM packet format follows the structure defined in `DebuggerRemotePacket`:
- Bytes 0-3: Checksum (lower 32 bits)
- Bytes 4-7: Checksum (upper 32 bits)
- Bytes 8-11: Indicator ("GDBR" = 0x52444247)
- Bytes 12-15: Indicator ("HYPE" = 0x48595045)
- Bytes 16-19: TypeOfThePacket
- Bytes 20-23: RequestedActionOfThePacket
- Bytes 24+: Optional data

**Sources:** [hwdbg/src/test/bram/script_buffer.hex.txt:1-6]()

---


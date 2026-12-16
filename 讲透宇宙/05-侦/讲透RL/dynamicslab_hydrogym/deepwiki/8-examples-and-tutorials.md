<!-- source: DeepWiki mcp.deepwiki.com · repo dynamicslab/hydrogym · page 8 Examples and Tutorials · fetched 2026-11-13 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cavity/run-transient.py](examples/cavity/run-transient.py)
- [examples/cavity/solve-steady.py](examples/cavity/solve-steady.py)
- [examples/cylinder/step_input.py](examples/cylinder/step_input.py)
- [examples/demo/checkpoint-coarse.h5](examples/demo/checkpoint-coarse.h5)
- [examples/demo/checkpoint.h5](examples/demo/checkpoint.h5)
- [examples/pinball/run-transient.py](examples/pinball/run-transient.py)
- [examples/step/run-transient.py](examples/step/run-transient.py)
- [examples/step/solve-steady.py](examples/step/solve-steady.py)
- [examples/step/unsteady.py](examples/step/unsteady.py)
- [hydrogym/firedrake/solvers/stabilization.py](hydrogym/firedrake/solvers/stabilization.py)

</details>



This section provides practical examples and tutorials demonstrating various HydroGym capabilities, from basic fluid dynamics simulations to advanced applications involving control systems and reinforcement learning. The examples are organized to guide users from fundamental concepts to sophisticated workflows.

For detailed documentation of the underlying solver implementations, see [Solvers and Time Integration](#4). For reinforcement learning applications, see [Reinforcement Learning Integration](#5). For control system design principles, see [Control and Analysis](#6).

## Example Organization and Workflow

The examples in HydroGym follow a consistent structure that demonstrates the framework's modular design. Each example typically involves flow configuration, solver setup, callback configuration, and simulation execution.

```mermaid
graph TD
    subgraph "Example Structure"
        E1["examples/cavity/"]
        E2["examples/cylinder/"]
        E3["examples/pinball/"]
        E4["examples/step/"]
    end
    
    subgraph "Common Workflow"
        FC["Flow Configuration"]
        SS["Solver Setup"]
        CC["Callback Configuration"]
        SE["Simulation Execution"]
    end
    
    subgraph "Core Components"
        FlowTypes["Flow Types<br/>Cylinder, Pinball<br/>Cavity, Step"]
        Solvers["Solvers<br/>NewtonSolver<br/>integrate()"]
        Callbacks["Callbacks<br/>LogCallback<br/>CheckpointCallback<br/>ParaviewCallback"]
    end
    
    E1 --> FC
    E2 --> FC
    E3 --> FC
    E4 --> FC
    
    FC --> SS
    SS --> CC
    CC --> SE
    
    FC -.-> FlowTypes
    SS -.-> Solvers
    CC -.-> Callbacks
```

**Sources:** [examples/cavity/run-transient.py:1-60](), [examples/pinball/run-transient.py:1-61](), [examples/step/run-transient.py:1-65](), [examples/cylinder/step_input.py:1-63]()

## Basic Simulation Examples

### Steady-State Solutions

Steady-state examples demonstrate how to compute equilibrium solutions using Newton-Raphson methods with Reynolds number continuation.

```mermaid
graph LR
    subgraph "Steady-State Workflow"
        Config["Flow Configuration<br/>hgym.Cavity(Re=7500)"]
        Newton["Newton Solver<br/>hgym.NewtonSolver()"]
        Ramp["Reynolds Ramping<br/>Re_init = [500, 1000, ...]"]
        Solve["solver.solve()"]
        Save["flow.save_checkpoint()"]
    end
    
    Config --> Newton
    Newton --> Ramp
    Ramp --> Solve
    Solve --> Save
    
    subgraph "Key Parameters"
        Stab["stabilization='gls'"]
        Mesh["mesh='fine'"]
        VelOrder["velocity_order=1"]
    end
    
    Config -.-> Stab
    Config -.-> Mesh
    Config -.-> VelOrder
```

The cavity steady-state example demonstrates Reynolds number continuation for high-Reynolds flows:

**Sources:** [examples/cavity/solve-steady.py:1-34](), [examples/step/solve-steady.py:1-40]()

### Basic Transient Simulations

Transient examples show time-dependent simulations using BDF time integration methods with comprehensive logging and monitoring.

```mermaid
graph TD
    subgraph "Transient Simulation Components"
        FlowInit["Flow Initialization<br/>flow = hgym.Pinball(Re=30)"]
        BaseFlow["Base Flow Setup<br/>flow.qB.assign(flow.q)"]
        Callbacks["Callback Setup<br/>LogCallback, CheckpointCallback"]
        Integration["Time Integration<br/>hgym.integrate()"]
    end
    
    subgraph "Integration Parameters"
        Method["method='BDF'"]
        Stab["stabilization='gls'"]
        TimeSpan["t_span=(0, Tf)"]
        TimeStep["dt=0.1"]
    end
    
    subgraph "Monitoring"
        LogPost["log_postprocess()<br/>Extract CL, CD, KE, TKE"]
        PrintFmt["print_fmt string<br/>Formatted output"]
        DataFile["filename='coeffs.dat'<br/>Data logging"]
    end
    
    FlowInit --> BaseFlow
    BaseFlow --> Callbacks
    Callbacks --> Integration
    
    Integration -.-> Method
    Integration -.-> Stab
    Integration -.-> TimeSpan
    Integration -.-> TimeStep
    
    Callbacks -.-> LogPost
    Callbacks -.-> PrintFmt
    Callbacks -.-> DataFile
```

**Sources:** [examples/pinball/run-transient.py:11-60](), [examples/cavity/run-transient.py:12-59](), [examples/step/run-transient.py:13-64]()

## Advanced Applications

### Control System Integration

The cylinder step input example demonstrates control system integration with feedback mechanisms and real-time actuation.

```mermaid
graph TD
    subgraph "Control System Workflow"
        SteadyBase["Steady Base Computation<br/>steady_solver = hgym.NewtonSolver()"]
        ControlDef["Controller Definition<br/>def controller(t, u)"]
        StepFunc["Step Input Logic<br/>flow.MAX_CONTROL if t > 5.0"]
        Integration["Controlled Integration<br/>hgym.integrate(controller=controller)"]
    end
    
    subgraph "Monitoring & Analysis"
        ObsExtract["Observation Extraction<br/>CL, CD = flow.get_observations()"]
        RealTimeLog["Real-time Logging<br/>LogCallback with custom postprocess"]
        Response["Step Response Analysis<br/>Control system characterization"]
    end
    
    SteadyBase --> ControlDef
    ControlDef --> StepFunc
    StepFunc --> Integration
    
    Integration --> ObsExtract
    ObsExtract --> RealTimeLog
    RealTimeLog --> Response
```

**Sources:** [examples/cylinder/step_input.py:18-62]()

### Multi-Phase Simulation Workflows

Advanced examples demonstrate multi-phase workflows combining steady-state computation, perturbation introduction, and transient analysis.

```mermaid
graph TD
    subgraph "Phase 1: Steady Computation"
        ReRamp["Reynolds Ramping<br/>Re_init = np.arange(100, Re+100, 100)"]
        SteadySolve["Newton Iteration<br/>solver.solve()"]
        BaseStore["Base Flow Storage<br/>flow.qB.assign(solver.solve())"]
    end
    
    subgraph "Phase 2: Perturbation"
        RandomGen["Random Perturbation<br/>rng = fd.RandomGenerator(fd.PCG64)"]
        PertAdd["Perturbation Addition<br/>flow.q += rng.normal(...)"]
        NoiseAmp["Noise Amplitude<br/>noise_amplitude=1.0"]
    end
    
    subgraph "Phase 3: Transient Analysis"
        TKEComp["TKE Computation<br/>flow.evaluate_objective()"]
        CFLMonitor["CFL Monitoring<br/>flow.max_cfl(dt)"]
        LongTime["Long-time Integration<br/>tf = 500"]
    end
    
    ReRamp --> SteadySolve
    SteadySolve --> BaseStore
    BaseStore --> RandomGen
    RandomGen --> PertAdd
    PertAdd --> NoiseAmp
    NoiseAmp --> TKEComp
    TKEComp --> CFLMonitor
    CFLMonitor --> LongTime
```

**Sources:** [examples/step/unsteady.py:28-83]()

## Callback System Architecture

The callback system provides a flexible framework for monitoring, logging, and post-processing during simulations.

```mermaid
graph LR
    subgraph "Callback Types"
        LogCB["LogCallback<br/>Real-time data logging"]
        CheckCB["CheckpointCallback<br/>Simulation state saving"]
        ParaCB["ParaviewCallback<br/>Visualization output"]
    end
    
    subgraph "LogCallback Configuration"
        PostProc["postprocess function<br/>Custom data extraction"]
        NVals["nvals parameter<br/>Number of output values"]
        Interval["interval parameter<br/>Logging frequency"]
        PrintFmt["print_fmt string<br/>Console output format"]
        Filename["filename parameter<br/>Output file path"]
    end
    
    subgraph "Common Postprocessing"
        Forces["Force Coefficients<br/>CL, CD extraction"]
        Energy["Energy Metrics<br/>KE, TKE computation"]
        CFL["CFL Number<br/>Stability monitoring"]
        Memory["Memory Usage<br/>psutil.virtual_memory()"]
    end
    
    LogCB --> PostProc
    PostProc --> NVals
    NVals --> Interval
    Interval --> PrintFmt
    PrintFmt --> Filename
    
    PostProc -.-> Forces
    PostProc -.-> Energy
    PostProc -.-> CFL
    PostProc -.-> Memory
```

**Sources:** [examples/pinball/run-transient.py:18-38](), [examples/cavity/run-transient.py:22-43](), [examples/step/run-transient.py:33-55]()

## Parameter Configuration Patterns

Examples demonstrate consistent patterns for configuring simulation parameters across different flow types and solver methods.

| Parameter Category | Common Values | Purpose |
|-------------------|---------------|---------|
| **Reynolds Numbers** | `Re=30` (Pinball), `Re=7500` (Cavity), `Re=600` (Step) | Flow regime control |
| **Mesh Resolution** | `"coarse"`, `"medium"`, `"fine"` | Computational accuracy |
| **Velocity Order** | `velocity_order=1` | Finite element discretization |
| **Stabilization** | `"gls"`, `"supg"`, `"none"` | Numerical stability |
| **Time Integration** | `method="BDF"`, `method="LinearizedBDF"` | Temporal discretization |
| **Time Step** | `dt=0.1` (coarse), `dt=0.01` (fine) | Temporal resolution |

**Sources:** [examples/pinball/run-transient.py:11-49](), [examples/cavity/solve-steady.py:7-14](), [examples/step/run-transient.py:7-30]()

The examples provide a comprehensive foundation for understanding HydroGym workflows, from basic simulations to advanced multi-physics applications with control systems and detailed monitoring capabilities.

---


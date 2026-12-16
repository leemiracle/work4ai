<!-- source: DeepWiki mcp.deepwiki.com · repo umd-memsys/DRAMsim3 · page 8 Thermal Modeling · fetched 2026-11-22 -->

# Thermal Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sp_ienv.c](src/sp_ienv.c)
- [src/thermal.cc](src/thermal.cc)
- [src/thermal.h](src/thermal.h)
- [src/thermal_config.h](src/thermal_config.h)
- [src/thermal_solver.c](src/thermal_solver.c)

</details>



The thermal modeling component in DRAMsim3 enables temperature analysis of DRAM devices during simulation by tracking power consumption and calculating the resulting temperature distribution. It supports various memory technologies including conventional DRAM, High Bandwidth Memory (HBM), and Hybrid Memory Cube (HMC). The thermal model accounts for different layer arrangements in these memory devices and provides both steady-state and transient temperature analysis capabilities.

For related thermal analysis topics, see [Thermal Replay](#8.1) and [Visualization Tools](#8.2).

## Architecture Overview

The thermal modeling subsystem consists of two primary components: the ThermalCalculator class within DRAMsim3, and the thermal solvers implemented in C. These components work together to model how memory operations generate heat and how that heat propagates through the various layers of the memory device.

```mermaid
flowchart TD
    subgraph "DRAMsim3 Core"
        MemSys["MemorySystem"]
        DRAM["JedecDRAMSystem"]
        HMC["HMCMemorySystem"]
        Ctrl["Controller"]
    end

    subgraph "Thermal Modeling"
        TCalc["ThermalCalculator"]
        SSolver["steady_thermal_solver()"]
        TSolver["transient_thermal_solver()"]
        Midx["Thermal Conductance Matrix"]
        Cap["Thermal Capacitance Array"]
    end

    subgraph "Output Files"
        Final["final_temp.csv"]
        Epoch["epoch_temp.csv"]
        MaxT["epoch_max_temp.csv"]
        BankPos["bank_pos.csv"]
    end

    MemSys --> DRAM
    MemSys --> HMC
    DRAM --> Ctrl
    HMC --> Ctrl
    
    Ctrl -->|"UpdateCMDPower()"| TCalc
    Ctrl -->|"UpdateBackgroundEnergy()"| TCalc
    
    TCalc -->|"Power Maps"| SSolver
    TCalc -->|"Power Maps"| TSolver
    SSolver -->|"Temperature"| TCalc
    TSolver -->|"Temperature"| TCalc
    
    TCalc -->|"PrintFinalPT()"| Final
    TCalc -->|"PrintTransPT()"| Epoch
    TCalc -->|"PrintTransPT()"| MaxT
    TCalc -->|"PrintCSV_bank()"| BankPos
```

Sources: [src/thermal.h:15-114](), [src/thermal.cc:21-114](), [src/thermal_solver.c:1-715]()

## ThermalCalculator Class

The ThermalCalculator class is the central component of the thermal modeling system. It maintains power maps for memory elements, handles the physical layout mapping, and interfaces with the thermal solvers.

```mermaid
classDiagram
    class ThermalCalculator {
        -Config config_
        -vector~vector~double~~ accu_Pmap
        -vector~vector~double~~ cur_Pmap
        -double **T_trans, **T_final
        -int dimX, dimY, numP
        -double **Midx
        -double *Cap
        +ThermalCalculator(const Config& config)
        +UpdateCMDPower(int channel, Command& cmd, uint64_t clk)
        +UpdateBackgroundEnergy(int channel, int rank, double energy)
        +UpdateEpoch(uint64_t clk)
        +SetLogicPower(double logic_power)
        +PrintTransPT(uint64_t clk)
        +PrintFinalPT(uint64_t clk)
        -InitPowerM(int case_id, uint64_t clk)
        -CalcTransT(int case_id)
        -CalcFinalT(int case_id, uint64_t clk)
    }
```

### Key Fields

- `accu_Pmap`: Tracks accumulated power over the entire simulation
- `cur_Pmap`: Tracks power for the current epoch (time period)
- `T_trans`: Stores transient temperature results
- `T_final`: Stores final steady-state temperature results
- `dimX, dimY, numP`: Dimensions of the memory chip model (X, Y, and number of layers)
- `Midx`: Matrix containing thermal conductance values
- `Cap`: Array containing thermal capacitance values

### Public Methods

- `UpdateCMDPower()`: Records power consumption for a memory command
- `UpdateBackgroundEnergy()`: Updates background power consumption
- `PrintTransPT()`: Calculates and outputs transient temperature
- `PrintFinalPT()`: Calculates and outputs steady-state temperature

Sources: [src/thermal.h:19-113]()

## Memory Layout Representation

The thermal model constructs a 3D grid representation of the memory device based on the configuration parameters. Different memory technologies are mapped according to their physical layouts:

### Layout Structure

```mermaid
graph TD
    subgraph "Memory Chip Layout"
        subgraph "Tier 1"
            VaultX1["Vault X"]
            BankX1["Bank X"]
            Grids1["Grids (dimX × dimY)"]
        end
        
        subgraph "Tier 2"
            VaultX2["Vault X"]
            BankX2["Bank X"]
            Grids2["Grids (dimX × dimY)"]
        end
        
        subgraph "Logic Layer"
            Logic["Logic Layer Grids"]
        end
    end
    
    VaultX1 --> BankX1
    BankX1 --> Grids1
    VaultX2 --> BankX2
    BankX2 --> Grids2
```

The thermal calculator determines grid dimensions based on the memory configuration:

```
dimX = vault_x * bank_x * config_.num_x_grids
dimY = vault_y * bank_y * config_.num_y_grids
numP = config_.num_dies + 1  // for 3D memories, +1 for logic layer
```

For conventional DRAM, HBM, and HMC, different layout arrangements are used:

- **Conventional DRAM**: Simple 2D arrangement with banks organized in X-Y grid (single tier)
- **HBM**: Multiple tiers with 8×2 banks per tier and a logic layer
- **HMC**: Multiple tiers with banks arranged in vaults plus a logic layer

Sources: [src/thermal.cc:25-85](), [src/thermal.cc:238-256](), [src/thermal.cc:259-300]()

## Physical Model Layers

Each DRAM device is modeled as multiple layers with distinct thermal properties:

```mermaid
graph TD
    HS["Heat Sink Layer"]
    
    subgraph "Die Layers (repeated for each die)"
        direction TB
        SI["Silicon Layer (Active)"]
        CU["Copper Layer (Wiring)"]
        IN["Insulator Layer"] 
    end
    
    HS --> SI
    SI --> CU
    CU --> IN
```

### Thermal Properties

Each layer has defined thermal conductance, capacitance, and height values:

| Layer | Material | Conductance (W/m·K) | Capacitance (J/m³·K) | Height (μm) |
|-------|----------|---------------------|----------------------|-------------|
| Active | Silicon | 148.0 | 1.66×10⁶ | 400 |
| Wiring | Copper | 401.0 | 3.2×10⁶ | 5 |
| Insulator | Dielectric | 1.5 | 1.65×10⁶ | 20 |
| Heat Sink | Metal | 4.0 | 2.42×10⁶ | 1000 |

The thermal model also accounts for Through-Silicon Vias (TSVs) with radius of 5μm, which provide thermal paths between layers in 3D memory devices like HMC and HBM.

Sources: [src/thermal_config.h:1-31](), [src/thermal_solver.c:89-257]()

## Memory Address Mapping

The thermal calculator maps memory addresses to physical locations on the 3D grid. This mapping process involves:

1. Mapping the channel to the vault coordinates (`MapToVault()`)
2. Mapping the bank group and bank to bank coordinates (`MapToBank()`)
3. Mapping the bank to the appropriate layer/tier (`MapToZ()`)
4. Mapping the row and column to grid coordinates (`MapToXY()`)

The mapping can be customized using the `loc_mapping` configuration parameter, which allows for flexible physical layouts.

```mermaid
sequenceDiagram
    participant Cmd as "Command"
    participant TC as "ThermalCalculator"
    participant Map as "Position Mapping"
    
    Cmd->>TC: UpdateCMDPower(channel, cmd, clk)
    TC->>Map: MapToVault(channel)
    Map-->>TC: vault_id_x, vault_id_y
    TC->>Map: MapToBank(bankgroup, bank)
    Map-->>TC: bank_id_x, bank_id_y
    TC->>Map: MapToXY(cmd, vault_x, vault_y, bank_x, bank_y)
    Map-->>TC: x[], y[]
    TC->>Map: MapToZ(channel, bank)
    Map-->>TC: z
    TC->>TC: Add energy to power map
```

Sources: [src/thermal.cc:132-348](), [src/thermal.cc:351-428]()

## Power Tracking

The thermal calculator tracks power consumption in two main ways:

1. **Command-based power**: Records energy consumption for each memory command (activate, read, write, refresh)
2. **Background power**: Tracks constant background power consumption for each channel and rank

### Command Power Processing

```mermaid
flowchart TD
    Command["Memory Command"] -->|"UpdateCMDPower()"| Type["Command Type Analysis"]
    Type -->|"ACTIVATE"| Act["act_energy_inc"]
    Type -->|"READ"| Read["read_energy_inc"]
    Type -->|"WRITE"| Write["write_energy_inc"]
    Type -->|"REFRESH"| Refresh["ref_energy_inc / banks"]
    Type -->|"REFRESH_BANK"| RefBank["refb_energy_inc"]
    
    Act --> Map["Location Mapping"]
    Read --> Map
    Write --> Map
    Refresh --> RefMap["Refresh Location Mapping"]
    RefBank --> RefMap
    
    Map --> Power["Add to Power Maps"]
    RefMap --> Power
```

When a command is processed:
1. The calculator determines the energy consumption based on command type
2. Maps the command to physical locations
3. Adds the corresponding energy to power maps (`accu_Pmap` and `cur_Pmap`)

For refresh operations, multiple rows are updated with fractional energy values.

Sources: [src/thermal.cc:448-516](), [src/thermal.cc:517-546]()

## Temperature Calculation

The thermal calculator uses two types of thermal solvers:

1. **Steady-state solver**: Calculates the final equilibrium temperature
2. **Transient solver**: Calculates temperature evolution over time

### Thermal Solver Process

```mermaid
sequenceDiagram
    participant TCalc as "ThermalCalculator"
    participant PMap as "Power Map"
    participant Solver as "Thermal Solver"
    participant TMap as "Temperature Map"
    
    TCalc->>PMap: InitPowerM(case_id, clk)
    PMap-->>TCalc: powerM[][][] 
    
    alt Transient Analysis
        TCalc->>Solver: transient_thermal_solver(powerM, ...)
        Solver-->>TCalc: T_trans[]
    else Steady-state Analysis
        TCalc->>Solver: steady_thermal_solver(powerM, ...)
        Solver-->>TCalc: T_final[]
    end
    
    TCalc->>TMap: Store temperature results
    TCalc->>TCalc: Output to CSV files
```

### Thermal Model

The thermal calculations are based on a 3D heat transfer model with:

1. **Heat conduction**: Between adjacent cells in X, Y, and Z directions
2. **Thermal capacitance**: For transient analysis, storing thermal energy
3. **Ambient heat transfer**: From the heat sink to ambient temperature
4. **Heat generation**: From power consumption in active layers

For steady-state analysis, a large sparse linear system is solved using SuperLU to find the equilibrium temperature distribution. For transient analysis, time-stepping is used to model temperature evolution over time.

Sources: [src/thermal.cc:625-644](), [src/thermal_solver.c:423-608](), [src/thermal_solver.c:610-704]()

## Output and Visualization

The thermal calculator generates several CSV files for analysis and visualization:

| File | Description | Contents |
|------|-------------|----------|
| final_temp.csv | Final steady-state temperatures | X, Y, Z coordinates, power, temperature |
| epoch_temp.csv | Temperature at each epoch | X, Y, Z coordinates, power, temperature, epoch |
| epoch_max_temp.csv | Maximum temperature by layer | Layer, max temperature, epoch time |
| bank_pos.csv | Bank positions | Vault ID, bank ID, X-Y coordinates, Z layer |

The level of output detail is controlled by the `output_level` configuration parameter:
- Level 0+: final_temp.csv, bank_pos.csv, epoch_max_temp.csv
- Level 2+: epoch_temp.csv (full temperature grid at each epoch)

```mermaid
flowchart TD
    TCalc["ThermalCalculator"] --> Final["final_temperature_file_csv_"]
    TCalc --> Max["epoch_max_temp_file_csv_"]
    TCalc --> Bank["bank_position_csv_"]
    TCalc --> Epoch["epoch_temperature_file_csv_"]
    
    Final --> Viz["Temperature Visualization"]
    Max --> Trends["Temperature Trends"]
    Bank --> Layout["Memory Layout Visualization"]
    Epoch --> Anim["Temperature Animation"]
```

Sources: [src/thermal.cc:554-622](), [src/thermal.cc:787-866]()

## Integration with DRAMsim3

The thermal calculator integrates with the rest of DRAMsim3 through the controller component, which forwards memory commands and background power information.

### Integration Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MS as "MemorySystem"
    participant DS as "DRAMSystem"
    participant Ctrl as "Controller"
    participant TC as "ThermalCalculator"
    
    App->>MS: AddTransaction()
    MS->>DS: AddTransaction()
    DS->>Ctrl: AddTransaction()
    
    loop Each Clock Cycle
        App->>MS: ClockTick()
        MS->>DS: ClockTick()
        DS->>Ctrl: ClockTick()
        
        Ctrl->>TC: UpdateCMDPower(channel, cmd, clk)
        Ctrl->>TC: UpdateBackgroundEnergy(channel, rank, energy)
    end
    
    alt Each Epoch
        Ctrl->>TC: UpdateEpoch(clk)
        Ctrl->>TC: PrintTransPT(clk)
    end
    
    App->>MS: Exit/End
    MS->>DS: Exit/End
    DS->>Ctrl: Exit/End
    Ctrl->>TC: PrintFinalPT(clk)
```

To enable thermal modeling in DRAMsim3, the THERMAL flag must be set during compilation, and appropriate configuration parameters must be provided in the configuration file.

Key integration points:
- The Controller calls `UpdateCMDPower()` when memory commands are issued
- The Controller calls `UpdateBackgroundEnergy()` to update background power
- Periodic calls to `UpdateEpoch()` and `PrintTransPT()` generate thermal snapshots
- A final call to `PrintFinalPT()` generates the steady-state temperature analysis

Sources: [src/thermal.cc:25-130](), [src/thermal.cc:448-515](), [src/thermal.cc:554-623]()

## Initialization and Configuration

The thermal calculator is initialized with the following configuration parameters:

| Parameter | Description |
|-----------|-------------|
| chip_dim_x, chip_dim_y | Physical dimensions of the chip |
| num_x_grids, num_y_grids | Number of grid cells in X and Y |
| bank_asr | Bank aspect ratio |
| num_dies | Number of die layers |
| amb_temp | Ambient temperature (°C) |
| devices_per_rank | Number of physical devices per rank |
| num_row_refresh | Number of rows refreshed per refresh command |
| act_energy_inc | Energy for activate command (mW) |
| read_energy_inc | Energy for read command (mW) |
| write_energy_inc | Energy for write command (mW) |
| ref_energy_inc | Energy for refresh command (mW) |
| refb_energy_inc | Energy for bank refresh command (mW) |
| loc_mapping | Physical location mapping pattern |
| output_level | Thermal output detail level |
| output_prefix | Output file name prefix |

During initialization, the calculator determines the grid dimensions, creates power maps, initializes thermal conductance and capacitance matrices, and prepares output files.

Sources: [src/thermal.cc:25-128](), [src/thermal.cc:87-101](), [src/thermal.cc:688-760]()

---


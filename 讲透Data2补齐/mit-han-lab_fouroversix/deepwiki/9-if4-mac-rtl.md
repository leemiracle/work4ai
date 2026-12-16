<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fouroversix · page 9 IF4 MAC RTL · fetched 2026-11-22 -->

# IF4 MAC RTL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [if4_mac/README.md](if4_mac/README.md)
- [if4_mac/rtl/if4_mac/if4_mac.sv](if4_mac/rtl/if4_mac/if4_mac.sv)
- [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv](if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv)

</details>



This section documents the hardware Register Transfer Level (RTL) implementation for the **IF4** and **NVFP4** multiply-accumulate (MAC) units. These units are designed to handle 4-bit quantization formats with associated scale factors, providing high-throughput arithmetic for machine learning workloads.

The RTL implementation includes the core MAC logic, sub-modules for handling scale factors and element-wise products, and a verification environment consisting of SystemVerilog testbenches and Python-based golden reference generation [if4_mac/README.md:1-11]().

### Hardware Overview

The RTL is organized into two primary architectures, both utilizing a three-stage pipeline (Multiplication, Accumulation, and Final Reduction) to process blocks of data [if4_mac/rtl/if4_mac/if4_mac.sv:133-207]().

#### RTL Architecture Relationship
The following diagram illustrates how the top-level MAC modules interface with their internal components and external IP.

**MAC RTL Entity Map**
```mermaid
graph TD
    subgraph "Top Level Modules"
        IF4["if4_mac.sv"]
        NVFP4["nvfp4_mac.sv"]
    end

    subgraph "Internal Logic"
        SFM["scale_factors_multiplier"]
        WAM["w_a_multiplier"]
        WSM["wa_sf_multiplier"]
    end

    subgraph "External IP (Chipware)"
        FPA["CW_fp_add"]
        FPM["CW_fp_mult"]
    end

    IF4 --> SFM
    IF4 --> WAM
    IF4 --> WSM
    NVFP4 --> SFM
    NVFP4 --> WAM
    NVFP4 --> WSM

    WSM --> FPM
    IF4 --> FPA
    NVFP4 --> FPA
```
Sources: [if4_mac/rtl/if4_mac/if4_mac.sv:61-125](), [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:58-119](), [if4_mac/README.md:13-27]()

---

### IF4 MAC Architecture

The `if4_mac` module implements a MAC unit for the IF4 format. It processes inputs in blocks (default `BLOCK_SIZE = 16`) [if4_mac/rtl/if4_mac/if4_mac.sv:1-2](). 

Key features include:
*   **Scale Factor Handling**: A shared scale-factor product is broadcast to every lane via the `scale_factors_multiplier` [if4_mac/rtl/if4_mac/if4_mac.sv:63-72]().
*   **Lane-wise Accumulation**: Each lane maintains its own FP32 running accumulation [if4_mac/rtl/if4_mac/if4_mac.sv:92-107]().
*   **Tree Reduction**: A final reduction stage reuses a tree of FP32 adders to produce a single 32-bit result [if4_mac/rtl/if4_mac/if4_mac.sv:109-125]().

For details, see [IF4 MAC Architecture](#9.1).

Sources: [if4_mac/rtl/if4_mac/if4_mac.sv:1-125]()

---

### NVFP4 MAC Architecture

The `nvfp4_mac` module provides the implementation for the NVFP4 format. While it shares the same high-level pipeline structure as the IF4 MAC (Multiplication, Accumulation, and Reduction), it utilizes specialized sub-modules for the NVFP4 bit-level representation [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:72-84]().

Key differences from IF4:
*   **Input Mapping**: Uses `w_a_multiplier` specifically tuned for `w_nvfp4` and `a_nvfp4` inputs [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:74-77]().
*   **Format Specifics**: The internal combinational logic handles the specific exponent and mantissa layout of the NVFP4 format before converting to FP16/FP32 for accumulation.

For details, see [NVFP4 MAC Architecture](#9.2).

Sources: [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:1-119]()

---

### Testbenches and Verification

Verification is performed by comparing RTL simulation results against a golden reference. The environment requires external floating-point IP simulation models (`CW_fp_add.v` and `CW_fp_mult.v`) [if4_mac/README.md:13-27]().

**Verification Workflow**
```mermaid
graph LR
    GRG["gen_golden_ref.py"] -- "Generates" --> GV["Golden Vectors"]
    GV -- "Input to" --> TB["SystemVerilog TB"]
    RTL["MAC RTL"] -- "Instantiated in" --> TB
    TB -- "Compares" --> Result{"Pass/Fail"}
```
Sources: [if4_mac/README.md:5-11](), [if4_mac/README.md:28-39]()

The verification process involves:
1.  **Golden Reference Generation**: Using `scripts/gen_golden_ref.py` to create deterministic test vectors [if4_mac/README.md:10]().
2.  **Simulation**: Running the testbenches via `scripts/run_testbench.sh` using the Xcelium simulator [if4_mac/README.md:11]().
3.  **Flushing**: The testbench includes a final flush transaction because the final accumulated output is produced when the next segment begins [if4_mac/README.md:41-45]().

For details, see [Testbenches and Golden Reference](#9.3).

Sources: [if4_mac/README.md:1-45]()

---


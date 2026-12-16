<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Chip-Level Verification Strategy · fetched 2026-11-19 -->

# Chip-Level Verification Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/top_darjeeling/data/chip_conn_testplan.hjson](hw/top_darjeeling/data/chip_conn_testplan.hjson)
- [hw/top_darjeeling/data/chip_testplan.hjson](hw/top_darjeeling/data/chip_testplan.hjson)
- [hw/top_darjeeling/dv/chip_sim.core](hw/top_darjeeling/dv/chip_sim.core)
- [hw/top_darjeeling/dv/chip_sim_cfg.hjson](hw/top_darjeeling/dv/chip_sim_cfg.hjson)
- [hw/top_darjeeling/dv/chip_smoketests.hjson](hw/top_darjeeling/dv/chip_smoketests.hjson)
- [hw/top_darjeeling/dv/env/chip_env_cfg.sv](hw/top_darjeeling/dv/env/chip_env_cfg.sv)
- [hw/top_darjeeling/dv/env/chip_env_pkg.sv](hw/top_darjeeling/dv/env/chip_env_pkg.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_base_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_base_vseq.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_sw_base_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_sw_base_vseq.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_vseq.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_sw_lc_base_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_sw_lc_base_vseq.sv)
- [hw/top_darjeeling/dv/tb/tb.sv](hw/top_darjeeling/dv/tb/tb.sv)
- [hw/top_darjeeling/dv/tests/chip_base_test.sv](hw/top_darjeeling/dv/tests/chip_base_test.sv)
- [hw/top_darjeeling/dv/vcs_xprop.cfg](hw/top_darjeeling/dv/vcs_xprop.cfg)
- [hw/top_darjeeling/ip/ast/README.md](hw/top_darjeeling/ip/ast/README.md)
- [hw/top_darjeeling/ip/ast/ast.core](hw/top_darjeeling/ip/ast/ast.core)
- [hw/top_darjeeling/ip/ast/data/ast.hjson](hw/top_darjeeling/ip/ast/data/ast.hjson)
- [hw/top_darjeeling/ip/ast/data/ast_cdc_abstract.sgdc](hw/top_darjeeling/ip/ast/data/ast_cdc_abstract.sgdc)
- [hw/top_darjeeling/ip/ast/lint/ast.vbl](hw/top_darjeeling/ip/ast/lint/ast.vbl)
- [hw/top_darjeeling/ip/ast/lint/ast.waiver](hw/top_darjeeling/ip/ast/lint/ast.waiver)
- [hw/top_darjeeling/ip/ast/rtl/ast.sv](hw/top_darjeeling/ip/ast/rtl/ast.sv)
- [hw/top_darjeeling/ip/ast/rtl/ast_bhv_pkg.sv](hw/top_darjeeling/ip/ast/rtl/ast_bhv_pkg.sv)
- [hw/top_darjeeling/ip/ast/rtl/ast_pkg.sv](hw/top_darjeeling/ip/ast/rtl/ast_pkg.sv)
- [hw/top_darjeeling/ip/ast/rtl/ast_reg_pkg.sv](hw/top_darjeeling/ip/ast/rtl/ast_reg_pkg.sv)
- [hw/top_darjeeling/ip/ast/rtl/rng.sv](hw/top_darjeeling/ip/ast/rtl/rng.sv)
- [hw/top_darjeeling/rtl/autogen/chip_darjeeling_asic.sv](hw/top_darjeeling/rtl/autogen/chip_darjeeling_asic.sv)
- [hw/top_darjeeling/templates/chiplevel.sv.tpl](hw/top_darjeeling/templates/chiplevel.sv.tpl)
- [hw/top_earlgrey/data/chip_testplan.hjson](hw/top_earlgrey/data/chip_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_adc_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_adc_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_alert_handler_testplan.hjson](hw/top_earlgrey/data/ip/chip_alert_handler_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_clkmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_clkmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_gpio_testplan.hjson](hw/top_earlgrey/data/ip/chip_gpio_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_kmac_testplan.hjson](hw/top_earlgrey/data/ip/chip_kmac_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_lc_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_lc_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_otp_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_otp_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_pwrmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_pwrmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rom_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_rom_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rstmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_rstmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rv_core_ibex_testplan.hjson](hw/top_earlgrey/data/ip/chip_rv_core_ibex_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rv_dm_testplan.hjson](hw/top_earlgrey/data/ip/chip_rv_dm_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_spi_device_testplan.hjson](hw/top_earlgrey/data/ip/chip_spi_device_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_spi_host_testplan.hjson](hw/top_earlgrey/data/ip/chip_spi_host_testplan.hjson)
- [hw/top_earlgrey/dv/chip_manuf_ate_tests.hjson](hw/top_earlgrey/dv/chip_manuf_ate_tests.hjson)
- [hw/top_earlgrey/dv/chip_sim.core](hw/top_earlgrey/dv/chip_sim.core)
- [hw/top_earlgrey/dv/chip_sim_cfg.hjson](hw/top_earlgrey/dv/chip_sim_cfg.hjson)
- [hw/top_earlgrey/dv/env/chip_common_pkg.sv](hw/top_earlgrey/dv/env/chip_common_pkg.sv)
- [hw/top_earlgrey/dv/env/chip_env.core](hw/top_earlgrey/dv/env/chip_env.core)
- [hw/top_earlgrey/dv/env/chip_env_cfg.sv](hw/top_earlgrey/dv/env/chip_env_cfg.sv)
- [hw/top_earlgrey/dv/env/chip_env_pkg.sv](hw/top_earlgrey/dv/env/chip_env_pkg.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_base_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_base_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_padctrl_attributes_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_padctrl_attributes_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_rom_ctrl_integrity_check_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_rom_ctrl_integrity_check_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_rom_e2e_asm_init_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_rom_e2e_asm_init_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_host_tx_rx_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_host_tx_rx_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_passthrough_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_passthrough_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_vseq_list.sv](hw/top_earlgrey/dv/env/seq_lib/chip_vseq_list.sv)
- [hw/top_earlgrey/dv/tests/chip_base_test.sv](hw/top_earlgrey/dv/tests/chip_base_test.sv)
- [hw/top_earlgrey/ip/ast/doc/interfaces.md](hw/top_earlgrey/ip/ast/doc/interfaces.md)
- [hw/top_earlgrey/ip/ast/rtl/rng.sv](hw/top_earlgrey/ip/ast/rtl/rng.sv)
- [sw/device/lib/dif/dif_pwm.c](sw/device/lib/dif/dif_pwm.c)
- [sw/device/lib/dif/dif_pwm.h](sw/device/lib/dif/dif_pwm.h)
- [sw/device/lib/dif/dif_pwm_unittest.cc](sw/device/lib/dif/dif_pwm_unittest.cc)
- [sw/device/lib/dif/dif_rom_ctrl_unittest.cc](sw/device/lib/dif/dif_rom_ctrl_unittest.cc)
- [sw/device/tests/BUILD](sw/device/tests/BUILD)
- [sw/device/tests/chip_power_idle_load_test.c](sw/device/tests/chip_power_idle_load_test.c)
- [sw/device/tests/chip_power_sleep_load_test.c](sw/device/tests/chip_power_sleep_load_test.c)
- [sw/device/tests/clkmgr_off_peri_test.c](sw/device/tests/clkmgr_off_peri_test.c)
- [sw/device/tests/clkmgr_off_trans_impl.c](sw/device/tests/clkmgr_off_trans_impl.c)
- [sw/device/tests/gpio_smoketest.c](sw/device/tests/gpio_smoketest.c)
- [sw/device/tests/power_virus_systemtest.c](sw/device/tests/power_virus_systemtest.c)
- [sw/device/tests/rv_core_ibex_mcounteren_writable_test.c](sw/device/tests/rv_core_ibex_mcounteren_writable_test.c)
- [sw/device/tests/sim_dv/BUILD](sw/device/tests/sim_dv/BUILD)
- [sw/device/tests/sim_dv/gpio_test.c](sw/device/tests/sim_dv/gpio_test.c)
- [sw/device/tests/sim_dv/spi_host_tx_rx_test.c](sw/device/tests/sim_dv/spi_host_tx_rx_test.c)
- [sw/device/tests/sim_dv/spi_passthrough_test.c](sw/device/tests/sim_dv/spi_passthrough_test.c)
- [sw/device/tests/sival/BUILD](sw/device/tests/sival/BUILD)

</details>



This page documents the verification strategy for full-chip integration testing of OpenTitan top-level designs (Earl Grey and Darjeeling). It covers the simulation configuration structure, testplan organization, verification environment architecture, virtual sequences, software test definitions via Bazel targets, and architectural differences between chip DV setups.

For IP-level verification using UVM testbenches, see [IP-Level Verification with UVM](#3.4.2). For hardware generation infrastructure, see [Top-Level Generation with topgen.py](#3.1).

## Verification Approach

Chip-level verification validates the integration of all hardware IP blocks, system interconnects, and the software stack in a complete system context. Unlike IP-level verification, which targets individual blocks in isolation, chip-level tests verify:

- Cross-IP interactions and system-level protocols across the `xbar_main` and `xbar_peri` interconnects.
- End-to-end software execution paths starting from the boot ROM.
- System power management, clock manager, and reset sequences (`pwrmgr`, `clkmgr`, `rstmgr`).
- Chip I/O behavior, pinmux muxing, and pad attribute configurations.
- Security features, lifecycle states (`lc_ctrl`), and key management (`keymgr_dpe`).

The verification strategy combines:
- **UVM-based DV sequences** for hardware stimulus, register abstraction layer (RAL) checks, and bus transactions.
- **C-based software tests** executed via the OpenTitan Test Framework (OTTF) or direct ROM binaries.
- **Mixed HW/SW tests** where UVM sequences coordinate with software execution by monitoring test status interfaces.

### Test Architecture Overview

The following diagram maps high-level verification concepts to specific code entities in the repository.

```mermaid
graph TD
    subgraph "Test Specification (HJSON)"
        TP["hw/top_earlgrey/data/chip_testplan.hjson<br/>Test specifications"]
        IP_TP["hw/top_earlgrey/data/ip/chip_aes_testplan.hjson<br/>IP-specific testpoints"]
    end
    
    subgraph "Test Implementation (C/SV)"
        SW_TESTS["sw/device/tests/aes_smoketest.c<br/>Software Tests"]
        DV_TESTS["hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv<br/>chip_sw_base_vseq"]
        ENV["hw/top_earlgrey/dv/env/chip_env_cfg.sv<br/>chip_env_cfg"]
    end
    
    subgraph "Test Configuration (HJSON/Bazel)"
        SIM_CFG["hw/top_earlgrey/dv/chip_sim_cfg.hjson<br/>chip_sim_cfg.hjson"]
        BUILD_FILE["sw/device/tests/BUILD<br/>opentitan_test macro"]
    end
    
    subgraph "Execution Target"
        VCS["VCS / Xcelium<br/>sim_dv"]
        VERILATOR["Verilator<br/>sim_verilator"]
        FPGA["FPGA<br/>fpga_cw310 / fpga_cw340"]
    end
    
    TP -->|"imports"| IP_TP
    TP -->|"references"| SW_TESTS
    TP -->|"links to"| BUILD_FILE
    
    SIM_CFG -->|"defines tests"| DV_TESTS
    SIM_CFG -->|"specifies sw_images"| SW_TESTS
    
    BUILD_FILE -->|"builds"| SW_TESTS
    
    DV_TESTS -->|"inherits"| ENV
    ENV -->|"configures"| SIM_CFG
    
    SIM_CFG -->|"targets"| VCS
    BUILD_FILE -->|"targets"| VERILATOR
    BUILD_FILE -->|"targets"| FPGA
```
Sources: `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:1-33](), [hw/top_earlgrey/data/chip_testplan.hjson:1-55](), [sw/device/tests/BUILD:66-87]()`

---

## Simulation Configuration (`chip_sim_cfg.hjson`)

The simulation configuration files (`chip_sim_cfg.hjson`) for Earl Grey and Darjeeling control the execution of dvsim regressions, specifying the design under test (DUT), FuseSoC core files, testplans, RAL specifications, and coverage configurations.

### Key Configuration Fields

- **`dut`**: Defines the top-level Verilog module name, such as `chip_earlgrey_asic` `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:9]()` or `chip_darjeeling_asic` `[hw/top_darjeeling/dv/chip_sim_cfg.hjson:9]()`.
- **`top_chip`**: Identifies the system top name (`top_earlgrey` `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:12]()` or `top_darjeeling` `[hw/top_darjeeling/dv/chip_sim_cfg.hjson:12]()`).
- **`fusesoc_core`**: Specifies the FuseSoC target for building file lists, e.g., `lowrisc:dv:top_earlgrey_chip_sim:0.1` `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:21]()` or `lowrisc:dv:top_darjeeling_chip_sim:0.1` `[hw/top_darjeeling/dv/chip_sim_cfg.hjson:21]()`.
- **`testplan`**: Points to the top-level testplan HJSON while excluding connectivity tests or non-DV items `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:40](), [hw/top_darjeeling/dv/chip_sim_cfg.hjson:39]()`.
- **`sim_tops`**: Lists additional bind modules instantiated during simulation, including clock/reset managers (`clkmgr_bind`, `pwrmgr_bind`, `rstmgr_bind`), crossbars (`xbar_main_bind`, `xbar_peri_bind`), and error injection interfaces `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:52-61](), [hw/top_darjeeling/dv/chip_sim_cfg.hjson:45-54]()`.
- **`overrides`**: Adjusts global parameters such as TL-UL data width (`tl_dw = 64`) to accommodate JTAG agents and coverage configuration files (`default_vcs_cov_cfg_file`) `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:90-136](), [hw/top_darjeeling/dv/chip_sim_cfg.hjson:86-132]()`.

Sources: `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:1-153](), [hw/top_darjeeling/dv/chip_sim_cfg.hjson:1-148]()`

---

## Testplan Organization (`chip_testplan.hjson`)

The chip-level testplan (`chip_testplan.hjson`) aggregates verification requirements from common test frameworks and individual IP integration testplans.

### Structure and Imports

The testplan imports common test standards (such as CSR tests, TL device access types, ROM e2e testplans, and manufacturing testplans) alongside IP-specific integration testplans `[hw/top_earlgrey/data/chip_testplan.hjson:8-54](), [hw/top_darjeeling/data/chip_testplan.hjson:8-15]()`.

| Testplan Component | Purpose | Source Reference |
|----------------|---------|------------------|
| `csr_testplan.hjson` | Standard register accessibility and reset value checks | `[hw/top_earlgrey/data/chip_testplan.hjson:9]()` |
| `rom_e2e_testplan.hjson` | Secure boot ROM and ROM_EXT integration tests | `[hw/top_earlgrey/data/chip_testplan.hjson:15]()` |
| `chip_aes_testplan.hjson` | AES accelerator top-level integration and sideload verification | `[hw/top_earlgrey/data/ip/chip_aes_testplan.hjson:1]()` |
| `chip_pin_mux` testpoint | Validates MIO/DIO signal muxing and pad attributes | `[hw/top_earlgrey/data/chip_testplan.hjson:95-118]()` |

Sources: `[hw/top_earlgrey/data/chip_testplan.hjson:1-55](), [hw/top_darjeeling/data/chip_testplan.hjson:1-16]()`

---

## Verification Environment and Virtual Sequences (`chip_env` and `chip_sw_base_vseq`)

The chip-level UVM environment (`chip_env`) inherits from `cip_base_env` and coordinates multiple external agents (UART, SPI, JTAG, I2C, USB) with firmware execution.

### Environment Configuration (`chip_env_cfg.sv`)

The configuration class `chip_env_cfg` manages testbench parameters, virtual interfaces, memory backdoor utilities, and software image paths (`sw_images`) `[hw/top_earlgrey/dv/env/chip_env_cfg.sv:5-145](), [hw/top_darjeeling/dv/env/chip_env_cfg.sv:5-131]()`.

- **`sw_images`**: Maps software types (`sw_type_e`) to file paths. During initialization, `resolve_sw_image_paths()` appends the build device suffix to locate `.elf`, `.vmem`, `.rodata.txt`, and `.logs.txt` files `[hw/top_earlgrey/dv/env/chip_env_cfg.sv:44-56](), [hw/top_darjeeling/dv/env/chip_env_cfg.sv:39-54]()`.
- **`mem_bkdr_util`**: Maintains backdoor access handles for ROM, flash/RRAM, and main/retention SRAMs to initialize memories or inject ECC errors `[hw/top_earlgrey/dv/env/chip_env_cfg.sv:27-29](), [hw/top_darjeeling/dv/env/chip_env_cfg.sv:24-26]()`.

### Virtual Sequences (`chip_sw_base_vseq.sv`)

`chip_sw_base_vseq` extends `chip_base_vseq` to handle software-driven test scenarios. Its core duties include:

1. **Backdoor Memory Loading**: Loads `.32.vmem` into ROM and scrambled `.128.scr.vmem` images into RRAM or flash `[hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv:105-140]()`.
2. **SRAM Initialization**: Randomizes main SRAM and retention memories to prevent undefined (`X`) propagation during boot `[hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv:80-103]()`.
3. **Software Test Status Polling**: Monitors `sw_test_status_vif` to track execution states (`SwTestStatusInBootRom`, `SwTestStatusInTest`, `SwTestStatusPassed`) `[hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv:25-43]()`.

```mermaid
sequenceDiagram
    participant TB as UVM Testbench (tb.sv)
    participant VSEQ as chip_sw_base_vseq
    participant CPU as Ibex CPU
    participant SW as Software Test (OTTF)

    VSEQ->>TB: Backdoor load Flash/ROM (.vmem)
    VSEQ->>TB: Release Reset
    TB->>CPU: Start execution
    CPU->>SW: Run rom_main / ottf_main
    loop Status Polling
        VSEQ->>TB: Monitor sw_test_status_vif
        SW->>TB: Write to SW_DV_TEST_STATUS_ADDR
    end
    SW->>VSEQ: Signal SwTestStatusPassed
    VSEQ->>TB: Terminate Simulation
```
Sources: `[hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv:5-145](), [hw/top_earlgrey/dv/env/chip_env_cfg.sv:1-160]()`

---

## Software Test Targets and `opentitan_test` Framework

Software tests in OpenTitan are packaged as Bazel targets using the `opentitan_test` macro defined in `//rules/opentitan:defs.bzl`.

### Macro Parameters and Execution Environments

`opentitan_test` configures the test binary, linker script, test kind (`rom`, `binary`), and execution environments (`exec_env`) `[sw/device/tests/BUILD:66-111](), [sw/device/tests/sim_dv/BUILD:8-79]()`.

- **`exec_env`**: Specifies where a test runs. Environments are aggregated into sets such as `EARLGREY_TEST_ENVS` (Verilator, CW310/CW340 FPGA, and simulation) and `DARJEELING_TEST_ENVS` `[sw/device/tests/BUILD:23-35, 69-72]()`.
- **`kind = "rom"`**: Identifies tests designed to run entirely within the boot ROM stage without loading the OTTF test framework (e.g., `rram_rma_unlocked_test`) `[sw/device/tests/sim_dv/BUILD:74-80]()`.

```python
opentitan_test(
    name = "aes_smoketest",
    srcs = ["aes_smoketest.c"],
    exec_env = dicts.add(
        EARLGREY_TEST_ENVS,
        EARLGREY_SILICON_OWNER_ROM_EXT_ENVS,
        DARJEELING_TEST_ENVS,
    ),
    deps = [
        "//sw/device/lib/dif:aes",
        "//sw/device/lib/testing/test_framework:ottf_main",
    ],
)
```
Sources: `[sw/device/tests/BUILD:66-234](), [sw/device/tests/sim_dv/BUILD:8-111]()`

---

## Darjeeling vs. Earl Grey Chip DV Differences

While both Earl Grey (`top_earlgrey`) and Darjeeling (`top_darjeeling`) share common DV infrastructure (`cip_base_env`, `dvsim.py`), their architectural differences impact simulation configurations and verification flows.

| Feature / Subsystem | Earl Grey (`top_earlgrey`) | Darjeeling (`top_darjeeling`) |
|---------------------|---------------------------|------------------------------|
| **Non-Volatile Memory** | Flash Controller (`flash_ctrl`) with flash pages | RRAM Controller (`rram_ctrl`) with RRAM tiles `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:35](), [sw/device/tests/sim_dv/BUILD:53-68]()` |
| **Mailbox / SoC Proxy** | Standard peripheral set | `soc_proxy` interface and `chip_soc_mbx_reg_block` / `mbx_tl` mailboxes `[hw/top_darjeeling/dv/chip_sim_cfg.hjson:93-94]()` |
| **Simulation DUT Module** | `chip_earlgrey_asic` `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:9]()` | `chip_darjeeling_asic` `[hw/top_darjeeling/dv/chip_sim_cfg.hjson:9]()` |
| **Backdoor Utilities** | `rram_ctrl_bkdr_util` vs. Flash memory models | `rram_ctrl_bkdr_util` required in `sv_flist_gen_flags` `[hw/top_darjeeling/dv/chip_sim_cfg.hjson:35]()` |

Sources: `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:28-38](), [hw/top_darjeeling/dv/chip_sim_cfg.hjson:28-36](), [hw/top_darjeeling/dv/env/chip_env_cfg.sv:93-98]()`

---


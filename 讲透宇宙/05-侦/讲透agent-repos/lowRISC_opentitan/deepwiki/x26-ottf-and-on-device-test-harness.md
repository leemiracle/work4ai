<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page OTTF and On-Device Test Harness · fetched 2026-11-19 -->

# OTTF and On-Device Test Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_mp_regions_vseq.sv](hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_mp_regions_vseq.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_vseq.sv)
- [hw/top_earlgrey/data/chip_testplan.hjson](hw/top_earlgrey/data/chip_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_adc_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_adc_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_alert_handler_testplan.hjson](hw/top_earlgrey/data/ip/chip_alert_handler_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_clkmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_clkmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_gpio_testplan.hjson](hw/top_earlgrey/data/ip/chip_gpio_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_kmac_testplan.hjson](hw/top_earlgrey/data/ip/chip_kmac_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_lc_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_lc_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_otp_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_otp_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rom_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_rom_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rstmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_rstmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rv_core_ibex_testplan.hjson](hw/top_earlgrey/data/ip/chip_rv_core_ibex_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rv_dm_testplan.hjson](hw/top_earlgrey/data/ip/chip_rv_dm_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_spi_device_testplan.hjson](hw/top_earlgrey/data/ip/chip_spi_device_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_spi_host_testplan.hjson](hw/top_earlgrey/data/ip/chip_spi_host_testplan.hjson)
- [hw/top_earlgrey/dv/chip_manuf_ate_tests.hjson](hw/top_earlgrey/dv/chip_manuf_ate_tests.hjson)
- [hw/top_earlgrey/dv/chip_sim_cfg.hjson](hw/top_earlgrey/dv/chip_sim_cfg.hjson)
- [hw/top_earlgrey/dv/env/chip_common_pkg.sv](hw/top_earlgrey/dv/env/chip_common_pkg.sv)
- [hw/top_earlgrey/dv/env/chip_env.core](hw/top_earlgrey/dv/env/chip_env.core)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_host_tx_rx_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_host_tx_rx_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_passthrough_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_passthrough_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_vseq_list.sv](hw/top_earlgrey/dv/env/seq_lib/chip_vseq_list.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/seq_lib/flash_ctrl_mp_regions_vseq.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/seq_lib/flash_ctrl_mp_regions_vseq.sv)
- [sw/device/lib/dif/dif_alert_handler.c](sw/device/lib/dif/dif_alert_handler.c)
- [sw/device/lib/dif/dif_alert_handler.h](sw/device/lib/dif/dif_alert_handler.h)
- [sw/device/lib/dif/dif_pwm.c](sw/device/lib/dif/dif_pwm.c)
- [sw/device/lib/dif/dif_pwm.h](sw/device/lib/dif/dif_pwm.h)
- [sw/device/lib/dif/dif_pwm_unittest.cc](sw/device/lib/dif/dif_pwm_unittest.cc)
- [sw/device/lib/dif/dif_rom_ctrl_unittest.cc](sw/device/lib/dif/dif_rom_ctrl_unittest.cc)
- [sw/device/lib/runtime/BUILD](sw/device/lib/runtime/BUILD)
- [sw/device/lib/runtime/ibex.h](sw/device/lib/runtime/ibex.h)
- [sw/device/lib/runtime/print.c](sw/device/lib/runtime/print.c)
- [sw/device/lib/runtime/print.h](sw/device/lib/runtime/print.h)
- [sw/device/lib/testing/BUILD](sw/device/lib/testing/BUILD)
- [sw/device/lib/testing/aes_testutils.c](sw/device/lib/testing/aes_testutils.c)
- [sw/device/lib/testing/aes_testutils.h](sw/device/lib/testing/aes_testutils.h)
- [sw/device/lib/testing/alert_handler_testutils.c](sw/device/lib/testing/alert_handler_testutils.c)
- [sw/device/lib/testing/alert_handler_testutils.h](sw/device/lib/testing/alert_handler_testutils.h)
- [sw/device/lib/testing/aon_timer_testutils.c](sw/device/lib/testing/aon_timer_testutils.c)
- [sw/device/lib/testing/test_framework/BUILD](sw/device/lib/testing/test_framework/BUILD)
- [sw/device/lib/testing/test_framework/ottf_alerts.c](sw/device/lib/testing/test_framework/ottf_alerts.c)
- [sw/device/lib/testing/test_framework/ottf_alerts.h](sw/device/lib/testing/test_framework/ottf_alerts.h)
- [sw/device/lib/testing/test_framework/ottf_console.c](sw/device/lib/testing/test_framework/ottf_console.c)
- [sw/device/lib/testing/test_framework/ottf_console.h](sw/device/lib/testing/test_framework/ottf_console.h)
- [sw/device/lib/testing/test_framework/ottf_console_spi.c](sw/device/lib/testing/test_framework/ottf_console_spi.c)
- [sw/device/lib/testing/test_framework/ottf_console_spi.h](sw/device/lib/testing/test_framework/ottf_console_spi.h)
- [sw/device/lib/testing/test_framework/ottf_console_types.h](sw/device/lib/testing/test_framework/ottf_console_types.h)
- [sw/device/lib/testing/test_framework/ottf_console_uart.c](sw/device/lib/testing/test_framework/ottf_console_uart.c)
- [sw/device/lib/testing/test_framework/ottf_console_uart.h](sw/device/lib/testing/test_framework/ottf_console_uart.h)
- [sw/device/lib/testing/test_framework/ottf_isrs.c](sw/device/lib/testing/test_framework/ottf_isrs.c)
- [sw/device/lib/testing/test_framework/ottf_isrs.h](sw/device/lib/testing/test_framework/ottf_isrs.h)
- [sw/device/lib/testing/test_framework/ottf_main.c](sw/device/lib/testing/test_framework/ottf_main.c)
- [sw/device/lib/testing/test_framework/ottf_main.h](sw/device/lib/testing/test_framework/ottf_main.h)
- [sw/device/lib/testing/test_framework/ottf_test_config.h](sw/device/lib/testing/test_framework/ottf_test_config.h)
- [sw/device/lib/testing/test_framework/ujson_ottf.c](sw/device/lib/testing/test_framework/ujson_ottf.c)
- [sw/device/lib/ujson/example_roundtrip.c](sw/device/lib/ujson/example_roundtrip.c)
- [sw/device/lib/ujson/test_helpers.h](sw/device/lib/ujson/test_helpers.h)
- [sw/device/sca/aes_serial.c](sw/device/sca/aes_serial.c)
- [sw/device/sca/ecc256_sign_serial.c](sw/device/sca/ecc256_sign_serial.c)
- [sw/device/sca/ecc384_serial.c](sw/device/sca/ecc384_serial.c)
- [sw/device/sca/kmac_serial.c](sw/device/sca/kmac_serial.c)
- [sw/device/sca/otbn_vertical/otbn_vertical_serial.c](sw/device/sca/otbn_vertical/otbn_vertical_serial.c)
- [sw/device/sca/sha3_serial.c](sw/device/sca/sha3_serial.c)
- [sw/device/silicon_creator/lib/drivers/rnd_functest.c](sw/device/silicon_creator/lib/drivers/rnd_functest.c)
- [sw/device/tests/BUILD](sw/device/tests/BUILD)
- [sw/device/tests/aes_masking_off_test.c](sw/device/tests/aes_masking_off_test.c)
- [sw/device/tests/aes_smoketest.c](sw/device/tests/aes_smoketest.c)
- [sw/device/tests/aon_timer_irq_test.c](sw/device/tests/aon_timer_irq_test.c)
- [sw/device/tests/chip_power_idle_load_test.c](sw/device/tests/chip_power_idle_load_test.c)
- [sw/device/tests/chip_power_sleep_load_test.c](sw/device/tests/chip_power_sleep_load_test.c)
- [sw/device/tests/clkmgr_off_peri_test.c](sw/device/tests/clkmgr_off_peri_test.c)
- [sw/device/tests/clkmgr_off_trans_impl.c](sw/device/tests/clkmgr_off_trans_impl.c)
- [sw/device/tests/edn_auto_mode.c](sw/device/tests/edn_auto_mode.c)
- [sw/device/tests/edn_kat.c](sw/device/tests/edn_kat.c)
- [sw/device/tests/edn_sw_mode.c](sw/device/tests/edn_sw_mode.c)
- [sw/device/tests/gpio_smoketest.c](sw/device/tests/gpio_smoketest.c)
- [sw/device/tests/ottf_console_with_gpio_tx_indicator_test.c](sw/device/tests/ottf_console_with_gpio_tx_indicator_test.c)
- [sw/device/tests/power_virus_systemtest.c](sw/device/tests/power_virus_systemtest.c)
- [sw/device/tests/rstmgr_alert_info_test.c](sw/device/tests/rstmgr_alert_info_test.c)
- [sw/device/tests/rv_core_ibex_mcounteren_writable_test.c](sw/device/tests/rv_core_ibex_mcounteren_writable_test.c)
- [sw/device/tests/rv_core_ibex_mem_test.c](sw/device/tests/rv_core_ibex_mem_test.c)
- [sw/device/tests/sim_dv/BUILD](sw/device/tests/sim_dv/BUILD)
- [sw/device/tests/sim_dv/gpio_test.c](sw/device/tests/sim_dv/gpio_test.c)
- [sw/device/tests/sim_dv/spi_host_tx_rx_test.c](sw/device/tests/sim_dv/spi_host_tx_rx_test.c)
- [sw/device/tests/sim_dv/spi_passthrough_test.c](sw/device/tests/sim_dv/spi_passthrough_test.c)
- [sw/device/tests/sival/BUILD](sw/device/tests/sival/BUILD)
- [sw/device/tests/sram_ctrl_subword_access_test.c](sw/device/tests/sram_ctrl_subword_access_test.c)
- [sw/host/opentitanlib/src/console/spi.rs](sw/host/opentitanlib/src/console/spi.rs)
- [sw/host/tests/chip/ottf_console_with_gpio_tx_indicator/BUILD](sw/host/tests/chip/ottf_console_with_gpio_tx_indicator/BUILD)
- [sw/host/tests/chip/ottf_console_with_gpio_tx_indicator/src/main.rs](sw/host/tests/chip/ottf_console_with_gpio_tx_indicator/src/main.rs)

</details>



## Purpose and Scope

This document details the OpenTitan Test Framework (OTTF) and the on-device test infrastructure (`sw/device/lib/testing/test_framework`), which provides comprehensive runtime support for building and executing on-device tests across simulation (`sim_dv`, `sim_verilator`), FPGA (`fpga_cw310`, `fpga_cw340`), and physical silicon platforms. 

The scope covers:
- The `opentitan_test` Bazel macro and its parameters (`rules/opentitan/defs.bzl`)
- The OTTF entry point, execution flow, and startup libraries (`sw/device/lib/testing/test_framework:ottf_main`, `ottf_start`)
- Console subsystems supporting UART and SPI device interfaces (`ottf_console`, `ottf_console_uart`, `ottf_console_spi`)
- Interrupt service routines (`ottf_isrs`), alert handling (`ottf_alerts`), and test configuration (`ottf_test_config`)
- Test organization across simulation targets (`sim_dv`) and silicon validation suites (`sival`)

Sources:  
- `sw/device/lib/testing/test_framework/BUILD:29-236()`  
- `rules/opentitan/defs.bzl:289-391()`  

---

## Overview of the Device Testing Framework

The device testing framework coordinates test definitions, execution environment routing, artifact transformation, and target execution.

```mermaid
graph TB
    subgraph "Test_Definition"
        TEST_SRC["aes_smoketest.c"]
        OTTF_MAIN["ottf_main.c"]
        TEST_UTILS["aes_testutils.c"]
    end
    
    subgraph "Build_System"
        OPENTITAN_TEST["opentitan_test()"]
        EXEC_ENV["EARLGREY_TEST_ENVS"]
        PARAMS["fpga_params() / verilator_params()"]
    end
    
    subgraph "Execution_Environments"
        SIM_DV["sim_dv"]
        SIM_VERILATOR["sim_verilator"]
        FPGA_CW310["fpga_cw310_test_rom"]
    end
    
    TEST_SRC --> OPENTITAN_TEST
    OTTF_MAIN --> OPENTITAN_TEST
    TEST_UTILS --> OPENTITAN_TEST
    EXEC_ENV --> OPENTITAN_TEST
    PARAMS --> OPENTITAN_TEST
    
    OPENTITAN_TEST --> SIM_DV
    OPENTITAN_TEST --> SIM_VERILATOR
    OPENTITAN_TEST --> FPGA_CW310
```
Sources:  
- `sw/device/tests/BUILD:63-234()`  
- `rules/opentitan/defs.bzl:118-145()`  

---

## The OTTF (OpenTitan Test Framework) Implementation

The OTTF is a lightweight C runtime framework that initializes hardware state, sets up console I/O, configures interrupt handlers, and executes the user-defined `test_main()` function.

### Core Architecture and Execution Flow

```mermaid
graph TD
    RESET["DeviceReset"] --> CRT["ottf_start.S"]
    CRT --> MAIN["ottf_main()"]
    MAIN --> INIT_CONSOLE["ottf_console_init()"]
    INIT_CONSOLE --> INIT_ISRS["ottf_isrs_init()"]
    INIT_ISRS --> USER_TEST["test_main()"]
    USER_TEST --> REPORT_STATUS["ottf_report_test_status()"]
    REPORT_STATUS --> WFI["WFI_Loop"]
```
Sources:  
- `sw/device/lib/testing/test_framework/ottf_console.c:40-84()`  
- `sw/device/lib/testing/test_framework/BUILD:167-236()`  

### Console Subsystem over UART and SPI

The console abstraction (`ottf_console.h`) provides a unified sink interface used by logging and `ujson` command dispatchers. Depending on test configuration (`kOttfTestConfig`), the console initializes either a primary UART or a SPI device interface (`ottf_console_spi.c`).

- **UART Console**: Configured via `ottf_console_configure_uart()` [sw/device/lib/testing/test_framework/ottf_console.c:55()] using primary UART registers (`dt_uart_primary_reg_block`). Optional flow control is managed via `ottf_console_uart_flow_control_enable()` [sw/device/lib/testing/test_framework/ottf_console.c:58()].
- **SPI Device Console**: Configured via `ottf_console_configure_spi_device()` [sw/device/lib/testing/test_framework/ottf_console.c:64()] utilizing the SPI device flash buffer for data transmission. Framing headers include magic numbers (`kSpiDeviceFrameMagicNumber = 0xa5a5beef`) [sw/device/lib/testing/test_framework/ottf_console_spi.c:31()] to synchronize data transfer with host-side tools like `opentitantool`.

Sources:  
- `sw/device/lib/testing/test_framework/ottf_console.c:40-96()`  
- `sw/device/lib/testing/test_framework/ottf_console_spi.c:23-42()`  

### Interrupt Service Routines (ISRs) and Alerts

- **ISRs (`ottf_isrs.c`)**: Defines exception and interrupt vectors, hooking into the RISC-V PLIC (Platform-Level Interrupt Controller) via `dif_rv_plic` [sw/device/lib/testing/test_framework/BUILD:187()].
- **Alerts (`ottf_alerts.c`)**: Integrates with the alert handler IP (`dif_alert_handler`) to capture hardware security alerts, classifying them and routing them to test failure handlers or panic loops.

Sources:  
- `sw/device/lib/testing/test_framework/ottf_isrs.c`  
- `sw/device/lib/testing/test_framework/BUILD:167-198()`  

### Linker Scripts

The OTTF utilizes specialized linker scripts (`ottf_common.ld`, `ottf_silicon_owner_a.ld`, etc.) defined under `sw/device/lib/testing/test_framework/` to segment memory regions into creator slots, owner slots, static critical sections, and coverage zones.

Sources:  
- `sw/device/lib/testing/test_framework/BUILD:62-138()`  

---

## Test Definition Through `opentitan_test` Bazel Macro

The `opentitan_test` macro encapsulates compilation, linking, signing, and execution environment expansion for device tests.

### Key Parameters

| Parameter | Type | Description |
| --- | --- | --- |
| `name` | String | Target name for the test binary and execution wrapper. |
| `srcs` | List | Source files containing `test_main()`. |
| `exec_env` | Dictionary | Mapping of execution environments (e.g., `EARLGREY_TEST_ENVS`) to platform-specific overrides. |
| `deps` | List | Bazel dependencies, including `//sw/device/lib/testing/test_framework:ottf_main`. |
| `kind` | String | Special execution stage kind, such as `"rom"` for tests executing within the ROM boot stage. |
| `linker_script` | Target | Custom linker script target if standard OTTF scripts are not used. |

Sources:  
- `sw/device/tests/BUILD:66-87()`  
- `rules/opentitan/defs.bzl:289-391()`  

---

## Test Organization: Simulation DV (`sim_dv`) and Silicon Validation (`sival`)

Tests are organized into distinct directories based on target execution capabilities:

- **Simulation DV (`sw/device/tests/sim_dv/`)**: Tests that rely on DV-specific backdoors, DPI-C models, or memory initialization hooks (e.g., `i2c_host_tx_rx_test.c`, `flash_init_test.c`) [sw/device/tests/sim_dv/BUILD:9-102()].
- **Silicon Validation (`sw/device/tests/sival/`)**: Tests structured into validation tiers (`sv1`, `sv2`, `sv3`) targeting physical FPGA boards and silicon production environments.

Sources:  
- `sw/device/tests/sim_dv/BUILD:1-187()`  
- `hw/top_earlgrey/data/chip_testplan.hjson:18-22()`  

---

# Code Entity Mapping Diagrams

### OTTF Initialization and Console Routing

```mermaid
graph TD
    ENTRY["ottf_main()"] --> INIT["ottf_console_init()"]
    INIT --> CHECK_TYPE{"kOttfTestConfig.console.type"}
    CHECK_TYPE -->|kOttfConsoleUart| UART["ottf_console_configure_uart()"]
    CHECK_TYPE -->|kOttfConsoleSpiDevice| SPI["ottf_console_configure_spi_device()"]
    CHECK_TYPE -->|default| NULL["ottf_console_configure_null()"]
    UART --> SINK["base_set_stdout()"]
    SPI --> SINK
```
Sources:  
- `sw/device/lib/testing/test_framework/ottf_console.c:40-84()`  

### Bazel Test Macro and Execution Environment Integration

```mermaid
graph LR
    MACRO["opentitan_test()"] --> DICT["EARLGREY_TEST_ENVS"]
    DICT --> SIMDV["//hw/top_earlgrey:sim_dv"]
    DICT --> VERILATOR["//hw/top_earlgrey:sim_verilator"]
    DICT --> CW310["//hw/top_earlgrey:fpga_cw310_test_rom"]
    SIMDV --> RUNNER["dvsim.py"]
    VERILATOR --> VBIN["sim_verilator binary"]
    CW310 --> TOOL["opentitantool"]
```
Sources:  
- `sw/device/tests/BUILD:66-111()`  
- `rules/opentitan/defs.bzl:118-145()`  

---

# References

- `sw/device/tests/BUILD` — Test target definitions and `opentitan_test` instantiations  
- `sw/device/lib/testing/test_framework/BUILD` — OTTF library targets, linker scripts, and ISR modules  
- `sw/device/lib/testing/test_framework/ottf_console.c` — Console initialization and buffer routing  
- `sw/device/lib/testing/test_framework/ottf_console_spi.c` — SPI device console packet framing  
- `rules/opentitan/defs.bzl` — Macro definitions and environment collections (`EARLGREY_TEST_ENVS`)

---


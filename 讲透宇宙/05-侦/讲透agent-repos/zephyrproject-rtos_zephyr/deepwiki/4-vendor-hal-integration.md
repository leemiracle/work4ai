<!-- source: DeepWiki mcp.deepwiki.com · repo zephyrproject-rtos/zephyr · page 4 Vendor HAL Integration · fetched 2026-11-19 -->

# Vendor HAL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/ezurio/bl54l15_dvk/doc/bl54l15_dvk.rst](boards/ezurio/bl54l15_dvk/doc/bl54l15_dvk.rst)
- [boards/nordic/nrf21540dk/doc/index.rst](boards/nordic/nrf21540dk/doc/index.rst)
- [boards/nordic/nrf51dk/doc/index.rst](boards/nordic/nrf51dk/doc/index.rst)
- [boards/nordic/nrf51dongle/doc/index.rst](boards/nordic/nrf51dongle/doc/index.rst)
- [boards/nordic/nrf52833dk/doc/index.rst](boards/nordic/nrf52833dk/doc/index.rst)
- [boards/nordic/nrf52840dk/doc/index.rst](boards/nordic/nrf52840dk/doc/index.rst)
- [boards/nordic/nrf52840dongle/doc/index.rst](boards/nordic/nrf52840dongle/doc/index.rst)
- [boards/nordic/nrf52dk/doc/index.rst](boards/nordic/nrf52dk/doc/index.rst)
- [boards/nordic/nrf5340dk/doc/index.rst](boards/nordic/nrf5340dk/doc/index.rst)
- [boards/nordic/nrf54h20dk/doc/index.rst](boards/nordic/nrf54h20dk/doc/index.rst)
- [boards/nordic/nrf54l15dk/Kconfig](boards/nordic/nrf54l15dk/Kconfig)
- [boards/nordic/nrf54l15dk/doc/index.rst](boards/nordic/nrf54l15dk/doc/index.rst)
- [boards/nordic/nrf54lm20dk/Kconfig](boards/nordic/nrf54lm20dk/Kconfig)
- [boards/nordic/nrf54lm20dk/doc/index.rst](boards/nordic/nrf54lm20dk/doc/index.rst)
- [boards/nordic/nrf7120dk/doc/index.rst](boards/nordic/nrf7120dk/doc/index.rst)
- [boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig](boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig)
- [boards/u-blox/ubx_evknorab2/Kconfig](boards/u-blox/ubx_evknorab2/Kconfig)
- [boards/u-blox/ubx_evknorab2/Kconfig.defconfig](boards/u-blox/ubx_evknorab2/Kconfig.defconfig)
- [boards/u-blox/ubx_evknorab2/Kconfig.ubx_evknorab2](boards/u-blox/ubx_evknorab2/Kconfig.ubx_evknorab2)
- [boards/u-blox/ubx_evknorab2/board.yml](boards/u-blox/ubx_evknorab2/board.yml)
- [boards/u-blox/ubx_evknorab2/doc/index.rst](boards/u-blox/ubx_evknorab2/doc/index.rst)
- [boards/u-blox/ubx_evknorab2/nrf54l_05_10_15_cpuapp_common.dtsi](boards/u-blox/ubx_evknorab2/nrf54l_05_10_15_cpuapp_common.dtsi)
- [boards/u-blox/ubx_evknorab2/support/nrf54l_05_10_15_cpuflpr.JLinkScript](boards/u-blox/ubx_evknorab2/support/nrf54l_05_10_15_cpuflpr.JLinkScript)
- [boards/u-blox/ubx_evknorab2/ubx_evknorab2_common.dtsi](boards/u-blox/ubx_evknorab2/ubx_evknorab2_common.dtsi)
- [boards/u-blox/ubx_evknorab2/ubx_evknorab2_nrf54l05_cpuapp.dts](boards/u-blox/ubx_evknorab2/ubx_evknorab2_nrf54l05_cpuapp.dts)
- [boards/u-blox/ubx_evknorab2/ubx_evknorab2_nrf54l05_cpuapp.yaml](boards/u-blox/ubx_evknorab2/ubx_evknorab2_nrf54l05_cpuapp.yaml)
- [drivers/counter/CMakeLists.txt](drivers/counter/CMakeLists.txt)
- [drivers/counter/Kconfig](drivers/counter/Kconfig)
- [drivers/counter/Kconfig.k3_rtc_counter](drivers/counter/Kconfig.k3_rtc_counter)
- [drivers/counter/Kconfig.mchp](drivers/counter/Kconfig.mchp)
- [drivers/counter/Kconfig.mcux_wake_timer](drivers/counter/Kconfig.mcux_wake_timer)
- [drivers/counter/Kconfig.renesas_rz](drivers/counter/Kconfig.renesas_rz)
- [drivers/counter/Kconfig.silabs](drivers/counter/Kconfig.silabs)
- [drivers/counter/counter_handlers.c](drivers/counter/counter_handlers.c)
- [drivers/counter/counter_k3_rtc.c](drivers/counter/counter_k3_rtc.c)
- [drivers/counter/counter_mchp_rtc_g1.c](drivers/counter/counter_mchp_rtc_g1.c)
- [drivers/counter/counter_mchp_tc_g1.c](drivers/counter/counter_mchp_tc_g1.c)
- [drivers/counter/counter_mchp_tc_g2.c](drivers/counter/counter_mchp_tc_g2.c)
- [drivers/counter/counter_mcux_wake_timer.c](drivers/counter/counter_mcux_wake_timer.c)
- [drivers/counter/counter_renesas_rza2m_ostm.c](drivers/counter/counter_renesas_rza2m_ostm.c)
- [drivers/counter/counter_silabs_protimer.c](drivers/counter/counter_silabs_protimer.c)
- [drivers/counter/counter_silabs_timer.c](drivers/counter/counter_silabs_timer.c)
- [drivers/ethernet/Kconfig.sam_gmac](drivers/ethernet/Kconfig.sam_gmac)
- [drivers/ethernet/Kconfig.w5500](drivers/ethernet/Kconfig.w5500)
- [drivers/ethernet/dsa/CMakeLists.txt](drivers/ethernet/dsa/CMakeLists.txt)
- [drivers/ethernet/dsa/Kconfig](drivers/ethernet/dsa/Kconfig)
- [drivers/ethernet/eth_e1000.c](drivers/ethernet/eth_e1000.c)
- [drivers/ethernet/eth_nxp_s32_netc_psi.c](drivers/ethernet/eth_nxp_s32_netc_psi.c)
- [drivers/ethernet/eth_renesas_ra.c](drivers/ethernet/eth_renesas_ra.c)
- [drivers/ethernet/eth_sam_gmac.c](drivers/ethernet/eth_sam_gmac.c)
- [drivers/ethernet/eth_sam_gmac_priv.h](drivers/ethernet/eth_sam_gmac_priv.h)
- [drivers/ethernet/eth_sensry_sy1xx_mac.c](drivers/ethernet/eth_sensry_sy1xx_mac.c)
- [drivers/ethernet/eth_w5500.c](drivers/ethernet/eth_w5500.c)
- [drivers/ethernet/eth_w5500_priv.h](drivers/ethernet/eth_w5500_priv.h)
- [drivers/ethernet/eth_w6100.c](drivers/ethernet/eth_w6100.c)
- [drivers/ethernet/eth_xmc4xxx.c](drivers/ethernet/eth_xmc4xxx.c)
- [drivers/memc/memc_silabs_siwx91x_qspi.c](drivers/memc/memc_silabs_siwx91x_qspi.c)
- [dts/bindings/arm/nxp,nbu.yaml](dts/bindings/arm/nxp,nbu.yaml)
- [dts/bindings/counter/renesas,rza2m-ostm-counter.yaml](dts/bindings/counter/renesas,rza2m-ostm-counter.yaml)
- [dts/bindings/counter/silabs,protimer.yaml](dts/bindings/counter/silabs,protimer.yaml)
- [dts/bindings/ethernet/wiznet,w5500.yaml](dts/bindings/ethernet/wiznet,w5500.yaml)
- [include/zephyr/drivers/counter.h](include/zephyr/drivers/counter.h)
- [modules/hal_infineon/CMakeLists.txt](modules/hal_infineon/CMakeLists.txt)
- [modules/hal_infineon/btstack-integration/CMakeLists.txt](modules/hal_infineon/btstack-integration/CMakeLists.txt)
- [modules/hal_infineon/infineon_kconfig.h](modules/hal_infineon/infineon_kconfig.h)
- [modules/hal_infineon/mtb-dsl-pse8xxgp/CMakeLists.txt](modules/hal_infineon/mtb-dsl-pse8xxgp/CMakeLists.txt)
- [modules/hal_infineon/mtb-hal-cat1/CMakeLists.txt](modules/hal_infineon/mtb-hal-cat1/CMakeLists.txt)
- [modules/hal_infineon/mtb-pdl-cat1/CMakeLists.txt](modules/hal_infineon/mtb-pdl-cat1/CMakeLists.txt)
- [modules/hal_infineon/mtb-pdl-cat2/CMakeLists.txt](modules/hal_infineon/mtb-pdl-cat2/CMakeLists.txt)
- [modules/hal_infineon/mtb-pdl-cat2/include/cy_device_headers.h](modules/hal_infineon/mtb-pdl-cat2/include/cy_device_headers.h)
- [modules/hal_infineon/mtb-srf/CMakeLists.txt](modules/hal_infineon/mtb-srf/CMakeLists.txt)
- [modules/hal_infineon/mtb-template-cat1/CMakeLists.txt](modules/hal_infineon/mtb-template-cat1/CMakeLists.txt)
- [modules/hal_infineon/mtb-template-cat2/CMakeLists.txt](modules/hal_infineon/mtb-template-cat2/CMakeLists.txt)
- [modules/hal_infineon/mtb-template-pse8xxgp/CMakeLists.txt](modules/hal_infineon/mtb-template-pse8xxgp/CMakeLists.txt)
- [modules/hal_infineon/serial-memory/CMakeLists.txt](modules/hal_infineon/serial-memory/CMakeLists.txt)
- [modules/hal_infineon/zephyr-ifx-cycfg/CMakeLists.txt](modules/hal_infineon/zephyr-ifx-cycfg/CMakeLists.txt)
- [modules/hal_nordic/nrfx/CMakeLists.txt](modules/hal_nordic/nrfx/CMakeLists.txt)
- [modules/hal_nxp/mcux/mcux-sdk-ng/components/components.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/components/components.cmake)
- [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake)
- [modules/hal_nxp/mcux/mcux-sdk-ng/middleware/bluetooth_controller.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/middleware/bluetooth_controller.cmake)
- [modules/hal_nxp/mcux/mcux-sdk-ng/middleware/connectivity_framework.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/middleware/connectivity_framework.cmake)
- [modules/hal_silabs/wiseconnect/nwp_fw_version.c](modules/hal_silabs/wiseconnect/nwp_fw_version.c)
- [soc/microchip/sam/sama7/sama7g5/soc.c](soc/microchip/sam/sama7/sama7g5/soc.c)
- [soc/nordic/common/gppi_init.c](soc/nordic/common/gppi_init.c)
- [soc/nordic/common/nrfx_gppi_sd2ppi_global.c](soc/nordic/common/nrfx_gppi_sd2ppi_global.c)
- [soc/nordic/common/nrfx_gppi_sd2ppi_global.h](soc/nordic/common/nrfx_gppi_sd2ppi_global.h)
- [soc/nordic/nrf54l/Kconfig](soc/nordic/nrf54l/Kconfig)
- [soc/nordic/nrf54l/Kconfig.defconfig.nrf54lm20_a_b_cpuapp](soc/nordic/nrf54l/Kconfig.defconfig.nrf54lm20_a_b_cpuapp)
- [soc/nordic/nrf54l/Kconfig.defconfig.nrf54lm20_a_b_cpuflpr](soc/nordic/nrf54l/Kconfig.defconfig.nrf54lm20_a_b_cpuflpr)
- [soc/nordic/nrf54l/Kconfig.soc](soc/nordic/nrf54l/Kconfig.soc)
- [soc/nordic/nrf54l/Kconfig.sysbuild](soc/nordic/nrf54l/Kconfig.sysbuild)
- [soc/nordic/soc.yml](soc/nordic/soc.yml)
- [soc/nxp/common/CMakeLists.txt](soc/nxp/common/CMakeLists.txt)
- [soc/nxp/common/nxp_nbu.c](soc/nxp/common/nxp_nbu.c)
- [soc/nxp/mcx/mcxw/CMakeLists.txt](soc/nxp/mcx/mcxw/CMakeLists.txt)
- [soc/nxp/rw/Kconfig.defconfig](soc/nxp/rw/Kconfig.defconfig)
- [west.yml](west.yml)

</details>



## Purpose and Scope

This document describes how vendor-specific Hardware Abstraction Layers (HALs) are integrated into Zephyr RTOS and how they interact with Zephyr's native driver infrastructure. Vendor HALs provide low-level hardware access routines for specific SoC families (STM32, NXP, Silicon Labs, Nordic, etc.) and are managed as external modules through the West meta-tool.

For information about the West manifest system that pulls in HAL modules, see [West Manifest and Module Dependencies](#1.1). For details on specific vendor implementations, see child pages: [NXP MCUX SDK Integration](#4.1), [STM32 HAL and LL Drivers](#4.2), [Silicon Labs WiseConnect Integration](#4.3), and [Nordic UICR Generation](#4.4).

This page focuses on the architectural patterns and integration mechanisms common across vendor HALs, using STM32, NXP, and Nordic as primary examples.

## HAL Module Architecture

Vendor HALs are integrated into Zephyr as external Git repositories defined in the West manifest. Each HAL provides vendor-specific peripheral drivers, startup code, CMSIS headers, and middleware components.

### HAL Module Structure in West Manifest

```mermaid
graph TB
    subgraph "west.yml Manifest"
        WEST["west.yml<br/>Manifest Definition"]
    end
    
    subgraph "HAL Modules"
        HAL_NXP["hal_nxp<br/>modules/hal/nxp<br/>revision: f2a28824"]
        HAL_STM32["hal_stm32<br/>modules/hal/stm32<br/>revision: e05bb470"]
        HAL_SILABS["hal_silabs<br/>modules/hal/silabs<br/>revision: 6bde23d6"]
        HAL_NORDIC["hal_nordic<br/>modules/hal/nordic<br/>revision: 18da0cc9"]
        HAL_INFINEON["hal_infineon<br/>modules/hal/infineon<br/>revision: a5c0f895"]
    end
    
    subgraph "Zephyr Drivers"
        DRV_VIDEO["drivers/video/<br/>video_stm32_dcmipp.c"]
        DRV_COUNTER["drivers/counter/<br/>counter_mcux_ctimer.c<br/>counter_nrfx_rtc.c"]
        DRV_ETH["drivers/ethernet/<br/>eth_sam_gmac.c"]
    end
    
    subgraph "SoC Integration"
        SOC_NORDIC["soc/nordic/common/<br/>gppi_init.c"]
        SOC_INFINEON["modules/hal_infineon/<br/>ifx_cycfg_init.c"]
    end
    
    WEST --> HAL_NXP
    WEST --> HAL_STM32
    WEST --> HAL_SILABS
    WEST --> HAL_NORDIC
    WEST --> HAL_INFINEON
    
    HAL_NXP --> DRV_COUNTER
    HAL_NORDIC --> DRV_COUNTER
    HAL_NORDIC --> SOC_NORDIC
    HAL_INFINEON --> SOC_INFINEON
```

Sources: [west.yml:205-217](), [west.yml:149-153](), [west.yml:190-194]()

### HAL Module Properties

| Property | Description | Example |
|----------|-------------|---------|
| `name` | Module identifier | `hal_nordic`, `hal_nxp` |
| `revision` | Git commit hash for reproducibility | `18da0cc9726f8759c627dba3180b3ba9294e433c` |
| `path` | Local installation path | `modules/hal/nordic`, `modules/hal/nxp` |
| `groups` | Optional grouping for filtering | `hal` |

Sources: [west.yml:205-209](), [west.yml:215-217]()

## Integration Patterns Overview

### HAL to Zephyr Driver Mapping

Vendor HALs are typically mapped to Zephyr drivers via CMake and Kconfig. Zephyr drivers act as shims that translate generic Zephyr APIs into vendor-specific HAL calls.

```mermaid
graph LR
    subgraph "Zephyr API Space"
        API_COUNTER["counter.h<br/>counter_start()<br/>counter_set_top_value()"]
    end

    subgraph "Zephyr Driver Shim"
        SHIM_NXP["counter_mcux_ctimer.c<br/>Translates to NXP SDK"]
        SHIM_NRF["counter_nrfx_rtc.c<br/>Translates to nrfx"]
    end

    subgraph "Vendor HAL Space"
        HAL_NXP_SDK["fsl_ctimer.c<br/>CTIMER_Start()"]
        HAL_NRFX["nrfx_rtc.c<br/>nrfx_rtc_counter_get()"]
    end

    API_COUNTER --> SHIM_NXP
    API_COUNTER --> SHIM_NRF
    SHIM_NXP --> HAL_NXP_SDK
    SHIM_NRF --> HAL_NRFX
```

Sources: [include/zephyr/drivers/counter.h:1-250](), [drivers/counter/CMakeLists.txt:40-60](), [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake:17-50]()

## NXP MCUX SDK Integration Patterns

### MCUX Component Selection

NXP uses a component-based system where specific SDK drivers are enabled based on Zephyr Kconfig selections. This is managed in `drivers.cmake`.

| Zephyr Kconfig | MCUX SDK Component | MCUX Driver File |
|----------------|-------------------|------------------|
| `CONFIG_ADC_MCUX_LPADC` | `driver.lpadc` | `fsl_lpadc.c` |
| `CONFIG_I2C_MCUX_LPI2C` | `driver.lpflexcomm_lpi2c` | `fsl_lpflexcomm.c` |
| `CONFIG_UART_MCUX_LPUART` | `driver.lpflexcomm_lpuart` | `fsl_lpuart.c` |
| `CONFIG_CAN_MCUX_FLEXCAN` | `driver.flexcan` | `fsl_flexcan.c` |

Sources: [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake:16-55]()

## Nordic nrfx Integration Patterns

### nrfx System Initialization

Nordic SoCs utilize the `nrfx` HAL for peripheral management. A key integration point is the initialization of the General Purpose Programmable Peripheral Interconnect (GPPI), which allows hardware events to trigger tasks across different peripheral domains.

```mermaid
graph TD
    subgraph "SoC Initialization"
        SYS_INIT["SYS_INIT(gppi_init, ...)<br/>soc/nordic/common/gppi_init.c"]
    end

    subgraph "nrfx GPPI Layer"
        NRFX_INIT["nrfx_gppi_init()"]
        NRFX_CH["nrfx_gppi_channel_init()"]
        NRFX_GRP["nrfx_gppi_groups_init()"]
    end

    subgraph "Hardware Domains"
        DPPIC0["DPPIC00 (App Domain)"]
        DPPIC1["DPPIC10 (Radio Domain)"]
    end

    SYS_INIT --> NRFX_INIT
    NRFX_INIT --> NRFX_CH
    NRFX_INIT --> NRFX_GRP
    NRFX_CH --> DPPIC0
    NRFX_CH --> DPPIC1
```

Sources: [soc/nordic/common/gppi_init.c:16-155](), [modules/hal_nordic/nrfx/CMakeLists.txt:31-100]()

## Infineon PDL Integration

Infineon integration uses the Peripheral Driver Library (PDL) and Configuration Configurator (CyCfg) headers. Drivers are selected using `zephyr_library_sources_ifdef` based on `CONFIG_USE_INFINEON_*` symbols.

| Feature | PDL Source File | Kconfig Symbol |
|---------|-----------------|----------------|
| I2C | `cy_scb_i2c.c` | `CONFIG_USE_INFINEON_I2C` |
| SPI | `cy_scb_spi.c` | `CONFIG_USE_INFINEON_SPI` |
| RTC | `cy_rtc.c` | `CONFIG_USE_INFINEON_RTC` |
| DMA | `cy_dma.c` | `CONFIG_USE_INFINEON_DMA` |

Sources: [modules/hal_infineon/mtb-dsl-pse8xxgp/CMakeLists.txt:40-70](), [modules/hal_infineon/zephyr-ifx-cycfg/CMakeLists.txt:1-40]()

## Common Integration Techniques

### DMA and Memory Management

Many vendor HALs require specific memory alignment or non-cacheable regions for DMA descriptors. Zephyr drivers often use the `__nocache` or `__aligned` attributes to satisfy these requirements.

**Example: Atmel SAM GMAC RX Descriptors**
```c
static struct gmac_desc rx_desc_que[PRIORITY_QUEUE_RX_DESC_COUNT]
    __nocache __aligned(GMAC_DESC_ALIGNMENT);
```

Sources: [drivers/ethernet/eth_sam_gmac.c:153-162]()

### Summary of Integration Points

1.  **West Manifest**: Pins HAL modules to specific revisions for stability.
2.  **CMake Modules**: Conditionally include vendor source files based on Zephyr Kconfig.
3.  **SoC Init**: System-level initialization (clocks, GPPI, MDK) performed during `PRE_KERNEL_1` or `EARLY` phases.
4.  **Driver Shims**: Native Zephyr drivers implement standard APIs (UART, SPI, Counter) by calling HAL-specific functions.
5.  **Device Tree**: Hardware addresses and IRQ numbers are extracted from DTS and passed to HAL configuration structures.

For details on specific vendor implementations, see:
*   [NXP MCUX SDK Integration](#4.1)
*   [STM32 HAL and LL Drivers](#4.2)
*   [Silicon Labs WiseConnect Integration](#4.3)
*   [Nordic UICR Generation](#4.4)

---


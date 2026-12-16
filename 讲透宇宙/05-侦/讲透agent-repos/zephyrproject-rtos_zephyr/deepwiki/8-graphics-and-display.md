<!-- source: DeepWiki mcp.deepwiki.com · repo zephyrproject-rtos/zephyr · page 8 Graphics and Display · fetched 2026-11-19 -->

# Graphics and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Kconfig.zephyr](Kconfig.zephyr)
- [boards/seeed/reterminal_e1002/Kconfig](boards/seeed/reterminal_e1002/Kconfig)
- [boards/seeed/reterminal_e1002/Kconfig.reterminal_e1002](boards/seeed/reterminal_e1002/Kconfig.reterminal_e1002)
- [boards/seeed/reterminal_e1002/Kconfig.sysbuild](boards/seeed/reterminal_e1002/Kconfig.sysbuild)
- [boards/seeed/reterminal_e1002/board.cmake](boards/seeed/reterminal_e1002/board.cmake)
- [boards/seeed/reterminal_e1002/board.yml](boards/seeed/reterminal_e1002/board.yml)
- [boards/seeed/reterminal_e1002/doc/img/reterminal_e1002.webp](boards/seeed/reterminal_e1002/doc/img/reterminal_e1002.webp)
- [boards/seeed/reterminal_e1002/doc/index.rst](boards/seeed/reterminal_e1002/doc/index.rst)
- [boards/seeed/reterminal_e1002/reterminal_e1002-pinctrl.dtsi](boards/seeed/reterminal_e1002/reterminal_e1002-pinctrl.dtsi)
- [boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.dts](boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.dts)
- [boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.yaml](boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.yaml)
- [boards/seeed/reterminal_e1002/reterminal_e1002_appcpu_defconfig](boards/seeed/reterminal_e1002/reterminal_e1002_appcpu_defconfig)
- [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts](boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts)
- [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.yaml](boards/seeed/reterminal_e1002/reterminal_e1002_procpu.yaml)
- [boards/solderedelectronics/inkplate_6color/inkplate_6color_procpu.dts](boards/solderedelectronics/inkplate_6color/inkplate_6color_procpu.dts)
- [cmake/bintools/gnu/target_bintools.cmake](cmake/bintools/gnu/target_bintools.cmake)
- [cmake/compiler/arcmwdt/compiler_flags.cmake](cmake/compiler/arcmwdt/compiler_flags.cmake)
- [cmake/compiler/clang/target_arm.cmake](cmake/compiler/clang/target_arm.cmake)
- [cmake/emu/qemu.cmake](cmake/emu/qemu.cmake)
- [cmake/gcc-m-fpu.cmake](cmake/gcc-m-fpu.cmake)
- [cmake/linker/iar/config_file_script.cmake](cmake/linker/iar/config_file_script.cmake)
- [cmake/linker_script/arm/linker.cmake](cmake/linker_script/arm/linker.cmake)
- [cmake/llext-edk.cmake](cmake/llext-edk.cmake)
- [cmake/modules/FindCcache.cmake](cmake/modules/FindCcache.cmake)
- [cmake/modules/FindTargetTools.cmake](cmake/modules/FindTargetTools.cmake)
- [cmake/modules/extensions.cmake](cmake/modules/extensions.cmake)
- [cmake/modules/git.cmake](cmake/modules/git.cmake)
- [cmake/modules/kernel.cmake](cmake/modules/kernel.cmake)
- [cmake/modules/zephyr_default.cmake](cmake/modules/zephyr_default.cmake)
- [cmake/sca/eclair/ECL/analysis.ecl](cmake/sca/eclair/ECL/analysis.ecl)
- [cmake/sca/eclair/ECL/deviations.ecl](cmake/sca/eclair/ECL/deviations.ecl)
- [cmake/sca/eclair/ECL/zephyr_common_config.ecl](cmake/sca/eclair/ECL/zephyr_common_config.ecl)
- [cmake/toolchain/iar/Kconfig.defconfig](cmake/toolchain/iar/Kconfig.defconfig)
- [doc/services/connectivity/networking/networking_with_multiple_instances.rst](doc/services/connectivity/networking/networking_with_multiple_instances.rst)
- [drivers/display/CMakeLists.txt](drivers/display/CMakeLists.txt)
- [drivers/display/Kconfig](drivers/display/Kconfig)
- [drivers/display/Kconfig.ac057tc1](drivers/display/Kconfig.ac057tc1)
- [drivers/display/Kconfig.ed2208_gca](drivers/display/Kconfig.ed2208_gca)
- [drivers/display/Kconfig.hx8353e](drivers/display/Kconfig.hx8353e)
- [drivers/display/Kconfig.it8951](drivers/display/Kconfig.it8951)
- [drivers/display/Kconfig.rpi_bcm2711_fb](drivers/display/Kconfig.rpi_bcm2711_fb)
- [drivers/display/display_ac057tc1.c](drivers/display/display_ac057tc1.c)
- [drivers/display/display_ed2208_gca.c](drivers/display/display_ed2208_gca.c)
- [drivers/display/display_hx8353e.c](drivers/display/display_hx8353e.c)
- [drivers/display/display_it8951.c](drivers/display/display_it8951.c)
- [drivers/display/display_rpi_bcm2711_fb.c](drivers/display/display_rpi_bcm2711_fb.c)
- [dts/bindings/display/eink,ac057tc1.yaml](dts/bindings/display/eink,ac057tc1.yaml)
- [dts/bindings/display/eink,ed2208-gca.yaml](dts/bindings/display/eink,ed2208-gca.yaml)
- [dts/bindings/display/himax,hx8353e.yaml](dts/bindings/display/himax,hx8353e.yaml)
- [dts/bindings/display/ite,it8951.yaml](dts/bindings/display/ite,it8951.yaml)
- [dts/bindings/display/panel/zephyr,panel-color-palette.yaml](dts/bindings/display/panel/zephyr,panel-color-palette.yaml)
- [dts/bindings/display/raspberrypi,bcm2711-framebuffer.yaml](dts/bindings/display/raspberrypi,bcm2711-framebuffer.yaml)
- [include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld](include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld)
- [include/zephyr/arch/arm/cortex_m/scripts/linker.ld](include/zephyr/arch/arm/cortex_m/scripts/linker.ld)
- [include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h](include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h)
- [include/zephyr/arch/arm64/scripts/linker.ld](include/zephyr/arch/arm64/scripts/linker.ld)
- [include/zephyr/arch/mips/linker.ld](include/zephyr/arch/mips/linker.ld)
- [include/zephyr/arch/openrisc/linker.ld](include/zephyr/arch/openrisc/linker.ld)
- [include/zephyr/arch/riscv/common/linker.ld](include/zephyr/arch/riscv/common/linker.ld)
- [include/zephyr/arch/rx/linker.ld](include/zephyr/arch/rx/linker.ld)
- [include/zephyr/arch/x86/memory.ld](include/zephyr/arch/x86/memory.ld)
- [include/zephyr/drivers/display.h](include/zephyr/drivers/display.h)
- [include/zephyr/drivers/display/ac057tc1.h](include/zephyr/drivers/display/ac057tc1.h)
- [include/zephyr/drivers/display/ed2208-gca.h](include/zephyr/drivers/display/ed2208-gca.h)
- [include/zephyr/dt-bindings/display/panel.h](include/zephyr/dt-bindings/display/panel.h)
- [include/zephyr/kernel/internal/mm.h](include/zephyr/kernel/internal/mm.h)
- [include/zephyr/linker/linker-tool-gcc.h](include/zephyr/linker/linker-tool-gcc.h)
- [include/zephyr/sys/byteorder.h](include/zephyr/sys/byteorder.h)
- [include/zephyr/toolchain/gcc.h](include/zephyr/toolchain/gcc.h)
- [misc/llext_edk/CMakeLists.txt](misc/llext_edk/CMakeLists.txt)
- [scripts/build/gen_offset_header.py](scripts/build/gen_offset_header.py)
- [scripts/schemas/build-schema.yml](scripts/schemas/build-schema.yml)
- [tests/drivers/build_all/display/app.overlay](tests/drivers/build_all/display/app.overlay)
- [tests/drivers/build_all/display/prj.conf](tests/drivers/build_all/display/prj.conf)
- [tests/kernel/common/testcase.yaml](tests/kernel/common/testcase.yaml)

</details>



This document covers the graphics and display subsystem in Zephyr RTOS, focusing on video capture interfaces and display driver infrastructure. For detailed information about the LVGL graphics library integration, see [LVGL Graphics Library](#8.1). For display output driver framework details, see [Display Driver Framework](#8.2).

The graphics and display subsystem provides:
- **Video Capture**: Hardware interfaces for capturing video frames from cameras and sensors.
- **Display Output**: Driver framework for controlling display panels and framebuffers [include/zephyr/drivers/display.h:18-29]().
- **Graphics Library Integration**: Support for LVGL and other graphics libraries via the `DISPLAY` menuconfig [drivers/display/Kconfig:6-11]().
- **Pixel Format Management**: Standardized definitions for RGB, ARGB, Mono, and Greyscale formats [include/zephyr/drivers/display.h:49-249]().

## Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        LVGL["LVGL Graphics Library<br/>(see page 8.1)"]
    end
    
    subgraph "Video API Layer"
        VIDEO_API["Video Device API<br/>video_format<br/>video_buffer"]
        DISPLAY_API["Display API<br/>display_write<br/>display_get_capabilities"]
    end
    
    subgraph "STM32 Video Capture Drivers"
        DCMIPP["video_stm32_dcmipp<br/>3-pipe architecture"]
        DCMI["video_stm32_dcmi<br/>Single-pipe capture"]
    end
    
    subgraph "Display Drivers"
        DISPLAY_DRV["Display Drivers<br/>(see page 8.2)"]
        MIPI_DBI["MIPI DBI SPI/I80<br/>zephyr,mipi-dbi-spi"]
    end
    
    subgraph "Hardware Abstraction"
        HAL_STM32["STM32 HAL/LL"]
        DMA_ENGINE["DMA Controller"]
    end
    
    subgraph "Hardware"
        DCMIPP_HW["DCMIPP Peripheral"]
        DCMI_HW["DCMI Peripheral"]
        CAMERA["Camera Sensor"]
        PANEL["Display Panel<br/>(ILI9341, ST7789V, etc)"]
    end
    
    APP --> VIDEO_API
    APP --> DISPLAY_API
    LVGL --> DISPLAY_API
    
    VIDEO_API --> DCMIPP
    VIDEO_API --> DCMI
    DISPLAY_API --> DISPLAY_DRV
    
    DISPLAY_DRV --> MIPI_DBI
    DCMIPP --> HAL_STM32
    DCMI --> HAL_STM32
    
    HAL_STM32 --> DMA_ENGINE
    
    HAL_STM32 --> DCMIPP_HW
    HAL_STM32 --> DCMI_HW
    
    DCMIPP_HW --> CAMERA
    DCMI_HW --> CAMERA
    MIPI_DBI --> PANEL
```

Sources: [include/zephyr/drivers/display.h:18-35](), [drivers/display/CMakeLists.txt:1-75](), [tests/drivers/build_all/display/app.overlay:38-45]()

## Display Driver Infrastructure

The display subsystem is enabled via `CONFIG_DISPLAY=y` [drivers/display/Kconfig:6-7](). Drivers are registered using the standard Zephyr device model and initialized at a configurable priority, defaulting to `85` [drivers/display/Kconfig:13-15]().

### Pixel Format Definitions

Zephyr defines a wide range of pixel formats used across both display and video subsystems. These are shared between C code and Devicetree via specific headers [include/zephyr/dt-bindings/display/panel.h:13-15]().

| Format Identifier | Bits Per Pixel | Description | Code Entity |
|-------------------|----------------|-------------|-------------|
| `RGB_888` | 24 | 8 bits per component | `PIXEL_FORMAT_RGB_888` |
| `RGB_565` | 16 | 5 red, 6 green, 5 blue | `PIXEL_FORMAT_RGB_565` |
| `MONO01` | 1 | 0=Black, 1=White | `PIXEL_FORMAT_MONO01` |
| `ARGB_8888` | 32 | 8 bits per component + Alpha | `PIXEL_FORMAT_ARGB_8888` |
| `I_4` | 4 | Packed indexed color | `PIXEL_FORMAT_I_4` |

Sources: [include/zephyr/drivers/display.h:49-249](), [include/zephyr/dt-bindings/display/panel.h:30-44]()

### Display Interface Mapping

The system maps Devicetree nodes to specific driver implementations via `compatible` strings. For example, the `zephyr,mipi-dbi-spi` compatible allows driving panels over SPI using the MIPI Display Bus Interface protocol [tests/drivers/build_all/display/app.overlay:38-40]().

```mermaid
graph LR
    subgraph "Devicetree Entity"
        DT_NODE["ili9342c@0<br/>compatible = 'ilitek,ili9342c'"]
        DBI_NODE["test_mipi_dbi<br/>compatible = 'zephyr,mipi-dbi-spi'"]
    end

    subgraph "Code Entity Space"
        DRV_ILI["display_ili9xxx.c<br/>DEVICE_DT_INST_DEFINE"]
        DRV_DBI["mipi_dbi_spi.c<br/>MIPI_DBI_SPI_DEFINE"]
    end

    DT_NODE -- "child of" --> DBI_NODE
    DT_NODE -- "binds to" --> DRV_ILI
    DBI_NODE -- "binds to" --> DRV_DBI
```

Sources: [tests/drivers/build_all/display/app.overlay:38-54](), [drivers/display/CMakeLists.txt:32-35]()

## Hardware Abstraction and Integration

### MIPI DBI and Controller Drivers
Many modern small-form-factor displays use the MIPI DBI interface. Zephyr provides a layer to abstract the transport (SPI, parallel) from the controller commands (e.g., Sitronix ST7789V, Ilitek ILI9341) [tests/drivers/build_all/display/app.overlay:46-109]().

### Color Palettes
For low-power or e-ink displays, Zephyr supports color palettes defined in Devicetree using the `zephyr,panel-color-palette` compatible [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts:121-123](). This allows mapping ARGB8888 values to hardware-specific color indices [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts:124-130]().

### Build System Integration
Display drivers are conditionally compiled based on Kconfig symbols. The `drivers/display/CMakeLists.txt` file uses `zephyr_library_sources_ifdef` to include specific driver files like `display_ssd1306.c` or `display_st7789v.c` [drivers/display/CMakeLists.txt:55-69]().

Sources: [drivers/display/CMakeLists.txt:11-73](), [drivers/display/Kconfig:38-94](), [include/zephyr/dt-bindings/display/panel.h:56-64]()

## Sub-Topic Overview

### LVGL Graphics Library
Zephyr provides a deep integration with the LVGL library, including a dedicated OSAL that maps LVGL's internal tasks to Zephyr threads and semaphores. It supports various input devices (touchscreens, encoders) through the Zephyr input subsystem.
For details, see [LVGL Graphics Library](#8.1).

### Display Driver Framework
This framework defines the `struct display_driver_api`, which includes mandatory callbacks like `write` for sending pixel data and `get_capabilities` for retrieving screen resolution and supported pixel formats [include/zephyr/drivers/display.h:18-29]().
For details, see [Display Driver Framework](#8.2).

Sources: [include/zephyr/drivers/display.h:1-40](), [drivers/display/Kconfig:1-11]()

---


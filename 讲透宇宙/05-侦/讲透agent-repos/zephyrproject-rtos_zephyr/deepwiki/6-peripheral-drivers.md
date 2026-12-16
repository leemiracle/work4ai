<!-- source: DeepWiki mcp.deepwiki.com · repo zephyrproject-rtos/zephyr · page 6 Peripheral Drivers · fetched 2026-11-19 -->

# Peripheral Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/st/nucleo_n657x0_q/nucleo_n657x0_q_stm32n657xx_sb.dts](boards/st/nucleo_n657x0_q/nucleo_n657x0_q_stm32n657xx_sb.dts)
- [boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_fsbl.dts](boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_fsbl.dts)
- [boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_sb.dts](boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_sb.dts)
- [doc/build/dts/bindings-upstream.rst](doc/build/dts/bindings-upstream.rst)
- [doc/releases/migration-guide-4.4.rst](doc/releases/migration-guide-4.4.rst)
- [doc/releases/release-notes-4.4.rst](doc/releases/release-notes-4.4.rst)
- [drivers/display/Kconfig.stm32_ltdc](drivers/display/Kconfig.stm32_ltdc)
- [drivers/flash/Kconfig.stm32_xspi](drivers/flash/Kconfig.stm32_xspi)
- [drivers/flash/flash_stm32_ospi.c](drivers/flash/flash_stm32_ospi.c)
- [drivers/flash/flash_stm32_qspi.c](drivers/flash/flash_stm32_qspi.c)
- [drivers/flash/flash_stm32_xspi.c](drivers/flash/flash_stm32_xspi.c)
- [drivers/flash/flash_stm32_xspi.h](drivers/flash/flash_stm32_xspi.h)
- [drivers/flash/flash_stm32h7x.c](drivers/flash/flash_stm32h7x.c)
- [drivers/i2c/Kconfig.stm32](drivers/i2c/Kconfig.stm32)
- [drivers/i2c/i2c_stm32.c](drivers/i2c/i2c_stm32.c)
- [drivers/i2c/i2c_stm32.h](drivers/i2c/i2c_stm32.h)
- [drivers/i2c/i2c_stm32_common.c](drivers/i2c/i2c_stm32_common.c)
- [drivers/i2c/i2c_stm32_rtio.c](drivers/i2c/i2c_stm32_rtio.c)
- [drivers/i2c/i2c_stm32_v1.c](drivers/i2c/i2c_stm32_v1.c)
- [drivers/i2c/i2c_stm32_v1_rtio.c](drivers/i2c/i2c_stm32_v1_rtio.c)
- [drivers/i2c/i2c_stm32_v2.c](drivers/i2c/i2c_stm32_v2.c)
- [drivers/i2c/i2c_stm32_v2_rtio.c](drivers/i2c/i2c_stm32_v2_rtio.c)
- [drivers/i2s/Kconfig.siwx91x](drivers/i2s/Kconfig.siwx91x)
- [drivers/i2s/Kconfig.stm32](drivers/i2s/Kconfig.stm32)
- [drivers/memc/Kconfig.stm32](drivers/memc/Kconfig.stm32)
- [drivers/memc/memc_stm32_xspi_psram.c](drivers/memc/memc_stm32_xspi_psram.c)
- [drivers/mspi/mspi_stm32.h](drivers/mspi/mspi_stm32.h)
- [drivers/mspi/mspi_stm32_ospi.c](drivers/mspi/mspi_stm32_ospi.c)
- [drivers/mspi/mspi_stm32_qspi.c](drivers/mspi/mspi_stm32_qspi.c)
- [drivers/mspi/mspi_stm32_xspi.c](drivers/mspi/mspi_stm32_xspi.c)
- [drivers/spi/Kconfig.max32](drivers/spi/Kconfig.max32)
- [drivers/spi/Kconfig.stm32](drivers/spi/Kconfig.stm32)
- [drivers/spi/spi_max32.c](drivers/spi/spi_max32.c)
- [drivers/video/CMakeLists.txt](drivers/video/CMakeLists.txt)
- [drivers/video/Kconfig](drivers/video/Kconfig)
- [drivers/video/Kconfig.arducam_mega](drivers/video/Kconfig.arducam_mega)
- [drivers/video/Kconfig.hm01b0](drivers/video/Kconfig.hm01b0)
- [drivers/video/Kconfig.imx219](drivers/video/Kconfig.imx219)
- [drivers/video/Kconfig.sw_generator](drivers/video/Kconfig.sw_generator)
- [drivers/video/hm01b0.c](drivers/video/hm01b0.c)
- [drivers/video/hm0360.c](drivers/video/hm0360.c)
- [drivers/video/imx219.c](drivers/video/imx219.c)
- [drivers/video/imx335.c](drivers/video/imx335.c)
- [drivers/video/ov5640.c](drivers/video/ov5640.c)
- [drivers/video/video_arducam_mega.c](drivers/video/video_arducam_mega.c)
- [drivers/video/video_common.c](drivers/video/video_common.c)
- [drivers/video/video_ctrls.c](drivers/video/video_ctrls.c)
- [drivers/video/video_ctrls.h](drivers/video/video_ctrls.h)
- [drivers/video/video_emul_imager.c](drivers/video/video_emul_imager.c)
- [drivers/video/video_mcux_csi.c](drivers/video/video_mcux_csi.c)
- [drivers/video/video_stm32_dcmi.c](drivers/video/video_stm32_dcmi.c)
- [drivers/video/video_stm32_dcmipp.c](drivers/video/video_stm32_dcmipp.c)
- [drivers/video/video_sw_generator.c](drivers/video/video_sw_generator.c)
- [drivers/video/video_sw_generator_input/color_bar.jpg](drivers/video/video_sw_generator_input/color_bar.jpg)
- [drivers/video/video_sw_generator_input/color_bar.png](drivers/video/video_sw_generator_input/color_bar.png)
- [drivers/video/video_sw_generator_input/color_bar_hflip.jpg](drivers/video/video_sw_generator_input/color_bar_hflip.jpg)
- [drivers/video/video_sw_generator_input/color_bar_hflip.png](drivers/video/video_sw_generator_input/color_bar_hflip.png)
- [dts/bindings/flash_controller/st,stm32-xspi-nor.yaml](dts/bindings/flash_controller/st,stm32-xspi-nor.yaml)
- [dts/bindings/ospi/st,stm32-ospi.yaml](dts/bindings/ospi/st,stm32-ospi.yaml)
- [dts/bindings/video/arducam,mega.yaml](dts/bindings/video/arducam,mega.yaml)
- [dts/bindings/video/sony,imx219.yaml](dts/bindings/video/sony,imx219.yaml)
- [dts/bindings/xspi/st,stm32-xspim.yaml](dts/bindings/xspi/st,stm32-xspim.yaml)
- [include/zephyr/drivers/video-controls.h](include/zephyr/drivers/video-controls.h)
- [include/zephyr/drivers/video.h](include/zephyr/drivers/video.h)
- [include/zephyr/drivers/video/arducam_mega.h](include/zephyr/drivers/video/arducam_mega.h)
- [include/zephyr/sys/set.h](include/zephyr/sys/set.h)
- [include/zephyr/video/video.h](include/zephyr/video/video.h)
- [lib/utils/CMakeLists.txt](lib/utils/CMakeLists.txt)
- [lib/utils/set.c](lib/utils/set.c)
- [samples/drivers/video/capture/CMakeLists.txt](samples/drivers/video/capture/CMakeLists.txt)
- [samples/drivers/video/capture/Kconfig](samples/drivers/video/capture/Kconfig)
- [samples/drivers/video/capture/src/main.c](samples/drivers/video/capture/src/main.c)
- [samples/drivers/video/capture/src/transform.h](samples/drivers/video/capture/src/transform.h)
- [soc/st/stm32/common/CMakeLists.txt](soc/st/stm32/common/CMakeLists.txt)
- [soc/st/stm32/common/Kconfig](soc/st/stm32/common/Kconfig)
- [tests/drivers/spi/spi_controller_peripheral/Kconfig](tests/drivers/spi/spi_controller_peripheral/Kconfig)
- [tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.conf](tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.overlay](tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.overlay)
- [tests/drivers/spi/spi_controller_peripheral/half-duplex.overlay](tests/drivers/spi/spi_controller_peripheral/half-duplex.overlay)
- [tests/drivers/spi/spi_controller_peripheral/src/main.c](tests/drivers/spi/spi_controller_peripheral/src/main.c)
- [tests/drivers/spi/spi_controller_peripheral/testcase.yaml](tests/drivers/spi/spi_controller_peripheral/testcase.yaml)
- [tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.conf](tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.conf)
- [tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.overlay](tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.overlay)
- [tests/drivers/spi/spi_loopback/overlay-max32-spi-dma.conf](tests/drivers/spi/spi_loopback/overlay-max32-spi-dma.conf)
- [tests/drivers/spi/spi_loopback/overlay-max32-spi-rtio-dma.conf](tests/drivers/spi/spi_loopback/overlay-max32-spi-rtio-dma.conf)
- [tests/drivers/spi/spi_loopback/src/spi_rtio.c](tests/drivers/spi/spi_loopback/src/spi_rtio.c)
- [tests/drivers/video/api/CMakeLists.txt](tests/drivers/video/api/CMakeLists.txt)
- [tests/drivers/video/api/src/video_common.c](tests/drivers/video/api/src/video_common.c)
- [tests/drivers/video/api/src/video_formats.c](tests/drivers/video/api/src/video_formats.c)
- [tests/drivers/video/test_pattern/src/main.c](tests/drivers/video/test_pattern/src/main.c)

</details>



## Purpose and Scope

This document details specific peripheral driver implementations across communication interfaces (UART, I2C, SPI, I3C), storage controllers (QSPI/OSPI/XSPI flash), video capture (DCMI/DCMIPP), audio interfaces (I2S/SAI), and general-purpose peripherals (ADC, GPIO, PWM, RTC, Watchdog). Each driver implements the APIs defined in the Device Driver Framework ([Driver API Patterns and Registration](#5.1)) and integrates with clock control ([Clock Control Subsystem](#5.2)), power management ([Power Management Integration](#5.3)), and DMA subsystems ([DMA and Interrupt Handling](#5.4)).

For vendor HAL integration patterns, see NXP MCUX SDK ([NXP MCUX SDK Integration](#4.1)), STM32 HAL/LL ([STM32 HAL and LL Drivers](#4.2)), and Silicon Labs WiseConnect ([Silicon Labs WiseConnect Integration](#4.3)). For higher-level networking and graphics drivers, see Networking Stack ([Networking Stack](#7)) and Graphics/Display ([Graphics and Display](#8)).

---

## Communication Drivers (UART, I2C, SPI, I3C)

Zephyr provides a unified interface for serial communication, supporting polling, interrupt-driven, and asynchronous (DMA-based) I/O.

### I2C and RTIO Integration
The STM32 I2C driver supports standard master/slave operations and integrates with the **RTIO (Real-Time I/O)** subsystem to enable non-blocking, asynchronous transfers [drivers/i2c/i2c_stm32_rtio.c:142-156](). It utilizes `struct i2c_rtio` for context management and supports "reload mode" on STM32 V2 peripherals to handle multi-message transfers without intermediate stop conditions [drivers/i2c/i2c_stm32_rtio.c:101-109]().

### SPI and MAX32 Implementation
The MAX32 SPI driver demonstrates integration with the `spi_context` framework [drivers/spi/spi_max32.c:27-28](). It supports half-duplex, dual, and quad modes [drivers/spi/spi_max32.c:135-158](). DMA support is managed through `max32_spi_dma_config`, allowing high-speed transfers with minimal CPU overhead [drivers/spi/spi_max32.c:32-38]().

For details, see [UART, I2C, SPI, and I3C Drivers](#6.1).

**Sources:** [drivers/i2c/i2c_stm32_v2.c:1-31](), [drivers/i2c/i2c_stm32_rtio.c:1-25](), [drivers/spi/spi_max32.c:1-26]().

---

## Flash Memory Controllers

Zephyr supports a wide array of flash controllers, including QSPI, OSPI, and XSPI, often utilizing **SFDP (Serial Flash Discoverable Parameters)** for automatic configuration [drivers/flash/flash_stm32_xspi.c:233-242]().

### XSPI and MSPI
The STM32 XSPI driver supports eXtended SPI interfaces, providing high-bandwidth access to external NOR flash [drivers/flash/flash_stm32_xspi.c:1-14](). Additionally, the **MSPI (Multi-SPI)** driver class provides a generic interface for controllers that can act as SPI, Dual-SPI, Quad-SPI, or Octo-SPI [drivers/mspi/mspi_stm32_ospi.c:21-31](). These drivers support **Memory-Mapped Mode**, allowing the CPU to execute code directly from external flash (XIP) [drivers/mspi/mspi_stm32_ospi.c:179-185]().

For details, see [Flash Memory Controllers](#6.2).

**Sources:** [drivers/flash/flash_stm32_xspi.c:49-50](), [drivers/mspi/mspi_stm32_ospi.c:1-13](), [doc/releases/release-notes-4.4.rst:85-89]().

---

## Video Capture Subsystem

The video subsystem provides a standardized API for camera interfaces and pixel processing pipelines [include/zephyr/drivers/video.h:18-25]().

### Video Pipeline Architecture
The STM32 DCMIPP (Digital Camera and Memory Interface Pixel Pipeline) driver manages complex data flows, including frame capture, decimation, and format conversion [drivers/video/video_stm32_dcmipp.c:1-20](). It utilizes a buffer management system where `video_buffer` structures are queued in `fifo_in` and retrieved from `fifo_out` upon completion [include/zephyr/drivers/video.h:146-173]().

```mermaid
graph TD
    subgraph "Video API [include/zephyr/drivers/video.h]"
        V_API["video_dequeue() / video_enqueue()"]
        V_BUF["struct video_buffer"]
    end

    subgraph "DCMIPP Driver [drivers/video/video_stm32_dcmipp.c]"
        PIPE["Pixel Pipeline (Pipe 0/1/2)"]
        DMA_M["DMA Buffer Management"]
        IRQ_H["HAL_DCMIPP_PIPE_FrameEventCallback()"]
    end

    V_API --> DMA_M
    DMA_M --> PIPE
    PIPE --> IRQ_H
    IRQ_H --> V_BUF
```

For details, see [Video Capture Subsystem](#6.3).

**Sources:** [include/zephyr/drivers/video.h:47-64](), [drivers/video/video_stm32_dcmipp.c:1-20]().

---

## Audio and Analog Peripherals

### I2S and Audio Streaming
The I2S (Inter-IC Sound) API facilitates digital audio streaming. Drivers for STM32 SAI (Serial Audio Interface) manage DMA-based transfers to ensure jitter-free audio playback and recording [drivers/i2s/Kconfig.stm32:1-10]().

### ADC, GPIO, and PWM
General-purpose peripherals provide the interface to the physical world:
*   **ADC**: Supports multi-channel sampling and hardware oversampling [drivers/adc/adc_stm32.c:692-700]().
*   **GPIO**: Implements pin configuration and interrupt management via EXTI [drivers/gpio/gpio_stm32.c:1-10]().
*   **PWM**: Used for motor control and LED dimming [drivers/pwm/Kconfig:1-10]().

For details, see [I2S Audio Interfaces](#6.4) and [ADC, GPIO, and PWM Peripherals](#6.5).

**Sources:** [drivers/i2s/Kconfig.stm32:1-10](), [drivers/adc/adc_stm32.c:1-20]().

---

## Watchdog and RTC Drivers

System stability and timekeeping are managed by Watchdog and Real-Time Clock (RTC) drivers.
*   **Watchdog (WDT)**: Prevents system lockups by requiring periodic "feeds" [doc/releases/release-notes-4.4.rst:67-68]().
*   **RTC**: Maintains wall-clock time and provides wake-up interrupts from low-power states [drivers/rtc/Kconfig:1-10]().

For details, see [Watchdog and RTC Drivers](#6.6).

**Sources:** [doc/releases/release-notes-4.4.rst:67-68](), [drivers/rtc/Kconfig:1-10]().

---

## Peripheral Driver Map

The following diagram maps high-level peripheral categories to their primary driver implementation files and entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        COMM["Serial Communication"]
        STOR["Flash Storage"]
        AUD["Digital Audio"]
        VID["Video Capture"]
    end

    subgraph "Code Entity Space"
        I2C_DRV["drivers/i2c/i2c_stm32_v2.c<br/>(I2C_TypeDef)"]
        SPI_DRV["drivers/spi/spi_max32.c<br/>(mxc_spi_regs_t)"]
        FLASH_DRV["drivers/flash/flash_stm32_xspi.c<br/>(XSPI_RegularCmdTypeDef)"]
        SAI_DRV["drivers/i2s/i2s_stm32_sai.c<br/>(SAI_HandleTypeDef)"]
        DCMI_DRV["drivers/video/video_stm32_dcmipp.c<br/>(DCMIPP_HandleTypeDef)"]
    end

    COMM --> I2C_DRV
    COMM --> SPI_DRV
    STOR --> FLASH_DRV
    AUD --> SAI_DRV
    VID --> DCMI_DRV
```

**Sources:** [drivers/i2c/i2c_stm32_v2.c:19](), [drivers/spi/spi_max32.c:41](), [drivers/flash/flash_stm32_xspi.c:65](), [drivers/video/video_stm32_dcmipp.c:1-20]().

---


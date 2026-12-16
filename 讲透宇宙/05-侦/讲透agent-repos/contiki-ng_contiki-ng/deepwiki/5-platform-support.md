<!-- source: DeepWiki mcp.deepwiki.com · repo contiki-ng/contiki-ng · page 5 Platform Support · fetched 2026-11-19 -->

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/platform/cc2538dk/contiki-conf.h](arch/platform/cc2538dk/contiki-conf.h)
- [arch/platform/cc2538dk/platform.c](arch/platform/cc2538dk/platform.c)
- [arch/platform/cc26x0-cc13x0/platform.c](arch/platform/cc26x0-cc13x0/platform.c)
- [arch/platform/cooja/contiki-conf.h](arch/platform/cooja/contiki-conf.h)
- [arch/platform/cooja/dev/moteid.c](arch/platform/cooja/dev/moteid.c)
- [arch/platform/gecko/platform.c](arch/platform/gecko/platform.c)
- [arch/platform/native/contiki-conf.h](arch/platform/native/contiki-conf.h)
- [arch/platform/nrf/platform.c](arch/platform/nrf/platform.c)
- [arch/platform/nrf52840/platform.c](arch/platform/nrf52840/platform.c)
- [arch/platform/openmote/platform.c](arch/platform/openmote/platform.c)
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c](arch/platform/simplelink/cc13xx-cc26xx/platform.c)
- [arch/platform/sky/contiki-conf.h](arch/platform/sky/contiki-conf.h)
- [arch/platform/sky/platform.c](arch/platform/sky/platform.c)
- [arch/platform/z1/platform.c](arch/platform/z1/platform.c)
- [arch/platform/zoul/contiki-conf.h](arch/platform/zoul/contiki-conf.h)
- [arch/platform/zoul/platform.c](arch/platform/zoul/platform.c)
- [examples/hello-world/Makefile](examples/hello-world/Makefile)
- [examples/hello-world/hello-world.c](examples/hello-world/hello-world.c)

</details>



Platform support in Contiki-NG provides a hardware abstraction layer that enables the operating system to run across diverse embedded devices and simulation environments. This abstraction allows applications to be portable across different microcontroller architectures, radio chipsets, and peripheral configurations while maintaining platform-specific optimizations where needed.

This page provides an overview of the platform abstraction architecture, supported hardware targets, and the mechanisms used to adapt Contiki-NG to different platforms. For detailed information about platform initialization and configuration macros, see [Platform Configuration](#5.1). For information about the Cooja network simulator, see [COOJA Simulator](#5.2). For guidance on building applications for different platforms, see [Example Applications](#5.3).

## Platform Abstraction Layer

Contiki-NG defines a standard platform API that all platforms must implement. This API is declared in `os/sys/platform.h` and consists of initialization functions, idle handling, and optional main loop customization.

### Core Platform Functions

Every platform must implement the following functions in its `platform.c` file:

```c
void platform_init_stage_one(void)
void platform_init_stage_two(void)
void platform_init_stage_three(void)
void platform_idle(void)
```

The three-stage initialization provides controlled sequencing of hardware setup, driver initialization, and system services:

**Stage One**: Early hardware initialization before interrupts are enabled. Typical tasks include CPU/SoC initialization, LED setup, and basic GPIO configuration.

**Stage Two**: Peripheral initialization with interrupts enabled. Typical tasks include UART setup, serial line initialization, network address population, button HAL initialization, and CSPRNG seeding.

**Stage Three**: Final system initialization and process startup. Typical tasks include radio parameter configuration, sensor process startup, and board-specific finalization.

```mermaid
sequenceDiagram
    participant Main as contiki-main.c
    participant Platform as platform.c
    participant Drivers as Hardware Drivers
    participant Network as Network Stack
    
    Main->>Platform: platform_init_stage_one()
    Platform->>Drivers: Initialize LEDs, GPIO
    Note over Platform: Interrupts disabled
    
    Main->>Main: Enable interrupts
    
    Main->>Platform: platform_init_stage_two()
    Platform->>Drivers: Initialize UART, buttons
    Platform->>Platform: Populate link address
    Platform->>Platform: Seed CSPRNG
    Note over Platform: Interrupts enabled
    
    Main->>Main: Initialize network stack
    
    Main->>Platform: platform_init_stage_three()
    Platform->>Network: Set radio parameters
    Platform->>Main: Start sensors_process
    
    Main->>Main: Event loop begins
    loop Event Processing
        Main->>Platform: platform_idle()
        Platform->>Drivers: Enter low power mode
    end
```

**Sources:**
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:146-265]()
- [arch/platform/zoul/platform.c:177-254]()
- [arch/platform/sky/platform.c:113-235]()
- [arch/platform/nrf52840/platform.c:92-157]()

### Platform Idle Handling

The `platform_idle()` function is called when the event queue is empty, allowing platforms to enter low-power modes. The implementation varies significantly across platforms:

**Embedded platforms** typically check for pending events and enter sleep modes using LPM (Low Power Mode) APIs specific to their microcontroller.

**Native platform** uses `select()` to multiplex I/O operations and sleep until file descriptors become ready.

**Cooja platform** has special requirements for the JNI interface and does not implement deep sleep.

```mermaid
graph TB
    IDLE[platform_idle called]
    
    IDLE --> CHECK_EVENTS{Events pending?}
    CHECK_EVENTS -->|Yes| RETURN[Return immediately]
    CHECK_EVENTS -->|No| PLATFORM_TYPE{Platform type?}
    
    PLATFORM_TYPE -->|ARM Cortex-M| ARM_LPM["Check watchdog<br/>Clock arch idle<br/>Power_idleFunc()"]
    PLATFORM_TYPE -->|MSP430| MSP_LPM["Check DCO required<br/>LPM1 or LPM3"]
    PLATFORM_TYPE -->|Native| NATIVE_SELECT["select() on FDs<br/>TUN/TAP ready"]
    PLATFORM_TYPE -->|Cooja| COOJA_NOP["No deep sleep<br/>Simulator control"]
    
    ARM_LPM --> WAKEUP[Wake on interrupt]
    MSP_LPM --> WAKEUP
    NATIVE_SELECT --> WAKEUP
    COOJA_NOP --> RETURN
    WAKEUP --> RETURN
```

**Sources:**
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:267-289]()
- [arch/platform/sky/platform.c:196-235]()
- [arch/platform/native/contiki-conf.h:44-50]()

## Supported Platforms

Contiki-NG supports a wide range of embedded platforms and simulation environments, organized by CPU architecture and use case.

### Platform Categories

| Category | Platforms | CPU Architecture | Primary Use |
|----------|-----------|------------------|-------------|
| **Simulation** | Native, Cooja | x86/x64, POSIX | Development, testing, border router |
| **ARM Cortex-M** | CC26xx/CC13xx, nRF52840, EFR32, CC2538 | ARM Cortex-M3/M4 | Production IoT devices |
| **MSP430** | Sky/TelosB, Z1 | TI MSP430 | Legacy IoT devices, research |

### Simulation Platforms

**Native**: Runs Contiki-NG as a POSIX process on Linux/macOS. Provides TUN/TAP networking for border router functionality and uses real-time system clocks. The native platform defines `PLATFORM_CONF_PROVIDES_MAIN_LOOP` and implements a custom main loop using `select()` for I/O multiplexing.

**Cooja**: Compiles to shared libraries (`.so`/`.dll`) loaded by the Java-based Cooja network simulator. Provides deterministic simulation of wireless sensor networks with controllable time progression and radio propagation. The platform defines special symbols like `simMoteID` and `simRandomSeed` for JNI communication.

**Sources:**
- [arch/platform/native/contiki-conf.h:1-109]()
- [arch/platform/cooja/contiki-conf.h:1-156]()
- [arch/platform/cooja/dev/moteid.c:38-60]()

### ARM Cortex-M Platforms

**CC26xx/CC13xx (SimpleLink)**: Texas Instruments dual-band (2.4GHz and Sub-1GHz) SoCs. Uses TI's DriverLib and NoRTOS framework. Supports IEEE 802.15.4, BLE, and proprietary modes. Platforms include LaunchPads and SensorTags.

**nRF52840**: Nordic Semiconductor SoC with BLE and IEEE 802.15.4 support. Uses Nordic's SDK and nrfx drivers. Supports USB device mode for DFU and serial communication.

**EFR32 (Gecko)**: Silicon Labs EFR32 family with multi-protocol wireless capabilities. Uses Silicon Labs SDK with hardware abstraction layers for power management and peripherals.

**CC2538**: Earlier TI SoC with integrated IEEE 802.15.4 radio and AES-128 crypto accelerator. Used in Zoul and OpenMote platforms. Supports both 2.4GHz (CC2538 RF) and Sub-1GHz (with external CC1200) operation.

**Sources:**
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:1-294]()
- [arch/platform/nrf52840/platform.c:1-162]()
- [arch/platform/gecko/platform.c:1-129]()
- [arch/platform/zoul/platform.c:1-303]()

### MSP430 Platforms

**Sky/TelosB**: Classic TI MSP430-based mote with CC2420 radio (2.4GHz IEEE 802.15.4). Includes sensors, external flash (xmem), and low power operation. Still used in research and education.

**Z1**: Zolertia Z1 mote with MSP430 and CC2420 radio, plus ADXL345 accelerometer. Similar architecture to Sky with additional sensors.

**Sources:**
- [arch/platform/sky/platform.c:1-236]()
- [arch/platform/sky/contiki-conf.h:1-42]()
- [arch/platform/z1/platform.c:1-284]()

```mermaid
graph TB
    subgraph "Simulation Platforms"
        NATIVE["Native<br/>arch/platform/native<br/>POSIX, TUN/TAP"]
        COOJA["Cooja<br/>arch/platform/cooja<br/>JNI, Shared Library"]
    end
    
    subgraph "ARM Cortex-M Platforms"
        CC26XX["CC26xx/CC13xx<br/>arch/platform/simplelink<br/>TI DriverLib, NoRTOS"]
        NRF52["nRF52840<br/>arch/platform/nrf52840<br/>Nordic SDK, nrfx"]
        GECKO["EFR32 Gecko<br/>arch/platform/gecko<br/>Silicon Labs SDK"]
        CC2538["CC2538<br/>arch/platform/zoul<br/>arch/platform/cc2538dk"]
    end
    
    subgraph "MSP430 Platforms"
        SKY["Sky/TelosB<br/>arch/platform/sky<br/>MSP430, CC2420"]
        Z1["Z1<br/>arch/platform/z1<br/>MSP430, CC2420"]
    end
    
    subgraph "CPU Architectures"
        ARM_CPU["ARM Cortex-M3/M4<br/>arch/cpu/arm"]
        MSP_CPU["MSP430<br/>arch/cpu/msp430"]
        NATIVE_CPU["Native CPU<br/>arch/cpu/native"]
    end
    
    NATIVE --> NATIVE_CPU
    COOJA --> NATIVE_CPU
    
    CC26XX --> ARM_CPU
    NRF52 --> ARM_CPU
    GECKO --> ARM_CPU
    CC2538 --> ARM_CPU
    
    SKY --> MSP_CPU
    Z1 --> MSP_CPU
```

**Sources:**
- [arch/platform/native/contiki-conf.h:1-109]()
- [arch/platform/cooja/contiki-conf.h:1-156]()
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:1-294]()
- [arch/platform/nrf52840/platform.c:1-162]()
- [arch/platform/sky/platform.c:1-236]()

## Platform Configuration System

Each platform provides a `contiki-conf.h` header that defines platform-specific configuration macros. This header is included by the core system and allows platforms to customize:

- **Network stack configuration**: Buffer sizes, queue depths, neighbor table sizes
- **Radio driver selection**: `NETSTACK_CONF_RADIO` macro
- **Clock and timer parameters**: `CLOCK_CONF_SECOND`, `RTIMER_CONF_CLOCK_SIZE`
- **Hardware capabilities**: `PLATFORM_HAS_BUTTON`, `PLATFORM_HAS_LEDS`
- **Low power mode settings**: `LPM_CONF_ENABLE`, `LPM_CONF_MAX_PM`
- **Feature enablement**: `UART_CONF_ENABLE`, `USB_SERIAL_CONF_ENABLE`, `CRYPTO_CONF_INIT`

### Configuration Hierarchy

The configuration system follows an inclusion hierarchy that allows overrides at multiple levels:

```mermaid
graph TB
    PROJECT["Project Makefile<br/>defines PROJECT_CONF_PATH"]
    PROJECT_CONF["project-conf.h<br/>(application-specific)"]
    PLATFORM_CONF["contiki-conf.h<br/>(platform-specific)"]
    CPU_CONF["CPU configuration<br/>cc2538-conf.h, msp430-conf.h"]
    ARCH_DEF["Architecture defaults<br/>cc2538-def.h, sky-def.h"]
    SYSTEM_DEFAULT["System defaults<br/>contiki-default-conf.h"]
    
    PROJECT -->|defines| PROJECT_CONF
    PROJECT_CONF -->|included by| PLATFORM_CONF
    PLATFORM_CONF -->|includes| ARCH_DEF
    PLATFORM_CONF -->|includes| CPU_CONF
    CPU_CONF -->|fallback to| SYSTEM_DEFAULT
```

**Sources:**
- [arch/platform/cooja/contiki-conf.h:36-43]()
- [arch/platform/zoul/contiki-conf.h:52-55]()
- [arch/platform/native/contiki-conf.h:36-39]()

### Common Configuration Macros

Platforms commonly define or override these macros in their `contiki-conf.h`:

| Macro | Purpose | Example Values |
|-------|---------|----------------|
| `NETSTACK_CONF_RADIO` | Radio driver to use | `cc2538_rf_driver`, `cc1200_driver`, `cooja_radio_driver` |
| `CLOCK_CONF_SECOND` | System clock ticks per second | `1000` (1ms tick), `1000000` (1μs tick) |
| `NETSTACK_MAX_ROUTE_ENTRIES` | Maximum routing table entries | `300` (simulation), `30` (constrained) |
| `QUEUEBUF_CONF_NUM` | Number of packet queue buffers | `64` (simulation), `8` (constrained) |
| `PLATFORM_CONF_PROVIDES_MAIN_LOOP` | Platform has custom main loop | `1` (native), `0` (most platforms) |

**Sources:**
- [arch/platform/cooja/contiki-conf.h:74-96]()
- [arch/platform/native/contiki-conf.h:64-92]()
- [arch/platform/zoul/contiki-conf.h:117-138]()

## Radio and Network Configuration

Platforms configure their radio parameters during `platform_init_stage_three()` by calling `NETSTACK_RADIO` API functions. The standard pattern involves:

1. Reading IEEE 802.15.4 address from hardware-specific location (e.g., Info Page, FICR)
2. Deriving short address from last two bytes of extended address
3. Setting PAN ID, channel, short address, and extended address

```mermaid
graph LR
    HW_ADDR["Hardware Address<br/>ieee_addr_cpy_to()<br/>FICR, Info Page"]
    
    HW_ADDR --> EXT_ADDR["Extended Address<br/>64-bit IEEE"]
    EXT_ADDR --> SHORT_ADDR["Short Address<br/>Last 2 bytes"]
    EXT_ADDR --> LINK_ADDR["linkaddr_node_addr<br/>Global node address"]
    
    SHORT_ADDR --> RADIO_PARAMS["NETSTACK_RADIO.set_value()<br/>RADIO_PARAM_16BIT_ADDR"]
    EXT_ADDR --> RADIO_PARAMS2["NETSTACK_RADIO.set_object()<br/>RADIO_PARAM_64BIT_ADDR"]
    
    CONFIG["IEEE802154_PANID<br/>IEEE802154_DEFAULT_CHANNEL"] --> RADIO_PARAMS3["NETSTACK_RADIO.set_value()<br/>PAN_ID, CHANNEL"]
```

**Example from CC2538DK:**
```c
// arch/platform/cc2538dk/platform.c:95-110
static void
set_rf_params(void)
{
  uint16_t short_addr;
  uint8_t ext_addr[8];

  ieee_addr_cpy_to(ext_addr, 8);

  short_addr = ext_addr[7];
  short_addr |= ext_addr[6] << 8;

  NETSTACK_RADIO.set_value(RADIO_PARAM_PAN_ID, IEEE802154_PANID);
  NETSTACK_RADIO.set_value(RADIO_PARAM_16BIT_ADDR, short_addr);
  NETSTACK_RADIO.set_value(RADIO_PARAM_CHANNEL, IEEE802154_DEFAULT_CHANNEL);
  NETSTACK_RADIO.set_object(RADIO_PARAM_64BIT_ADDR, ext_addr, 8);
}
```

**Sources:**
- [arch/platform/cc2538dk/platform.c:95-110]()
- [arch/platform/zoul/platform.c:160-175]()
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:126-144]()
- [arch/platform/sky/platform.c:159-171]()

## Platform-Specific Features

### LED Fading Pattern

Many embedded platforms implement a visual LED "fade" pattern during initialization stages to provide visual feedback. This is typically implemented using busy-wait loops with direct LED manipulation:

```c
// Common pattern across platforms
static void
fade(leds_mask_t l)
{
  volatile int i;
  int k, j;
  for(k = 0; k < 800; ++k) {
    j = k > 400 ? 800 - k : k;
    
    leds_on(l);
    for(i = 0; i < j; ++i) {
      __asm("nop");
    }
    leds_off(l);
    for(i = 0; i < 400 - j; ++i) {
      __asm("nop");
    }
  }
}
```

The fade color typically indicates the initialization stage:
- **Stage One**: Red or Yellow (early hardware init)
- **Stage Two**: Blue or Green (peripherals ready)
- **Stage Three**: Orange or final color (system ready)

**Sources:**
- [arch/platform/zoul/platform.c:85-102]()
- [arch/platform/cc2538dk/platform.c:76-93]()
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:101-122]()

### CSPRNG Seeding

Platforms with hardware random number generators seed the Cryptographically Secure Pseudo-Random Number Generator (CSPRNG) during `platform_init_stage_two()`:

**CC13xx/CC26xx (SimpleLink)**:
```c
// arch/platform/simplelink/cc13xx-cc26xx/platform.c:211-217
#if CSPRNG_ENABLED
  struct csprng_seed seed;
  if(trng_rand(seed.u8, sizeof(seed.u8), TRNG_WAIT_FOREVER)) {
    csprng_feed(&seed);
  }
#endif
```

**nRF52**:
```c
// arch/platform/nrf52840/platform.c:99-112
#if CSPRNG_ENABLED
  struct csprng_seed seed;
  NRF_RNG->TASKS_START = 1;
  for(size_t i = 0; i < sizeof(seed.u8); i++) {
    NRF_RNG->EVENTS_VALRDY = 0;
    while(!NRF_RNG->EVENTS_VALRDY);
    seed.u8[i] = NRF_RNG->VALUE;
  }
  NRF_RNG->TASKS_STOP = 1;
  csprng_feed(&seed);
#endif
```

**Cooja** (simulation):
```c
// arch/platform/cooja/dev/moteid.c:44-57
sha_256_hkdf(NULL, 0,
             (const uint8_t *)&simRandomSeed, sizeof(simRandomSeed),
             NULL, 0,
             csprng_seed.u8, sizeof(csprng_seed.u8));
csprng_feed(&csprng_seed);
```

**Sources:**
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:211-217]()
- [arch/platform/nrf52840/platform.c:99-112]()
- [arch/platform/cooja/dev/moteid.c:44-57]()

### Dynamic Radio Parameter Functions

Some platforms (notably Zoul with dual-radio support for CC2538 RF and CC1200) implement dynamic radio parameter functions that query the current radio driver at runtime:

```c
// arch/platform/zoul/platform.c:256-297
unsigned
radio_phy_overhead(void) {
  radio_value_t ret;
  NETSTACK_RADIO.get_value(RADIO_CONST_PHY_OVERHEAD, &ret);
  return (unsigned)ret;
}

unsigned
radio_byte_air_time(void) {
  radio_value_t ret;
  NETSTACK_RADIO.get_value(RADIO_CONST_BYTE_AIR_TIME, &ret);
  return (unsigned)ret;
}

uint16_t *
radio_tsch_timeslot_timing(void) {
  uint16_t *ret;
  NETSTACK_RADIO.get_object(RADIO_CONST_TSCH_TIMING, &ret, sizeof(ret));
  return ret;
}
```

These functions are then referenced in the platform's `contiki-conf.h`:

```c
// arch/platform/zoul/contiki-conf.h:69-76
#define RADIO_PHY_OVERHEAD        radio_phy_overhead()
#define RADIO_BYTE_AIR_TIME       radio_byte_air_time()
#define RADIO_DELAY_BEFORE_TX     radio_delay_before_tx()
#define RADIO_DELAY_BEFORE_RX     radio_delay_before_rx()
#define RADIO_DELAY_BEFORE_DETECT radio_delay_before_detect()

#define TSCH_CONF_DYNAMIC_TIMESLOT_TEMPLATE 1
#define TSCH_CONF_DEFAULT_TIMESLOT_TIMING   radio_tsch_timeslot_timing()
```

This allows TSCH and other protocols to automatically adapt to different radio characteristics.

**Sources:**
- [arch/platform/zoul/platform.c:256-297]()
- [arch/platform/zoul/contiki-conf.h:69-76]()

## Platform Selection During Build

The build system selects the platform based on the `TARGET` variable in the application's Makefile. The platform-specific Makefile is included through the hierarchical inclusion chain:

```
examples/hello-world/Makefile
  -> Makefile.include
    -> Makefile.identify-target
      -> arch/platform/$(TARGET)/Makefile.$(TARGET)
        -> arch/cpu/$(CPU)/Makefile.$(CPU)
          -> arch/cpu/$(ARCH)/Makefile.$(ARCH)
```

For example, building for the Zoul platform:
```bash
make TARGET=zoul
```

This causes `arch/platform/zoul/Makefile.zoul` to be included, which sets `CPU=cc26xx-cc13xx`, which in turn includes `arch/cpu/cc26xx-cc13xx/Makefile.cc26xx-cc13xx`.

**Sources:**
- [examples/hello-world/Makefile:1-6]()

## Platform-Specific Initialization Examples

### SimpleLink CC13xx/CC26xx

```c
// arch/platform/simplelink/cc13xx-cc26xx/platform.c:146-196
void
platform_init_stage_one(void)
{
  DRIVERLIB_ASSERT_CURR_RELEASE();
  
  /* Enable flash cache */
  VIMSModeSet(VIMS_BASE, VIMS_MODE_ENABLED);
  VIMSConfigure(VIMS_BASE, true, true);
  
  Power_init();
  
  if(PIN_init(BoardGpioInitTable) != PIN_SUCCESS) {
    for(;;) { /* hang */ }
  }
  
  Board_initHook();
  
  gpio_hal_init();
  leds_init();
  fade(Board_PIN_LED0);
  
  /* Initialize TI Drivers */
#if TI_UART_CONF_ENABLE
  UART_init();
#endif
  
  TRNG_init();
  NoRTOS_start();
}
```

Key features:
- Vendor-specific DriverLib initialization
- Board-specific GPIO table initialization via PIN API
- TI-RTOS driver framework (UART, I2C, SPI, NVS)
- NoRTOS compatibility layer for power management

**Sources:**
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:146-196]()

### Sky/TelosB (MSP430)

```c
// arch/platform/sky/platform.c:114-157
void
platform_init_stage_one(void)
{
  msp430_cpu_init();
  leds_init();
  leds_on(LEDS_RED);
}

void
platform_init_stage_two(void)
{
  uart1_init(BAUD2UBR(115200));
  leds_on(LEDS_GREEN);
  ds2411_init();
  
  /* Fix MAC address to be even (compatible with Ethernet) */
  ds2411_id[2] &= 0xfe;
  
  leds_on(LEDS_BLUE);
  xmem_init();
  leds_off(LEDS_RED);
  leds_off(LEDS_BLUE);
  
  set_lladdr();
  cc2420_init();
}
```

Key features:
- MSP430-specific CPU initialization
- DS2411 1-wire ID chip for unique addresses
- External memory (xmem) support
- CC2420 radio early initialization

**Sources:**
- [arch/platform/sky/platform.c:114-157]()

### Native Platform

The native platform has special requirements because it runs as a POSIX process. It implements a custom main loop using `select()`:

```c
// arch/platform/native/contiki-conf.h:44-50
struct select_callback {
  int  (* set_fd)(fd_set *fdr, fd_set *fdw);
  void (* handle_fd)(fd_set *fdr, fd_set *fdw);
};
int select_set_callback(int fd, const struct select_callback *callback);
```

This allows the TUN/TAP driver and other I/O subsystems to register file descriptors for multiplexing.

**Sources:**
- [arch/platform/native/contiki-conf.h:44-50]()

## Summary

Platform support in Contiki-NG provides:

1. **Unified initialization sequence** via three-stage `platform_init_*()` functions
2. **Configuration flexibility** through `contiki-conf.h` macro overrides
3. **Hardware abstraction** for LEDs, buttons, UART, radio, and sensors
4. **Portable applications** that compile for simulation, ARM, and MSP430 targets
5. **Platform-specific optimizations** such as low-power modes, crypto accelerators, and dynamic radio parameters

The abstraction layer balances portability with performance, allowing platform-specific features to be leveraged when available while maintaining a common API for application development.

**Sources:**
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:1-294]()
- [arch/platform/zoul/platform.c:1-303]()
- [arch/platform/sky/platform.c:1-236]()
- [arch/platform/native/contiki-conf.h:1-109]()
- [arch/platform/cooja/contiki-conf.h:1-156]()
- [arch/platform/nrf52840/platform.c:1-162]()

---


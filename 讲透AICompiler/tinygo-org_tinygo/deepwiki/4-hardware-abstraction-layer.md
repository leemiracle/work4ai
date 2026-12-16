<!-- source: DeepWiki mcp.deepwiki.com · repo tinygo-org/tinygo · page 4 Hardware Abstraction Layer · fetched 2026-11-17 -->

# Hardware Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/machine/board_arduino_mkrwifi1010.go](src/machine/board_arduino_mkrwifi1010.go)
- [src/machine/board_arduino_nano33.go](src/machine/board_arduino_nano33.go)
- [src/machine/board_circuitplay_express.go](src/machine/board_circuitplay_express.go)
- [src/machine/board_fe310.go](src/machine/board_fe310.go)
- [src/machine/board_feather-m0.go](src/machine/board_feather-m0.go)
- [src/machine/board_grandcentral-m4.go](src/machine/board_grandcentral-m4.go)
- [src/machine/board_hifive1b.go](src/machine/board_hifive1b.go)
- [src/machine/board_itsybitsy-m0.go](src/machine/board_itsybitsy-m0.go)
- [src/machine/board_p1am-100.go](src/machine/board_p1am-100.go)
- [src/machine/board_qtpy.go](src/machine/board_qtpy.go)
- [src/machine/board_trinket.go](src/machine/board_trinket.go)
- [src/machine/board_wioterminal.go](src/machine/board_wioterminal.go)
- [src/machine/board_xiao.go](src/machine/board_xiao.go)
- [src/machine/machine_atsamd21.go](src/machine/machine_atsamd21.go)
- [src/machine/machine_atsamd51.go](src/machine/machine_atsamd51.go)
- [src/machine/machine_esp32.go](src/machine/machine_esp32.go)
- [src/machine/machine_esp32c3_spi.go](src/machine/machine_esp32c3_spi.go)
- [src/machine/machine_esp8266.go](src/machine/machine_esp8266.go)
- [src/machine/machine_fe310.go](src/machine/machine_fe310.go)
- [src/machine/machine_generic.go](src/machine/machine_generic.go)
- [src/machine/machine_k210.go](src/machine/machine_k210.go)
- [src/machine/machine_nrf.go](src/machine/machine_nrf.go)

</details>



The Hardware Abstraction Layer (HAL) in TinyGo provides a unified interface for interacting with hardware peripherals across different microcontroller platforms. It enables developers to write platform-agnostic code that can run on various supported hardware targets while abstracting away the complexities and differences between specific hardware implementations.

For information about specific hardware targets and their capabilities, see [Supported Platforms](#1.2). For details on the runtime environment that works alongside the HAL, see [Runtime System](#3).

## Architecture Overview

The HAL is implemented in the `machine` package and consists of several core components that work together to provide hardware abstraction:

```mermaid
flowchart TD
    subgraph "TinyGo Hardware Abstraction Layer"
        direction LR
        Common["Common Interfaces
        (machine package)"]
        Platform["Platform-Specific
        Implementations"]
        Board["Board-Specific
        Definitions"]
        
        Common --> Platform
        Platform --> Board
    end

    User["User Application"] --> Common
    Board --> Hardware["Physical Hardware"]
    
    style Common stroke-width:2px
    style Platform stroke-width:2px
    style Board stroke-width:2px
```

The HAL architecture follows a layered approach:

1. **Common Interfaces**: Defines standardized APIs for interacting with hardware peripherals
2. **Platform-Specific Implementations**: Provides concrete implementations for each supported microcontroller family
3. **Board-Specific Definitions**: Maps logical pins to physical pins and configures defaults for specific development boards

Sources: [src/machine/machine_atsamd21.go](). [src/machine/machine_atsamd51.go](). [src/machine/machine_nrf.go](). [src/machine/machine_esp32.go](). [src/machine/board_arduino_nano33.go]().

## Core Components

The HAL provides abstraction for the following hardware components:

```mermaid
flowchart TD
    HAL["Hardware Abstraction Layer"]
    
    HAL --> GPIO["GPIO (Pin)
    - Digital I/O
    - Pin Modes
    - Interrupts"]
    
    HAL --> Communications["Communication Protocols
    - UART (Serial)
    - SPI
    - I2C
    - I2S"]
    
    HAL --> Analog["Analog Interfaces
    - ADC
    - DAC
    - PWM"]
    
    HAL --> Other["Other Peripherals
    - Flash Memory
    - RTC
    - Random Number Gen"]
    
    style HAL stroke-width:2px
```

Sources: [src/machine/machine_atsamd21.go](). [src/machine/machine_atsamd51.go](). [src/machine/machine_nrf.go](). [src/machine/machine_esp32.go]().

### Pin Abstraction

The foundation of the HAL is the `Pin` type, which represents a GPIO pin on the microcontroller:

```mermaid
classDiagram
    class Pin {
        <<numeric type>>
        +Configure(config PinConfig)
        +Set(high bool)
        +Get() bool
        +PortMaskSet() (*uint32, uint32)
        +PortMaskClear() (*uint32, uint32)
        +SetInterrupt(change PinChange, callback func(Pin)) error
    }
    
    class PinConfig {
        +Mode PinMode
    }
    
    class PinMode {
        <<enumeration>>
        PinInput
        PinOutput
        PinInputPullup
        PinInputPulldown
        PinSPI
        PinI2C
        PinPWM
        PinUART
    }
    
    class PinChange {
        <<enumeration>>
        PinRising
        PinFalling
        PinToggle
    }
    
    Pin -- PinConfig : configured with
    PinConfig -- PinMode : contains
    Pin -- PinChange : interrupts on
```

Sources: [src/machine/machine_atsamd21.go:24-37](). [src/machine/machine_atsamd51.go:28-52](). [src/machine/machine_nrf.go:43-47](). [src/machine/machine_esp32.go:26-31]().

### Communication Interfaces

The HAL provides abstractions for common communication protocols:

```mermaid
classDiagram
    class UART {
        +Bus platform-specific
        +Buffer *RingBuffer
        +Configure(config UARTConfig)
        +WriteByte(b byte) error
        +Write(data []byte) (n int, err error)
        +Read(data []byte) (n int, err error)
        +ReadByte() (byte, error)
        +Buffered() int
    }
    
    class SPI {
        +Bus platform-specific
        +Configure(config SPIConfig)
        +Transfer(w byte) (byte, error)
        +Tx(w, r []byte) error
    }
    
    class I2C {
        +Bus platform-specific
        +Configure(config I2CConfig)
        +Tx(addr uint16, w, r []byte) error
        +SetBaudRate(br uint32) error
    }
    
    class UARTConfig {
        +BaudRate uint32
        +TX Pin
        +RX Pin
        +RTS Pin
        +CTS Pin
    }
    
    class SPIConfig {
        +Frequency uint32
        +SCK Pin
        +SDO Pin
        +SDI Pin
        +LSBFirst bool
        +Mode uint8
    }
    
    class I2CConfig {
        +Frequency uint32
        +SCL Pin
        +SDA Pin
    }
    
    UART -- UARTConfig : configured with
    SPI -- SPIConfig : configured with
    I2C -- I2CConfig : configured with
```

Sources: [src/machine/machine_atsamd21.go:504-666](). [src/machine/machine_nrf.go:160-225](). [src/machine/machine_fe310.go:74-122]().

### Analog Interfaces

The HAL provides abstraction for analog-to-digital conversion:

```mermaid
classDiagram
    class ADC {
        +Pin Pin
        +Configure(config ADCConfig)
        +Get() uint16
    }
    
    class ADCConfig {
        +Reference uint32
        +Resolution uint32
        +Samples uint32
    }
    
    ADC -- ADCConfig : configured with
```

Sources: [src/machine/machine_atsamd21.go:287-449](). [src/machine/machine_atsamd51.go:686-898]().

## Implementation Approach

The TinyGo HAL is implemented using conditional compilation to include platform-specific code for each target. The implementation follows these principles:

1. **Common Interface**: All platforms implement the same interface, ensuring consistent API across targets
2. **Platform Specialization**: Each platform provides optimized implementations using the specific hardware features
3. **Board Adaptability**: Board-specific files define pin mappings and default configurations

```mermaid
flowchart TD
    subgraph "Hardware Abstraction Layer Implementation"
        Interface["Common Interface Definitions
        (machine package)"]

        subgraph "Platform Implementations"
            ARM["ARM Implementations
            - ATSAMD21 (M0+)
            - ATSAMD51 (M4F)
            - nRF (Nordic)"]
            
            RISCV["RISC-V Implementations
            - FE310 (SiFive)
            - K210 (Kendryte)"]
            
            ESP["ESP Implementations
            - ESP32
            - ESP8266"]
            
            Generic["Generic Implementation
            (non-baremetal fallback)"]
        end

        subgraph "Board Definitions"
            Arduino["Arduino Boards
            - Nano33
            - MKR WiFi 1010"]
            
            Adafruit["Adafruit Boards
            - Feather M0
            - ItsyBitsy M0
            - CircuitPlay Express
            - Trinket M0
            - QT Py"]
            
            Other["Other Boards
            - XIAO
            - Wio Terminal
            - HiFive1B
            - P1AM-100"]
        end

        Interface --> ARM
        Interface --> RISCV
        Interface --> ESP
        Interface --> Generic

        ARM --> Arduino
        ARM --> Adafruit
        ARM --> Other
        RISCV --> Other
    end
```

Sources: [src/machine/machine_atsamd21.go](). [src/machine/machine_atsamd51.go](). [src/machine/machine_nrf.go](). [src/machine/machine_esp32.go](). [src/machine/machine_k210.go](). [src/machine/machine_fe310.go](). [src/machine/machine_generic.go](). [src/machine/board_arduino_nano33.go](). [src/machine/board_feather-m0.go]().

## Platform-Specific Implementations

Each supported microcontroller platform has its own implementation of the HAL interfaces, tailored to the specific hardware characteristics:

### ARM-based Implementations

#### ATSAMD21 (Cortex-M0+)

The ATSAMD21 implementation provides access to the following peripherals:
- GPIO pins with various modes (input, output, pullup, pulldown)
- UART via SERCOM peripherals
- SPI via SERCOM peripherals
- I2C via SERCOM peripherals
- ADC for analog input
- Timer control for PWM

Key parts of the implementation include:
- Finding pin pad mappings for SERCOM peripherals
- Configuring clocks for peripherals
- Managing interrupts via the External Interrupt Controller (EIC)

Sources: [src/machine/machine_atsamd21.go](). [src/machine/board_feather-m0.go](). [src/machine/board_itsybitsy-m0.go](). [src/machine/board_trinket.go](). [src/machine/board_qtpy.go](). [src/machine/board_xiao.go]().

#### ATSAMD51 (Cortex-M4F)

Similar to the ATSAMD21 but with additional features to support the more powerful ATSAMD51:
- Higher clock speeds
- More SERCOM peripherals
- Enhanced ADC capabilities

Sources: [src/machine/machine_atsamd51.go](). [src/machine/board_wioterminal.go](). [src/machine/board_grandcentral-m4.go]().

#### Nordic nRF

The Nordic nRF implementation supports:
- GPIO with input/output modes and interrupts
- UART communication
- SPI and I2C peripherals
- Flash memory access
- Temperature measurement
- Random number generation

Sources: [src/machine/machine_nrf.go](). [src/machine/board_arduino_nano33.go]().

### RISC-V Implementations

#### FE310 (SiFive)

The SiFive FE310 implementation includes:
- GPIO control
- UART via the UART0 peripheral
- SPI via the QSPI controller
- I2C communication

Sources: [src/machine/machine_fe310.go](). [src/machine/board_hifive1b.go]().

#### K210 (Kendryte)

The Kendryte K210 implementation provides:
- GPIO with the Field Programmable IO Array (FPIOA)
- UART, SPI, and I2C interfaces
- Interrupt handling

Sources: [src/machine/machine_k210.go]().

### ESP Implementations

#### ESP32

The ESP32 implementation includes:
- GPIO pin control through GPIO matrix routing
- UART via the UART0/UART1/UART2 peripherals
- SPI communication
- I2C interface

Sources: [src/machine/machine_esp32.go](). [src/machine/machine_esp32c3_spi.go]().

#### ESP8266

The ESP8266 implementation supports:
- GPIO pin control
- UART communication
- Basic SPI and I2C functionality

Sources: [src/machine/machine_esp8266.go]().

### Generic Implementation

For non-baremetal environments (such as simulations or WebAssembly), TinyGo provides a generic implementation that forwards hardware requests to the host environment:

- Calls out to external functions for GPIO operations
- Simulates UART, SPI, I2C, and other peripherals
- Supports testing and development on non-embedded platforms

Sources: [src/machine/machine_generic.go]().

## Board Support

Board-specific files define the mapping between logical pin names and physical pins for specific development boards:

```mermaid
flowchart TB
    subgraph "Board Support Example (Arduino Nano 33 IoT)"
        LogicalPins["Logical Pin Names
        - D2, D3, D4, ...
        - A0, A1, A2, ...
        - LED, RX0, TX1
        - SDA_PIN, SCL_PIN
        - SPI0_SCK_PIN, ..."]
        
        PhysicalPins["Physical Pin Assignments
        - D2 = PB10
        - D3 = PB11
        - A0 = PA02
        - LED = PA17
        - SDA_PIN = A4
        - SCL_PIN = A5
        - etc."]
        
        Peripherals["Peripheral Definitions
        - UART1 (NINA-W102)
        - UART2 (TX/RX pins)
        - SPI0 (main SPI bus)
        - SPI1 (NINA SPI)
        - I2C0"]
        
        LogicalPins --> PhysicalPins
        PhysicalPins --> Peripherals
    end
```

Board-specific files typically define:
1. The mapping between logical pin names (D0, A0, LED, etc.) and physical pins
2. Default pins for peripherals (UART, SPI, I2C)
3. Special hardware configurations (like WiFi modules, LEDs, buttons)
4. USB identifiers for boards with USB capability

Sources: [src/machine/board_arduino_nano33.go](). [src/machine/board_feather-m0.go](). [src/machine/board_itsybitsy-m0.go](). [src/machine/board_circuitplay_express.go]().

## Using the HAL

Here's how to use various components of the HAL in your TinyGo code:

### GPIO Operations

```go
// Configure a pin for output
led := machine.LED
led.Configure(machine.PinConfig{Mode: machine.PinOutput})

// Set a pin high or low
led.Set(true)  // high
led.Set(false) // low

// Configure a pin for input
button := machine.BUTTON
button.Configure(machine.PinConfig{Mode: machine.PinInputPullup})

// Read the state of a pin
if button.Get() {
    // Button is pressed
}

// Set up an interrupt
button.SetInterrupt(machine.PinFalling, func(p machine.Pin) {
    // This will be called when the button is pressed
})
```

### UART Communication

```go
// Configure UART
uart := machine.UART1
uart.Configure(machine.UARTConfig{
    BaudRate: 115200,
})

// Write data
uart.Write([]byte("Hello, TinyGo!"))

// Read data
buf := make([]byte, 64)
n, _ := uart.Read(buf)
```

### SPI Communication

```go
// Configure SPI
spi := machine.SPI0
spi.Configure(machine.SPIConfig{
    Frequency: 4000000, // 4MHz
    SCK:       machine.SPI0_SCK_PIN,
    SDO:       machine.SPI0_SDO_PIN,
    SDI:       machine.SPI0_SDI_PIN,
})

// Transfer a byte
received, _ := spi.Transfer(0x42)

// Transfer multiple bytes
tx := []byte{0x01, 0x02, 0x03}
rx := make([]byte, len(tx))
spi.Tx(tx, rx)
```

### I2C Communication

```go
// Configure I2C
i2c := machine.I2C0
i2c.Configure(machine.I2CConfig{
    Frequency: 400000, // 400KHz
})

// Communicate with a device
addr := uint16(0x42)
tx := []byte{0x01, 0x02}
rx := make([]byte, 2)
i2c.Tx(addr, tx, rx)
```

### ADC Reading

```go
// Configure ADC
adc := machine.ADC{Pin: machine.A0}
adc.Configure(machine.ADCConfig{})

// Read analog value
value := adc.Get()
```

Sources: [src/machine/machine_atsamd21.go](). [src/machine/machine_nrf.go](). [src/machine/machine_esp32.go]().

## Platform-Specific Hardware Access

While the HAL provides a consistent interface across platforms, you can also access platform-specific features when needed:

```go
// Example for Nordic nRF chips: reading temperature
temp := machine.ReadTemperature()

// Example for ESP32: configuring a pin with the GPIO matrix
pin := machine.GPIO16
pin.configure(config, signal) // Lower-level configure function

// Example for K210: setting FPIOA function
pin := machine.Pin(10)
pin.SetFPIOAFunction(machine.FUNC_GPIOHS10)
```

Sources: [src/machine/machine_nrf.go:345-354](). [src/machine/machine_esp32.go:85-141](). [src/machine/machine_k210.go:69-77]().

## Extending the HAL

When adding support for new hardware, the HAL needs to be extended in several ways:

1. **Platform Support**: Implement the common interfaces for the new microcontroller family
2. **Board Definitions**: Create board-specific files mapping logical pins to physical pins
3. **Register Definitions**: Ensure proper register definitions are available in the `device` package

The modular architecture of the HAL makes it relatively straightforward to add support for new hardware by following the patterns established in existing implementations.

## Summary

The Hardware Abstraction Layer in TinyGo provides a consistent interface for interacting with hardware peripherals across different microcontrollers and platforms. It enables developers to write portable code that can run on a wide range of supported hardware while taking advantage of platform-specific features when needed.

The HAL is implemented in the `machine` package and follows a layered approach, with common interfaces, platform-specific implementations, and board-specific definitions working together to provide hardware abstraction. This architecture makes TinyGo code highly portable while still maintaining efficient use of hardware resources.

---


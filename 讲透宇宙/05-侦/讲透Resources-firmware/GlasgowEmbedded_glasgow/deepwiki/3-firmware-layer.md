<!-- source: DeepWiki mcp.deepwiki.com · repo GlasgowEmbedded/glasgow · page 3 Firmware Layer · fetched 2026-11-16 -->

# Firmware Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmware/Makefile](firmware/Makefile)
- [firmware/adc_adc081c.c](firmware/adc_adc081c.c)
- [firmware/adc_ina233.c](firmware/adc_ina233.c)
- [firmware/dac_ldo.c](firmware/dac_ldo.c)
- [firmware/fpga.c](firmware/fpga.c)
- [firmware/glasgow.h](firmware/glasgow.h)
- [firmware/main.c](firmware/main.c)
- [firmware/util.c](firmware/util.c)

</details>



## Purpose and Scope

The Firmware Layer consists of C code running on the Cypress CY7C68013A FX2LP USB microcontroller (8051-based, 48 MHz). This firmware acts as the primary bridge between the host computer and the Glasgow hardware, managing USB communication, I2C peripheral control, FPGA configuration, and voltage safety monitoring.

For information about the FPGA gateware that runs on the iCE40 FPGA, see [Gateware Architecture](#5). For information about the Python software that communicates with this firmware over USB, see [Hardware Assembly and Communication](#4.3).

**Sources**: [firmware/main.c:1-1056](), [firmware/glasgow.h:1-196]()

---

## Firmware Architecture Overview

```mermaid
graph TB
    subgraph "Host Computer"
        Python["Python Software<br/>HardwareAssembly"]
    end
    
    subgraph "FX2 Microcontroller - firmware/main.c"
        USB["USB Stack<br/>usb_device<br/>usb_configs<br/>usb_descriptor_set"]
        MainLoop["Main Event Loop<br/>main()"]
        SetupHandler["Setup Request Handler<br/>handle_pending_usb_setup()"]
        AlertHandler["Alert Handler<br/>handle_pending_alert()"]
        
        MainLoop --> SetupHandler
        MainLoop --> AlertHandler
    end
    
    subgraph "Peripheral Control APIs"
        FPGAAPI["FPGA API<br/>fpga_init()<br/>fpga_reset()<br/>fpga_load()<br/>fpga_start()"]
        DACAPI["DAC/LDO API<br/>iobuf_set_voltage()<br/>iobuf_enable()"]
        ADCAPI["ADC API<br/>iobuf_measure_voltage_*()<br/>iobuf_poll_alert_*()"]
        PULLAPI["Pull API<br/>iobuf_set_pull()"]
    end
    
    subgraph "I2C Bus (400 kHz)"
        EEPROM_FX2["FX2 EEPROM<br/>I2C_ADDR_FX2_MEM<br/>Config + Bitstream"]
        EEPROM_ICE["FPGA EEPROM<br/>I2C_ADDR_ICE_MEM<br/>Bitstream"]
        DAC_A["DAC Port A<br/>I2C_ADDR_IOA_DAC_*"]
        DAC_B["DAC Port B<br/>I2C_ADDR_IOB_DAC"]
        ADC_A["ADC Port A<br/>INA233/ADC081C"]
        ADC_B["ADC Port B<br/>INA233/ADC081C"]
        FPGA_I2C["FPGA I2C Target<br/>I2C_ADDR_FPGA<br/>Register Access"]
        PULL_A["Pull Resistors A<br/>I2C_ADDR_IOA_PULL"]
        PULL_B["Pull Resistors B<br/>I2C_ADDR_IOB_PULL"]
    end
    
    subgraph "FPGA"
        FPGACore["iCE40 FPGA<br/>Configuration Pins"]
        FPGAReg["Register Interface"]
    end
    
    subgraph "Hardware Control"
        LEDs["Status LEDs<br/>IO_LED_FX2<br/>IO_LED_ICE<br/>IO_LED_ACT<br/>IO_LED_ERR"]
        LDOs["LDO Enable Pins<br/>IO_ENVA<br/>IO_ENVB"]
        AlertPin["Alert Pin<br/>IO_ALERT_N<br/>INT0 Interrupt"]
    end
    
    Python <-->|"USB Bulk & Control<br/>Transfers"| USB
    USB --> MainLoop
    SetupHandler --> FPGAAPI
    SetupHandler --> DACAPI
    SetupHandler --> ADCAPI
    SetupHandler --> PULLAPI
    
    FPGAAPI <-->|"I2C + SPI<br/>Configuration"| EEPROM_FX2
    FPGAAPI <-->|"I2C + SPI<br/>Configuration"| EEPROM_ICE
    FPGAAPI -->|"SPI + Control Pins"| FPGACore
    FPGAAPI <-->|"I2C"| FPGA_I2C
    
    DACAPI <-->|"I2C"| DAC_A
    DACAPI <-->|"I2C"| DAC_B
    DACAPI --> LDOs
    
    ADCAPI <-->|"I2C"| ADC_A
    ADCAPI <-->|"I2C"| ADC_B
    
    PULLAPI <-->|"I2C"| PULL_A
    PULLAPI <-->|"I2C"| PULL_B
    
    AlertPin -.->|"Interrupt"| AlertHandler
    ADC_A -.->|"~ALERT"| AlertPin
    ADC_B -.->|"~ALERT"| AlertPin
    
    AlertHandler --> DACAPI
    
    MainLoop --> LEDs
    FPGAAPI --> LEDs
    
    FPGACore <--> FPGAReg
    FPGA_I2C <--> FPGAReg
```

**Diagram: Firmware Architecture and Component Relationships**

The firmware operates as a USB device implementing a vendor-specific interface. It services USB control requests synchronously in the main loop while managing I2C peripherals and monitoring voltage alerts through interrupt-driven mechanisms. The design prioritizes safety: voltage alerts trigger immediate hardware shutdown via interrupt handlers.

**Sources**: [firmware/main.c:1-1056](), [firmware/glasgow.h:1-196](), [firmware/fpga.c:1-223](), [firmware/dac_ldo.c:1-174]()

---

## USB Device Implementation

### USB Descriptors and Configurations

The firmware implements a USB 2.0 High-Speed device with vendor-specific class. It presents two alternate configurations to support different streaming scenarios:

| Configuration | Interfaces | Endpoints | Use Case |
|--------------|------------|-----------|----------|
| **Config 1** (4-pipe) | 4 interfaces, each with alt 0 (disabled) and alt 1 (enabled) | EP2OUT, EP4OUT, EP6IN, EP8IN | Full duplex with analyzer |
| **Config 2** (2-pipe) | 2 interfaces, each with alt 0 (disabled) and alt 1 (enabled) | EP2OUT, EP6IN | Basic bidirectional streaming |

```mermaid
graph TB
    subgraph "USB Device Structure - main.c:20-184"
        Device["usb_device<br/>VID: 0x20b7 (QIHW)<br/>PID: 0x9db1 (Glasgow)<br/>bcdDevice: API_LEVEL << 8 | HW_REV"]
        
        Config1["usb_config_4_pipes<br/>bConfigurationValue: 1<br/>4 Interfaces"]
        Config2["usb_config_2_pipes<br/>bConfigurationValue: 2<br/>2 Interfaces"]
        
        Device --> Config1
        Device --> Config2
        
        Config1 --> IF0_4P["Interface 0<br/>Alt 0: Disabled<br/>Alt 1: EP2OUT"]
        Config1 --> IF1_4P["Interface 1<br/>Alt 0: Disabled<br/>Alt 1: EP4OUT"]
        Config1 --> IF2_4P["Interface 2<br/>Alt 0: Disabled<br/>Alt 1: EP6IN"]
        Config1 --> IF3_4P["Interface 3<br/>Alt 0: Disabled<br/>Alt 1: EP8IN"]
        
        Config2 --> IF0_2P["Interface 0<br/>Alt 0: Disabled<br/>Alt 1: EP2OUT"]
        Config2 --> IF1_2P["Interface 1<br/>Alt 0: Disabled<br/>Alt 1: EP6IN"]
    end
    
    subgraph "Endpoint Properties - main.c:78-96"
        EP2["EP2OUT<br/>Bulk, 512 bytes"]
        EP4["EP4OUT<br/>Bulk, 512 bytes"]
        EP6["EP6IN<br/>Bulk, 512 bytes"]
        EP8["EP8IN<br/>Bulk, 512 bytes"]
    end
    
    IF0_4P -.-> EP2
    IF1_4P -.-> EP4
    IF2_4P -.-> EP6
    IF3_4P -.-> EP8
    
    IF0_2P -.-> EP2
    IF1_2P -.-> EP6
```

**Diagram: USB Descriptor Hierarchy**

The device descriptor's `bcdDevice` field encodes both the firmware API level (high byte) and hardware revision (low byte), allowing software to detect compatibility. Serial numbers follow the format `XX-XXXXXXXXXXXXXXXX` where the first two characters indicate hardware revision (e.g., `C3` for revC3).

**Sources**: [firmware/main.c:20-184](), [firmware/glasgow.h:12-32]()

### Vendor Command Interface

The firmware implements 16 vendor-specific USB control requests for device configuration and data access:

| Request | Code | Direction | Purpose |
|---------|------|-----------|---------|
| `USB_REQ_EEPROM` | 0x10 | IN/OUT | Read/write EEPROM (FX2, FPGA, bitstream tail) |
| `USB_REQ_FPGA_CFG` | 0x11 | OUT | Download FPGA bitstream chunks |
| `USB_REQ_STATUS` | 0x12 | IN | Read status register (error, FPGA ready, alert) |
| `USB_REQ_REGISTER` | 0x13 | IN/OUT | Access FPGA registers via I2C |
| `USB_REQ_IO_VOLT` | 0x14 | IN/OUT | Set/get port voltage (DAC control) |
| `USB_REQ_SENSE_VOLT` | 0x15 | IN | Measure actual port voltage (ADC) |
| `USB_REQ_ALERT_VOLT` | 0x16 | IN/OUT | Set/get voltage alert thresholds |
| `USB_REQ_POLL_ALERT` | 0x17 | IN | Check which ports triggered alerts |
| `USB_REQ_BITSTREAM_ID` | 0x18 | IN/OUT | Get/set bitstream identifier |
| `USB_REQ_IOBUF_ENABLE` | 0x19 | OUT | Enable/disable I/O buffers (revAB only) |
| `USB_REQ_LIMIT_VOLT` | 0x1A | IN/OUT | Set/get voltage limits (safety) |
| `USB_REQ_PULL` | 0x1B | IN/OUT | Configure pull resistors (revC0+) |
| `USB_REQ_TEST_LEDS` | 0x1C | OUT | Enter LED test mode |

```mermaid
sequenceDiagram
    participant Host as "Host Software"
    participant USB as "USB Stack"
    participant Handler as "handle_pending_usb_setup()"
    participant I2C as "I2C Bus"
    participant HW as "Hardware"
    
    Note over Host,HW: Example: Set Port A Voltage to 3.3V
    
    Host->>USB: Control OUT<br/>USB_REQ_IO_VOLT<br/>wIndex=IO_BUF_A<br/>wValue=0, wLength=2<br/>Data: [3300 mV]
    USB->>Handler: pending_setup = true
    Handler->>Handler: Check wIndex mask
    Handler->>Handler: Verify <= voltage_limit
    Handler->>Handler: Calculate DAC code word
    Handler->>I2C: Write to I2C_ADDR_IOA_DAC
    Handler->>HW: Set IO_ENVA = 1 (enable LDO)
    Handler->>USB: ACK_EP0()
    USB-->>Host: Success
    
    Note over Host,HW: Example: Read FPGA Register
    
    Host->>USB: Control IN<br/>USB_REQ_REGISTER<br/>wValue=0x01 (FPGA_REG_PIPE_RST)<br/>wLength=1
    USB->>Handler: pending_setup = true
    Handler->>Handler: fpga_reg_select(0x01)
    Handler->>I2C: I2C START<br/>addr=I2C_ADDR_FPGA<br/>write reg address
    Handler->>I2C: I2C RESTART<br/>read 1 byte
    Handler->>Handler: fpga_reg_read(EP0BUF, 1)
    Handler->>USB: SETUP_EP0_IN_BUF(1)
    USB-->>Host: Register value
    
    Note over Host,HW: Example: Alert Triggered
    
    HW->>Handler: INT0 interrupt<br/>IO_ALERT_N asserted
    Handler->>Handler: isr_IE0()<br/>armed_alert = false
    Handler->>Handler: handle_pending_alert()
    Handler->>I2C: Poll ADCs for alert status
    Handler->>Handler: iobuf_set_voltage(mask, 0)
    Handler->>HW: Disable LDO(s)
    Handler->>Handler: status |= ST_ALERT
    Handler->>HW: IO_LED_ERR = 1
```

**Diagram: Vendor Command Processing Flow**

The `handle_pending_usb_setup()` function at [firmware/main.c:443-871]() implements a large switch statement processing these requests. The `pending_setup` flag synchronizes between the USB interrupt handler and the main loop, allowing time-consuming operations (like EEPROM writes) to execute without blocking interrupts.

**Sources**: [firmware/main.c:301-326](), [firmware/main.c:377-384](), [firmware/main.c:443-871]()

---

## Main Event Loop and Initialization

### Initialization Sequence

```mermaid
graph TB
    Start["main() Entry"] --> ClockConfig["Configure CPU<br/>CPUCS = CLKOE|CLKSPD1<br/>48 MHz, CLKOUT enabled"]
    ClockConfig --> I2CSpeed["Set I2C Speed<br/>I2CTL = 400KHZ"]
    I2CSpeed --> ConfigInit["config_init()<br/>Load glasgow_config<br/>from EEPROM"]
    ConfigInit --> DescInit["descriptors_init()<br/>Populate USB strings<br/>Set bcdDevice"]
    DescInit --> DACInit["iobuf_init_dac_ldo()<br/>Configure DAC pins<br/>Enable buffers (revAB)"]
    DACInit --> ADCCheck{"Hardware<br/>Revision?"}
    
    ADCCheck -->|"revC2+"| ADCInitNew["iobuf_init_adc_ina233()<br/>Configure INA233 ADCs<br/>Mask all alerts"]
    ADCCheck -->|"Earlier"| ADCInitOld["iobuf_init_adc_adc081c()<br/>Configure ADC081C<br/>Set up INT0 interrupt"]
    
    ADCInitNew --> FPGAInit
    ADCInitOld --> FPGAInit["fpga_init()<br/>Set up FPGA control pins"]
    
    FPGAInit --> FIFOInit["fifo_init()<br/>Configure FX2 FIFOs<br/>Disable EP1IN/OUT"]
    FIFOInit --> LEDInit["Configure LEDs<br/>OED setup<br/>IO_LED_FX2 = 1"]
    LEDInit --> TimerInit["Setup Timer 2<br/>For ACT LED pulsing"]
    TimerInit --> EPIntr["Enable EP interrupts<br/>For ACT LED trigger"]
    EPIntr --> AlertArm["Arm alert interrupt<br/>armed_alert = true<br/>EX0 = true"]
    AlertArm --> BitstreamCheck{"Bitstream in<br/>EEPROM?"}
    
    BitstreamCheck -->|"Yes<br/>size > 0"| LoadBS["Load bitstream<br/>from EEPROM<br/>fpga_reset()<br/>fpga_load() chunks<br/>fpga_start()"]
    BitstreamCheck -->|"No"| USBInit
    LoadBS --> USBInit["usb_init(reconnect=true)<br/>Enumerate on USB"]
    
    USBInit --> MainLoop["Enter Main Loop"]
```

**Diagram: Firmware Initialization Flow**

The `config_init()` function at [firmware/main.c:233-258]() loads the `glasgow_config` structure from EEPROM. This contains critical device information including hardware revision, serial number, voltage limits, and bitstream size. If the configuration is corrupted (indicated by an invalid load command at address 0), it loads safe defaults to prevent the device from hanging during enumeration.

**Sources**: [firmware/main.c:940-1025](), [firmware/main.c:233-258](), [firmware/main.c:265-299]()

### Main Event Loop Structure

```mermaid
graph LR
    Loop["while(1)"] --> CheckSetup{"pending_setup?"}
    CheckSetup -->|"Yes"| HandleSetup["handle_pending_usb_setup()"]
    CheckSetup -->|"No"| CheckAlert
    HandleSetup --> CheckAlert
    
    CheckAlert{"!armed_alert?"}
    CheckAlert -->|"Yes"| HandleAlert["handle_pending_alert()"]
    CheckAlert -->|"No"| CheckAddr
    HandleAlert --> CheckAddr
    
    CheckAddr{"test_leds?"}
    CheckAddr -->|"No"| AddrCheck{"FNADDR == 0?"}
    CheckAddr -->|"Yes"| Loop
    
    AddrCheck -->|"Yes<br/>Not enumerated"| Breathe["Breathe FX2 LED<br/>Based on USB frame counter"]
    AddrCheck -->|"No<br/>Enumerated"| Solid["FX2 LED solid on"]
    
    Breathe --> Loop
    Solid --> Loop
```

**Diagram: Main Event Loop Logic**

The main loop at [firmware/main.c:1027-1054]() processes two types of deferred work: USB setup requests and voltage alerts. Both are triggered by interrupts but processed in the main loop to avoid blocking interrupt handlers. The loop also implements a helpful diagnostic: if the device hasn't been assigned a USB address (`FNADDR == 0`), it slowly "breathes" the FX2 LED to indicate a potential power-only USB cable issue.

**Sources**: [firmware/main.c:1027-1054](), [firmware/main.c:370-384]()

---

## I2C Peripheral Management

The firmware communicates with multiple I2C devices at 400 kHz using the libfx2 I2C primitives. All I2C addresses are 7-bit unshifted values defined in [firmware/glasgow.h:77-91]().

### I2C Device Map

| Device | Address | Purpose | Revisions |
|--------|---------|---------|-----------|
| `I2C_ADDR_FX2_MEM` (0x51) | 0b1010001 | FX2 EEPROM: config, bitstream tail | All |
| `I2C_ADDR_ICE_MEM` (0x52) | 0b1010010 | FPGA bitstream EEPROM | All |
| `I2C_ADDR_ICE_MEM + 1` (0x53) | 0b1010011 | FPGA bitstream EEPROM (upper half) | All |
| `I2C_ADDR_IOA_DAC_REVBC12` (0x0C) | 0b0001100 | Port A DAC | revB, revC1-C2 |
| `I2C_ADDR_IOA_DAC_REVC3` (0x0E) | 0b0001110 | Port A DAC | revC3 |
| `I2C_ADDR_IOB_DAC` (0x0D) | 0b0001101 | Port B DAC | All |
| `I2C_ADDR_ALL_DAC` (0x48) | 0b1001000 | Broadcast address for both DACs | All |
| `I2C_ADDR_IOA_ADC_ADC081C` (0x54) | 0b1010100 | Port A voltage monitor | revA-C1 |
| `I2C_ADDR_IOB_ADC_ADC081C` (0x55) | 0b1010101 | Port B voltage monitor | revA-C1 |
| `I2C_ADDR_IOA_ADC_INA233` (0x40) | 0b1000000 | Port A power monitor | revC2+ |
| `I2C_ADDR_IOB_ADC_INA233` (0x41) | 0b1000001 | Port B power monitor | revC2+ |
| `I2C_ADDR_IOA_PULL` (0x20) | 0b0100000 | Port A pull resistors | revC0+ |
| `I2C_ADDR_IOB_PULL` (0x21) | 0b0100001 | Port B pull resistors | revC0+ |
| `I2C_ADDR_FPGA` (0x08) | 0b0001000 | FPGA I2C target (register access) | All |

### Utility Functions for Register Access

The firmware provides two helper functions at [firmware/util.c:5-42]() for standardized I2C register read/write operations:

```c
bool i2c_reg8_read(uint8_t addr, uint8_t reg, 
                   __pdata uint8_t *value, uint8_t length);
bool i2c_reg8_write(uint8_t addr, uint8_t reg,
                    __pdata const uint8_t *value, uint8_t length);
```

These functions handle the common pattern of writing a register address followed by reading or writing data, with proper I2C START/STOP conditions. The `length = 0` case in `i2c_reg8_write()` supports "send byte" commands per PMBus specification, used for commands like `INA233_REG_RESTORE_DEFAULT_ALL`.

**Sources**: [firmware/util.c:5-42](), [firmware/glasgow.h:77-91]()

---

## FPGA Management

### FPGA Control Interface

```mermaid
graph TB
    subgraph "FPGA API - fpga.c"
        Init["fpga_init()<br/>Configure control pins<br/>Read initial CDONE status"]
        Reset["fpga_reset()<br/>1. Disable Vio (revC)<br/>2. Assert CRESET<br/>3. Enable SPI pins<br/>4. Wait 1200 µs"]
        Load["fpga_load(data, len)<br/>Shift bitstream via SPI<br/>6 MHz SCLK"]
        Start["fpga_start()<br/>1. Clock 49 extra cycles<br/>2. Enable IFCONFIG<br/>3. Check CDONE"]
        RegSel["fpga_reg_select(addr)<br/>I2C write register address"]
        RegRd["fpga_reg_read(buf, len)<br/>I2C read register value"]
        RegWr["fpga_reg_write(buf, len)<br/>I2C write register value"]
        PipeRst["fpga_pipe_rst(set, clr)<br/>Control pipe reset register"]
    end
    
    subgraph "Hardware Signals"
        CRESET["CRESET Pin<br/>PINA_CRESET_N_REVC (revC)<br/>PIND_CRESET_N_REVAB (revAB)"]
        CDONE["CDONE Pin<br/>PINA_CDONE<br/>Config complete indicator"]
        SPI["SPI Pins<br/>PINB_SCK<br/>PINB_SS_N<br/>PINB_SI"]
        I2C_FPGA["I2C to FPGA<br/>I2C_ADDR_FPGA<br/>Register access"]
        LED_ICE["ICE LED<br/>PIND_LED_ICE<br/>Indicates FPGA ready"]
    end
    
    Init --> CDONE
    Init --> LED_ICE
    
    Reset --> CRESET
    Reset --> SPI
    
    Load --> SPI
    
    Start --> CDONE
    Start --> LED_ICE
    
    RegSel --> I2C_FPGA
    RegRd --> I2C_FPGA
    RegWr --> I2C_FPGA
    PipeRst --> RegSel
    PipeRst --> RegWr
```

**Diagram: FPGA Control Functions and Hardware Interface**

### Configuration Loading Sequence

The FPGA configuration process at [firmware/fpga.c:26-163]() follows the iCE40 SPI slave configuration protocol:

1. **Reset Phase** (`fpga_reset()`):
   - On revC, disable voltage outputs first to prevent damage from FPGA pull-ups (wait 250ms for discharge)
   - Assert CRESET_N low for 1 µs minimum
   - Deassert CRESET_N and wait 1200 µs for FPGA initialization (HX8K requirement)
   - Disable FIFO bus to prevent spurious data
   - Enable SPI pins (SCK, SS_N, SI) as outputs

2. **Loading Phase** (`fpga_load()`):
   - Bitstream transferred in chunks via bit-banged SPI at ~6 MHz
   - Assembly code at [firmware/fpga.c:96-126]() uses autopointer for efficient buffer traversal
   - Each bit takes 8 CPU cycles (2c each for: clear SCK, load bit to C, move to SI, set SCK)

3. **Startup Phase** (`fpga_start()`):
   - Clock an additional 49 cycles to complete configuration
   - Tristate SPI pins (FPGA may drive them now)
   - Enable FX2-FPGA interface clock and FIFO bus via `IFCONFIG`
   - Check CDONE signal to verify successful configuration
   - Initialize pipe reset register shadow to 0b1111

The firmware can automatically load a bitstream from EEPROM on boot if `glasgow_config.bitstream_size > 0`. This spans up to three I2C address spaces: the main FPGA EEPROM (`I2C_ADDR_ICE_MEM`, 64KB), its upper bank (`I2C_ADDR_ICE_MEM + 1`, 64KB), and a tail region in the FX2 EEPROM at 0x7000 to accommodate the HX8K's ~135KB bitstream size.

**Sources**: [firmware/fpga.c:8-163](), [firmware/main.c:983-1022]()

### FPGA Register Access

Register access uses the FPGA's I2C target interface at address `I2C_ADDR_FPGA` (0x08):

```mermaid
sequenceDiagram
    participant FW as "Firmware"
    participant I2C as "I2C Bus"
    participant FPGA as "FPGA I2C Target"
    participant Reg as "Register File"
    
    Note over FW,Reg: Write Operation
    FW->>FW: fpga_reg_select(0x01)
    FW->>I2C: START + addr(0x08) + W
    FW->>I2C: Write reg address (0x01)
    I2C->>FPGA: Register pointer = 0x01
    FW->>FW: fpga_reg_write(data, len)
    FW->>I2C: Write data bytes
    I2C->>FPGA: Data bytes
    FPGA->>Reg: Write to register 0x01
    FW->>I2C: STOP
    
    Note over FW,Reg: Read Operation
    FW->>FW: fpga_reg_select(0x00)
    FW->>I2C: START + addr(0x08) + W
    FW->>I2C: Write reg address (0x00)
    I2C->>FPGA: Register pointer = 0x00
    FW->>FW: fpga_reg_read(buf, len)
    FW->>I2C: START + addr(0x08) + R
    FPGA->>Reg: Read from register 0x00
    Reg->>FPGA: Register value
    FPGA->>I2C: Data bytes
    I2C->>FW: Data bytes
    FW->>I2C: STOP
```

**Diagram: FPGA Register Access Protocol**

Two registers are currently defined at [firmware/glasgow.h:104-108]():
- `FPGA_REG_HEALTH (0x00)`: Reserved for health monitoring
- `FPGA_REG_PIPE_RST (0x01)`: Controls pipe reset state (4 bits, one per endpoint pair)

The `fpga_pipe_rst()` function at [firmware/fpga.c:201-222]() maintains a shadow register to enable atomic set/clear operations without read-modify-write cycles, critical during USB interface state changes.

**Sources**: [firmware/fpga.c:165-222](), [firmware/glasgow.h:104-108]()

---

## Voltage Management System

### DAC Control and LDO Management

The voltage output system uses I2C DACs (MCP4728 or similar) to control adjustable LDOs:

```mermaid
graph TB
    subgraph "Voltage Control Flow - dac_ldo.c"
        SetReq["iobuf_set_voltage(mask, millivolts)"]
        CheckLimit["Check against<br/>voltage_limit[0/1]"]
        CalcCode["Calculate DAC code<br/>code = 254<<4 - ((mV-1650)>>4)*269>>4"]
        SelectDAC["Select DAC address<br/>based on mask"]
        WriteI2C["I2C write to DAC"]
        EnableLDO["Set IO_ENVA/IO_ENVB"]
        
        SetReq --> CheckLimit
        CheckLimit -->|"Valid"| CalcCode
        CheckLimit -->|"Exceeds limit"| ReturnFalse["Return false"]
        CalcCode --> SelectDAC
        SelectDAC --> WriteI2C
        WriteI2C --> EnableLDO
    end
    
    subgraph "DAC Addressing"
        MaskA["IO_BUF_A (0x01)"]
        MaskB["IO_BUF_B (0x02)"]
        MaskAll["IO_BUF_ALL (0x03)"]
        
        MaskA --> DACA["I2C_ADDR_IOA_DAC_*<br/>Port A DAC"]
        MaskB --> DACB["I2C_ADDR_IOB_DAC<br/>Port B DAC"]
        MaskAll --> DACBcast["I2C_ADDR_ALL_DAC<br/>Broadcast address"]
    end
    
    subgraph "LDO Control - Hardware"
        LDO_A["LDO A Enable<br/>IO_ENVA (PIND_ENVA)"]
        LDO_B["LDO B Enable<br/>IO_ENVB (PIND_ENVB)"]
    end
    
    DACA -.-> LDO_A
    DACB -.-> LDO_B
    DACBcast -.-> LDO_A
    DACBcast -.-> LDO_B
```

**Diagram: Voltage Setting Architecture**

The voltage formula at [firmware/dac_ldo.c:82-83]() implements the transfer function:
```
DAC_code = (254 << 4) - (((millivolts - 1650) >> 4) * 269) >> 4
```

This maps voltages linearly from 1650 mV to 5500 mV across the 12-bit DAC range with a slope of -15.2 mV/LSB. The DAC outputs control adjustable LDOs that provide the actual port voltages.

The `iobuf_set_voltage_limit()` function at [firmware/dac_ldo.c:136-173]() implements a safety mechanism: it first reduces the current voltage if it exceeds the new limit, then stores the limit in `glasgow_config.voltage_limit[]`, which is persisted to EEPROM. This prevents accidentally applying dangerous voltages to sensitive devices.

**Sources**: [firmware/dac_ldo.c:56-134](), [firmware/dac_ldo.c:136-173]()

### ADC Voltage Monitoring

Two ADC implementations exist for different hardware revisions:

#### ADC081C (revA through revC1)

```mermaid
graph TB
    subgraph "ADC081C Interface - adc_adc081c.c"
        Init081["iobuf_init_adc_adc081c()<br/>Enable INT0 level interrupt"]
        Measure081["iobuf_measure_voltage_adc081c()<br/>Read ADC081_REG_CONV_RESULT"]
        SetAlert081["iobuf_set_alert_adc081c()<br/>Configure LOW/HIGH_LIMIT<br/>Enable ALERT_PIN_EN"]
        PollAlert081["iobuf_poll_alert_adc081c()<br/>Read ALERT_STATUS<br/>Clear/re-arm alert"]
    end
    
    subgraph "Alert Mechanism"
        AlertPin081["IO_ALERT_N pin<br/>Active low<br/>OR of both ADCs"]
        INT0["INT0 Interrupt<br/>Level triggered"]
        MainLoop081["Main loop checks<br/>!armed_alert"]
    end
    
    subgraph "ADC081C Registers"
        ConvRes["0x0: CONV_RESULT<br/>12-bit voltage reading"]
        AlertStat["0x1: ALERT_STATUS<br/>UNDER/OVER_RANGE bits"]
        Config["0x2: CONFIGURATION<br/>Alert enable, sample rate"]
        LowLim["0x3: LOW_LIMIT<br/>Under-voltage threshold"]
        HighLim["0x4: HIGH_LIMIT<br/>Over-voltage threshold"]
    end
    
    SetAlert081 --> LowLim
    SetAlert081 --> HighLim
    SetAlert081 --> Config
    
    AlertPin081 --> INT0
    INT0 -.->|"Sets armed_alert=false"| MainLoop081
    MainLoop081 --> PollAlert081
    PollAlert081 --> AlertStat
```

**Diagram: ADC081C Monitoring System**

The ADC081C uses an 8-bit resolution with a 6.6V reference range. The conversion formula at [firmware/adc_adc081c.c:44-50]() is:
```
millivolts = (code_word >> 4) * 259 / 10
// Where code_word is 12-bit with only upper 8 bits significant
```

Alert hysteresis is fixed by the ADC's internal `ADC081_REG_HYSTERESIS` register.

**Sources**: [firmware/adc_adc081c.c:1-183]()

#### INA233 (revC2 and later)

```mermaid
graph TB
    subgraph "INA233 Interface - adc_ina233.c"
        InitINA["iobuf_init_adc_ina233()<br/>Reset both INA233s<br/>Mask all alerts<br/>Clear status cache"]
        ResetINA["iobuf_reset_ina233(addr)<br/>RESTORE_DEFAULT_ALL<br/>Set MFR_ALERT_MASK=0xFF"]
        MeasureINA["iobuf_measure_voltage_ina233()<br/>Read INA233_REG_READ_VIN"]
        SetAlertINA["iobuf_set_alert_ina233()<br/>Set VIN_UV/OV_WARN_LIMIT<br/>Unmask alert bits<br/>CLEAR_FAULTS"]
        PollINA["iobuf_poll_alert_ina233()<br/>Read STATUS_MFR_SPECIFIC<br/>Update status_cache"]
        ClearINA["iobuf_clear_alert_ina233()<br/>Read current limits<br/>Reset INA233<br/>Restore limits"]
    end
    
    subgraph "INA233 Status Cache"
        Cache["ina233_status_cache[2]<br/>Firmware-maintained<br/>Survives INA233 reset"]
        ReadCache["iobuf_read_alert_cache_ina233()<br/>Return cached status<br/>No I2C access"]
    end
    
    subgraph "Alert Handling Difference"
        HWDisable["On revC2+<br/>~ALERT disables Vreg<br/>in hardware"]
        NeedReset["Must reset INA233<br/>to clear ~ALERT<br/>Not just CLEAR_FAULTS"]
    end
    
    InitINA --> ResetINA
    SetAlertINA -.->|"Configures"| MeasureINA
    
    PollINA --> Cache
    Cache --> ReadCache
    
    ClearINA --> ResetINA
    
    HWDisable -.-> NeedReset
    NeedReset -.-> ClearINA
```

**Diagram: INA233 Monitoring System**

The INA233 provides 16-bit voltage measurements with 1.25 mV/LSB resolution (40.96V full scale). The conversion at [firmware/adc_ina233.c:79-86]() is:
```
millivolts = (code_dword * 5) / 4
// Where code_dword is 16-bit LSB-first
```

The INA233 implementation has a critical architectural difference: clearing the `~ALERT` line requires a full `RESTORE_DEFAULT_ALL` command, not just `CLEAR_FAULTS`. This necessitates the `ina233_status_cache` array at [firmware/adc_ina233.c:35]() to preserve alert information across resets. The sequence is:
1. `iobuf_poll_alert_ina233()` reads and caches status
2. Firmware disables LDO
3. `iobuf_clear_alert_ina233()` resets INA233 (clears `~ALERT`)
4. Restore alert limits from saved values

On revC2+, the `~ALERT` line directly disables the LDO in hardware (see hardware schematic), providing a failsafe even if firmware is unresponsive.

**Sources**: [firmware/adc_ina233.c:1-275]()

### Alert Interrupt Handling

```mermaid
sequenceDiagram
    participant ADC as "INA233/ADC081C"
    participant Pin as "IO_ALERT_N Pin"
    participant ISR as "isr_IE0()"
    participant Main as "main() loop"
    participant Handler as "handle_pending_alert()"
    participant DAC as "DAC/LDO"
    participant Status as "Status Register"
    participant LED as "ERR LED"
    
    Note over ADC,LED: Normal Operation
    ADC->>ADC: Voltage exceeds threshold
    ADC->>Pin: Pull ~ALERT low
    Pin->>ISR: INT0 interrupt triggered
    ISR->>ISR: armed_alert = false<br/>(Disable interrupt)
    
    Note over Main,Handler: Main Loop Processing
    Main->>Main: Check !armed_alert
    Main->>Handler: handle_pending_alert()
    Handler->>Status: status |= ST_ALERT
    Handler->>LED: IO_LED_ERR = 1
    Handler->>ADC: Poll for alert source<br/>iobuf_poll_alert_*()
    ADC-->>Handler: mask (which ports)
    
    Note over Handler,DAC: Emergency Shutdown
    Handler->>Handler: millivolts = 0
    Handler->>DAC: iobuf_set_voltage(mask, 0)
    DAC->>DAC: Disable LDO(s) immediately
    
    Note over Handler,Pin: Clear Alert Line
    Handler->>ADC: iobuf_clear_alert_*(mask)
    ADC->>Pin: Release ~ALERT high
    Pin->>ISR: Line goes high
    Handler->>ISR: armed_alert = true<br/>(Re-enable interrupt)
    
    Note over Main,LED: Host Polling
    Main->>Status: Read USB_REQ_STATUS
    Status-->>Main: ST_ALERT bit set
    Main->>LED: Check USB_REQ_POLL_ALERT
    LED-->>Main: Affected port mask
    LED->>Status: status &= ~ST_ALERT
    LED->>LED: IO_LED_ERR = 0
```

**Diagram: Voltage Alert Handling Flow**

The interrupt service routine `isr_IE0()` at [firmware/main.c:878-882]() is deliberately minimal: it only disables the interrupt by clearing `armed_alert` (which aliases to `EX0`). This prevents interrupt storms from the level-triggered `~ALERT` line. All actual processing occurs in `handle_pending_alert()` at [firmware/main.c:884-914](), which:

1. Sets `ST_ALERT` status bit and lights ERR LED
2. Polls ADCs to determine which ports triggered
3. **Immediately disables voltage** to those ports (safety critical)
4. Clears the `~ALERT` line (device-specific method)
5. Re-enables the interrupt (`armed_alert = true`)

The status bit is cleared when the host reads `USB_REQ_STATUS`, and the cached alert information is cleared when the host reads `USB_REQ_POLL_ALERT`. This self-clearing latch design provides fast error indication (LED lights immediately) without blocking USB control transfers with timeouts.

**Sources**: [firmware/main.c:878-914](), [firmware/main.c:328-368]()

---

## Configuration Storage

The `glasgow_config` structure at [firmware/glasgow.h:125-133]() occupies the last 64 bytes of FX2 SRAM (0x3FC0-0x3FFF) and is mirrored in EEPROM at offset 8+4:

```c
struct glasgow_config {
  uint8_t   revision;                              // +0: Hardware revision byte
  char      serial[16];                            // +1: Serial number ASCII
  uint32_t  bitstream_size;                        // +17: Size of FPGA bitstream
  char      bitstream_id[16];                      // +21: Current bitstream identifier
  uint16_t  voltage_limit[2];                      // +37: Port A/B voltage limits (mV)
  char      manufacturer[22];                      // +41: Manufacturer string override
  uint8_t   flags;                                 // +63: Configuration flags
};
```

| Offset | Field | Size | Purpose |
|--------|-------|------|---------|
| 0 | `revision` | 1 | Hardware revision (e.g., `0x33` = revC3) |
| 1 | `serial` | 16 | Serial number (16 hex digits) |
| 17 | `bitstream_size` | 4 | Size of bitstream in EEPROM (0 = none) |
| 21 | `bitstream_id` | 16 | Identifier of loaded bitstream |
| 37 | `voltage_limit` | 4 | Maximum allowed voltage per port (mV) |
| 41 | `manufacturer` | 22 | Custom manufacturer string (optional) |
| 63 | `flags` | 1 | `CONFIG_FLAG_MODIFIED_DESIGN` (0x01) |

The EEPROM layout uses three distinct load mechanisms detected by the byte at address 0:
- **0xC2**: C2 load with firmware - automatically loads config at offset 8+4
- **0xC0**: C0 load factory-programmed - requires explicit config load
- **0xFF** or other: Invalid/blank - loads safe defaults

The `bitstream_id` field is volatile (not stored in EEPROM) and is set by the host when completing a bitstream download via `USB_REQ_BITSTREAM_ID`. This allows software to verify the currently-loaded gateware matches expectations.

The `voltage_limit` fields are written back to EEPROM at [firmware/main.c:764-771]() when modified via `USB_REQ_LIMIT_VOLT`, using a 64-byte page write operation with 5ms timeout. These limits are enforced in `iobuf_set_voltage()` at [firmware/dac_ldo.c:67-68]() for all voltage set operations.

**Sources**: [firmware/glasgow.h:125-133](), [firmware/main.c:233-258](), [firmware/main.c:746-775]()

---

## Status Register and LED Control

### Status Register Bits

The 8-bit status register at [firmware/main.c:345]() provides device state to the host:

| Bit | Name | Meaning |
|-----|------|---------|
| 0 | `ST_ERROR` | Error condition occurred (self-clearing on read) |
| 1 | `ST_FPGA_RDY` | FPGA configuration complete (`CDONE` asserted) |
| 2 | `ST_ALERT` | Voltage alert triggered (self-clearing on poll) |

The `ST_ERROR` bit uses a self-clearing latch pattern: when an error occurs (e.g., I2C communication failure), `latch_status_bit(ST_ERROR)` sets the bit and lights the ERR LED. When the host reads `USB_REQ_STATUS`, `reset_status_bit(ST_ERROR)` clears the bit and turns off the LED. This provides immediate visual feedback while avoiding USB timeouts from stalled transfers.

### LED Functions

Four LEDs indicate device state:

| LED | Signal | Purpose |
|-----|--------|---------|
| **FX2** | `IO_LED_FX2` | USB enumeration status |
| **ICE** | `IO_LED_ICE` | FPGA configuration status (follows `CDONE`) |
| **ACT** | `IO_LED_ACT` | USB activity indicator |
| **ERR** | `IO_LED_ERR` | Error or alert condition |

The FX2 LED implements a "breathing" pattern at [firmware/main.c:1040-1048]() when the device lacks a USB address (`FNADDR == 0`), indicating potential power-only cable issues:
```c
switch (USBFRAMEH >> 1) {
  case 0b00: IO_LED_FX2 = 1; break;  // On
  case 0b10: IO_LED_FX2 = 0; break;  // Off
  case 0b01:
  case 0b11: IO_LED_FX2 ^= 1; break; // Toggle
}
```

The ACT LED pulses on any endpoint activity using Timer 2. Each USB transaction triggers `isr_EPn()` at [firmware/main.c:923-931](), which starts Timer 2 to turn on the LED. The timer ISR at [firmware/main.c:916-921]() turns it off after ~16ms, creating a visible pulse for brief transactions.

LED test mode (`USB_REQ_TEST_LEDS`) at [firmware/main.c:809-823]() directly controls all four LEDs from `wIndex` bits, disabling automatic control until device reset.

**Sources**: [firmware/main.c:328-368](), [firmware/main.c:916-931](), [firmware/main.c:1040-1053]()

---

## Build System and Versioning

The firmware uses libfx2 and SDCC with custom build rules defined in [firmware/Makefile:1-38]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `CODE_SIZE` | 0x3e00 (15.5 KB) | Leave room for configuration block |
| `XRAM_SIZE` | 0x01c0 (448 bytes) | External RAM below config area |
| `CONF_SIZE` | 0x0040 (64 bytes) | Reserved for `glasgow_config` at 0x3FC0 |
| `MODEL` | medium | SDCC memory model (allows > 256 byte functions) |

The Git revision is embedded in USB descriptors through a two-stage process:
1. `GIT_REV_SHORT` is computed during makefile evaluation at [firmware/Makefile:29]()
2. A temporary `.version.h` is generated and atomically moved to `version.h` only if changed
3. The revision appears in the product string: `"Glasgow Interface Explorer (git xxxxxxxx)"`

This ensures firmware can be correlated to source code when debugging issues reported by users. If building in a clean environment (e.g., for distribution), set `GIT_REV_SHORT=<commit>` explicitly to ensure reproducible builds.

The firmware defines API level `CUR_API_LEVEL = 0x04` at [firmware/glasgow.h:31](), which is encoded in the high byte of `bcdDevice`. The Python software checks this to ensure firmware-software compatibility.

**Sources**: [firmware/Makefile:1-38](), [firmware/main.c:14-18](), [firmware/main.c:271]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo GlasgowEmbedded/glasgow · page 10 Sensor and Measurement Applets · fetched 2026-11-16 -->

# Sensor and Measurement Applets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/audio/yamaha_opx/__init__.py](software/glasgow/applet/audio/yamaha_opx/__init__.py)
- [software/glasgow/applet/audio/yamaha_opx/index.html](software/glasgow/applet/audio/yamaha_opx/index.html)
- [software/glasgow/applet/control/tps6598x/__init__.py](software/glasgow/applet/control/tps6598x/__init__.py)
- [software/glasgow/applet/interface/analyzer/__init__.py](software/glasgow/applet/interface/analyzer/__init__.py)
- [software/glasgow/applet/interface/i2c_target/__init__.py](software/glasgow/applet/interface/i2c_target/__init__.py)
- [software/glasgow/applet/interface/jtag_pinout/__init__.py](software/glasgow/applet/interface/jtag_pinout/__init__.py)
- [software/glasgow/applet/internal/benchmark/__init__.py](software/glasgow/applet/internal/benchmark/__init__.py)
- [software/glasgow/applet/internal/selftest/__init__.py](software/glasgow/applet/internal/selftest/__init__.py)
- [software/glasgow/applet/memory/_24x/__init__.py](software/glasgow/applet/memory/_24x/__init__.py)
- [software/glasgow/applet/memory/prom/__init__.py](software/glasgow/applet/memory/prom/__init__.py)
- [software/glasgow/applet/program/m16c/__init__.py](software/glasgow/applet/program/m16c/__init__.py)
- [software/glasgow/applet/program/stusb4500_nvm/__init__.py](software/glasgow/applet/program/stusb4500_nvm/__init__.py)
- [software/glasgow/applet/sensor/bmx280/__init__.py](software/glasgow/applet/sensor/bmx280/__init__.py)
- [software/glasgow/applet/sensor/ina260/__init__.py](software/glasgow/applet/sensor/ina260/__init__.py)
- [software/glasgow/applet/sensor/scd30/__init__.py](software/glasgow/applet/sensor/scd30/__init__.py)
- [software/glasgow/applet/sensor/sen5x/__init__.py](software/glasgow/applet/sensor/sen5x/__init__.py)
- [software/glasgow/database/jedec.py](software/glasgow/database/jedec.py)
- [software/glasgow/protocol/bsdl.py](software/glasgow/protocol/bsdl.py)

</details>



## Purpose and Scope

This page documents Glasgow's sensor and measurement applets, which enable reading environmental conditions and electrical parameters from external sensor devices. These applets communicate with sensor ICs over I²C to acquire measurements such as temperature, pressure, humidity, CO₂ concentration, air quality (particulate matter, VOC, NOx), and electrical power parameters (voltage, current, power).

For programming and memory operations, see [Memory Device Applets](#7). For general interface protocols, see [Interface Applets](#6).

---

## Overview

Sensor applets follow a consistent architecture pattern built on the I²C controller interface. Each applet consists of:

1. **Device-specific interface class** - Handles register access, data parsing, and CRC verification
2. **Measurement data structures** - Type-safe containers for sensor readings
3. **Applet class** - Integrates with Glasgow framework and provides CLI operations
4. **Data logging support** - Real-time streaming to CSV/JSON via `DataLogger`

```mermaid
graph TB
    subgraph "User Layer"
        CLI["glasgow CLI<br/>sensor-* commands"]
    end
    
    subgraph "Applet Layer"
        SCD30["SensorSCD30Applet"]
        BMx280["SensorBMx280Applet"]
        SEN5x["SensorSEN5xApplet"]
        INA260["SensorINA260Applet"]
    end
    
    subgraph "Interface Layer"
        SCD30Iface["SCD30I2CInterface"]
        BMx280Iface["BMx280Interface"]
        SEN5xIface["SEN5xI2CInterface"]
        INA260Iface["INA260I2CInterface"]
    end
    
    subgraph "Protocol Layer"
        I2CController["I2CControllerInterface"]
        DataLogger["DataLogger"]
    end
    
    subgraph "Hardware Layer"
        I2CGateware["I2C Gateware<br/>SCL/SDA"]
    end
    
    CLI --> SCD30
    CLI --> BMx280
    CLI --> SEN5x
    CLI --> INA260
    
    SCD30 --> SCD30Iface
    BMx280 --> BMx280Iface
    SEN5x --> SEN5xIface
    INA260 --> INA260Iface
    
    SCD30Iface --> I2CController
    BMx280Iface --> I2CController
    SEN5xIface --> I2CController
    INA260Iface --> I2CController
    
    SCD30 --> DataLogger
    BMx280 --> DataLogger
    SEN5x --> DataLogger
    INA260 --> DataLogger
    
    I2CController --> I2CGateware
    
    style I2CController fill:#ffe1e1
    style DataLogger fill:#e1ffe1
```

**Diagram: Sensor Applet Architecture**

Sources: [software/glasgow/applet/sensor/scd30/__init__.py:1-321](), [software/glasgow/applet/sensor/bmx280/__init__.py:1-424](), [software/glasgow/applet/sensor/sen5x/__init__.py:1-210](), [software/glasgow/applet/sensor/ina260/__init__.py:1-150]()

---

## Environmental Sensor Applets

### SCD30 - CO₂, Humidity, and Temperature

The `SensorSCD30Applet` interfaces with Sensirion SCD30 NDIR CO₂ sensors to measure carbon dioxide concentration, relative humidity, and temperature.

#### Interface Class: `SCD30I2CInterface`

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `firmware_version()` | - | `tuple[int, int]` | Read firmware major/minor version |
| `start_measurement()` | `pressure_mbar: int \| None` | - | Begin continuous measurement with optional pressure compensation |
| `stop_measurement()` | - | - | Stop continuous measurement |
| `is_data_ready()` | - | `bool` | Check if new measurement is available |
| `read_measurement()` | - | `SCD30Measurement` | Read CO₂ (ppm), temperature (°C), humidity (%) |
| `set_measurement_interval()` | `interval_s: int` | - | Set measurement interval (2-1800 seconds) |
| `set_auto_self_calibration()` | `enabled: bool` | - | Enable/disable automatic baseline correction |
| `set_forced_calibration()` | `co2_ppm: int` | - | Force calibration to known CO₂ level (400-2000 ppm) |
| `set_temperature_offset()` | `temp_degC: float` | - | Set temperature offset for self-heating compensation |
| `set_altitude_compensation()` | `altitude_m: int` | - | Set altitude for pressure compensation |

**Measurement Data Structure:**

```python
@dataclass
class SCD30Measurement:
    co2_ppm: float      # CO₂ concentration in parts per million
    temp_degC: float    # Temperature in degrees Celsius
    rh_pct: float       # Relative humidity in percent
```

#### Protocol Details

The SCD30 uses I²C at address `0x61` with a maximum clock rate of 50 kHz (recommended) to 100 kHz. All multi-byte values are big-endian. Data integrity is protected by CRC-8 (polynomial 0x31, initial value 0xFF) on each 16-bit word.

```mermaid
sequenceDiagram
    participant Host as SCD30I2CInterface
    participant I2C as I²C Bus
    participant SCD30 as SCD30 Sensor
    
    Host->>I2C: Write [0x0010] (START_MEASURE)
    I2C->>SCD30: Command + Args
    
    loop Every measurement_interval
        Host->>I2C: Write [0x0202] (DATA_READY)
        I2C->>SCD30: Query
        SCD30->>I2C: [ready_flag]
        I2C->>Host: ready=True/False
        
        alt Data Ready
            Host->>I2C: Write [0x0300] (READ_MEASURE)
            I2C->>SCD30: Command
            SCD30->>I2C: [data[0:2], crc, data[2:4], crc, ...]
            I2C->>Host: 18 bytes (6 words with CRC)
            Host->>Host: Verify CRC, unpack floats
        end
    end
```

**Diagram: SCD30 Measurement Flow**

#### CLI Operations

| Operation | Description | Example |
|-----------|-------------|---------|
| `calibrate` | View/modify calibration parameters | `glasgow run sensor-scd30 calibrate --auto-calibration` |
| `start` | Begin measurements | `glasgow run sensor-scd30 start 1013` |
| `stop` | Stop measurements | `glasgow run sensor-scd30 stop` |
| `measure` | Read one sample | `glasgow run sensor-scd30 measure` |
| `log` | Continuous logging to file | `glasgow run sensor-scd30 log --csv data.csv` |

Sources: [software/glasgow/applet/sensor/scd30/__init__.py:47-321]()

---

### BMx280 - Pressure, Temperature, and Humidity

The `SensorBMx280Applet` supports Bosch BMP280 (pressure/temperature) and BME280 (adds humidity) environmental sensors with configurable oversampling and filtering.

#### Interface Class: `BMx280Interface`

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `identify()` | - | `"BMP280" \| "BME280"` | Read chip ID and determine model |
| `reset()` | - | - | Soft reset the sensor |
| `configure()` | Multiple options | - | Set oversampling, IIR filter, standby time |
| `measure_once()` | - | `BMx280Measurement` | Force single measurement |
| `read_measurement()` | - | `BMx280Measurement` | Read from sensor (must be in normal mode) |

**Configuration Parameters:**

| Parameter | Type | Values | Description |
|-----------|------|--------|-------------|
| `mode` | `str` | `"sleep"`, `"force"`, `"normal"` | Operating mode |
| `osrs_temp` | `int` | `0, 1, 2, 4, 8, 16` | Temperature oversampling (0=skip) |
| `osrs_press` | `int` | `0, 1, 2, 4, 8, 16` | Pressure oversampling (0=skip) |
| `osrs_hum` | `int` | `0, 1, 2, 4, 8, 16` | Humidity oversampling (0=skip, BME280 only) |
| `filter` | `int` | `0, 2, 4, 8, 16` | IIR filter coefficient (0=off) |
| `t_standby` | `float` | `0.5ms` to `4s` | Standby time in normal mode |

**Measurement Data Structure:**

```python
@dataclass
class BMx280Measurement:
    press_pa: float      # Pressure in pascals
    temp_degC: float     # Temperature in degrees Celsius
    hum_pct: float | None  # Humidity in percent (BME280 only)
```

#### Compensation Algorithm

The BMx280 sensors store calibration parameters in non-volatile memory that must be read once and applied to raw ADC values. The compensation formulas use integer arithmetic for efficiency:

1. **Temperature compensation** produces `t_fine`, an intermediate value used by pressure and humidity
2. **Pressure compensation** requires `t_fine` from temperature
3. **Humidity compensation** (BME280 only) also requires `t_fine`

The interface handles all compensation internally, returning calibrated SI units.

```mermaid
graph LR
    subgraph "Sensor Registers"
        CAL["Calibration Data<br/>T1-T3, P1-P9, H1-H6"]
        RAW["Raw ADC Values<br/>press_adc, temp_adc, hum_adc"]
    end
    
    subgraph "Compensation Pipeline"
        TEMP["Temperature<br/>Compensation<br/>→ t_fine, temp_degC"]
        PRESS["Pressure<br/>Compensation<br/>→ press_pa"]
        HUM["Humidity<br/>Compensation<br/>→ hum_pct"]
    end
    
    CAL --> TEMP
    CAL --> PRESS
    CAL --> HUM
    RAW --> TEMP
    RAW --> PRESS
    RAW --> HUM
    
    TEMP -->|t_fine| PRESS
    TEMP -->|t_fine| HUM
```

**Diagram: BMx280 Compensation Pipeline**

Sources: [software/glasgow/applet/sensor/bmx280/__init__.py:155-424]()

---

### SEN5x - Multi-Parameter Air Quality Sensor

The `SensorSEN5xApplet` interfaces with Sensirion SEN5x all-in-one environmental nodes measuring particulate matter (PM1.0, PM2.5, PM4.0, PM10), VOC index, NOx index, humidity, and temperature.

#### Interface Class: `SEN5xI2CInterface`

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `product_name()` | - | `str` | Read product name (e.g., "SEN54", "SEN55") |
| `serial_number()` | - | `str` | Read unique serial number |
| `firmware_version()` | - | `int` | Read firmware version number |
| `start_measurement()` | - | - | Begin continuous measurement |
| `stop_measurement()` | - | - | Stop continuous measurement |
| `is_data_ready()` | - | `bool` | Check if new measurement is available |
| `read_measurement()` | - | `SEN5xMeasurement` | Read all sensor values |

**Measurement Data Structure:**

```python
@dataclass
class SEN5xMeasurement:
    pm1_0: float       # PM1.0 in µg/m³
    pm2_5: float       # PM2.5 in µg/m³
    pm4_0: float       # PM4.0 in µg/m³
    pm10: float        # PM10 in µg/m³
    rh_pct: float      # Relative humidity in %
    temp_degC: float   # Temperature in °C
    voc_index: float   # VOC index (1-500, 100=typical)
    nox_index: float   # NOx index (1-500, 100=typical)
```

#### Protocol Details

The SEN5x uses I²C at address `0x69` with CRC-8 verification identical to SCD30. Commands require a 20ms delay before reading results. Measurements are provided as scaled integers that the interface converts to floating-point SI units.

| Measurement | Raw Type | Scale Factor | Final Unit |
|-------------|----------|--------------|------------|
| PM values | `uint16` | ÷10 | µg/m³ |
| Humidity | `int16` | ÷100 | % |
| Temperature | `int16` | ÷200 | °C |
| VOC/NOx Index | `int16` | ÷10 | index value |

Sources: [software/glasgow/applet/sensor/sen5x/__init__.py:49-210]()

---

## Power Measurement Applet

### INA260 - Precision Power Monitor

The `SensorINA260Applet` interfaces with Texas Instruments INA260 current/power monitors, which integrate a shunt resistor to measure voltage, current, and power with high accuracy.

#### Interface Class: `INA260I2CInterface`

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `identify()` | - | - | Verify vendor ID (0x5449) and product ID (0x2270) |
| `get_voltage()` | - | `float` | Read bus voltage in volts |
| `get_current()` | - | `float` | Read current in amperes (can be negative) |
| `get_power()` | - | `float` | Read power in watts |

**Register Map:**

| Register | Address | Type | Resolution | Range |
|----------|---------|------|------------|-------|
| `REG_VOLTAGE` | `0x02` | `uint16` | 1.25 mV/LSB | 0-40.96 V |
| `REG_CURRENT` | `0x01` | `int16` | 1.25 mA/LSB | ±20.48 A |
| `REG_POWER` | `0x03` | `uint16` | 10 mW/LSB | 0-419.4 W |

#### Hardware Considerations

The INA260 includes an internal 2 mΩ shunt resistor and measures both bus voltage and voltage across the shunt. Current is derived from shunt voltage, and power is calculated as V×I by the device. The I²C address is configurable via A0/A1 pins (default `0x40`, range `0x40-0x4F`).

```mermaid
graph LR
    VIN["V+ Input"]
    INA260["INA260<br/>Internal 2mΩ Shunt"]
    VOUT["V+ Output<br/>(to load)"]
    I2C["I²C Interface<br/>SCL/SDA"]
    
    VIN --> INA260
    INA260 --> VOUT
    INA260 --> I2C
    
    INA260 -.->|Measures| VBUS["Bus Voltage"]
    INA260 -.->|Measures| VSHUNT["Shunt Voltage"]
    INA260 -.->|Calculates| CURRENT["Current = V_shunt / 2mΩ"]
    INA260 -.->|Calculates| POWER["Power = V_bus × I"]
```

**Diagram: INA260 Measurement Topology**

Sources: [software/glasgow/applet/sensor/ina260/__init__.py:1-150]()

---

## Data Logging

All sensor applets integrate with the `DataLogger` utility to support continuous measurement streaming to CSV or JSON files with automatic error handling and timestamp generation.

### DataLogger Integration Pattern

```python
# From sensor applet run() method:
data_logger = await DataLogger(self.logger, args, 
    field_names=dict(co2="CO₂(ppm)", t="T(°C)", rh="RH(%)"))

while True:
    try:
        sample = await sensor_iface.read_measurement()
        fields = dict(co2=sample.co2_ppm, t=sample.temp_degC, rh=sample.rh_pct)
        await data_logger.report_data(fields)
    except SensorError as error:
        await data_logger.report_error(str(error), exception=error)
```

### Common CLI Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--csv FILE` | File path | Write CSV format with header row |
| `--json FILE` | File path | Write JSON format (one object per line) |
| `--timestamp` | Flag | Include timestamp column (ISO 8601 format) |
| `--interval SECONDS` | Float | Override default measurement interval |

**Example CSV Output (SCD30):**

```
timestamp,CO₂(ppm),T(°C),RH(%)
2024-01-15T10:30:00.123Z,412.5,22.3,45.2
2024-01-15T10:30:02.456Z,413.1,22.4,45.1
```

Sources: [software/glasgow/applet/sensor/scd30/__init__.py:295-316](), [software/glasgow/applet/sensor/bmx280/__init__.py:401-424](), [software/glasgow/applet/sensor/sen5x/__init__.py:183-210]()

---

## I²C Interface Details

All sensor applets use `I2CControllerInterface` from [Interface Applets](#6.2) as their communication layer. Key configuration parameters:

| Parameter | Typical Value | Notes |
|-----------|---------------|-------|
| Clock Frequency | 50-400 kHz | SCD30 requires ≤100 kHz, others support 400 kHz |
| Clock Stretching | Supported | Required by SCD30, optional for others |
| Pull-ups | External required | Typically 4.7kΩ to 10kΩ |
| Voltage Level | 1.8V - 5V | Configure via `--voltage` argument |

### Sensor I²C Addresses

| Sensor | Default Address | Configurable | Address Range |
|--------|----------------|--------------|---------------|
| SCD30 | `0x61` | No | Fixed |
| BMP280 | `0x76` or `0x77` | Via SDO pin | 2 options |
| BME280 | `0x76` or `0x77` | Via SDO pin | 2 options |
| SEN5x | `0x69` | No | Fixed |
| INA260 | `0x40` | Via A0/A1 pins | `0x40-0x4F` (16 options) |

Sources: [software/glasgow/applet/sensor/scd30/__init__.py:47-51](), [software/glasgow/applet/sensor/ina260/__init__.py:11-36]()

---

## Error Handling

Each sensor applet defines a specific exception class derived from `GlasgowAppletError`:

| Exception Class | Raised By | Common Causes |
|----------------|-----------|---------------|
| `SCD30Error` | `SCD30I2CInterface` | CRC failure, timeout, invalid command |
| `BMx280Error` | `BMx280Interface` | Wrong chip ID, I²C NACK |
| `SEN5xError` | `SEN5xI2CInterface` | CRC failure, invalid product |
| `INA260Error` | `INA260I2CInterface` | Wrong vendor/product ID, I²C NACK |

### CRC Verification

SCD30 and SEN5x use CRC-8 with polynomial 0x31 (NRSC-5), initial value 0xFF, no final XOR. The verification is automatic in the interface classes:

```python
# From SCD30I2CInterface._read_raw():
for index, (chunk, crc) in enumerate(struct.iter_unpack(">2sB", crc_data)):
    if self._crc(chunk) != crc:
        raise SCD30Error(f"CRC failed on word {index}")
```

Sources: [software/glasgow/applet/sensor/scd30/__init__.py:59-71](), [software/glasgow/applet/sensor/sen5x/__init__.py:61-76]()

---

## Typical Usage Workflows

### Environmental Monitoring Station

```bash
# Configure CO₂ sensor with altitude compensation
glasgow run sensor-scd30 calibrate --altitude-compensation 100

# Start measurement with ambient pressure compensation (1013 mbar)
glasgow run sensor-scd30 start 1013

# Log data continuously
glasgow run sensor-scd30 log --csv environment.csv --timestamp
```

### Power Supply Characterization

```bash
# Monitor power consumption in real-time
glasgow run sensor-ina260 log --csv power.csv --timestamp

# Output columns: timestamp, voltage(V), current(A), power(W)
```

### Air Quality Monitoring

```bash
# Start SEN5x measurement
glasgow run sensor-sen5x start

# Log all parameters (PM, VOC, NOx, RH, T)
glasgow run sensor-sen5x log --json airquality.json
```

Sources: [software/glasgow/applet/sensor/scd30/__init__.py:253-316](), [software/glasgow/applet/sensor/ina260/__init__.py:102-150](), [software/glasgow/applet/sensor/sen5x/__init__.py:161-210]()

---


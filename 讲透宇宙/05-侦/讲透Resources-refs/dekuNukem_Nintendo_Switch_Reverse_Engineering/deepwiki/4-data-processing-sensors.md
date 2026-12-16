<!-- source: DeepWiki mcp.deepwiki.com · repo dekuNukem/Nintendo_Switch_Reverse_Engineering · page 4 Data Processing & Sensors · fetched 2026-11-16 -->

# Data Processing & Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datasheets/LSM6DS3_application_info.pdf](datasheets/LSM6DS3_application_info.pdf)
- [imu_sensor_notes.md](imu_sensor_notes.md)
- [push.sh](push.sh)

</details>



This page provides an overview of how the Nintendo Switch Joy-Con processes data from various sensors and input mechanisms. It covers the hardware components involved in data collection, how raw data is processed, calibrated, and transmitted to the Nintendo Switch console.

For detailed information on specific components, see the following pages:
- For IMU sensor details, see [IMU Sensor](#4.1)
- For rumble functionality, see [Rumble Data Processing](#4.2)
- For button and joystick processing, see [Button & Input Processing](#4.3)
- For communication protocols that transport this data, see [Communication Protocols](#3)

## Sensor Hardware Overview

The Joy-Con controllers contain several sensors that gather data about the controller's state and movement:

1. **LSM6DS3 6-axis MEMS** - Accelerometer and gyroscope sensor
2. **Buttons** - Arranged in a keypad configuration
3. **Joystick** - Analog stick with digital press capability
4. **IR Camera & NFC** - In the right Joy-Con (handled by a separate MCU)
5. **HD Rumble Motor** - For haptic feedback (receives rather than generates data)

```mermaid
graph TD
    subgraph "Joy-Con Hardware Sensors"
        LSM6DS3["LSM6DS3 IMU Sensor"]
        Buttons["Button Keypad Matrix"]
        Joystick["Analog Joystick"]
        IRNFC["IR Camera & NFC (Right Joy-Con)"]
        HDRumble["HD Rumble Motor"]
    end
    
    subgraph "Data Processing"
        BCM20734["BCM20734 Microcontroller"]
        IMUProc["IMU Data Processing"]
        ButtonProc["Button State Processing"]
        JoystickProc["Joystick Processing"]
        SensorData["Processed Sensor Data"]
    end
    
    subgraph "Data Transmission"
        BT["Bluetooth HID"]
        Rail["Rail Connection"]
        InputReports["Input Reports"]
    end
    
    LSM6DS3 -->|"Raw Accel/Gyro Data"| IMUProc
    Buttons -->|"Matrix State"| ButtonProc
    Joystick -->|"Analog X/Y Values"| JoystickProc
    
    IMUProc --> BCM20734
    ButtonProc --> BCM20734
    JoystickProc --> BCM20734
    
    BCM20734 --> SensorData
    SensorData --> InputReports
    InputReports --> BT
    InputReports --> Rail
    
    BT -->|"Wireless"| Console["Nintendo Switch Console"]
    Rail -->|"Physical"| Console
```

Sources: [README.md:33-37](), [README.md:180-197]()

## IMU Sensor Configuration

The Joy-Con uses the LSM6DS3 inertial measurement unit (IMU) which provides both accelerometer and gyroscope functionality. Upon connection, the microcontroller initializes the MEMS chip with specific parameters:

| Component      | Configuration                                     |
|----------------|--------------------------------------------------|
| Accelerometer  | ODR 1.66KHz, full-scale ±8g                      |
| Gyroscope      | ODR 208Hz, full-scale 2000dps                    |
| Filters        | AA filter at 100Hz, low-pass and slope filters enabled |

The Joy-Con polls the IMU every 1.35ms (740Hz) for accelerometer and gyroscope data across all axes, collecting 12 bytes (6 axes, 2 bytes per axis) in each poll.

```mermaid
flowchart LR
    subgraph "IMU Initialization"
        Init["BCM20734 MCU"]
        Reset["Software Reset"]
        AccelConfig["Configure Accelerometer\n1.66KHz ODR, ±8g"]
        GyroConfig["Configure Gyroscope\n208Hz ODR, 2000dps"]
        FilterConfig["Configure Filters\n100Hz AA, Low-pass enabled"]
    end
    
    subgraph "Data Collection"
        Poll["Poll Every 1.35ms (740Hz)"]
        Raw["Raw IMU Data\n12 bytes total"]
        Accel["Accelerometer\n3 axes × 2 bytes"]
        Gyro["Gyroscope\n3 axes × 2 bytes"]
    end
    
    Init --> Reset
    Reset --> AccelConfig
    Reset --> GyroConfig
    Reset --> FilterConfig
    
    AccelConfig --> Poll
    GyroConfig --> Poll
    FilterConfig --> Poll
    
    Poll --> Raw
    Raw --> Accel
    Raw --> Gyro
```

Sources: [README.md:41-53](), [imu_sensor_notes.md:1-17]()

## IMU Axes Definition

Due to the physical placement of the IMU chip, the axes are defined differently for the left and right Joy-Con. The following diagram illustrates the axes definition for both controllers:

```mermaid
graph TD
    subgraph "Left Joy-Con Axes"
        L_AccX["Accelerometer X"]
        L_AccY["Accelerometer Y"]
        L_AccZ["Accelerometer Z"]
        L_GyroX["Gyroscope X"]
        L_GyroY["Gyroscope Y"]
        L_GyroZ["Gyroscope Z"]
    end
    
    subgraph "Right Joy-Con Axes"
        R_AccX["Accelerometer X"]
        R_AccY["Accelerometer Y (Reversed)"]
        R_AccZ["Accelerometer Z"]
        R_GyroX["Gyroscope X"]
        R_GyroY["Gyroscope Y (Reversed)"]
        R_GyroZ["Gyroscope Z"]
    end
    
    Note["Note: The Y axis is reversed\nbetween left and right Joy-Con"]
```

Sources: [imu_sensor_notes.md:19-25]()

## IMU Data Processing

### Raw to Meaningful Values Conversion

The Joy-Con internally processes raw IMU data to convert it into meaningful physical values:

#### Accelerometer (Acceleration in G)

For the default ±8000 mG range:
```
acc_vector_component = acc_raw_component * 0.000244f
```

#### Gyroscope (Rotation in Degrees/s)

For the default ±2000 dps range:
```
gyro_vector_component = gyro_raw_component * 0.070f
```

For rotation in revolutions/s:
```
gyro_revolutions = gyro_raw_component * 0.0001944f
```

Sources: [imu_sensor_notes.md:29-84]()

### Calibration Process

The Joy-Con uses factory calibration values stored in SPI flash memory to improve sensor accuracy. The calibration process involves:

1. **Origin offsets** - Compensating for the neutral position when the Joy-Con is held horizontally
2. **Sensitivity coefficients** - Adjusting for the specific sensitivity of the individual sensor

```mermaid
flowchart TD
    Raw["Raw Sensor Data"]
    SPI["SPI Flash Memory"]
    CalValues["Calibration Values"]
    
    subgraph "Accelerometer Calibration"
        AccOrigin["cal_acc_origin\n(Zero Position)"]
        AccHorizOffset["cal_acc_horizontal_offset\n(Flat Surface Correction)"]
        AccCoeff["cal_acc_coeff\n(Sensitivity Adjustment)"]
    end
    
    subgraph "Gyroscope Calibration"
        GyroOffset["cal_gyro_offset\n(Zero Position)"]
        GyroCoeff["cal_gyro_coeff\n(Sensitivity Adjustment)"]
    end
    
    SPI --> CalValues
    CalValues --> AccOrigin
    CalValues --> AccHorizOffset
    CalValues --> AccCoeff
    CalValues --> GyroOffset
    CalValues --> GyroCoeff
    
    Raw --> Apply["Apply Calibration"]
    AccOrigin --> Apply
    AccHorizOffset --> Apply
    AccCoeff --> Apply
    GyroOffset --> Apply
    GyroCoeff --> Apply
    
    Apply --> Calibrated["Calibrated Sensor Data"]
```

Sources: [imu_sensor_notes.md:85-146]()

### Noise Cancellation

The Joy-Con applies noise cancellation based on the sensor's sensitivity configuration. The following table shows the noise level ranges for different configurations:

| Accelerometer Sensitivity | Noise Level Range |
|---------------------------|-------------------|
| ±2G                       | 2050              |
| ±4G                       | 410               |
| ±8G (default)             | 205               |
| ±16G                      | Not specified     |

| Gyroscope Sensitivity     | Noise Level Range |
|---------------------------|-------------------|
| ±250dps                   | 590               |
| ±500dps                   | 295               |
| ±1000dps                  | 147               |
| ±2000dps (default)        | 75                |

Sources: [imu_sensor_notes.md:147-169]()

## Button and Input Processing

### Button Matrix Configuration

The Joy-Con uses a keypad matrix configuration for reading buttons, where buttons are arranged in rows and columns. This differs from the traditional "one side pulled-up other side to ground" approach typically used in game controllers. The BCM20734 microcontroller has a built-in keypad scanner that runs at 128KHz to read the button states.

The only button that's not part of the keypad matrix is the joystick button, which is activated by pulling it down to ground.

Button states are represented as bits in a 16-bit value within the input report:

```mermaid
graph TD
    subgraph "Button Bit Mapping"
        Byte16["Byte 16 (Lower Byte)"]
        Byte17["Byte 17 (Upper Byte)"]
        
        B16b0["Bit 0: Y/Down"]
        B16b1["Bit 1: X/Up"]
        B16b2["Bit 2: B/Left"]
        B16b3["Bit 3: A/Right"]
        B16b4["Bit 4: SR"]
        B16b5["Bit 5: SL"]
        B16b6["Bit 6: R/ZR"]
        B16b7["Bit 7: ZL/ZR"]
        
        B17b0["Bit 0: Minus/Plus"]
        B17b1["Bit 1: Stick Button"]
        B17b2["Bit 2: Home/Capture"]
        B17b3["Bit 3: Not Used"]
        B17b4["Bit 4: Not Used"]
        B17b5["Bit 5: Not Used"]
        B17b6["Bit 6: Not Used"]
        B17b7["Bit 7: Not Used"]
        
        Byte16 --> B16b0
        Byte16 --> B16b1
        Byte16 --> B16b2
        Byte16 --> B16b3
        Byte16 --> B16b4
        Byte16 --> B16b5
        Byte16 --> B16b6
        Byte16 --> B16b7
        
        Byte17 --> B17b0
        Byte17 --> B17b1
        Byte17 --> B17b2
        Byte17 --> B17b3
        Byte17 --> B17b4
        Byte17 --> B17b5
        Byte17 --> B17b6
        Byte17 --> B17b7
    end
```

Sources: [README.md:25-27](), [README.md:188-197]()

### Joystick Processing

Joystick values are represented as raw 8-bit ADC data in the input report. Byte 19 represents the X-axis and byte 20 represents the Y-axis. Interestingly, the X nibble is reversed, meaning a value of `0xF7` should actually be interpreted as `0x7F` (127, which is the neutral position). The Y value is represented directly, with `0x81` (129) being the neutral position.

Sources: [README.md:195-197]()

## Data Transmission

The Joy-Con transmits processed sensor data to the Nintendo Switch console either through Bluetooth (wireless connection) or through the physical rail connection.

### Input Report Structure

When using standard input mode (0x30), the data is structured as follows:

```mermaid
graph TD
    subgraph "Input Report Structure (0x30 Mode)"
        Header["Header (13 bytes)"]
        InputData["Input Data (3 bytes)"]
        
        IMU1["IMU Sample 1 (12 bytes)\nTime: t"]
        IMU2["IMU Sample 2 (12 bytes)\nTime: t+5ms"]
        IMU3["IMU Sample 3 (12 bytes)\nTime: t+10ms"]
    end
    
    Header --> InputData
    Header --> IMU1
    Header --> IMU2
    Header --> IMU3
    
    subgraph "IMU Sample Structure"
        AccelX["Accelerometer X (2 bytes)"]
        AccelY["Accelerometer Y (2 bytes)"]
        AccelZ["Accelerometer Z (2 bytes)"]
        GyroX["Gyroscope X (2 bytes)"]
        GyroY["Gyroscope Y (2 bytes)"]
        GyroZ["Gyroscope Z (2 bytes)"]
    end
```

The Joy-Con reports contain three separate IMU samples, each taken 5ms apart. This allows for higher precision motion tracking (5ms precision) despite the standard 15ms reporting interval for controller updates.

Sources: [imu_sensor_notes.md:1-17]()

### Update Frequency

The Joy-Con provides updates at different rates depending on the connection type and data being reported:

1. **IMU polling rate**: 740Hz (every 1.35ms)
2. **Controller status update** (when connected via rail): 66.6Hz (every 15ms)
3. **Input report rate** (wireless): 66.6Hz (every 15ms)

This design illustrates how the Joy-Con is processing data internally at a much higher rate than it's reporting to the console, potentially performing averaging or other processing on the data before transmission.

Sources: [README.md:41-53](), [README.md:141-148]()

## Data Storage

The Joy-Con stores calibration data and other configuration in its SPI flash memory. This includes:

1. Factory calibration for accelerometer and gyroscope
2. User calibration data
3. Color information
4. Serial number
5. Other configuration parameters

This stored data is critical for accurately processing the raw sensor inputs into meaningful values that can be used by games and applications.

Sources: [README.md:31-37](), [imu_sensor_notes.md:85-146]()

---


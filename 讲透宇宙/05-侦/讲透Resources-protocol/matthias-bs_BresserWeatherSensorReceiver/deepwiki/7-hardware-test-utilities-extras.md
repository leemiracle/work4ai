<!-- source: DeepWiki mcp.deepwiki.com · repo matthias-bs/BresserWeatherSensorReceiver · page 7 Hardware Test Utilities (extras/) · fetched 2026-11-16 -->

# Hardware Test Utilities (extras/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extras/hw_test/docs/flowcharts/data_storage.txt](extras/hw_test/docs/flowcharts/data_storage.txt)
- [extras/hw_test/docs/flowcharts/reception+filtering.txt](extras/hw_test/docs/flowcharts/reception+filtering.txt)
- [extras/hw_test/find_transmitter/find_transmitter.ino](extras/hw_test/find_transmitter/find_transmitter.ino)
- [extras/hw_test/lightning/lightning_tester/README.md](extras/hw_test/lightning/lightning_tester/README.md)
- [extras/hw_test/lightning/lightning_tester/lightning_tester+bresser_lightning_sensor.mp4](extras/hw_test/lightning/lightning_tester/lightning_tester+bresser_lightning_sensor.mp4)
- [extras/hw_test/pm/Python-Sensirion-SPS30/LICENSE](extras/hw_test/pm/Python-Sensirion-SPS30/LICENSE)
- [extras/hw_test/pm/Python-Sensirion-SPS30/README.md](extras/hw_test/pm/Python-Sensirion-SPS30/README.md)
- [extras/hw_test/pm/Python-Sensirion-SPS30/log_monitor.py](extras/hw_test/pm/Python-Sensirion-SPS30/log_monitor.py)
- [extras/hw_test/pm/Python-Sensirion-SPS30/sps30.py](extras/hw_test/pm/Python-Sensirion-SPS30/sps30.py)

</details>



The `extras/` directory contains specialized utilities and documentation for validating hardware components, locating physical sensors, and verifying the library's internal data processing logic. These tools bridge the gap between raw hardware signals and the high-level library implementation.

## RF Transmitter Locator (`find_transmitter`)

The `find_transmitter.ino` sketch is designed for the TTGO LoRa32-OLED board equipped with a directional antenna. It assists in the physical location of a Bresser sensor by correlating the radio signal strength (RSSI) with a compass heading.

### Implementation Details
The sketch integrates the `WeatherSensor` class with an `Adafruit_LSM303DLH_Mag` electronic compass. It operates by clearing sensor slots and attempting a non-blocking reception in each loop iteration.

*   **Heading Calculation**: Uses `atan2(event.magnetic.y, event.magnetic.x)` from the LSM303DLH sensor to compute a 0-360° heading [extras/hw_test/find_transmitter/find_transmitter.ino:116-121]().
*   **Data Acquisition**: Calls `ws.getMessage()` to retrieve the latest packet [extras/hw_test/find_transmitter/find_transmitter.ino:131]().
*   **User Interface**: Displays the sensor ID, type, battery status, current heading, and RSSI on the built-in SSD1306 OLED [extras/hw_test/find_transmitter/find_transmitter.ino:150-163]().

### Hardware Mapping
| Code Entity | Physical Component | Role |
| :--- | :--- | :--- |
| `ws` (`WeatherSensor`) | CC1101/SX1276 | Radio reception and RSSI measurement |
| `mag` (`Adafruit_LSM303DLH_Mag_Unified`) | LSM303DLH Module | Electronic compass (I2C) |
| `display` (`Adafruit_SSD1306`) | SSD1306 OLED | Real-time telemetry display |

**Sources:** [extras/hw_test/find_transmitter/find_transmitter.ino:62-82](), [extras/hw_test/find_transmitter/find_transmitter.ino:107-166]()

---

## Lightning Sensor Validation

The library provides tools to validate the lightning sensor decoder without waiting for natural lightning events. This is achieved through a hardware emulator that mimics the electrical signature of a lightning strike detected by an AS3935 chip.

### Lightning Tester Components
1.  **Hardware Emulator**: Based on the Michael Gasperi AS3935 Workbook circuit, adapted for the ATtiny841 (e.g., Wattuino Nanite 841) [extras/hw_test/lightning/lightning_tester/README.md:3-4]().
2.  **Circuit Hints**: Recommends using a BC547 or 2N2222 transistor and a Fastron 77A 330µH inductor to generate the required pulse [extras/hw_test/lightning/lightning_tester/README.md:6-8]().
3.  **Visual Validation**: A video file (`lightning_tester+bresser_lightning_sensor.mp4`) demonstrates the emulator triggering a Bresser lightning sensor, which is then successfully decoded by the library [extras/hw_test/lightning/lightning_tester/lightning_tester+bresser_lightning_sensor.mp4:1]().

**Sources:** [extras/hw_test/lightning/lightning_tester/README.md:1-9]()

---

## PM Sensor Hardware Validation (`Python-Sensirion-SPS30`)

To validate the Bresser Air Quality (PM2.5/PM10) sensor, the project includes Python scripts to monitor the Sensirion SPS30 sensor used internally by the Bresser hardware.

### Implementation: `log_monitor.py`
This script performs passive monitoring of the SPS30 UART TX output. Its primary goal is to provide a "ground truth" for the actual particulate matter concentrations, allowing developers to identify where this data is stored in the 868 MHz FSK radio payload [extras/hw_test/pm/Python-Sensirion-SPS30/log_monitor.py:34-38]().

*   **`SPS30` Class**: Handles SHDLC framing and byte-stuffing reversal for communication with the sensor [extras/hw_test/pm/Python-Sensirion-SPS30/sps30.py:38-114]().
*   **`monitor_values()`**: Interprets the SHDLC frame (Command ID `0x03`) and unpacks the payload into floating-point values for PM1, PM2.5, PM4, and PM10 [extras/hw_test/pm/Python-Sensirion-SPS30/sps30.py:50-60]().
*   **Averaging**: The script averages blocks of sensor data separated by transmission gaps to improve accuracy [extras/hw_test/pm/Python-Sensirion-SPS30/log_monitor.py:77-93]().

**Sources:** [extras/hw_test/pm/Python-Sensirion-SPS30/log_monitor.py:41-114](), [extras/hw_test/pm/Python-Sensirion-SPS30/sps30.py:38-60]()

---

## Logic and Data Flow Diagrams

The following diagrams illustrate the internal logic of the library's reception and storage subsystems as documented in the `extras/` directory.

### Sensor Reception and Filtering
This flowchart describes the logic used during a reception cycle, specifically how the library handles `Include` and `Exclude` lists defined in `WeatherSensorCfg.h`.

```mermaid
graph TB
    A["Start Reception"] --> B["Receive (ws.getMessage)"]  
    B --> H{"RX Timeout?"}
    H -- "N" --> C{"Preamble, Checksum, Digest valid?"}
    H -- "Y" --> I["Process Data (ws.getData)"]
    C -- "Y" --> D{"Include List empty?"}
    C -- "N" --> B
    D -- "N" --> E{"ID in Include List?"}
    D -- "Y" --> G{"ID in Exclude List?"}
    G -- "Y" --> B
    G -- "N" --> F
    E -- "Y" --> F["Store in RX Buffer (ws.sensor[])"] 
    E -- "N" --> B
    F --> J{"RX Data Complete?"}
    J -- "Y" --> I
    J -- "N" --> B
```
**Sources:** [extras/hw_test/docs/flowcharts/reception+filtering.txt:1-21]()

### Sensor Data Storage Logic
This diagram bridges the gap between the incoming radio data and the `sensor_t` array management within the `WeatherSensor` class.

```mermaid
graph TB
    A["RX Data (decodeMessage)"] --> B{"ID already stored in ws.sensor[]?"} 
    B -- "Y" --> C["Update existing entry (findSlot)"]
    B -- "N" --> D{"Free entry available in ws.sensor[]?"}
    D -- "Y" --> E["Store as new entry"]
    D -- "N" --> F["Discard data"]
    C --> G["Done"]
    E --> G
    F --> G
```
**Sources:** [extras/hw_test/docs/flowcharts/data_storage.txt:1-14]()

---


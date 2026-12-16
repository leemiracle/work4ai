# DeepWiki 索引 — dekuNukem/Nintendo_Switch_Reverse_Engineering

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 25 页 · 全文 303921 字符

- [1 Overview](1-overview.md)
  - [1.1 Project Purpose & Goals](1.1-project-purpose-goals.md)
  - [1.2 Repository Structure](1.2-repository-structure.md)
  - [1.3 Key Components](1.3-key-components.md)
- [2 Hardware Architecture](2-hardware-architecture.md)
  - [2.1 Joy-Con PCB Layout](2.1-joy-con-pcb-layout.md)
  - [2.2 Key Hardware Components](2.2-key-hardware-components.md)
  - [2.3 Startlink Toy Joycon System](2.3-startlink-toy-joycon-system.md)
- [3 Communication Protocols](3-communication-protocols.md)
  - [3.1 UART Communication](3.1-uart-communication.md)
  - [3.2 SPI Protocol](3.2-spi-protocol.md)
  - [3.3 I2C Protocol](3.3-i2c-protocol.md)
  - [3.4 Bluetooth HID Protocol](3.4-bluetooth-hid-protocol.md)
- [4 Data Processing & Sensors](4-data-processing-sensors.md)
  - [4.1 IMU Sensor](4.1-imu-sensor.md)
  - [4.2 Rumble Data Processing](4.2-rumble-data-processing.md)
  - [4.3 Button & Input Processing](4.3-button-input-processing.md)
- [5 Software & Analysis Tools](5-software-analysis-tools.md)
  - [5.1 NXBT Protocol Dissector](5.1-nxbt-protocol-dissector.md)
  - [5.2 Packet Parsing Tools](5.2-packet-parsing-tools.md)
  - [5.3 Logic Capture Analysis](5.3-logic-capture-analysis.md)
- [6 Firmware & Memory](6-firmware-memory.md)
  - [6.1 SPI Flash Memory Map](6.1-spi-flash-memory-map.md)
  - [6.2 OTA Firmware Updates](6.2-ota-firmware-updates.md)
  - [6.3 Failsafe Mechanisms](6.3-failsafe-mechanisms.md)

## 附：结构清单外的页
- [HID Subcommands](x1-hid-subcommands.md)
- [Input, Output, and Feature Reports](x2-input-output-and-feature-reports.md)
- [USB HID Implementation](x3-usb-hid-implementation.md)

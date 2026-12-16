# DeepWiki 索引 — 0xCAFEDECAF/VanBus

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 18 页 · 全文 158822 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Hardware Setup](1.1-getting-started-hardware-setup.md)
  - [1.2 VAN Protocol Primer](1.2-van-protocol-primer.md)
  - [1.3 Versioning and Release History](1.3-versioning-and-release-history.md)
- [2 Library Core (src/)](2-library-core-src.md)
  - [2.1 Receiver: VanBusRx](2.1-receiver-vanbusrx.md)
  - [2.2 Transmitter: VanBusTx](2.2-transmitter-vanbustx.md)
  - [2.3 Platform Abstraction (ESP8266 vs ESP32)](2.3-platform-abstraction-esp8266-vs-esp32.md)
- [3 Example Sketches](3-example-sketches.md)
  - [3.1 VanBusDump and SendPacket](3.1-vanbusdump-and-sendpacket.md)
  - [3.2 PacketParser](3.2-packetparser.md)
  - [3.3 DisplayNotifications](3.3-displaynotifications.md)
  - [3.4 LiveWebPage Application](3.4-livewebpage-application.md)
- [4 Build, CI and Developer Tooling](4-build-ci-and-developer-tooling.md)
  - [4.1 Continuous Integration Workflows](4.1-continuous-integration-workflows.md)
  - [4.2 IDE Environment Scripts and extras/](4.2-ide-environment-scripts-and-extras.md)
  - [4.3 Library Packaging and Distribution](4.3-library-packaging-and-distribution.md)
- [5 Glossary](5-glossary.md)

## 附：结构清单外的页
- [CRC Checking and Packet Repair](x1-crc-checking-and-packet-repair.md)
- [IR Remote and ESP Diagnostics](x2-ir-remote-and-esp-diagnostics.md)
- [Packet Preparation and Bit Stuffing](x3-packet-preparation-and-bit-stuffing.md)
- [Packet-to-JSON Conversion and Filtering](x4-packet-to-json-conversion-and-filtering.md)
- [RX ISR and Bit Decoding](x5-rx-isr-and-bit-decoding.md)
- [Receive Queue and Drop Policy](x6-receive-queue-and-drop-policy.md)
- [TX Timer ISR, Arbitration and Collisions](x7-tx-timer-isr-arbitration-and-collisions.md)
- [Web UI, WebSockets and Wi-Fi](x8-web-ui-websockets-and-wi-fi.md)

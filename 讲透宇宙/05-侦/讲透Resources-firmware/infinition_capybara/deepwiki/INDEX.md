# DeepWiki 索引 — infinition/capybara

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 26 页 · 全文 190702 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Build Configuration](1.1-getting-started-build-configuration.md)
  - [1.2 Application Entry & Startup Flow](1.2-application-entry-startup-flow.md)
- [2 Emulation Core](2-emulation-core.md)
  - [2.1 Machine Runtime Loop](2.1-machine-runtime-loop.md)
  - [2.2 CPU Core](2.2-cpu-core.md)
  - [2.3 Memory Map & MMU](2.3-memory-map-mmu.md)
  - [2.4 Firmware Loading & Decryption](2.4-firmware-loading-decryption.md)
- [3 Peripherals](3-peripherals.md)
  - [3.1 UART & Serial Link](3.1-uart-serial-link.md)
  - [3.2 Flash Controller, DMA and Checksum](3.2-flash-controller-dma-and-checksum.md)
  - [3.3 GPIO, Display and Timing](3.3-gpio-display-and-timing.md)
  - [3.4 Power, ADC, SPI, USB and Fuses](3.4-power-adc-spi-usb-and-fuses.md)
- [4 State, Saves and Snapshots](4-state-saves-and-snapshots.md)
  - [4.1 Snapshots & History (Instantane / Historique)](4.1-snapshots-history-instantane-historique.md)
  - [4.2 Save Slots & Recovery Points](4.2-save-slots-recovery-points.md)
- [5 User Interface](5-user-interface.md)
  - [5.1 TamagotchiApp State Machine](5.1-tamagotchiapp-state-machine.md)
  - [5.2 Device Shell Rendering & Appearance](5.2-device-shell-rendering-appearance.md)
  - [5.3 Debug & Inspection Panels](5.3-debug-inspection-panels.md)
  - [5.4 Audio, Localization and Web Bridge](5.4-audio-localization-and-web-bridge.md)
- [6 Testing, Probes and CI](6-testing-probes-and-ci.md)
  - [6.1 Test Suites](6.1-test-suites.md)
  - [6.2 Reverse-Engineering Probes (examples/)](6.2-reverse-engineering-probes-examples.md)
  - [6.3 Build, Packaging and Release](6.3-build-packaging-and-release.md)
- [7 Glossary](7-glossary.md)

## 附：结构清单外的页
- [Interrupts & Exceptions (NVIC)](x1-interrupts-exceptions-nvic.md)
- [SPI Flash Model](x2-spi-flash-model.md)
- [Thumb-16 and Thumb-32 Decoders](x3-thumb-16-and-thumb-32-decoders.md)

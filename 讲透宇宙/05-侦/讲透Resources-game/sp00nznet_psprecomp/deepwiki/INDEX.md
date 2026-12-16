# DeepWiki 索引 — sp00nznet/psprecomp

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 26 页 · 全文 168078 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started and Build System](1.1-getting-started-and-build-system.md)
  - [1.2 CLI Usage (allegrexrecomp)](1.2-cli-usage-allegrexrecomp.md)
  - [1.3 Bring-Up Guide](1.3-bring-up-guide.md)
- [2 Recompiler Toolchain](2-recompiler-toolchain.md)
  - [2.1 Container Peeling and Decryption](2.1-container-peeling-and-decryption.md)
  - [2.2 Instruction Decoder](2.2-instruction-decoder.md)
  - [2.3 Function Discovery and Analysis](2.3-function-discovery-and-analysis.md)
  - [2.4 C Code Emitter](2.4-c-code-emitter.md)
- [3 Runtime Library](3-runtime-library.md)
  - [3.1 CPU State and Semantic Helpers](3.1-cpu-state-and-semantic-helpers.md)
  - [3.2 Memory Model](3.2-memory-model.md)
  - [3.3 Dispatch and Tracing](3.3-dispatch-and-tracing.md)
  - [3.4 VFPU Runtime](3.4-vfpu-runtime.md)
  - [3.5 Module Loading, Constructors and Window](3.5-module-loading-constructors-and-window.md)
- [4 HLE Firmware Layer](4-hle-firmware-layer.md)
  - [4.1 HLE Dispatch and Calling Convention](4.1-hle-dispatch-and-calling-convention.md)
  - [4.2 Memory and Power Subsystems](4.2-memory-and-power-subsystems.md)
  - [4.3 Thread Manager and Scheduling](4.3-thread-manager-and-scheduling.md)
  - [4.4 Interrupts and Misc Services](4.4-interrupts-and-misc-services.md)
  - [4.5 Graphics: GE, Display and Renderer](4.5-graphics-ge-display-and-renderer.md)
  - [4.6 Audio and File I/O](4.6-audio-and-file-i-o.md)
- [5 Testing and Contribution](5-testing-and-contribution.md)
  - [5.1 Test Suite Structure](5.1-test-suite-structure.md)
  - [5.2 Contributing and Roadmap](5.2-contributing-and-roadmap.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [Control Flow, Delay Slots and Labels](x1-control-flow-delay-slots-and-labels.md)
- [Generated Output Layout](x2-generated-output-layout.md)

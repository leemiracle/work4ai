# DeepWiki 索引 — arcanite24/gb-recompiled

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 23 页 · 全文 153454 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Build Setup](1.1-getting-started-build-setup.md)
  - [1.2 CLI Reference (gbrecomp)](1.2-cli-reference-gbrecomp.md)
  - [1.3 Game Boy Color (CGB) Support](1.3-game-boy-color-cgb-support.md)
  - [1.4 Android Deployment](1.4-android-deployment.md)
- [2 Recompiler Architecture](2-recompiler-architecture.md)
  - [2.1 ROM Loading & Header Parsing](2.1-rom-loading-header-parsing.md)
  - [2.2 Static Analyzer & Control Flow Graph](2.2-static-analyzer-control-flow-graph.md)
  - [2.3 Intermediate Representation (IR)](2.3-intermediate-representation-ir.md)
  - [2.4 Symbol Table & Name Sanitization](2.4-symbol-table-name-sanitization.md)
  - [2.5 C Code Generation (CEmitter)](2.5-c-code-generation-cemitter.md)
  - [2.6 Multi-ROM Launcher & Batch Mode](2.6-multi-rom-launcher-batch-mode.md)
- [3 Runtime Library (libgbrt)](3-runtime-library-libgbrt.md)
  - [3.1 GBContext & Memory Bus](3.1-gbcontext-memory-bus.md)
  - [3.2 PPU (Pixel Processing Unit)](3.2-ppu-pixel-processing-unit.md)
  - [3.3 APU (Audio Processing Unit)](3.3-apu-audio-processing-unit.md)
  - [3.4 Interpreter & Differential Execution](3.4-interpreter-differential-execution.md)
  - [3.5 Platform Layer (SDL2)](3.5-platform-layer-sdl2.md)
- [4 Testing & Verification](4-testing-verification.md)
  - [4.1 Automated Test Runner (Blargg & Mooneye)](4.1-automated-test-runner-blargg-mooneye.md)
  - [4.2 Ground Truth & Trace-Guided Recompilation](4.2-ground-truth-trace-guided-recompilation.md)
  - [4.3 Interpreter Hotspot Analysis & Benchmarking](4.3-interpreter-hotspot-analysis-benchmarking.md)
- [5 Glossary](5-glossary.md)

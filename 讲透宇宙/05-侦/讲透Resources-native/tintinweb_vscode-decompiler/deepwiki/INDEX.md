# DeepWiki 索引 — tintinweb/vscode-decompiler

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 20 页 · 全文 130069 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Configuration](1.1-getting-started-configuration.md)
  - [1.2 Changelog & Version History](1.2-changelog-version-history.md)
- [2 Extension Architecture](2-extension-architecture.md)
  - [2.1 Extension Entry Point & Lifecycle](2.1-extension-entry-point-lifecycle.md)
  - [2.2 Virtual File System (decompileFs)](2.2-virtual-file-system-decompilefs.md)
  - [2.3 Command Dispatch & Settings](2.3-command-dispatch-settings.md)
- [3 Decompiler Backends](3-decompiler-backends.md)
  - [3.1 Native Binary Decompilation (Ghidra & IDA Pro)](3.1-native-binary-decompilation-ghidra-ida-pro.md)
  - [3.2 Java & Android Decompilation (JADX, JD-CLI, dex2jar)](3.2-java-android-decompilation-jadx-jd-cli-dex2jar.md)
  - [3.3 Python Bytecode Decompilation (uncompyle6)](3.3-python-bytecode-decompilation-uncompyle6.md)
  - [3.4 EVM Bytecode Decompilation (Panoramix)](3.4-evm-bytecode-decompilation-panoramix.md)
- [4 Bundled Tools Reference](4-bundled-tools-reference.md)
  - [4.1 JADX 1.4.2](4.1-jadx-1.4.2.md)
  - [4.2 JD-CLI 1.2.1 & dex-tools 2.1](4.2-jd-cli-1.2.1-dex-tools-2.1.md)
  - [4.3 Panoramix EVM Decompiler Engine](4.3-panoramix-evm-decompiler-engine.md)
- [5 Helper Scripts](5-helper-scripts.md)
  - [5.1 ghidra_decompile.py — Ghidra Headless Post-Script](5.1-ghidra-decompile.py-ghidra-headless-post-script.md)
  - [5.2 ida_batch_decompile.py — IDA Pro Batch Plugin](5.2-ida-batch-decompile.py-ida-pro-batch-plugin.md)
- [6 Glossary](6-glossary.md)

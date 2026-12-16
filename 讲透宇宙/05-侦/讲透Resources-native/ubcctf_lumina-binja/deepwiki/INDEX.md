# DeepWiki 索引 — ubcctf/lumina-binja

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 19 页 · 全文 102729 字符

- [1 Overview](1-overview.md)
  - [1.1 Installation and Configuration](1.1-installation-and-configuration.md)
  - [1.2 Plugin Entrypoints and Commands](1.2-plugin-entrypoints-and-commands.md)
  - [1.3 Supported Features and Limitations](1.3-supported-features-and-limitations.md)
- [2 Lumina Client and Protocol](2-lumina-client-and-protocol.md)
  - [2.1 Connection Lifecycle and Authentication](2.1-connection-lifecycle-and-authentication.md)
  - [2.2 RPC Dispatch and Error Recovery](2.2-rpc-dispatch-and-error-recovery.md)
  - [2.3 Pull and Push Workflows](2.3-pull-and-push-workflows.md)
- [3 Metadata Translation Layer](3-metadata-translation-layer.md)
  - [3.1 Extracting and Crafting Metadata](3.1-extracting-and-crafting-metadata.md)
  - [3.2 Applying Metadata to Binary Ninja](3.2-applying-metadata-to-binary-ninja.md)
  - [3.3 Type Reconstruction (type.py)](3.3-type-reconstruction-type.py.md)
- [4 Signature Generation Subsystem](4-signature-generation-subsystem.md)
  - [4.1 Sig Base Class and Architecture Mapping](4.1-sig-base-class-and-architecture-mapping.md)
  - [4.2 x86 / x86_64 Signature Implementation](4.2-x86-x86-64-signature-implementation.md)
- [5 Testing and IDA Validation](5-testing-and-ida-validation.md)
  - [5.1 check_against_ida Harness](5.1-check-against-ida-harness.md)
  - [5.2 Frida Instrumentation and IDA Script](5.2-frida-instrumentation-and-ida-script.md)
- [6 Glossary](6-glossary.md)

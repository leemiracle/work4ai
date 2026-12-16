# DeepWiki 索引 — jjbott/RocketLeagueReplayParser

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 20 页 · 全文 166735 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 Console Application (CLI)](1.2-console-application-cli.md)
- [2 Replay File Format and Top-Level Parsing](2-replay-file-format-and-top-level-parsing.md)
  - [2.1 Replay Header and Metadata Properties](2.1-replay-header-and-metadata-properties.md)
  - [2.2 Class Hierarchy: ClassIndex and ClassNetCache](2.2-class-hierarchy-classindex-and-classnetcache.md)
  - [2.3 CRC Validation and Round-Trip Serialization](2.3-crc-validation-and-round-trip-serialization.md)
- [3 Network Stream Subsystem](3-network-stream-subsystem.md)
  - [3.1 Bit-Level I/O: BitReader and BitWriter](3.1-bit-level-i-o-bitreader-and-bitwriter.md)
  - [3.2 Frames and Actor Lifecycle](3.2-frames-and-actor-lifecycle.md)
  - [3.3 Actor State Properties](3.3-actor-state-properties.md)
  - [3.4 Version Compatibility Handling](3.4-version-compatibility-handling.md)
- [4 JSON Serialization Layer](4-json-serialization-layer.md)
  - [4.1 JsonSerializer Pipeline](4.1-jsonserializer-pipeline.md)
  - [4.2 Custom JsonConverters](4.2-custom-jsonconverters.md)
- [5 Testing and Release Engineering](5-testing-and-release-engineering.md)
  - [5.1 Test Suite](5.1-test-suite.md)
  - [5.2 Build, Packaging and Publishing](5.2-build-packaging-and-publishing.md)
  - [5.3 Debugging Parser Failures](5.3-debugging-parser-failures.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [Gameplay Event Types](x1-gameplay-event-types.md)
- [Geometry and Physics Types](x2-geometry-and-physics-types.md)
- [Player Identity, Loadouts and Camera](x3-player-identity-loadouts-and-camera.md)

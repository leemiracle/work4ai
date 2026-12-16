# DeepWiki 索引 — nyarime/gho

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 19 页 · 全文 114896 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 GHO File Format Reference](1.2-gho-file-format-reference.md)
- [2 Reading Images](2-reading-images.md)
  - [2.1 Image Parsing Pipeline](2.1-image-parsing-pipeline.md)
  - [2.2 Partition Decompression and Verification](2.2-partition-decompression-and-verification.md)
  - [2.3 Spanned Images (.ghs)](2.3-spanned-images-.ghs.md)
- [3 Writing Images](3-writing-images.md)
  - [3.1 Writer Internals](3.1-writer-internals.md)
  - [3.2 Header Fixup (ghofixup replication)](3.2-header-fixup-ghofixup-replication.md)
- [4 Compression and Encryption Engines](4-compression-and-encryption-engines.md)
  - [4.1 Fast LZ (Z1) Decompressor](4.1-fast-lz-z1-decompressor.md)
  - [4.2 Fast LZ (Z1) Compressor](4.2-fast-lz-z1-compressor.md)
  - [4.3 Zlib (Z3–Z9) Codec](4.3-zlib-z3-z9-codec.md)
  - [4.4 CRC-16 Stream Cipher](4.4-crc-16-stream-cipher.md)
- [5 Command-Line Tool](5-command-line-tool.md)
  - [5.1 info and extract Commands](5.1-info-and-extract-commands.md)
  - [5.2 create and fixup Commands](5.2-create-and-fixup-commands.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [Constants, Types and Parsers (defines.go)](x1-constants-types-and-parsers-defines.go.md)

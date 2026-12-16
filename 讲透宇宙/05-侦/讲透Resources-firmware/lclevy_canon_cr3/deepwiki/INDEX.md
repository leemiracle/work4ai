# DeepWiki 索引 — lclevy/canon_cr3

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 17 页 · 全文 109350 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 Repository Map](1.2-repository-map.md)
- [2 CR3 File Format Specification](2-cr3-file-format-specification.md)
  - [2.1 ISOBMFF Container Structure](2.1-isobmff-container-structure.md)
  - [2.2 Canon Custom Boxes and UUIDs](2.2-canon-custom-boxes-and-uuids.md)
  - [2.3 CRX Codec Internals](2.3-crx-codec-internals.md)
  - [2.4 Canon Timed Metadata (CTMD)](2.4-canon-timed-metadata-ctmd.md)
  - [2.5 CRM and HEIF/HIF Variants](2.5-crm-and-heif-hif-variants.md)
- [3 Python Tooling](3-python-tooling.md)
  - [3.1 parse_cr3.py CLI and Box Walker](3.1-parse-cr3.py-cli-and-box-walker.md)
  - [3.2 CRaw3 Library Modules](3.2-craw3-library-modules.md)
- [4 Reference Data and Validation](4-reference-data-and-validation.md)
  - [4.1 ExifTool Dumps](4.1-exiftool-dumps.md)
  - [4.2 Recorded parse_cr3 Output](4.2-recorded-parse-cr3-output.md)
  - [4.3 Sample Files and Test Suite](4.3-sample-files-and-test-suite.md)
- [5 Glossary](5-glossary.md)

## 附：结构清单外的页
- [Cr2 and Jpeg Helpers](x1-cr2-and-jpeg-helpers.md)
- [Crx — CRX Structure Parser](x2-crx-crx-structure-parser.md)
- [Ctmd — Timed Metadata Parser](x3-ctmd-timed-metadata-parser.md)
- [TiffIfd — TIFF/EXIF/MakerNote Parsing](x4-tiffifd-tiff-exif-makernote-parsing.md)

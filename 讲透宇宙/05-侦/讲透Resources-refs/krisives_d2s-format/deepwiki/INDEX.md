# DeepWiki 索引 — krisives/d2s-format

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 17 页 · 全文 87415 字符

- [1 Overview](1-overview.md)
  - [1.1 Format Fundamentals and Conventions](1.1-format-fundamentals-and-conventions.md)
  - [1.2 File Versions and Compatibility](1.2-file-versions-and-compatibility.md)
- [2 Header Structure](2-header-structure.md)
  - [2.1 Checksum Calculation](2.1-checksum-calculation.md)
  - [2.2 Character Identity Fields](2.2-character-identity-fields.md)
  - [2.3 Game Progress Fields](2.3-game-progress-fields.md)
  - [2.4 Waypoints](2.4-waypoints.md)
  - [2.5 Mercenary, Hotkeys and UI Fields](2.5-mercenary-hotkeys-and-ui-fields.md)
- [3 Variable-Length Sections](3-variable-length-sections.md)
  - [3.1 Stats Section](3.1-stats-section.md)
  - [3.2 Item Lists and Base Item Structure](3.2-item-lists-and-base-item-structure.md)
- [4 Implementing a Parser](4-implementing-a-parser.md)
  - [4.1 Bit-Level Reading Techniques](4.1-bit-level-reading-techniques.md)
  - [4.2 Writing Valid Save Files](4.2-writing-valid-save-files.md)
  - [4.3 Known Gaps and Contributing](4.3-known-gaps-and-contributing.md)
- [5 Glossary](5-glossary.md)

## 附：结构清单外的页
- [Extended Item Data](x1-extended-item-data.md)
- [Item Location: Parent, Stash and Equipped Slots](x2-item-location-parent-stash-and-equipped-slots.md)
- [Item Mods and ItemStatCost.txt](x3-item-mods-and-itemstatcost.txt.md)

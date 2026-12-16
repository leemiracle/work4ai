# DeepWiki 索引 — atom0s/XiPackets

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 26 页 · 全文 213512 字符

- [1 Overview](1-overview.md)
  - [1.1 Repository Layout and Documentation Conventions](1.1-repository-layout-and-documentation-conventions.md)
  - [1.2 Contributing and Legal](1.2-contributing-and-legal.md)
- [2 Server Architecture and Connection Flow](2-server-architecture-and-connection-flow.md)
  - [2.1 Patch Server](2.1-patch-server.md)
  - [2.2 Lobby Server](2.2-lobby-server.md)
  - [2.3 World Server Protocol Basics](2.3-world-server-protocol-basics.md)
- [3 World Server-to-Client Packets (GP_SERV_COMMAND_*)](3-world-server-to-client-packets-gp-serv-command.md)
  - [3.1 Session, Zoning and Entity Updates](3.1-session-zoning-and-entity-updates.md)
  - [3.2 Chat, Messages and GM Commands](3.2-chat-messages-and-gm-commands.md)
  - [3.3 Combat and Actions](3.3-combat-and-actions.md)
  - [3.4 Inventory, Shops and Trading](3.4-inventory-shops-and-trading.md)
  - [3.5 Bazaar, Auction House and Economy](3.5-bazaar-auction-house-and-economy.md)
  - [3.6 Character, Configuration and Social Systems](3.6-character-configuration-and-social-systems.md)
  - [3.7 Modern and Extended Opcodes (0x00C8-0x011E)](3.7-modern-and-extended-opcodes-0x00c8-0x011e.md)
- [4 World Client-to-Server Packets (GP_CLI_COMMAND_*)](4-world-client-to-server-packets-gp-cli-command.md)
  - [4.1 Session, Movement and Entity Requests](4.1-session-movement-and-entity-requests.md)
  - [4.2 Player Actions and Combat Requests](4.2-player-actions-and-combat-requests.md)
  - [4.3 Items, Trade, Shops and Synthesis](4.3-items-trade-shops-and-synthesis.md)
  - [4.4 Social, Group and Search Systems](4.4-social-group-and-search-systems.md)
  - [4.5 Mog House, Key Items and Quests](4.5-mog-house-key-items-and-quests.md)
  - [4.6 Modern Client Opcodes (0x00C0-0x011D)](4.6-modern-client-opcodes-0x00c0-0x011d.md)
- [5 Reverse Engineering Methodology](5-reverse-engineering-methodology.md)
  - [5.1 Client Handler Discovery and Symbol Recovery](5.1-client-handler-discovery-and-symbol-recovery.md)
  - [5.2 Patch Server Reversing Notes](5.2-patch-server-reversing-notes.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [Lobby Client Requests (C2S)](x1-lobby-client-requests-c2s.md)
- [Lobby Protocol and Header](x2-lobby-protocol-and-header.md)
- [Lobby Server Responses (S2C)](x3-lobby-server-responses-s2c.md)

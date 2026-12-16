<!-- source: DeepWiki mcp.deepwiki.com · repo liguobao/ds-harness-remote · page 5 Agent Backends: ACP and CodeX · fetched 2026-11-13 -->

# Agent Backends: ACP and CodeX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/src/services/cursor.ts](apps/android/src/services/cursor.ts)
- [apps/android/tests/cursor-frame.test.ts](apps/android/tests/cursor-frame.test.ts)
- [docs/acp-integration.md](docs/acp-integration.md)
- [packages/client-core/src/acp-client.ts](packages/client-core/src/acp-client.ts)
- [packages/plugin/src/acp/gateway.ts](packages/plugin/src/acp/gateway.ts)
- [packages/plugin/src/acp/method-policy.ts](packages/plugin/src/acp/method-policy.ts)
- [packages/plugin/src/acp/virtual-contract.ts](packages/plugin/src/acp/virtual-contract.ts)
- [packages/plugin/src/acp/virtual-harness.ts](packages/plugin/src/acp/virtual-harness.ts)
- [packages/plugin/tests/acp-gateway.test.ts](packages/plugin/tests/acp-gateway.test.ts)
- [packages/plugin/tests/acp-method-policy.test.ts](packages/plugin/tests/acp-method-policy.test.ts)
- [packages/plugin/tests/acp-virtual-harness.test.ts](packages/plugin/tests/acp-virtual-harness.test.ts)

</details>



## Purpose and Scope
This page provides a high-level overview of agent integrations beyond the native Harness in `ds-harness-remote`, covering the Agent Client Protocol (ACP) gateway, per-backend adapters, the CodeX domain, and virtual harness projections. 

For technical details, see the respective child pages:
- [ACP Gateway and Virtual Harness](#5.1)
- [ACP Backend Adapters](#5.2)
- [CodeX Domain](#5.3)

---

## 5.1 ACP Gateway and Virtual Harness
The Host-side ACP gateway (`AcpRemoteGateway`) reuses the authenticated remote channel and delegates requests to independently configured agent adapters (Cursor, Antigravity, Pi, OpenCode, Claude, and Hermes) [packages/plugin/src/acp/gateway.ts:95-100](). It handles method policy enforcement [packages/plugin/src/acp/method-policy.ts:77-79](), session ownership tracking, streaming subscriptions, and permission/approval handles.

The browser-safe, in-memory `AcpVirtualHarness` projects `cwd` workspaces and ACP sessions onto the native DSH workspace, session, and composer surface without writing to the DSH `SessionStore` [packages/plugin/src/acp/virtual-harness.ts:46-50]().

For details, see [ACP Gateway and Virtual Harness](#5.1).

*Sources:* `packages/plugin/src/acp/gateway.ts`, `packages/plugin/src/acp/method-policy.ts`, `packages/plugin/src/acp/virtual-harness.ts`

---

## 5.2 ACP Backend Adapters
The integration layer implements specific adapters for each supported backend to bridge process execution, transcript loading/watching, and tool execution:
- **Antigravity**: Process management, transcript loading, and execution [packages/plugin/src/acp/gateway.ts:147-148]()
- **OpenCode**: Native session archiving (`dsh/sessionArchive`) [packages/client-core/src/acp-client.ts:42-44]()
- **Claude & Hermes**: Independent agent processes adhering to the ACP standard
- **Pi & Cursor**: Specialized process wrappers and protocol handlers

For details, see [ACP Backend Adapters](#5.2).

*Sources:* `packages/plugin/src/acp/gateway.ts`, `packages/client-core/src/acp-client.ts`, `docs/acp-integration.md`

---

## 5.3 CodeX Domain
The CodeX integration (`CodexRemoteDomain`) manages the app-server client connection, virtual harness history, live projections, method policies, and workspace bridges, maintaining a dedicated data plane distinct from the generic ACP domain.

For details, see [CodeX Domain](#5.3).

*Sources:* `docs/acp-integration.md`

---


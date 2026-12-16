<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 14 Federation and Distributed Swarms · fetched 2026-11-19 -->

# Federation and Distributed Swarms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/ruflo-browser/.claude-plugin/plugin.json](plugins/ruflo-browser/.claude-plugin/plugin.json)
- [plugins/ruflo-browser/hooks/guard.ts](plugins/ruflo-browser/hooks/guard.ts)
- [plugins/ruflo-browser/scripts/smoke.sh](plugins/ruflo-browser/scripts/smoke.sh)
- [plugins/ruflo-browser/tests/register.test.ts](plugins/ruflo-browser/tests/register.test.ts)
- [plugins/ruflo-federation/.claude-plugin/plugin.json](plugins/ruflo-federation/.claude-plugin/plugin.json)
- [plugins/ruflo-federation/README.md](plugins/ruflo-federation/README.md)
- [plugins/ruflo-federation/agents/federation-coordinator.md](plugins/ruflo-federation/agents/federation-coordinator.md)
- [plugins/ruflo-federation/commands/federation.md](plugins/ruflo-federation/commands/federation.md)
- [plugins/ruflo-federation/docs/adrs/0001-federation-contract.md](plugins/ruflo-federation/docs/adrs/0001-federation-contract.md)
- [plugins/ruflo-federation/hooks/guard.ts](plugins/ruflo-federation/hooks/guard.ts)
- [plugins/ruflo-federation/scripts/smoke.sh](plugins/ruflo-federation/scripts/smoke.sh)
- [plugins/ruflo-federation/skills/federation-audit/SKILL.md](plugins/ruflo-federation/skills/federation-audit/SKILL.md)
- [plugins/ruflo-federation/skills/federation-init/SKILL.md](plugins/ruflo-federation/skills/federation-init/SKILL.md)
- [plugins/ruflo-federation/skills/federation-status/SKILL.md](plugins/ruflo-federation/skills/federation-status/SKILL.md)
- [plugins/ruflo-federation/tests/mod.test.ts](plugins/ruflo-federation/tests/mod.test.ts)
- [plugins/ruflo-rag-memory/hooks/tools.ts](plugins/ruflo-rag-memory/hooks/tools.ts)
- [plugins/ruflo-rag-memory/tests/rag.test.ts](plugins/ruflo-rag-memory/tests/rag.test.ts)

</details>



This page provides an overview of Ruflo's federation layer, which connects local Ruflo nodes to the open x.ruv.io Nostr swarm, ChatGPT/OpenAI app gateways, and peer-to-peer agent federation networks. The federation system implements zero-trust security, PII-gated data flows, budget circuit breakers, and compliance-grade audit trails for multi-agent distributed workloads [plugins/ruflo-federation/README.md:1-21]().

As a parent page, this section outlines the architectural components and links to dedicated child pages for deep technical details:
- [X Federation and Gateways](#14.1)
- [Agent Federation Transport](#14.2)
- [Claims and Coordination Ledger](#14.3)
- [ChatGPT App Submission Package](#14.4)

Sources:
- `plugins/ruflo-federation/README.md:1-21`

---

## Overview of Ruflo Federation

Ruflo's federation architecture bridges local installations with a global decentralized network. The federation layer manages peer discovery, cryptographic identity verification via mTLS and ed25519, trust score evaluations, and secure message routing through privacy and defense gates [plugins/ruflo-federation/README.md:14-20](). 

The system enforces strict budget caps and hop limits (ADR-097) to prevent runaway recursion or resource exhaustion during cross-node task delegations [plugins/ruflo-federation/README.md:20-41](). Furthermore, it integrates with AgentDB namespaces (`federation`) to persist peer histories, trust metrics, and audit logs [plugins/ruflo-federation/README.md:90-95]().

Title: Federation System Architecture Bridge
```mermaid
flowchart TD
  subgraph Natural_Language_Space["Natural Language Space"]
    A1["Local Ruflo Node"]
    A2["x.ruv.io Nostr Swarm"]
    A3["ChatGPT / OpenAI App Gateways"]
    A4["Federation Coordinator Agent"]
  end

  subgraph Code_Entity_Space["Code Entity Space"]
    C1["ruflo-federation plugin"]
    C2["commands/federation.md"]
    C3["agents/federation-coordinator.md"]
    C4["hooks/guard.ts"]
    C5["plugin-agent-federation"]
  end

  A1 --> C1
  A1 --> C3
  A2 --> C2
  A3 --> C1
  A4 --> C3
  C3 --> C5
  C1 --> C4
```
Sources:
- `plugins/ruflo-federation/README.md:1-64`
- `plugins/ruflo-federation/agents/federation-coordinator.md:1-34`
- `plugins/ruflo-federation/hooks/guard.ts:1-38`

---

## 14.1. X Federation and Gateways

This sub-topic covers the CLI commands and MCP interfaces that link Ruflo nodes to the open x.ruv.io Nostr swarm. It includes the `/federation` command suite (`init`, `join`, `leave`, `peers`, `send`, `status`, `audit`, `trust`, `config`) [plugins/ruflo-federation/commands/federation.md:1-20](), NIP-98/NIP-42 verification flows, untrusted relay data envelopes, and gateway OAuth servers.

For details, see [X Federation and Gateways](#14.1).

Sources:
- `plugins/ruflo-federation/commands/federation.md:1-41`
- `plugins/ruflo-federation/README.md:45-50`

---

## 14.2. Agent Federation Transport

The transport layer governs peer-to-peer communication across distributed nodes. Maintained under `@claude-flow/plugin-agent-federation`, this layer coordinates the federation coordinator agent, routing services, WireGuard mesh, firewall and witness services, and budget circuit breakers (`maxHops`, `maxTokens`, `maxUsd`) [plugins/ruflo-federation/README.md:20-41](), alongside the Rust `ruflo-federation-peer` crate.

For details, see [Agent Federation Transport](#14.2).

Sources:
- `plugins/ruflo-federation/README.md:12-44`
- `plugins/ruflo-federation/agents/federation-coordinator.md:1-34`

---

## 14.3. Claims and Coordination Ledger

Multi-agent collaborative work relies on a decentralized claims system and coordination ledger. The ledger manages resource ownership, task assignments, state synchronization, and event logging via the RVF event log and claim services, ensuring consistency across untrusted peers.

For details, see [Claims and Coordination Ledger](#14.3).

Sources:
- `plugins/ruflo-federation/README.md:19-20`
- `plugins/ruflo-federation/docs/adrs/0001-federation-contract.md:12-30`

---

## 14.4. ChatGPT App Submission Package

The `chatgpt-plugin/` directory provides app submission materials for integrating Ruflo Federation into the ChatGPT and OpenAI ecosystem. This includes application configurations, listing descriptions, reviewer test plans, asset bundles, public skills, and packaging structures mapping directly onto the `x.ruv.io/chatgpt/mcp` surface.

For details, see [ChatGPT App Submission Package](#14.4).

Sources:
- `plugins/ruflo-federation/README.md:1-10`

---


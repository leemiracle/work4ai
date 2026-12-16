<!-- source: DeepWiki mcp.deepwiki.com · repo ZhangHanDong/harness-engineering-from-cc-to-ai-coding · page 9 Appendices · fetched 2026-11-13 -->

# Appendices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/appendix/a-file-index.md](book/src/appendix/a-file-index.md)
- [book/src/appendix/b-env-vars.md](book/src/appendix/b-env-vars.md)
- [book/src/appendix/c-glossary.md](book/src/appendix/c-glossary.md)
- [book/src/appendix/d-feature-flags.md](book/src/appendix/d-feature-flags.md)

</details>



This section provides a comprehensive technical reference for the Claude Code v2.1.88 codebase. It serves as a centralized repository for file mappings, configuration parameters, domain-specific terminology, and the extensive feature flag system that governs the application's evolution.

The following diagram illustrates how the conceptual "Natural Language Space" of user requirements and system behavior maps into the "Code Entity Space" documented in these appendices.

### System Mapping: From Concepts to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space (Concepts)"
        A["User Intent / Query"]
        B["Context Management"]
        C["Security & Safety"]
        D["Experimental Features"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["queryLoop in query.ts"]
        A2["REPL.tsx UI Component"]
        
        B1["autoCompact.ts Logic"]
        B2["toolResultStorage.ts"]
        
        C1["yoloClassifier.ts"]
        C2["bashPermissions.ts"]
        
        D1["feature() Gate"]
        D2["GrowthBook Toggles"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1
    D --> D2
```

Sources: [book/src/appendix/a-file-index.md:5-95](), [book/src/appendix/d-feature-flags.md:1-133]()

---

## 9.1 Appendix A — Key File Index

This appendix provides a structured guide to the most critical source files in the Claude Code repository. It organizes files by functional subsystems, such as the Agent Loop, Tool System, and Context Compression. This index is essential for navigating the 5,000+ line components like `REPL.tsx` or understanding the state machine transitions defined in `query/transitions.ts`.

For details, see [Appendix A — Key File Index](#9.1).

Sources: [book/src/appendix/a-file-index.md:1-96]()

## 9.2 Appendix B — Environment Variable Reference

Claude Code's behavior is heavily modulated by environment variables. This reference covers everything from API provider settings (e.g., `CLAUDE_CODE_USE_BEDROCK`) to internal performance tuning like `BASH_MAX_OUTPUT_LENGTH` and `MCP_TIMEOUT`. It also documents debug flags such as `CLAUDE_CODE_DUMP_AUTO_MODE` which are vital for inspecting the YOLO classifier's decision-making process.

For details, see [Appendix B — Environment Variable Reference](#9.2).

Sources: [book/src/appendix/b-env-vars.md:1-104]()

## 9.3 Appendix C — Glossary of Core Terms

The "Harness Engineering" discipline introduces specific terminology to describe AI agent behaviors. This glossary defines technical terms used throughout this documentation, such as **Latching** (preventing cache oscillation), **Microcompact** (surgical context pruning), and **Fail-Closed** (security-first defaults). Each entry provides the English original and a concise technical definition.

For details, see [Appendix C — Glossary of Core Terms](#9.3).

Sources: [book/src/appendix/c-glossary.md:1-32]()

## 9.4 Appendix D — Complete Feature Flag Catalog

Claude Code v2.1.88 contains 89 distinct feature flags managed by the `feature()` function. This appendix catalogs these flags across six domains, including Autonomous Agents (`KAIROS`), Remote Control (`BRIDGE_MODE`), and Context Optimization (`CACHED_MICROCOMPACT`). The catalog includes citation counts for each flag, providing a proxy for the implementation depth of unreleased features.

### Feature Flag Domain Distribution

```mermaid
pie
    "Autonomous Agents" : 19
    "Remote Control" : 10
    "Multimedia & UI" : 17
    "Context & Performance" : 16
    "Memory & Knowledge" : 13
    "Infrastructure & Telemetry" : 14
```

For details, see [Appendix D — Complete Feature Flag Catalog](#9.4).

Sources: [book/src/appendix/d-feature-flags.md:1-133]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo cloudflare/security-audit-skill · page 3 Attack Class Library · fetched 2026-11-19 -->

# Attack Class Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/ATTACK-CLASSES.md](skills/security-audit/ATTACK-CLASSES.md)

</details>



This page provides an overview of how `skills/security-audit/ATTACK-CLASSES.md` routes application profiles to domain-specific hunting modules during Phase 2 [skills/security-audit/ATTACK-CLASSES.md:3-27](). As a parent page, it introduces the high-level taxonomy and routing logic, deferring deep technical specifications, edge cases, and module-specific validation rules to the dedicated child pages.

## Routing and Architecture Overview

The security audit skill does not apply every attack class uniformly [skills/security-audit/ATTACK-CLASSES.md:3-5](). Instead, Phase 1 reconnaissance outputs determine which attack classes and target-specific modules are activated [skills/security-audit/ATTACK-CLASSES.md:3-5](). The orchestrator routes execution paths to specialized domain modules based on application traits such as binary targets, AI agents, web protocols, or infrastructure components [skills/security-audit/ATTACK-CLASSES.md:9-27]().

The following diagram bridges natural language attack categories to specific codebase entities and routing targets:

**Natural Language to Code Entity Routing**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1[""Memory Safety & Binaries""]
        NL2[""Web Protocols & Auth""]
        NL3[""AI & LLM Agents""]
    end

    subgraph "CodeEntitySpace"
        CE1[""unsafe fn", "ffi_call()", "RawFd""]
        CE2[""req.cookies", "jwt.verify()", "passport.authenticate()""]
        CE3[""prompt_template", "mcp_client", "tool_schema""]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
Sources: [skills/security-audit/ATTACK-CLASSES.md:9-15]()

---

## 3.1 Core Attack Classes

The core attack classes cover foundational vulnerability types applicable across general-purpose software components, web applications, and services. These include injection vectors, access control enforcement, resource and file handling, cryptography and secrets management, business logic flaws, feature abuse, chained trust boundaries, and baseline checks [skills/security-audit/ATTACK-CLASSES.md:29-70](). 

Subagents operate under the `general` subagent type to trace untrusted inputs, verify permission models, inspect cryptographic primitive usage, and uncover complex state machine violations [skills/security-audit/ATTACK-CLASSES.md:29-70](). For detailed analysis, prompt templates, and validation rules regarding core classes, see Core Attack Classes (#3.1).

**Core Attack Class Code Mapping**
```mermaid
graph LR
    subgraph "CodebaseEntities"
        DB[""db.query() / ORM""]
        AUTH[""middleware/auth.js""]
        FS[""fs.readFile()""]
    end

    subgraph "CoreClasses"
        INJ[""Injection""]
        ACC[""Access Control""]
        RES[""Resource Handling""]
    end

    DB --> INJ
    AUTH --> ACC
    FS --> RES
```
Sources: [skills/security-audit/ATTACK-CLASSES.md:29-55]()

Sources: [skills/security-audit/ATTACK-CLASSES.md:29-70]()

---

## 3.2 Web, Auth & Client-Side Modules

Web, authentication, and client-side targets involve complex state management, protocol framing, browser storage, and identity federation [skills/security-audit/ATTACK-CLASSES.md:13-15](). These modules handle HTTP framing, session handling, OAuth/OIDC/SAML, MFA, DOM XSS, service workers, and cross-window messaging trust.

For comprehensive coverage of web protocols, authentication flows, and client-side attack surfaces, see Web, Auth & Client-Side Modules (#3.2).

Sources: [skills/security-audit/ATTACK-CLASSES.md:13-15]()

---

## 3.3 Memory Safety & Binary Module

Native, binary, and kernel targets—including C/C++/Rust unsafe code, kernel modules, parsers, decoders, FFI boundaries, binary loaders, and JIT compilers—require specialized low-level analysis [skills/security-audit/ATTACK-CLASSES.md:9-9](). This module addresses bounds checking, integer overflows, lifetime/type/concurrency issues, and sanitizer-backed validation rules.

For deep technical criteria on memory safety and binary targets, see Memory Safety & Binary Module (#3.3).

Sources: [skills/security-audit/ATTACK-CLASSES.md:9-10]()

---

## 3.4 AI, LLM & Agent Module

AI and LLM targets involve non-deterministic inputs, persistent memory, tool-calling agents, Model Context Protocol (MCP) servers/clients, and prompt assembly pipelines [skills/security-audit/ATTACK-CLASSES.md:11-12](). Hunting modules in this domain focus on indirect injection, memory poisoning, tool-argument injection, excessive agency, and output disclosure disciplines.

For detailed hunting prompts and validation standards for AI systems, see AI, LLM & Agent Module (#3.4).

Sources: [skills/security-audit/ATTACK-CLASSES.md:11-12]()

---

## 3.5 Infrastructure, Supply-Chain & Platform Modules

Cloud infrastructure, supply-chain dependencies, custom RPC protocols, resource availability, data lifecycle stores, and local IPC mechanisms govern the broader platform ecosystem [skills/security-audit/ATTACK-CLASSES.md:17-27](). These modules evaluate IAM policies, container/Kubernetes configurations, dependency resolution, Protobuf/gRPC contracts, denial-of-service vectors, multi-tenant isolation, and local daemon sockets.

For complete coverage across infrastructure and platform domains, see Infrastructure, Supply-Chain & Platform Modules (#3.5).

Sources: [skills/security-audit/ATTACK-CLASSES.md:17-27]()

---


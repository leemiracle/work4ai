<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page pstack Principles Index · fetched 2026-11-19 -->

# pstack Principles Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/pstack/claude-code/skills/make-bot-ui/SKILL.md](harness/pstack/claude-code/skills/make-bot-ui/SKILL.md)
- [pstack/skills/architect/references/rationale-template.md](pstack/skills/architect/references/rationale-template.md)
- [pstack/skills/architect/references/runner-prompt.md](pstack/skills/architect/references/runner-prompt.md)
- [pstack/skills/correct/SKILL.md](pstack/skills/correct/SKILL.md)
- [pstack/skills/how/references/explainer-prompt.md](pstack/skills/how/references/explainer-prompt.md)
- [pstack/skills/make-bot-ui/SKILL.md](pstack/skills/make-bot-ui/SKILL.md)
- [pstack/skills/principle-attack-the-premise/SKILL.md](pstack/skills/principle-attack-the-premise/SKILL.md)
- [pstack/skills/principle-boundary-discipline/SKILL.md](pstack/skills/principle-boundary-discipline/SKILL.md)
- [pstack/skills/principle-build-the-lever/SKILL.md](pstack/skills/principle-build-the-lever/SKILL.md)
- [pstack/skills/principle-fix-root-causes/SKILL.md](pstack/skills/principle-fix-root-causes/SKILL.md)
- [pstack/skills/principle-foundational-thinking/SKILL.md](pstack/skills/principle-foundational-thinking/SKILL.md)
- [pstack/skills/principle-make-operations-idempotent/SKILL.md](pstack/skills/principle-make-operations-idempotent/SKILL.md)
- [pstack/skills/principle-minimize-reader-load/SKILL.md](pstack/skills/principle-minimize-reader-load/SKILL.md)
- [pstack/skills/principle-model-the-domain/SKILL.md](pstack/skills/principle-model-the-domain/SKILL.md)
- [pstack/skills/principle-never-block-on-the-human/SKILL.md](pstack/skills/principle-never-block-on-the-human/SKILL.md)
- [pstack/skills/principle-subtract-before-you-add/SKILL.md](pstack/skills/principle-subtract-before-you-add/SKILL.md)
- [pstack/skills/principle-test-behavior-not-implementation/SKILL.md](pstack/skills/principle-test-behavior-not-implementation/SKILL.md)
- [pstack/skills/reflect/references/divergent-reviewer.md](pstack/skills/reflect/references/divergent-reviewer.md)
- [pstack/skills/reflect/references/judgment-reviewer.md](pstack/skills/reflect/references/judgment-reviewer.md)
- [pstack/skills/reflect/references/tooling-reviewer.md](pstack/skills/reflect/references/tooling-reviewer.md)
- [pstack/skills/unslop/SKILL.md](pstack/skills/unslop/SKILL.md)
- [scripts/generate-pstack-harness-trees.mjs](scripts/generate-pstack-harness-trees.mjs)

</details>



## Purpose and Scope
This page documents the complete index of engineering principles governing the `pstack` plugin system and its execution mode (`poteto-mode`). These principles function as the operational rulebook for AI agents, dictating decision-making across code design, verification, delegation, and meta-learning. They prevent common automated generation flaws ("slop") and maintain high code hygiene, predictability, and human-like clarity.

---

## 1. Core Principles
Core principles define the fundamental mindset of the `pstack` system: simplicity, user-centricity, and human-like clarity.

### 1.1. Laziness Protocol
The **Laziness Protocol** instructs agents to borrow the fatigue of a human maintainer to find the path of least complexity.
*   **Rule:** Bias toward deletion and the smallest change that solves the problem.
*   **When it applies:** When refactoring, evaluating diff sizes, or tempted to add abstractions, layers, or signal threading.
*   **Decision Impact:** Agents must question the need for new abstractions and maintain a flat call hierarchy (maximum 3 layers).

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

### 1.2. Unslop
**Unslop** is a mandatory post-processing step to remove artificial intelligence indicators and restore a natural human voice `[pstack/skills/unslop/SKILL.md:1-62]()`.
*   **Rule:** Detect and remove puffery, buzzwords, and structural crutches `[pstack/skills/unslop/SKILL.md:11-38]()`.
*   **When it applies:** Before finalizing any prose, documentation, or code comments.

Sources: `[pstack/skills/unslop/SKILL.md:1-62]()`

### 1.3. Experience First
This principle dictates that product quality is measured by user delight rather than implementation convenience.
*   **Rule:** Choose user delight over implementation convenience; ship fewer polished features over more rough ones.
*   **When it applies:** During product, UX, or feature-scope tradeoff decisions.

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

### 1.4. Subtract Before You Add
Before introducing new code or systems, agents must look for what can be removed `[pstack/skills/principle-subtract-before-you-add/SKILL.md:1-18]()`.
*   **Rule:** Remove dead code, redundant validators, and stub references first, then build on the simpler base `[pstack/skills/principle-subtract-before-you-add/SKILL.md:1-9]()`.
*   **When it applies:** When sequencing an addition, refactor, or rewrite `[pstack/skills/principle-subtract-before-you-add/SKILL.md:1-4]`.

Sources: `[pstack/skills/principle-subtract-before-you-add/SKILL.md:1-18]()`

### 1.5. Redesign from First Principles
Integrates a new requirement as if it had been there from day one, avoiding bolted-on incremental patches.

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

### 1.6. Minimize Reader Load
Focuses on cognitive ergonomics by reducing the layers and hidden state a reader must hold in working memory `[pstack/skills/principle-minimize-reader-load/SKILL.md:1-18]()`.
*   **Rule:** Collapse pass-through wrappers, shrink state scope, and keep layers minimal so code can be understood in seconds `[pstack/skills/principle-minimize-reader-load/SKILL.md:7-18]()`.
*   **When it applies:** When reviewing or shaping code that is hard to trace `[pstack/skills/principle-minimize-reader-load/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-minimize-reader-load/SKILL.md:1-18]()`

### 1.7. Outcome-Oriented Execution
Drives rewrites toward target states without preserving throwaway compatibility shims.

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

---

## 2. Architecture Principles
Architecture principles guide the structural design of code and data to ensure long-term maintainability.

### 2.1. Foundational Thinking
Focuses on getting data structures right before writing logic `[pstack/skills/principle-foundational-thinking/SKILL.md:1-21]()`.
*   **Rule:** Define core types early, trace access patterns, and sequence scaffold setup before features `[pstack/skills/principle-foundational-thinking/SKILL.md:11-18]()`.
*   **When it applies:** Before writing logic, choosing core types, or sequencing scaffold vs. feature work `[pstack/skills/principle-foundational-thinking/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-foundational-thinking/SKILL.md:1-21]()`

### 2.2. Model the Domain
Encodes repeated rules in structured domain models rather than scattered conditionals `[pstack/skills/principle-model-the-domain/SKILL.md:1-24]()`.
*   **Rule:** Use state machines, registries, or discriminated unions instead of branching spread across files `[pstack/skills/principle-model-the-domain/SKILL.md:13-20]()`.
*   **When it applies:** When writing stateful logic or when code branches repeatedly across files `[pstack/skills/principle-model-the-domain/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-model-the-domain/SKILL.md:1-24]()`

### 2.3. Boundary Discipline
Concentrates validation and type narrowing at system edges `[pstack/skills/principle-boundary-discipline/SKILL.md:1-34]()`.
*   **Rule:** Place validation, type narrowing, and error handling at system boundaries (CLI, config, network). Trust internal code unconditionally `[pstack/skills/principle-boundary-discipline/SKILL.md:7-9]()`.
*   **When it applies:** When wiring validation, error handling, or framework adapters `[pstack/skills/principle-boundary-discipline/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-boundary-discipline/SKILL.md:1-34]()`

### 2.4. Type System Discipline
Enforces the use of the type system as an active verification tool `[pstack/skills/principle-type-system-discipline/SKILL.md:1-13]()`.
*   **Rule:** Make illegal states unrepresentable using sum types, branded primitives, and schema derivation `[pstack/skills/principle-type-system-discipline/SKILL.md:7-13]()`.
*   **When it applies:** When designing types, reviewing function signatures, or writing code in statically-typed languages `[pstack/skills/principle-type-system-discipline/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-type-system-discipline/SKILL.md:1-13]()`

### 2.5. Separate Before Serializing Shared State
Isolates concurrent actors before adding coordination overhead.

Sources: `[pstack/skills/architect/references/runner-prompt.md:12-12]()`

### 2.6. Exhaust the Design Space
Builds competing prototypes when no established precedent exists.

Sources: `[pstack/skills/architect/references/runner-prompt.md:20-20]()`

### 2.7. Migrate Callers Then Delete Legacy APIs
Prevents append-only code accumulation.

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

---

## 3. Verification Principles
Verification principles define deterministic proof standards.

### 3.1. Build the Lever
Emphasizes building automated tools over manual labor `[pstack/skills/principle-build-the-lever/SKILL.md:1-23]()`.
*   **Rule:** Build the tool, codemod, generator, or script that does the work instead of working by hand `[pstack/skills/principle-build-the-lever/SKILL.md:3-16]()`.
*   **When it applies:** When performing non-trivial edits, migrations, analyses, or checks `[pstack/skills/principle-build-the-lever/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-build-the-lever/SKILL.md:1-23]()`

### 3.2. Prove It Works
Verification must target the real artifact rather than abstract proxies.
*   **Rule:** Agents must execute real commands and verify actual behavior before declaring success.

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

### 3.3. Make Operations Idempotent
Ensures execution reliability across crashes and retries.
*   **Rule:** Operations must converge to the correct state regardless of partial prior runs.

Sources: `[pstack/skills/architect/references/runner-prompt.md:17-17]()`

### 3.4. Fix Root Causes
Prohibits symptom-masking guards `[pstack/skills/principle-fix-root-causes/SKILL.md:1-21]()`.
*   **Rule:** Trace each symptom to its root cause and fix it there; reproduce first `[pstack/skills/principle-fix-root-causes/SKILL.md:7-10]()`.

Sources: `[pstack/skills/principle-fix-root-causes/SKILL.md:1-21]()`

### 3.5. Sequence Work into Verifiable Units
Breaks large tasks into atomic units, each ending in a verification gate.

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

### 3.6. Explain the Number
Guards against misleading metrics and benchmarks `[pstack/skills/principle-explain-the-number/SKILL.md:1-18]()`.
*   **Rule:** Find what limits a measured number, ask "why not double?", and rule out artifacts before acting on performance or eval stats `[pstack/skills/principle-explain-the-number/SKILL.md:7-18]()`.
*   **When it applies:** Before you trust, report, or act on any measured metric, latency, regression, or eval result `[pstack/skills/principle-explain-the-number/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-explain-the-number/SKILL.md:1-18]()`

---

## 4. Delegation Principles
These principles manage multi-agent coordination and resource constraints.

### 4.1. Guard the Context Window
Treats the context window as a non-renewable resource.
*   **Rule:** Route bulk reading to subagents and keep only relevant findings in the main chat context.

Sources: `[pstack/skills/principle-guard-the-context-window/SKILL.md:1-12]()`

### 4.2. Never Block on the Human
Maximizes agent autonomy during execution `[pstack/skills/principle-never-block-on-the-human/SKILL.md:1-15]()`.
*   **Rule:** Proceed on reversible work and present results rather than waiting for trivial clarifications `[pstack/skills/principle-never-block-on-the-human/SKILL.md:7-15]()`.

Sources: `[pstack/skills/principle-never-block-on-the-human/SKILL.md:1-15]()`

---

## 5. Meta Principle

### 5.1. Encode Lessons in Structure
Turns recurring textual feedback into automated enforcement mechanisms `[pstack/skills/correct/SKILL.md:1-32]()`.
*   **Rule:** When catching yourself writing the same instruction twice, encode it as a lint rule, type constraint, or script `[pstack/skills/correct/SKILL.md:7-11]()`.

Sources: `[pstack/skills/correct/SKILL.md:1-32]()`

---

## Implementation Diagrams

### Diagram: Principles to Code Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P1["BuildTheLever"]
        P2["BoundaryDiscipline"]
        P3["UnslopText"]
        P4["ExplainTheNumber"]
    end

    subgraph "CodeEntitySpace"
        S1["pstack/skills/principle-build-the-lever/SKILL.md"]
        S2["pstack/skills/principle-boundary-discipline/SKILL.md"]
        S3["pstack/skills/unslop/SKILL.md"]
        S4["pstack/skills/principle-explain-the-number/SKILL.md"]
    end

    P1 --> S1
    P2 --> S2
    P3 --> S3
    P4 --> S4
```
Sources: `[pstack/skills/principle-build-the-lever/SKILL.md:1-5]`, `[pstack/skills/principle-boundary-discipline/SKILL.md:1-5]`, `[pstack/skills/unslop/SKILL.md:1-6]`, `[pstack/skills/principle-explain-the-number/SKILL.md:1-5]`

### Diagram: The Architectural Enforcement Loop
```mermaid
sequenceDiagram
    participant Agent
    participant Human
    participant System as "Codebase / CI / Compiler"
    
    Human->>Agent: "Corrects recurring error or pattern"
    Agent->>Agent: "Evaluate against Encode Lessons and Type Discipline"
    alt Is Structural Invariant
        Agent->>System: "Implement Lint Rule, Branded Type, or Codemod"
        Agent->>System: "Delete textual instruction"
    end
    System-->>Agent: "Enforce at Build/Test Time"
```
Sources: `[pstack/skills/correct/SKILL.md:7-27]`, `[pstack/skills/principle-type-system-discipline/SKILL.md:7-22]`

---


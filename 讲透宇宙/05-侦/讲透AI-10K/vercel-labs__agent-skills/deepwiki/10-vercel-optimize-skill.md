<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-skills · page 10 vercel-optimize Skill · fetched 2026-11-19 -->

# vercel-optimize Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/vercel-optimize/AGENTS.md](skills/vercel-optimize/AGENTS.md)
- [skills/vercel-optimize/README.md](skills/vercel-optimize/README.md)
- [skills/vercel-optimize/SKILL.md](skills/vercel-optimize/SKILL.md)
- [skills/vercel-optimize/lib/vercel.mjs](skills/vercel-optimize/lib/vercel.mjs)

</details>



The `vercel-optimize` skill provides an observability-first audit pipeline designed to reduce Vercel costs and improve application performance. Unlike general code reviewers, this skill prioritizes production metrics and deterministic analysis to identify high-impact optimizations grounded in actual usage data [skills/vercel-optimize/SKILL.md:10-14]().

## Skill Overview and Prerequisites

The skill activates when a user requests Vercel bill reduction, performance audits, or investigation into specific usage metrics like Function Invocations or Fast Data Transfer [skills/vercel-optimize/SKILL.md:2-5](). It follows a strict "Metrics First" doctrine, refusing to inspect source code until production signals are collected and analyzed [skills/vercel-optimize/SKILL.md:10-12]().

**Key Requirements:**
*   **Vercel CLI v53+**: Required for `vercel metrics` and `vercel contract` support [skills/vercel-optimize/lib/vercel.mjs:10-13]().
*   **Observability Plus**: Necessary for route-level metric-backed recommendations [skills/vercel-optimize/SKILL.md:26]().
*   **Framework Support**: Optimized for Next.js (App/Pages Router) and SvelteKit, with limited support for Nuxt and Astro [skills/vercel-optimize/SKILL.md:34-40]().

For details, see [Skill Overview and Prerequisites](#10.1).

## Audit Pipeline

The optimization process follows a rigid multi-stage pipeline to ensure recommendations are evidence-based and safe to implement.

1.  **Data Ingestion**: `collect-signals.mjs` gathers Vercel metrics, usage, and project configuration [skills/vercel-optimize/SKILL.md:68]().
2.  **Static Analysis**: `scan-codebase.mjs` runs non-metric scanners to find anti-patterns [skills/vercel-optimize/SKILL.md:71]().
3.  **Unification**: `merge-signals.mjs` combines metrics with code scans into a single `signals.json` [skills/vercel-optimize/SKILL.md:72]().
4.  **Gating**: `gate-investigations.mjs` uses deterministic logic to select candidates for deep-dive investigation [skills/vercel-optimize/SKILL.md:15]().
5.  **Quality Control**: The pipeline concludes with `verify-and-regen.mjs` to ensure findings are accurate and citations are valid [skills/vercel-optimize/SKILL.md:17]().

For details, see [Audit Pipeline](#10.2).

### Pipeline Flow and Code Entities

This diagram maps the natural language stages of an audit to the specific scripts and data structures in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Start Audit"] --> B["Data Collection"]
        B --> C["Candidate Selection"]
        C --> D["Deep Dive"]
        D --> E["Report Generation"]
    end

    subgraph "Code Entity Space"
        B1["scripts/collect-signals.mjs"]
        B2["scripts/scan-codebase.mjs"]
        C1["scripts/gate-investigations.mjs"]
        D1["scripts/deep-dive.mjs"]
        E1["lib/report.mjs"]

        B1 -->|"vercel-signals.json"| B3["scripts/merge-signals.mjs"]
        B2 -->|"codebase.json"| B3
        B3 -->|"signals.json"| C1
        C1 -->|"budget-summary.json"| D1
        D1 -->|"reconciled-candidates.json"| E1
    end

    A -.-> B1
```
Sources: [skills/vercel-optimize/SKILL.md:63-73](), [skills/vercel-optimize/SKILL.md:116-120]()

## Signal Collection and Observability Plus

The `collect-signals.mjs` script is the entry point for data. It resolves the Vercel project scope (Team vs. Personal) and verifies the presence of Observability Plus [skills/vercel-optimize/SKILL.md:77-80](). If blockers are detected—such as `no_oplus_probe` or `daily_quota_exceeded`—the skill enters a "Stop-And-Ask" workflow to inform the user of limited audit capabilities [skills/vercel-optimize/SKILL.md:103-105]().

For details, see [Signal Collection and Observability Plus](#10.3).

## Gating, Scoring, and Candidate Selection

Candidate selection is handled by `gate-investigations.mjs`, which applies deterministic thresholds to the collected signals [skills/vercel-optimize/SKILL.md:15](). It evaluates various "gate types" such as `slow_route`, `isr_overrevalidation`, and `cold_start` [skills/vercel-optimize/SKILL.md:3](). This system ensures the agent only investigates issues with high potential ROI, staying within a defined "candidate budget" to prevent context overflow.

For details, see [Gating, Scoring, and Candidate Selection](#10.4).

## Report Generation and Verification

The final output is a structured Markdown report generated via `renderReport` [skills/vercel-optimize/SKILL.md:118](). Every recommendation must include:
*   **What/Why/Fix**: Clear explanation of the issue and the proposed solution.
*   **Impact Tier & Effort**: Estimated cost/performance benefit vs. implementation difficulty.
*   **Citations**: Version-aware links from `references/docs-library.json` [skills/vercel-optimize/SKILL.md:17]().

The `grade-and-verify` step removes any claims that contradict the project's actual configuration [skills/vercel-optimize/README.md:82]().

For details, see [Report Generation and Verification](#10.5).

## Scanners and Static Analysis

Located in `lib/scanners/`, these scripts perform static analysis to find common Vercel anti-patterns that might not be immediately obvious from metrics alone. Detections include:
*   Unoptimized images and large static assets.
*   Missing cache headers or `force-dynamic` usage.
*   `turbo-force-bypass` and date-stamp usage in cache keys.

For details, see [Scanners and Static Analysis](#10.6).

### Scanner Logic Mapping

This diagram shows how static scanners interact with the codebase and contribute to the final audit.

```mermaid
graph LR
    subgraph "Scanners (lib/scanners/)"
        S1["nextjs-scanner.mjs"]
        S2["sveltekit-scanner.mjs"]
        S3["generic-platform-scanner.mjs"]
    end

    subgraph "Detection Logic"
        D1["force-dynamic check"]
        D2["cache-header check"]
        D3["image-optimization check"]
    end

    subgraph "Output"
        O1["codebase.json"]
    end

    S1 --> D1
    S1 --> D2
    S2 --> D2
    S3 --> D3
    D1 --> O1
    D2 --> O1
    D3 --> O1
```
Sources: [skills/vercel-optimize/SKILL.md:34-40](), [skills/vercel-optimize/SKILL.md:71](), [skills/vercel-optimize/README.md:42-61]()

## Playbooks and Support Topics

To handle diverse application archetypes, the skill utilizes "Playbooks" for SaaS, e-commerce, and AI applications [skills/vercel-optimize/SKILL.md:3](). These are complemented by a `support-topics` library that provides deep-dive context on complex subjects like CDN cache safety, database egress, and ISR revalidation caveats.

For details, see [Playbooks and Support Topics](#10.7).

## Voice, Citations, and Safety

The skill adheres to a specific persona defined in `references/voice.md`, emphasizing cost magnitude (e.g., "high impact") over invented exact savings [skills/vercel-optimize/README.md:83](). A redaction layer ensures sensitive tokens are never exposed in chat, and a citation system prevents "hallucinated" documentation by enforcing an allow-list of URLs [skills/vercel-optimize/SKILL.md:17-18]().

For details, see [Voice, Citations, and Safety](#10.8).

---

**Sources:**
* [skills/vercel-optimize/SKILL.md:1-120]()
* [skills/vercel-optimize/lib/vercel.mjs:1-101]()
* [skills/vercel-optimize/README.md:1-92]()
* [skills/vercel-optimize/AGENTS.md:1-49]()

---


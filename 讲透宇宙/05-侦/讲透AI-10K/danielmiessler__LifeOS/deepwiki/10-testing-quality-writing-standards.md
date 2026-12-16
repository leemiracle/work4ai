<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/LifeOS · page 10 Testing, Quality & Writing Standards · fetched 2026-11-19 -->

# Testing, Quality & Writing Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/leak-scan.test.ts](.github/scripts/leak-scan.test.ts)
- [LifeOS/install/LIFEOS/AS3/Probes.ts](LifeOS/install/LIFEOS/AS3/Probes.ts)

</details>



## Purpose and Scope

This page summarizes how LifeOS connects quality expectations to executable checks and documented standards. The available code illustrates two concrete parts of that picture: tests that assert scanner behavior, and outcome probes that inspect real artifacts instead of treating documentation or labels as evidence. For details, see [Testing Doctrine & Harness](#10.1) and [Writing Standards & AI Pattern Detection](#10.2). [LifeOS/install/LIFEOS/AS3/Probes.ts:3-15]() [`.github/scripts/leak-scan.test.ts:1-10`]()

Sources: [LifeOS/install/LIFEOS/AS3/Probes.ts:3-15](), [`.github/scripts/leak-scan.test.ts:1-10`]()

## Quality Philosophy: Executable Evidence

Quality checks should make their evidence and limits explicit. The AS3 probes use exit status to distinguish a held outcome from a failed or unjudgeable one, and explain that a missing artifact reads red rather than green. The leak-scan tests exercise structural rules directly, including cases where secret indirection is intentionally ignored and where allowlisted text suppresses a finding. [LifeOS/install/LIFEOS/AS3/Probes.ts:8-15]() [`.github/scripts/leak-scan.test.ts:8-10`]() [`.github/scripts/leak-scan.test.ts:30-40`]() [`.github/scripts/leak-scan.test.ts:58-65`]()

The wider standards topics—canonical `bun test` practice, CLI-first design, writing-pattern detection, and Freshness—are covered in the child pages. This parent page keeps those topics at the overview level; the provided code excerpts substantiate the examples below, not the full harness or writing-standard rules. For details, see [Testing Doctrine & Harness](#10.1) and [Writing Standards & AI Pattern Detection](#10.2).

Sources: [LifeOS/install/LIFEOS/AS3/Probes.ts:8-15](), [`.github/scripts/leak-scan.test.ts:8-10`](), [`.github/scripts/leak-scan.test.ts:30-40`](), [`.github/scripts/leak-scan.test.ts:58-65`]()

### From Intent to a CLI Probe

The probe interface provides a concrete bridge from a quality question to a named executable entry point: `bun LIFEOS/AS3/Probes.ts` accepts probe names such as `sources` and `health`, with an optional `--json` flag. The probe contract reports whether an outcome held, or whether the outcome or evidence is missing. [LifeOS/install/LIFEOS/AS3/Probes.ts:10-15]()

**Diagram: Quality Question to Probe Entry Point**
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Q["Question: Did the outcome hold?"]
        Evidence["Evidence exists to judge it?"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        CLI["bun LIFEOS/AS3/Probes.ts"]
        Sources["sources"]
        Health["health"]
        Result["ProbeResult"]
        Exit["Exit 0 or 1"]
    end
    Q --> CLI
    CLI --> Sources
    CLI --> Health
    Sources --> Result
    Health --> Result
    Evidence --> Result
    Result --> Exit
```

Sources: [LifeOS/install/LIFEOS/AS3/Probes.ts:10-15]()

## Testing Doctrine & Harness

The available examples show tests asserting behavior at the rule and function level. The leak-scan test imports `scanText` and `allowedSpans`, then checks detection, suppression, and boundary behavior. Separately, `Probes.ts` describes outcome checks over real artifacts and states that absent evidence should not produce a pass. These examples illustrate complementary checks: unit-level rule behavior and outcome-level evidence. [`.github/scripts/leak-scan.test.ts:5-10`]() [`.github/scripts/leak-scan.test.ts:11-28`]() [`.github/scripts/leak-scan.test.ts:58-90`]() [LifeOS/install/LIFEOS/AS3/Probes.ts:5-15`]() 

For the canonical `bun test` doctrine, shared harness, parallel `test/` tree, coverage corpus, and ISA Test Strategy bridge, see [Testing Doctrine & Harness](#10.1). The supplied excerpts do not establish the harness layout or repository-wide test organization.

**Diagram: Test Assertions and Outcome Probes**
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        RuleQuestion["Does scanText catch or suppress the intended finding?"]
        OutcomeQuestion["Does the claimed outcome have artifact evidence?"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        TestFile[".github/scripts/leak-scan.test.ts"]
        Scan["scanText"]
        ProbeFile["LifeOS/install/LIFEOS/AS3/Probes.ts"]
        ProbeNames["sources | health"]
        Result["ProbeResult"]
    end
    RuleQuestion --> TestFile
    TestFile --> Scan
    OutcomeQuestion --> ProbeFile
    ProbeFile --> ProbeNames
    ProbeNames --> Result
```

Sources: [`.github/scripts/leak-scan.test.ts:5-10`](), [`.github/scripts/leak-scan.test.ts:58-90`](), [LifeOS/install/LIFEOS/AS3/Probes.ts:10-15](), [LifeOS/install/LIFEOS/AS3/Probes.ts:22-22`]()

## Writing Standards & Freshness

Writing standards, AI-pattern severity tiers, the No Negations rule, and Freshness conventions are topics for the child page [Writing Standards & AI Pattern Detection](#10.2). The supplied code shows a related quality principle: `Probes.ts` distinguishes declared provenance and confidence from whether a source actually supports an answer, and explicitly notes that the deterministic check cannot judge support. [LifeOS/install/LIFEOS/AS3/Probes.ts:60-67]() [LifeOS/install/LIFEOS/AS3/Probes.ts:92-105]()

The leak-scan tests cover security-oriented structural rules and allowlist behavior; they do not, in the supplied excerpt, demonstrate AI writing-pattern rules. Treat those as separate concerns rather than interpreting leak-scan test cases as evidence of writing-style enforcement. [`.github/scripts/leak-scan.test.ts:10-28`]() [`.github/scripts/leak-scan.test.ts:58-90`]()

For the detailed writing rules, `.help.md` conventions, and Freshness convention, see [Writing Standards & AI Pattern Detection](#10.2).

Sources: [LifeOS/install/LIFEOS/AS3/Probes.ts:60-67](), [LifeOS/install/LIFEOS/AS3/Probes.ts:92-105](), [`.github/scripts/leak-scan.test.ts:10-28`](), [`.github/scripts/leak-scan.test.ts:58-90`]()

---


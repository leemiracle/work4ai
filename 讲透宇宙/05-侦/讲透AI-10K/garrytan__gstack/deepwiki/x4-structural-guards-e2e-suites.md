<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · extra page Structural Guards & E2E Suites · fetched 2026-11-19 -->

# Structural Guards & E2E Suites (5.3.2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/evals.yml](.github/workflows/evals.yml)
- [TODOS.md](TODOS.md)
- [bun.lock](bun.lock)
- [scripts/one-way-doors.ts](scripts/one-way-doors.ts)
- [test/dependency-security.test.ts](test/dependency-security.test.ts)
- [test/fixtures/golden/claude-ship-SKILL.md](test/fixtures/golden/claude-ship-SKILL.md)
- [test/fixtures/golden/codex-ship-SKILL.md](test/fixtures/golden/codex-ship-SKILL.md)
- [test/fixtures/golden/factory-ship-SKILL.md](test/fixtures/golden/factory-ship-SKILL.md)
- [test/helpers/carve-guards.ts](test/helpers/carve-guards.ts)
- [test/helpers/touchfiles-data.ts](test/helpers/touchfiles-data.ts)
- [test/one-way-doors.test.ts](test/one-way-doors.test.ts)
- [test/skill-e2e-design.test.ts](test/skill-e2e-design.test.ts)
- [test/skill-e2e-review.test.ts](test/skill-e2e-review.test.ts)
- [test/skill-e2e-workflow.test.ts](test/skill-e2e-workflow.test.ts)
- [test/skill-routing-e2e.test.ts](test/skill-routing-e2e.test.ts)

</details>



This page details the structural guards, one-way-door checks, context-budget ratchets, dependency security tests, hook-script tests, golden fixtures, and the end-to-end (E2E) skill and routing suites within the gstack codebase. It also explains the GitHub Actions workflows that run these tests and their roles in ensuring the integrity, security, and correctness of the system workflows.

---

## 1. Purpose and Scope

The gstack project relies on a series of layered tests and guardrails to maintain reliability across its specialized cognitive skill workflows and multi-host AI integration. This encompasses:

- **Structural Guards**: Carving skeletons of skills (`SKILL.md`) into mandatory and optional sections to manage token budgets and control workflow complexity.
- **One-Way-Door Checks**: Safety checks to prevent destructive or irreversible operations from executing without explicit confirmation.
- **Context-Budget Ratchets**: Monitoring and enforcing limits on skill prompt size to control token usage while preserving critical behavior.
- **Dependency Security Tests**: Automated scanning to detect supply chain risks or vulnerable dependencies.
- **Hook-Script Tests**: Validations related to system hook scripts to ensure build, deploy, and runtime correctness.
- **Golden Fixtures**: Canonical test data driving behavior tests with known baseline inputs and expected outcomes.
- **Skill E2E and Routing Suites**: Full-scenario, real-workflow tests against key skills (`ship`, `review`, `document-release`, etc.) to validate logical correctness and integration.
- **GitHub Actions E2E Workflows**: Continuous Integration (CI) pipelines automating all the above tests with controlled concurrency, resource usage, and environment preparation.

This page is a leaf node in the wiki architecture, focusing on exhaustive technical detail regarding these systems and their integration points with the rest of gstack.

---

## 2. Structural Guards: Carve Guards and Skeleton Management

Gstack employs a "carved skill" system where large skill definitions (`SKILL.md`) are split ("carved") into smaller, manageable sections. This process helps with:

- Reducing the size of the main skeleton `SKILL.md` to fit strict token limits.
- Enabling on-demand reads of only relevant sections per scenario or test run.
- Ensuring essential invariants and dispatch rules remain in the loaded skeleton for operational correctness.

### The Carve Guards Registry

The central source of truth for carved skills is in `test/helpers/carve-guards.ts`. This pure data module registers each carved skill, listing:

- **Skill Name**: The skill being carved.
- **Expected Sections**: Section file names expected to be carved out and loaded on-demand.
- **Required Reads**: Subset of sections a specific test scenario must read.
- **Scenario**: A textual prompt driving a real `claude -p` run that exercises a stop-read path.
- **Static Invariants**: Substrings that must remain always in the skeleton, or must move to sections, ensuring dispatch gates and behavior are preserved.
- **Behavioral Mode**: Indicates whether the guard is exercised via plan fixtures, prompt-driven runs, or external bespoke tests.
- **Size Limits**: Byte size limits on skeleton and union of skeleton plus sections to prevent unbounded growth.
- **Must-Contain**: Critical content phrases to ensure preservation of expected behavior.

This registry supports multiple test layers (unit, behavioral, gate, periodic), enforcing carving correctness and guarding against silent regressions or expansions.

#### Example of "ship" Skill Carve Guard

For the `ship` skill (release engineering), the carve guard enforces reading of critical sections like `review-army.md` and `changelog.md`. It anchors critical phrases including version strings and handoff instructions in the skeleton [test/helpers/carve-guards.ts:98–140]().

---

## 3. One-Way-Door Checks: Preventing Unsafe Auto-Decisions

### Purpose

One-way-door checks ensure that destructive or non-reversible operations are always explicitly asked to the user, never auto-decided or silently approved. This is a crucial safety layer in `AskUserQuestion` interactions, which require human-in-the-loop confirmation for operations like deleting files, force-pushing git branches, revoking credentials, or rolling back deployments.

### Implementation

The primary safety gate is declared in the skill's question registry via the `door_type` field, but as a secondary safeguard, `scripts/one-way-doors.ts` implements keyword-pattern matching for unregistered ad-hoc questions. This fallback analyzes question summaries for destructive keywords (e.g., `rm -rf`, `delete`, `force push`, `revoke token`).

- The check classifies questions as:
  - **One-way**: Must always ask user.
  - **Two-way**: Can be suppressed or auto-decided based on user preference.

- Some skill-category pairs (like `cso:approval` or `land-and-deploy:approval`) are hardcoded as always one-way.

- This classifier uses a conservative regexp list to avoid false negatives; false positives are safer, causing extra prompts rather than missed checks.

### Testing

Unit tests in `test/one-way-doors.test.ts` rigorously verify that all credential rotate/revoke/reset patterns are captured, including singular/plural forms and varying noun phrases, preventing any silent bypasses.

### Data Flow

When `AskUserQuestion` fires:

1. Check registry for `door_type`.
2. If unknown, run keyword pattern match from `one-way-doors.ts`.
3. Result determines if question must be posed.

This layered check reduces risks of destructive errors during automatic skill runs.

---

## 4. Context-Budget Ratchet and Behavioral Guards

To control prompt size and model token budget consumption, gstack uses a context-budget ratchet:

- **Carve Guards** specify max skeleton size and union size limits; these are observed during skill publishing and test runs.
- Token budgets are monitored, with special focus on "static invariants" that must remain visible early in the skill, mainly dispatch directives and gate markers.
- Behavioral test scenarios invoke skill runs on fixtures or crafted prompts, asserting the correct sections are read and the final output respects budget constraints.

The ratchet design prevents prompt growth drift by asserting identity or strict bounds on skeleton-and-sections size and content per commit.

---

## 5. Dependency Security and Hook-Script Tests

Beyond skill correctness, gstack enforces security and build integrity:

- **Dependency Security Tests** (located in `test/dependency-security.test.ts`) scan dependencies for vulnerabilities or supply-chain risks using automated tools.
- **Hook-Script Tests** validate pre-commit, install, and deploy hook scripts ensuring they function properly and do not break the CI/CD flow.
- These tests ensure the overall environment remains reliable and secure against external and internal threats.

---

## 6. Golden Fixtures for Validation

Golden fixtures are canonical test data sets that verify behavioral correctness of skills under known conditions:

- Stored under `test/fixtures/golden/`, e.g., `factory-ship-SKILL.md`.
- These provide consistent skill skeletons and section excerpts that the E2E tests operate on for deterministic validation.
- They serve as the baseline for performance, correctness, and behavioral invariants.

---

## 7. Skill E2E and Routing Test Suites

Gstack's main behavioral validation occurs through full-scenario E2E tests, implemented in files like:

- `test/skill-e2e-review.test.ts`: Exercises the `/review` skill on a real git repo with vulnerable code injected, confirming detection of security issues like SQL injection [test/skill-e2e-review.test.ts:21-95]().

- `test/skill-e2e-workflow.test.ts`: Validates multi-step document release workflows against a real git branch, verifying changelog protection and README updates [test/skill-e2e-workflow.test.ts:20-126]().

- Additional suites include skills like `/document-release`, `/ship` (release workflow with clones and bare remotes), routing validation, and browse-driven skills.

These tests:

- Prepare temporary git repositories and file states.
- Extract minimal skill sections for performance and fidelity.
- Run the skill prompt executions with real files and mocks.
- Capture and assert output correctness and side effects (file writes, git commits).

They provide crucial behavioral gate coverage preventing regressions in core workflows.

---

## 8. GitHub Actions Workflows Running E2E Evaluations

The `.github/workflows/evals.yml` configures CI runners for the above test suites:

- **Build Image Step**: Builds a Docker image with a pre-baked toolchain and dependencies, caching layers using lockfiles for efficiency [`.github/workflows/evals.yml:19-86`]().
- **Plan Slices Step**: Splits the test manifest into "sliced lane" shards to reduce total runtime and allow parallel coverage.
- **Eval Slices Step**: Runs the sliced tests concurrently across runners with concurrency controls and resource limits.

This CI architecture ensures that every PR and selected commit undergoes rigorous gate testing for skill accuracy, security, and integration fidelity before merges.

---

## 9. Merkle-Diagram: Architectural Overview of Structural Guards and E2E Integration

```mermaid
graph TD
  NL1["Natural Language Intent: 'Ship code', 'Review PR', 'Deploy'"]
  NL2["Skill Workflow Markdowns: SKILL.md + sections/*.md"]
  CE1["Carve Guards Registry (test/helpers/carve-guards.ts)"]
  CE2["AskUserQuestion One-Way-Door Classifier (scripts/one-way-doors.ts)"]
  CE3["Skill E2E Test Suites (test/skill-e2e-*.test.ts)"]
  CE4["Golden Fixtures (test/fixtures/golden/*.md)"]
  CE5["CI Workflows (.github/workflows/evals.yml)"]
  CE6["Dependency Security & Hook-Script Tests (test/dependency-security.test.ts)"]

  NL1 --> NL2
  NL2 --> CE1
  NL1 --> CE2
  CE1 --> CE3
  CE4 --> CE3
  CE3 --> CE5
  CE6 --> CE5

  style NL1 fill:#f9f,stroke:#333,stroke-width:1px
  style CE1 fill:#bbf,stroke:#333,stroke-width:1px
  style CE2 fill:#cfc,stroke:#333,stroke-width:1px
  style CE3 fill:#ffc,stroke:#333,stroke-width:1px
  style CE4 fill:#fcc,stroke:#333,stroke-width:1px
  style CE5 fill:#8ef,stroke:#333,stroke-width:1px
  style CE6 fill:#fea,stroke:#333,stroke-width:1px
```

This diagram shows the flow from natural language user intent through skill markdown carving, question classification to ensure safe interaction, skill E2E tests driven by golden fixtures, supported by dependency security and hook-script tests, all orchestrated by the GitHub Actions workflows.

---

## 10. Merkle-Diagram: Data Flow in One-Way-Door Classification

```mermaid
graph LR
  A["AskUserQuestion fired"]
  B["Question ID lookup in Registry"]
  C["Registry Door Type: one-way or two-way"]
  D["If unknown, apply Keyword Patterns from one-way-doors.ts"]
  E["Final Classification: one-way or two-way"]
  F["Prompt user or auto-decide safely"]

  A --> B
  B -->|Found| C --> E
  B -->|Not found| D --> E
  E --> F
```

This exactly models the logic in `scripts/one-way-doors.ts` that ensures destructive operations are confirmed safely.

---

## 11. Summary

- Structural guards managed by the carve guard registry systematically partition skills into skeletons and sections, preserving key invariants and budgets.
- One-way-door question classification in `scripts/one-way-doors.ts` protects from irreversible actions without explicit user confirmation.
- Behavioral and budget ratchets maintain token usage discipline and correctness.
- Dependency security and hook-script tests add layers of supply chain and operational safety.
- Golden fixtures supply immutable test baselines.
- Skill E2E tests simulate real workflows driving realistic, scenario-grounded validation.
- GitHub Actions orchestrate all tests continuously with robust concurrency and caching.

Together these components form a tightly integrated, multifaceted safety and correctness framework essential for a system orchestrating AI-hosted cognitive modes and delivery workflows.

---

## References and Sources

- `test/helpers/carve-guards.ts` [test/helpers/carve-guards.ts:1-140]()
- `scripts/one-way-doors.ts` [scripts/one-way-doors.ts:1-166]()
- `test/one-way-doors.test.ts` [test/one-way-doors.test.ts:1-92]()
- `test/skill-e2e-review.test.ts` [test/skill-e2e-review.test.ts:1-95]()
- `test/skill-e2e-workflow.test.ts` [test/skill-e2e-workflow.test.ts:1-126]()
- `test/fixtures/golden/factory-ship-SKILL.md` [test/fixtures/golden/factory-ship-SKILL.md:1-140]()
- `.github/workflows/evals.yml` [.github/workflows/evals.yml:1-148]()

---


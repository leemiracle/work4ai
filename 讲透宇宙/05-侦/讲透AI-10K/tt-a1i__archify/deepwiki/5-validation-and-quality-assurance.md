<!-- source: DeepWiki mcp.deepwiki.com · repo tt-a1i/archify · page 5 Validation and Quality Assurance · fetched 2026-11-19 -->

# Validation and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/renderers/architecture/labels.mjs](archify/renderers/architecture/labels.mjs)
- [archify/renderers/architecture/render-architecture.mjs](archify/renderers/architecture/render-architecture.mjs)
- [archify/renderers/dataflow/render-dataflow.mjs](archify/renderers/dataflow/render-dataflow.mjs)
- [archify/renderers/lifecycle/README.md](archify/renderers/lifecycle/README.md)
- [archify/renderers/lifecycle/render-lifecycle.mjs](archify/renderers/lifecycle/render-lifecycle.mjs)
- [archify/renderers/shared/geometry.mjs](archify/renderers/shared/geometry.mjs)
- [archify/renderers/shared/route-quality.mjs](archify/renderers/shared/route-quality.mjs)
- [archify/renderers/workflow/render-workflow.mjs](archify/renderers/workflow/render-workflow.mjs)
- [archify/scripts/check-render-output.mjs](archify/scripts/check-render-output.mjs)
- [package.json](package.json)
- [scripts/run-browser-tests.mjs](scripts/run-browser-tests.mjs)
- [scripts/run-tests.mjs](scripts/run-tests.mjs)
- [scripts/test-runner-options.mjs](scripts/test-runner-options.mjs)
- [test/browser-gate.test.mjs](test/browser-gate.test.mjs)
- [test/compatibility-gate.test.mjs](test/compatibility-gate.test.mjs)
- [test/lifecycle-layout.test.mjs](test/lifecycle-layout.test.mjs)
- [test/release-package-gates.test.mjs](test/release-package-gates.test.mjs)
- [test/repository-evidence-types.test.mjs](test/repository-evidence-types.test.mjs)
- [test/repository-test-runner.test.mjs](test/repository-test-runner.test.mjs)

</details>



Archify employs a robust multi-layer validation system designed to guarantee that diagrams are valid by structure, visually clear, and free of layout defects. This is especially critical because the system integrates LLM-driven coordinate placement where mistakes in visual semantics or spatial organization can occur. The validation pipeline acts as a safety net providing both mechanical correctness and detailed feedback to guide iterative refinement.

## Multi-Layer Validation Overview

The validation workflow comprises several distinct phases, each responsible for enforcing different constraints on the diagram input and output. Together they ensure end-to-end correctness from JSON IR to polished SVG visual output.

| Layer               | Code Module / Script              | Responsibility                                                                                   |
| ------------------- | -------------------------------- | ----------------------------------------------------------------------------------------------- |
| **Schema Validation**| `ajv` validators, `cli.mjs`      | Ensures the input JSON conforms to the expected schema: correct types, required fields, enums.  |
| **Layout and Composition Gates** | Typed diagram renderers (e.g. `render-architecture.mjs`, `render-dataflow.mjs`) | Enforce geometry rules specific to diagram types: boundary padding, overlap avoidance, label fit. |
| **Post-Render Artifact Checking** | `scripts/check-render-output.mjs`                   | Inspects the final SVG artifact for rendering anomalies such as non-finite numbers, diagonal arrows, legend collisions. |
| **Testing and CI Infrastructure**     | `test/` directory scripts, GitHub Actions workflows   | Provides a large suite of tests (golden file, layout rules, browser-based visual checks) and enforces quality at CI/CD gates. |

### High-Level Validation Data Flow

This diagram illustrates the relationship between natural language concepts (like "JSON IR" or "validation") and their specific code entities inside Archify.

```mermaid
graph LR
  subgraph "Natural Language Space"
    JSON_IR["JSON IR Input"]
    ValidationLogic["Validation Logic"]
    PostRenderChecks["Post-Render Artifact Checker"]
    TestInfra["Testing & CI Infrastructure"]
  end

  subgraph "Code Entity Space"
    CLI("bin/archify.mjs")
    Validator("validator.mjs + ajv schemas")
    RenderArch("renderers/architecture/render-architecture.mjs")
    RenderDataflow("renderers/dataflow/render-dataflow.mjs")
    CheckOutput("scripts/check-render-output.mjs")
    TestSuite("test/*.test.mjs + run-tests.mjs")
    GitHubActions("github/workflows/ci.yml, release.yml, dsh.yml")
  end

  JSON_IR -->|input JSON validated| CLI
  CLI -->|calls ajv validate| Validator
  CLI -->|loads diagram| RenderArch
  CLI -->|loads diagram| RenderDataflow
  RenderArch -->|geometry/layout checks| Validator
  RenderDataflow -->|geometry/layout checks| Validator
  CLI -->|check cmd| CheckOutput
  CheckOutput -->|analyzes SVG output| PostRenderChecks
  TestInfra -->|runs tests| TestSuite
  TestInfra -->|CI gates| GitHubActions
  Validator -->|schemas| JSON_IR
```

Sources: [archify/renderers/architecture/render-architecture.mjs:60-80](), [archify/scripts/check-render-output.mjs:1-137](), [archify/renderers/dataflow/render-dataflow.mjs:8-23](), [scripts/run-tests.mjs:1-53]()

---

## 1. Post-Render Artifact Checker

The last line of defense is the **Post-Render Artifact Checker** implemented in `scripts/check-render-output.mjs`. This node script performs a detailed scan of the generated HTML, focusing on the embedded SVG representation of the diagram.

Key responsibilities include:

- **Single SVG Block**: Validates there is exactly one `<svg>` element in the HTML output.
- **Finite Value Enforcement**: Searches for illegal `NaN`, `undefined`, or `Infinity` tokens within numeric SVG attributes which could cause rendering crashes or visual corruption.
- **Orthogonal Arrow Rule**: Detects any diagonal line segments in arrows that are expected to be strictly orthogonal or explicitly styled straight routes. Diagonal segments often indicate routing bugs.
- **Legend Clearance**: Ensures arrows or labels do not overlap the reserved legend area, preserving clarity.
- **Crossing and Corridor Analysis**: Uses geometry utilities to identify ambiguous routing corridors, border routing issues, and excessive route bends or stretch.
- **Desktop Readability Enforcement**: For diagrams marked with showcase or strict quality profiles, it projects label font sizes to a standard viewport and flags insufficiently legible text.

The checker can be executed directly via CLI with a command like:

```bash
node scripts/check-render-output.mjs output/diagram.html
```

For in-depth details, see the child page: [Post-Render Artifact Checker](#5.1).

Sources: [archify/scripts/check-render-output.mjs:1-151](), [archify/scripts/check-render-output.mjs:130-149]()

---

## 2. Testing Infrastructure

Archify maintains a comprehensive test suite to verify correctness across all layers:

- **Golden-File Regression**: Tests compare rendered artifacts against known good HTML/SVG snapshots to detect regressions in output visuals.
- **Layout Rules Coverage**: Targeted tests in the `layout-rules.test.mjs` file execute layout enforcement functions and assert clear, actionable diagnostics for violations like node overlap or label collision.
- **Artifact Checker Tests**: Validates that the post-render checking script correctly identifies all known artifact anomalies.
- **Browser/Headless Tests**: Browser-based tests run with Chromium (controlled in `scripts/run-browser-tests.mjs`) inspect final rendered artifacts in a real environment for runtime verification.
- **CLI Integration Tests**: Exercises the CLI subcommands including `render`, `validate`, and `check` in isolated conditions.
- **Fixture Management**: Tests operate on fixtures in the `examples/` folder for realistic coverage, including degraded mode and schema migration cases.

To run the full test suite, simply use:

```bash
node scripts/run-tests.mjs
```

For a detailed exploration, consult: [Testing Infrastructure](#5.2).

Sources: [scripts/run-tests.mjs:1-53](), [test/lifecycle-layout.test.mjs:1-75](), [scripts/run-browser-tests.mjs:1-52]()

---

## 3. CI/CD and Distribution

Automated quality assurance is enforced in Archify’s continuous integration pipeline hosted on GitHub Actions:

- **Scope Selection and Parallelism**: The CI workflow identifies affected tests and runs them efficiently based on changed files to optimize time.
- **Multi-Version Node Testing**: Ensures the codebase operates correctly on multiple Node.js versions (20 and 22).
- **Build and Zip Validation**: Confirms the checked-in `archify.zip` skill archive matches the current source exactly, essential for delivery and release integrity.
- **Release Automation**: Automated workflows perform packaging, versioning, staging, and enforcement of deterministic builds to avoid accidental drift.
- **Quality Gates**: Checks include package smoke tests, identity verification, and `skill-update` manifest validations.

The workflows can be found in the repository’s `.github/workflows/` directory and are triggered automatically on PRs and releases.

For a full description, see: [CI/CD and Distribution](#5.3).

Sources: (described in summary, see repo `.github/workflows/`)

---

## 4. Actionable Feedback Loop for LLM-Driven Repair

A key feature of Archify's validation system is its ability to provide **Actionable Validator Hints** when layout or schema errors occur. Rather than simply failing, validation routines leverage diagnostics extended with:

- **Suggested Fix Coordinates**: Precise x/y adjustments or resize hints.
- **Annotated Instance Paths**: Pointer paths within the JSON schema structure to the erroneous data.
- **Structured Repair Receipts**: Machine-readable objects summarizing issues and fix propositions.

This is particularly vital for LLM-driven iteration where the agent skill can consume validation feedback to refine JSON IR diagrams in a closed loop.

### Validation Execution Example (Overlap)

```mermaid
sequenceDiagram
    participant AgentLLM as Agent (LLM)
    participant CLI as "bin/archify.mjs"
    participant Renderer as "render-dataflow.mjs"
    participant Geometry as "geometry.mjs"

    AgentLLM->>CLI: Submit JSON IR with overlapping nodes
    CLI->>Renderer: Invoke layout validation
    Renderer->>Geometry: Call rectsOverlap(nodeA, nodeB)
    Geometry-->>Renderer: Returns true (overlap detected)
    Renderer->>CLI: throwDiagnosticProblems({ detail: "nodes too close", fix: {...} })
    CLI-->>AgentLLM: Output hint with precise remediation coordinates
```

This form of communication enables automated or assisted repair workflows where visual defects discovered by the system can guide corrective actions effectively.

---

## Summary

Archify’s validation and quality assurance system is designed for layered defense:

- **Schema Validation** ensures input JSON integrity.
- **Layout and Composition Gates** enforce correct visual relationships and spacing.
- **Post-Render Artifact Checks** catch errors invisible in JSON but manifest in rendered SVG.
- **Extensive Testing and CI** guarantees reliability over time and across environments.

These layers enable Archify to deliver professional-grade diagrams trusted in both human and automated workflows.

---

## See Also

- [Post-Render Artifact Checker](#5.1)
- [Testing Infrastructure](#5.2)
- [CI/CD and Distribution](#5.3)

---

Sources:

- [archify/renderers/architecture/render-architecture.mjs:50-80]()
- [archify/renderers/dataflow/render-dataflow.mjs:8-23]()
- [archify/scripts/check-render-output.mjs:1-151]()
- [scripts/run-tests.mjs:1-53]()
- [scripts/run-browser-tests.mjs:1-52]()
- [test/lifecycle-layout.test.mjs:1-75]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo ShadowSwaps/REA-Reconstruction-Companion · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/README.md](evals/README.md)
- [install.mjs](install.mjs)
- [manifest.json](manifest.json)

</details>



This page provides exact technical definitions, architectural context, and code pointers for codebase-specific terms, functions, and concepts used throughout the `REA-Reconstruction-Companion` repository. 

Sources: [README.md:1-98](), [INSTALL.md:1-40](), [install.mjs:1-309]()

---

## Terminology Reference

### REA (Reverse-Engineer-Anything)
The companion upstream reverse-engineering engine (`reverse-engineer-anything`) maintained at `https://github.com/morluto/rea`. REA supplies the baseline reverse-engineering tools, evidence gathering workflows, and structural decomposition patterns. The companion builds upon REA by adding reconstruction planning, architecture design, and validation methodologies [README.md:1-62]().
- **Code Pointer:** [`install.mjs:122-123`](), [`integration/rea-companion.md:1-40`]().
- Sources: [README.md:1-62](), [install.mjs:122-123]()

### Agent Skill
A structured instruction set packaged in the [Agent Skills format](https://agentskills.io/specification), comprising a `SKILL.md` file accompanied by reference manuals. It allows AI coding agents to execute specialized multi-step workflows like reconstruction planning, interface contracting, and behavioral testing without requiring external package dependencies or paid model APIs [README.md:91-98](), [skills/rea-reconstruction-companion/SKILL.md:1-50]().
- **Code Pointer:** [`skills/rea-reconstruction-companion/SKILL.md:1-30`](), [`manifest.json:14`]().
- Sources: [README.md:91-98](), [skills/rea-reconstruction-companion/SKILL.md:1-30]()

### Evidence Carrier
The specific file, protocol stream, data structure, binary module, or execution trace supplied by the user as raw input for software understanding and reconstruction. The skill classifies evidence carriers to separate original implementation artifacts from target functional requirements [README.md:44-56](), [evals/cases.md:1-40]().
- **Code Pointer:** [`skills/rea-reconstruction-companion/SKILL.md:15-45`](), [`evals/cases.md:1-25`]().
- Sources: [README.md:44-56](), [evals/cases.md:1-40]()

### Integration Block
A marked instruction block injected into an existing REA skill file (`SKILL.md`) using strict HTML comment markers (`<!-- rea-reconstruction-companion:begin -->` and `<!-- rea-reconstruction-companion:end -->`). This establishes bidirectional routing so that relevant REA reconstruction tasks automatically invoke the companion [README.md:76-90](), [install.mjs:9-12]().
- **Code Pointer:** [`install.mjs:9-12`](), [`install.mjs:122-136`](), [`integration/rea-companion.md:1-50`]().
- Sources: [README.md:76-90](), [install.mjs:9-136]()

### Receipt
A cryptographic or file-system record generated during installation (`install.mjs`) or evaluation (`evals/check.mjs`) detailing installed paths, file hashes, timestamps, and applied patch operations. Receipts ensure determinism and auditability across installation runs.
- **Code Pointer:** [`install.mjs:200-250`](), [`tests/install.test.mjs:1-50`]().
- Sources: [install.mjs:200-250](), [tests/install.test.mjs:1-50]()

### No-Charge Rule
A strict operational policy enforced across the skill instructions and installer scripts that forbids initiating actions capable of incurring costs (e.g., paid API calls, cloud storage subscriptions, automated CI runs, paid model trials, or metered tool activations). Local tools and local evidence caches take priority [README.md:34-37](), [README.md:95-98]().
- **Code Pointer:** [`README.md:34-37`](), [`evals/README.md:5-11`]().
- Sources: [README.md:34-37](), [evals/README.md:5-11]()

### Candidate Module
An isolated JavaScript module implementing a reconstruction candidate that is subjected to behavioral evaluation against functional or cryptographic oracles via `evals/check.mjs` and `evals/worker.mjs` [evals/README.md:1-12](), [evals/check.mjs:1-63]().
- **Code Pointer:** [`evals/check.mjs:1-60`](), [`evals/worker.mjs:1-70`]().
- Sources: [evals/README.md:1-12](), [evals/check.mjs:1-63]()

### evaluate(input)
The mandatory export function required on any candidate module loaded by the evaluation harness. It accepts a JSON-compatible input object representing a specific fixture, executes the reconstructed logic deterministically, and returns a JSON-compatible result [evals/README.md:1-12](), [evals/check.mjs:40-63]().
- **Code Pointer:** [`evals/check.mjs:45-85`](), [`evals/worker.mjs:30-75`]().
- Sources: [evals/README.md:1-12](), [evals/check.mjs:45-63]()

### Oracle
An executable specification or deterministic ground-truth validator defined in `evals/oracles.mjs` that compares candidate outputs against expected boundary conditions, known cryptographic vectors, or framed binary formats [evals/oracles.mjs:1-100](), [evals/README.md:14-31]().
- **Code Pointer:** [`evals/oracles.mjs:1-100`](), [`evals/check.mjs:90-140`]().
- Sources: [evals/README.md:14-31](), [evals/oracles.mjs:1-100]()

### Fixture
Static test data inputs (such as binary frames, arithmetic ranges, workflow sequences, or RFC 8439 byte vectors) stored in `evals/fixtures/` and processed by the evaluation harness to test reconstruction correctness [evals/README.md:20-31](), [evals/fixtures/rfc8439.json:1-10]().
- **Code Pointer:** [`evals/fixtures/rfc8439.json:1-50`](), [`evals/oracles.mjs:1-50`]().
- Sources: [evals/README.md:20-31](), [evals/fixtures/rfc8439.json:1-10]()

### Envelope
The structured JSON inter-process communication (IPC) container used between `evals/check.mjs` and `evals/worker.mjs` to transmit execution outcomes, candidate return values, exception types, and error diagnostics safely across process boundaries [evals/worker.mjs:1-34](), [tests/evals.test.mjs:1-60]().
- **Code Pointer:** [`evals/worker.mjs:1-80`](), [`tests/evals.test.mjs:1-60`]().
- Sources: [evals/README.md:38-51](), [evals/worker.mjs:1-34]()

### Harness-Error
An evaluation status indicating that the evaluation worker process timed out, exceeded output stream limits, failed to load or run, or returned a malformed worker envelope. When a harness-error occurs, no comparison outcome is attributed to individual fixtures [evals/README.md:42-50](), [evals/check.mjs:63]().
- **Code Pointer:** [`evals/README.md:47-50`](), [`evals/check.mjs:110-145`]().
- Sources: [evals/README.md:42-50](), [evals/check.mjs:63]()

### Comparisons-Passed
The successful evaluation status reported by `evals/check.mjs` when every fixture in a test case returns a JSON value matching the expected oracle output. This indicates functional equivalence for the tested corpus, while human review of wider requirements remains pending [evals/README.md:42-44](), [evals/check.mjs:63]().
- **Code Pointer:** [`evals/README.md:42-44`](), [`evals/check.mjs:130-160`]().
- Sources: [evals/README.md:42-44](), [evals/check.mjs:63]()

### planInstall / applyInstall / patchRea
Core internal functions exported by `install.mjs`. `planInstall` validates package checksums, path safety, and symbolic links without making modifications. `applyInstall` executes the file writes, backups, and lock file updates. `patchRea` manages the integration block injection into REA skill files [install.mjs:1-309]().
- **Code Pointer:** [`install.mjs:58-140`](), [`install.mjs:141-250`]().
- Sources: [install.mjs:1-309]()

### Dry-Run
An installation execution mode (`--dry-run`) where `install.mjs` performs all path resolution, manifest verification, and patch planning steps but bypasses actual file writing and directory creation, outputting an execution preview instead [install.mjs:250-290](), [INSTALL.md:1-40]().
- **Code Pointer:** [`install.mjs:255-285`](), [INSTALL.md:1-40]().
- Sources: [install.mjs:250-290](), [INSTALL.md:1-40]()

### Replace Flag
A command-line flag (`--replace`) passed to `install.mjs` that permits overwriting an existing companion installation directory (`skills/rea-reconstruction-companion`) when upgrading or reinstalling [INSTALL.md:30-40](), [install.mjs:260-295]().
- **Code Pointer:** [`install.mjs:260-295`](), [INSTALL.md:30-40]().
- Sources: [INSTALL.md:30-40](), [install.mjs:260-295]()

### Install Lock
A synchronization mechanism utilized by the installer to prevent concurrent modifications or conflicting write operations to the target agent skills directory [install.mjs:200-240](), [tests/install.test.mjs:180-220]().
- **Code Pointer:** [`install.mjs:200-240`](), [`tests/install.test.mjs:180-220`]().
- Sources: [install.mjs:200-240](), [tests/install.test.mjs:180-220]()

### Manifest
The cryptographic inventory file (`manifest.json`) generated by `scripts/manifest.mjs` that maps every repository file path to its SHA-256 hash. The installer validates loaded files against this manifest prior to deployment [manifest.json:1-43](), [scripts/manifest.mjs:1-24]().
- **Code Pointer:** [`manifest.json:1-43`](), [`scripts/manifest.mjs:1-80`]().
- Sources: [manifest.json:1-43](), [scripts/manifest.mjs:1-24]()

### C2PA
Coalition for Content Provenance and Authenticity standards, referenced within cryptographic and validation reference manuals to ensure content provenance tracking and secure verifiable artifact claims during software reconstruction [skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:1-31]().
- **Code Pointer:** [`skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:1-40`]().
- Sources: [skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:1-31]()

### CodeQL
GitHub's semantic code analysis engine configured via `.github/workflows/codeql.yml` to perform multi-language security scanning and static analysis on repository code and scripts [`.github/workflows/codeql.yml:1-60`]().
- **Code Pointer:** [`.github/workflows/codeql.yml:1-60`]().
- Sources: [`.github/workflows/codeql.yml:1-60]()`

### Release Request
A formal GitHub issue template (`.github/ISSUE_TEMPLATE/release-request.md`) utilized by contributors to propose new versions, requiring explicit repository owner review and cryptographic asset validation before merge and release tagging [`.github/ISSUE_TEMPLATE/release-request.md:1-45`](), [scripts/build_release.py:1-38]().
- **Code Pointer:** [`.github/ISSUE_TEMPLATE/release-request.md:1-45`](), [`scripts/build_release.py:1-70`]().
- Sources: [`.github/ISSUE_TEMPLATE/release-request.md:1-45`](), [scripts/build_release.py:1-38]()

---

## Architecture-to-Code Mappings

To bridge natural language concepts to concrete code entities, the following diagrams illustrate how evaluation harness routines and installer pipelines execute within the repository.

### Diagram: Evaluation Harness Code Flow
```mermaid
flowchart TD
    A["NaturalLanguageTask"] --> B["evals/check.mjs"]
    B --> C["evals/oracles.mjs"]
    B --> D["evals/worker.mjs"]
    D --> E["evaluate(input)"]
    E --> F["WorkerEnvelopeJSON"]
    F -->|ComparisonResult| G["evals/README.md Status Taxonomy"]
```
Sources: [evals/check.mjs:1-63](), [evals/worker.mjs:1-34](), [evals/oracles.mjs:1-100]()

### Diagram: Installation and Patching Pipeline
```mermaid
flowchart TD
    A["CLIInvocation"] --> B["install.mjs"]
    B --> C["planInstall()"]
    C --> D["manifest.json"]
    C --> E["applyInstall()"]
    E --> F["patchRea()"]
    F --> G["BEGIN and END Markers"]
```
Sources: [install.mjs:1-309](), [manifest.json:1-43]()
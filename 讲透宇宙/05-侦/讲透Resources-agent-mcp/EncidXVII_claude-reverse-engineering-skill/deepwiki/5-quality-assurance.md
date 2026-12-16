<!-- source: DeepWiki mcp.deepwiki.com · repo EncidXVII/claude-reverse-engineering-skill · page 5 Quality Assurance · fetched 2026-11-16 -->

# Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [evals/README.md](evals/README.md)
- [tests/test_scripts.py](tests/test_scripts.py)

</details>



The `claude-reverse-engineering-skill` repository maintains correctness, platform portability, and behavioral safety through a strict quality assurance framework. This framework consists of a dependency-free test runner, a multi-platform continuous integration (CI) workflow, and dual evaluation sets for prompt triggering and policy enforcement. 

For deep technical details on individual components, refer to the child pages:
- Test routines and synthetic fixtures: [Test Suite (tests/test_scripts.py)](#5.1)
- CI jobs, matrix execution, and pinned integrations: [CI: validate.yml](#5.2)
- Prompt optimization and behavioral evaluation scopes: [Evals (trigger and behavioral)](#5.3)

```mermaid
graph TD
    sub-title1["QA Pipeline Architecture to Code Mapping"]
    sub-title1 --- A[""Dependency-Free Test Suite""] --> B[""tests/test_scripts.py:1-58""]
    sub-title1 --- C[""Multi-Platform CI Matrix""] --> D["".github/workflows/validate.yml:1-37""]
    sub-title1 --- E[""Pinned Ghidra Headless Job""] --> F["".github/workflows/validate.yml:78-140""]
    sub-title1 --- G[""Eval Behavioral Sets""] --> H[""evals/README.md:1-21""]

    style sub-title1 fill:none,stroke:none
```
Sources: [tests/test_scripts.py:1-58](), [.github/workflows/validate.yml:1-140](), [evals/README.md:1-21]()

---

## 5.1 Test Suite (`tests/test_scripts.py`)

The test suite is designed to run with plain CPython (`python tests/test_scripts.py`) without requiring third-party testing frameworks or external packages [tests/test_scripts.py:1-9](). It compiles all bundled Python scripts to verify syntax, executes triage routines against synthetic binary fixtures (such as custom PE and ELF headers), and enforces safety bounds against hanging processes using isolated subprocesses [tests/test_scripts.py:49-58]().

For detailed routines, synthetic fixture generation, robustness/hostile-input handling, and structure checks, see [Test Suite (tests/test_scripts.py)](#5.1).

Sources: [tests/test_scripts.py:1-156]()

---

## 5.2 CI: `validate.yml`

Continuous integration is handled via GitHub Actions in `.github/workflows/validate.yml` [,.github/workflows/validate.yml:1-8](). The workflow executes matrix tests across multiple operating systems (Ubuntu, macOS, Windows) and Python versions [,.github/workflows/validate.yml:13-37](), lints frontmatter against the Agent Skills specification [,.github/workflows/validate.yml:38-74](), runs a pinned Ghidra headless integration job [,.github/workflows/validate.yml:78-140](), and validates the skill and plugin manifests [,.github/workflows/validate.yml:142-161]().

```mermaid
graph TD
    sub-title2["CI Validation Flow to Code Entities"]
    sub-title2 --- CI1[""Matrix Test Runner""] --> CI2["".github/workflows/validate.yml:13-37""]
    sub-title2 --- CI3[""Frontmatter Linter""] --> CI4["".github/workflows/validate.yml:38-74""]
    sub-title2 --- CI5[""Ghidra 12.1.4 Integration""] --> CI6["".github/workflows/validate.yml:78-140""]
    sub-title2 --- CI7[""Claude CLI Plugin Validator""] --> CI8["".github/workflows/validate.yml:142-161""]

    style sub-title2 fill:none,stroke:none
```
Sources: [.github/workflows/validate.yml:1-160]()

For detailed matrix definitions, checksum pinning rules, and validation steps, see [CI: validate.yml](#5.2).

---

## 5.3 Evals (Trigger and Behavioral)

Behavioral correctness and prompt triggering are governed by two evaluation sets located in the `evals/` directory:
- `trigger-evals.json`: Contains 38 realistic prompts balancing valid skill triggers against vocabulary near-misses [evals/README.md:1-9]().
- `evals.json`: Defines behavioral cases for scope policies (such as proceeding on safe binaries versus declining malware/aimbot modifications) [evals/README.md:10-21]().

For details on the description optimization sets, crackme test fixtures, and grading criteria, see [Evals (trigger and behavioral)](#5.3).

Sources: [evals/README.md:1-21]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/formal-math · page 6 CI, Tooling and Validation Infrastructure · fetched 2026-11-22 -->

# CI, Tooling and Validation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/lean-projects.yml](.github/workflows/lean-projects.yml)
- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



The `anthropics/formal-math` repository relies on a robust automation and validation infrastructure to ensure that machine-checked Lean 4 formalizations meet the rigorous standards of the Palomar registry [README.md:1-17](). The CI architecture is split into two complementary pipelines: a generic, multi-project Lean CI workflow (`lean-projects.yml`) that verifies any modified Lake project in the repository, and a project-specific compliance pipeline (`zeta23-ci.yml`) tailored for the `zeta23` formalization [README.md:9-12](), [.github/workflows/zeta23-ci.yml:1-16]().

For details on how individual sub-topics operate, see the child pages below:
- [lean-projects Workflow: Change Detection and Build Verification](#6.1)
- [zeta23-ci Workflow: License, Metadata and Sandbox Checks](#6.2)
- [Formalization Metadata Validation](#6.3)
- [Landrun Sandbox Wrapper and Tests](#6.4)
- [Repository Hygiene and Dependency Updates](#6.5)

---

## 6.1 lean-projects Workflow: Change Detection and Build Verification

The generic CI workflow defined in [.github/workflows/lean-projects.yml:1-146]() orchestrates per-project change detection and build verification across the repository [README.md:9-12](). When pull requests are opened or commits are pushed to `main`, a detection job inspects git diffs to identify which top-level Lake projects contain modified files [.github/workflows/lean-projects.yml:52-139]().

For each selected project, the `verify` job resolves the project's elan toolchain pin, restores Mathlib build caches, compiles the Lake project, validates that any `sorry` usages are strictly confined to trusted challenge statement files (`Challenge.lean` and `Challenge/<Topic>.lean`), and executes the Palomar comparator acceptance harness via `.github/scripts/comparator-check.sh` [README.md:9-12](), [.github/workflows/lean-projects.yml:1-22]().

```mermaid
graph TD
    A["GitHubEvent"/.github/workflows/lean-projects.yml:23-33/] --> B["detectJob"/.github/workflows/lean-projects.yml:52-58/]
    B -->|GitDiff| C["selectedProjects"/.github/workflows/lean-projects.yml:111-139/]
    C --> D["verifyJob"/.github/workflows/lean-projects.yml:141-146/]
    D --> E["elanPin"/.github/workflows/lean-projects.yml:45-46/]
    D --> F["mathlibCache"/.github/workflows/lean-projects.yml:12-14/]
    D --> G["lakeBuild"/.github/workflows/lean-projects.yml:15-16/]
    D --> H["comparatorCheck"/.github/workflows/lean-projects.yml:17-21/]
```
*Diagram 6.1: Mapping of the generic Lean CI workflow to verification pipeline code entities.*

For details, see [lean-projects Workflow: Change Detection and Build Verification](#6.1).

Sources: `README.md`, `.github/workflows/lean-projects.yml`

---

## 6.2 zeta23-ci Workflow: License, Metadata and Sandbox Checks

Project-specific validation for the Alpöge–Furman Riemann zeta formalization is governed by [.github/workflows/zeta23-ci.yml:1-136](). This pipeline executes four primary compliance jobs whenever files under `zeta23/` are modified:
1. **License and Metadata Check**: Validates formalization metadata using Ruby scripts and tests, rejects retained template sentinel values, and verifies via `licensee` that both the root and `zeta23/` license files are precisely identified as `Apache-2.0` [.github/workflows/zeta23-ci.yml:29-54](). It also ensures `comparator.json` and `comparator-xiprime.json` adhere to expected structural shapes and permitted axiom lists [.github/workflows/zeta23-ci.yml:55-70]().
2. **Submission Link Check**: Confirms that `README.md` and documentation files correctly direct contributors to the official Palomar submission web form rather than retired issue templates [.github/workflows/zeta23-ci.yml:71-99]().
3. **Sandbox Policy Check**: Runs test suites covering the `landrun` sandboxing wrapper script [.github/workflows/zeta23-ci.yml:100-109]().
4. **API Documentation Build**: Generates `doc-gen4` HTML documentation artifacts on manual dispatch triggers [.github/workflows/zeta23-ci.yml:111-136]().

```mermaid
graph TD
    A["Zeta23CIWorkflow"/.github/workflows/zeta23-ci.yml:1-16/] --> B["licenseJob"/.github/workflows/zeta23-ci.yml:29-70/]
    A --> C["submissionLinkJob"/.github/workflows/zeta23-ci.yml:71-99/]
    A --> D["sandboxJob"/.github/workflows/zeta23-ci.yml:100-109/]
    A --> E["docsJob"/.github/workflows/zeta23-ci.yml:111-137/]
    B --> F["validateFormalization"/.github/workflows/zeta23-ci.yml:44-44/]
    B --> G["licenseeDetect"/.github/workflows/zeta23-ci.yml:48-53/]
    D --> H["landrunWrapperTest"/.github/workflows/zeta23-ci.yml:108-108/]
    E --> I["docBuild"/.github/workflows/zeta23-ci.yml:130-130/]
```
*Diagram 6.2: Mapping of Zeta23 compliance jobs to validation and testing scripts.*

For details, see [zeta23-ci Workflow: License, Metadata and Sandbox Checks](#6.2).

Sources: [.github/workflows/zeta23-ci.yml:1-136]()

---

## 6.3 Formalization Metadata Validation

To maintain strict compliance with Palomar registry expectations, formalization metadata declarations (`formalization.yaml`) are automatically validated [README.md:1-3](), [.github/workflows/zeta23-ci.yml:41-44](). The validation framework uses a Ruby validation script (`zeta23/scripts/validate-formalization.rb`) paired with a supporting Minitest suite (`zeta23/test/validate_formalization_test.rb`) [.github/workflows/zeta23-ci.yml:41-44](). These utilities enforce schema v0.4 rules, check for the presence of mandatory metadata fields, and detect unedited template sentinel values (`TEMPLATE`) that would otherwise invalidate a formalization submission [.github/workflows/zeta23-ci.yml:43-44]().

For details, see [Formalization Metadata Validation](#6.3).

Sources: [.github/workflows/zeta23-ci.yml:41-44]()

---

## 6.4 Landrun Sandbox Wrapper and Tests

Independent verification of exported Lean proofs utilizes the `landrun` sandboxing tool to restrict system calls and resource access during kernel evaluation [README.md:11](), [.github/workflows/zeta23-ci.yml:100-109](). The repository wraps this mechanism inside policy enforcement scripts (`landrun-wrapper.sh`), which are rigorously tested via `zeta23/test/landrun_wrapper_test.sh` [.github/workflows/zeta23-ci.yml:107-108](). These tests guarantee that the sandboxing contract functions correctly across different execution environments and correctly isolates the `nanoda` kernel during comparator verification runs [README.md:11](), [.github/workflows/zeta23-ci.yml:107-108]().

For details, see [Landrun Sandbox Wrapper and Tests](#6.4).

Sources: [README.md:11](), [.github/workflows/zeta23-ci.yml:100-109]()

---

## 6.5 Repository Hygiene and Dependency Updates

Maintaining a clean and up-to-date repository is crucial for long-term maintainability and security. This includes managing build artifacts and ensuring dependencies are current.

The `.gitignore` file specifies patterns for files and directories that should be ignored by Git, primarily focusing on Lake/Lean build artifacts generated within each project's `.lake/` directory. This prevents unnecessary files from being committed to the repository, keeping the codebase clean.

Licensing information is provided through `LICENSE` and `NOTICE` files at the repository root, ensuring clarity on usage rights and obligations.

To manage external dependencies, the repository utilizes Dependabot, configured to check for updates to GitHub Actions on a monthly interval [.github/dependabot.yml:1-6](). This automated process helps keep the CI/CD pipeline secure and up-to-date with the latest action versions.

For details, see [Repository Hygiene and Dependency Updates](#6.5).

Sources: [.github/dependabot.yml:1-6]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/console-skill · page 6 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/_load.py](tests/_load.py)
- [tests/test_repo.py](tests/test_repo.py)

</details>



The testing infrastructure (`tests/`) provides automated validation for all eleven skill folders in the `console-skill` repository. It guarantees that every Python tool executes correctly, implements strict isolation boundaries, maintains required documentation structures (`SKILL.md`), and complies with no-copyrighted-data repository policies [tests/test_repo.py:17-20]().

## Test Harness and Repo Invariants

The test harness manages dynamic code loading across hyphenated skill directories [tests/_load.py:1-16] and runs static and dynamic invariants across the repository [tests/test_repo.py:49-150](). It verifies that all eleven skill directories exist at the root level [tests/test_repo.py:50-54](), confirms frontmatter compliance in `SKILL.md` files [tests/test_repo.py:59-67](), and executes every python tool with `--help` to confirm valid CLI argument parsers [tests/test_repo.py:98-105]().

For details, see [Test Harness and Repo Invariants](#6.1).

```mermaid
graph TD
    Root[".git / Root Directory"] --> Load["tests/_load.py"]
    Root --> RepoTest["tests/test_repo.py"]
    Load --> DynamicLoad["load(folder, name)"]
    RepoTest --> SkillCheck["Repo.test_eleven_skill_folders_at_the_root"]
    RepoTest --> CLIValidate["Repo.test_every_tool_prints_help"]
    RepoTest --> Isolation["Repo.test_no_tool_reaches_into_another_skill"]

    subCodeSpace["Code Entity Space"]
    DynamicLoad --> subCodeSpace
    CLIValidate --> subCodeSpace
    Isolation --> subCodeSpace
```

Sources: `tests/_load.py:1-16`, `tests/test_repo.py:49-117`

---

## Per-Skill Test Suites

Individual skill test suites validate the domain-specific Python tools residing in each skill directory (such as `console-reverse`, `console-graphics`, `console-backend`, and others). These tests execute domain logic against synthetic fixtures or validate parsing routines for PS2 ELFs, VAG audio headers, TIM2 textures, and configuration schemas without requiring actual copyrighted game assets [tests/test_repo.py:131-140]().

For details, see [Per-Skill Test Suites](#6.2).

```mermaid
graph TD
    TestRunner["unittest Suite"] --> SkillTests["test_*.py Modules"]
    SkillTests --> ReverseTest["console-reverse tools"]
    SkillTests --> GraphicsTest["console-graphics tools"]
    SkillTests --> BackendTest["console-backend tools"]
    SkillTests --> AnywhereTest["console-anywhere targets.py"]

    subEntitySpace["Code Entity Space"]
    ReverseTest --> subEntitySpace
    GraphicsTest --> subEntitySpace
    BackendTest --> subEntitySpace
    AnywhereTest --> subEntitySpace
```

Sources: `tests/test_repo.py:10-48`, `tests/test_repo.py:90-117`

---


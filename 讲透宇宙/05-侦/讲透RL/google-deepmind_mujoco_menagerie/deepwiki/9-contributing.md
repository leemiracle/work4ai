<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_menagerie · page 9 Contributing · fetched 2026-11-13 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [FAQ.md](FAQ.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [agility_cassie/README.md](agility_cassie/README.md)
- [anybotics_anymal_b/README.md](anybotics_anymal_b/README.md)
- [anybotics_anymal_c/README.md](anybotics_anymal_c/README.md)
- [anybotics_anymal_c/anymal_c_mjx.xml](anybotics_anymal_c/anymal_c_mjx.xml)
- [anybotics_anymal_c/scene_mjx.xml](anybotics_anymal_c/scene_mjx.xml)
- [apptronik_apollo/scene.xml](apptronik_apollo/scene.xml)
- [assets/robotis_omy_3m-omy_3m.png](assets/robotis_omy_3m-omy_3m.png)
- [berkeley_humanoid/scene.xml](berkeley_humanoid/scene.xml)
- [bitcraze_crazyflie_2/scene.xml](bitcraze_crazyflie_2/scene.xml)
- [build_registry.py](build_registry.py)
- [franka_emika_panda/README.md](franka_emika_panda/README.md)
- [python/DOC.md](python/DOC.md)
- [python/tests/test_closure.py](python/tests/test_closure.py)
- [robotiq_2f85/README.md](robotiq_2f85/README.md)
- [robotstudio_so101/CHANGELOG.md](robotstudio_so101/CHANGELOG.md)
- [robotstudio_so101/LICENSE](robotstudio_so101/LICENSE)
- [robotstudio_so101/README.md](robotstudio_so101/README.md)
- [robotstudio_so101/assets/base_motor_holder_so101_v1.stl](robotstudio_so101/assets/base_motor_holder_so101_v1.stl)
- [robotstudio_so101/assets/base_so101_v2.stl](robotstudio_so101/assets/base_so101_v2.stl)
- [robotstudio_so101/assets/motor_holder_so101_base_v1.stl](robotstudio_so101/assets/motor_holder_so101_base_v1.stl)
- [robotstudio_so101/assets/motor_holder_so101_wrist_v1.stl](robotstudio_so101/assets/motor_holder_so101_wrist_v1.stl)
- [robotstudio_so101/assets/moving_jaw_so101_gripper_part0_v1.stl](robotstudio_so101/assets/moving_jaw_so101_gripper_part0_v1.stl)
- [robotstudio_so101/assets/moving_jaw_so101_gripper_part1_v1.stl](robotstudio_so101/assets/moving_jaw_so101_gripper_part1_v1.stl)
- [robotstudio_so101/assets/moving_jaw_so101_gripper_v1.stl](robotstudio_so101/assets/moving_jaw_so101_gripper_v1.stl)
- [robotstudio_so101/so101.xml](robotstudio_so101/so101.xml)
- [shadow_hand/README.md](shadow_hand/README.md)
- [unitree_a1/README.md](unitree_a1/README.md)
- [unitree_go1/README.md](unitree_go1/README.md)
- [universal_robots_ur5e/README.md](universal_robots_ur5e/README.md)

</details>



This page provides guidelines for contributing to the MuJoCo Menagerie repository. It covers the contribution process, development setup, XML formatting standards, quality grading, licensing, changelog conventions, pull request checklists, and `CONTRIBUTORS.md` maintenance. MuJoCo Menagerie is a curated collection of high-quality models for the [MuJoCo](https://github.com/google-deepmind/mujoco) physics engine, maintained by Google DeepMind and open-source contributors [CONTRIBUTORS.md:1-16]().

## Purpose and Scope of Contributions

MuJoCo Menagerie aims to provide the community with a robust library of models that work reliably out of the box [README.md:20-28](). We welcome contributions that:
- Fix issues or bugs with an existing model [CONTRIBUTING.md:7]()
- Improve model realism (e.g., via [system identification](https://en.wikipedia.org/wiki/System_identification)) [CONTRIBUTING.md:8-9]()
- Add entirely new models [CONTRIBUTING.md:10]()

All contributions must adhere to [Google's Open Source Community Guidelines](https://opensource.google/conduct/) [CONTRIBUTING.md:12]().

Sources: [CONTRIBUTING.md:1-12](), [README.md:20-28]()

## Contribution Workflow

Before starting work on major contributions, please open an issue on the [GitHub repository](https://github.com/google-deepmind/mujoco_menagerie/issues) to coordinate and avoid duplication [CONTRIBUTING.md:14-20]().

### Diagram: Contribution Process and Code Entities

```mermaid
flowchart TD
    A["Initial Contact"/.github/issues/] -->|"Open issue"| B["Coordinate Effort"]
    B -->|"Reach agreement"| C["Implementation"/\<model\>.xml/]
    C -->|"Run local checks"| D["make all" / Makefile]
    D -->|"Submit PR"| E["Pull Request Template"/.github/pull_request_template.md/]
    E -->|"CI validation"| F["CI Workflows"/.github/workflows/build.yml/]
    F -->|"Merge & auto-release"| G["Release Tagging"/.github/workflows/release.yml/]

    subgraph "Development Space"
        C
        D
    end

    subgraph "Verification Space"
        E
        F
    end
```

Sources: [CONTRIBUTING.md:14-24](), [Makefile:1-49](), [.github/workflows/build.yml:1-36](), [.github/workflows/release.yml:1-40]()

Sources: [CONTRIBUTING.md:14-24]()

## Development Setup & Makefile Commands

Development relies on a top-level `Makefile` wrapped around `uv` and pre-commit hooks [CHANGELOG.md:19](), [CONTRIBUTING.md:26-34](). The only prerequisite is installing [`uv`](https://docs.astral.sh/uv/) [CONTRIBUTING.md:29]().

```bash
make install   # one-time: installs pre-commit and the git hook
make all       # run every check CI runs (lint + format + license + XML + tests)
```

### Table: Makefile Targets

| Target | Command / Execution | Description |
| :--- | :--- | :--- |
| `make install` | `uv tool install pre-commit && pre-commit install` | Installs pre-commit hooks locally for commit-time validation. |
| `make check` | `ruff`, `format_xml.py`, license checker | Lints/formats python code and MJCF XML files, validates top-level LICENSE. |
| `make test` | `pytest test/` | Executes model simulation stability and structure test suites. |
| `make all` | `make check` followed by `make test` | Runs all checks that GitHub Actions CI executes. |

Sources: [CHANGELOG.md:19](), [CONTRIBUTING.md:26-48]()

Sources: [CONTRIBUTING.md:26-48]()

## Required Model Files & Directory Structure

Every model directory must follow a standard file layout and registry mapping (`catalog.py`) [README.md:55-86](), [CONTRIBUTING.md:55-58]().

### Diagram: Model Directory Layout

```mermaid
graph TD
    ModelDir["<model_name>/"] --> ModelXML["<model>.xml"]
    ModelDir --> SceneXML["scene.xml"]
    ModelDir --> ModelPng["<model>.png"]
    ModelDir --> ReadmeMD["README.md"]
    ModelDir --> ChangelogMD["CHANGELOG.md"]
    ModelDir --> License["LICENSE"]
    ModelDir --> AssetsDir["assets/"]
    ModelDir --> MjxXml["<model>_mjx.xml (optional)"]
    ModelDir --> MjxScene["scene_mjx.xml (optional)"]

    AssetsDir --> Meshes[".stl / .obj meshes"]

    ModelXML --> KinematicTree["Pure robot kinematic tree"]
    SceneXML --> Environment["Includes model + plane + lights"]
```

Sources: [README.md:55-86](), [CHANGELOG.md:26]()

Sources: [README.md:55-86](), [CHANGELOG.md:26]()

## XML Formatting Style and Tooling

MJCF files must comply with clean formatting standards enforced by `format_xml.py` (integrated into pre-commit and CI) [CHANGELOG.md:23](), [CONTRIBUTING.md:59-92]().

### Diagram: XML Formatting Rules

```mermaid
flowchart TD
    XML["MJCF XML File"] --> Indent["2-space indentation"]
    XML --> Quotes["Double-quoted attribute values"]
    XML --> EmptyElem["Self-closing elements: <foo/> (no space before slash)"]
    XML --> Wrap["Line wrap at 120 characters"]
    XML --> AttrOrder["Order: compiler, asset, default, worldbody, actuator"]
    
    FormatScript["format_xml.py"] --> WriteOpt["--write: rewrite in place"]
    FormatScript --> CheckOpt["--check: exit 1 if unformatted"]
```

Sources: [CONTRIBUTING.md:59-92]()

Sources: [CONTRIBUTING.md:59-92]()

## Model Quality Grading

To set proper user expectations, models are categorized according to system identification and behavioral stability [README.md:143-161]().

### Table: Quality Grading System

| Grade | Description |
| :--- | :--- |
| **A+** | Values are the product of proper system identification [README.md:148-150]() |
| **A** | Values are realistic, but have not been properly identified [README.md:151]() |
| **B** | Stable, but some values are unrealistic [README.md:152]() |
| **C** | Conditionally stable, can be significantly improved [README.md:153]() |

Sources: [README.md:143-161]()

## Licensing and Attribution

Each model directory must ship its own `LICENSE` file [README.md:76](), [CHANGELOG.md:26](). The package codebase is licensed under Apache-2.0 [python/DOC.md:122](). Third-party robot models carry their respective original licenses (e.g., MIT, custom commercial-friendly research licenses).

Sources: [LICENSE:1-150](), [python/DOC.md:122]()

## CHANGELOG Conventions

Documentation of updates must follow precise scope separation [CONTRIBUTING.md:94-104]().
- **Repo-wide changes** (CI, tooling, documentation, shared package infrastructure): update the global root `CHANGELOG.md` [CONTRIBUTING.md:98-99]().
- **Model-specific changes**: update the local `CHANGELOG.md` inside that model's directory (e.g., `robotstudio_so101/CHANGELOG.md`) [CONTRIBUTING.md:100-101](), [robotstudio_so101/CHANGELOG.md:1-15]().

Sources: [CHANGELOG.md:1-54](), [CONTRIBUTING.md:94-104](), [robotstudio_so101/CHANGELOG.md:1-15]()

## Pull Request Checklist

When submitting a pull request via [.github/pull_request_template.md](), verify the following items:

- [ ] `make all` passes locally (`make check` and `make test`) [.github/pull_request_template.md:12]()
- [ ] Added your name to `CONTRIBUTORS.md` sorted alphabetically by first name [.github/pull_request_template.md:13](), [CONTRIBUTORS.md:1-57]()
- [ ] Updated the relevant `CHANGELOG.md` (global or model-local) [.github/pull_request_template.md:14]()
- [ ] Signed the Contributor License Agreement (CLA) at [https://cla.developers.google.com/](https://cla.developers.google.com/) [.github/pull_request_template.md:15](), [CONTRIBUTING.md:106-116]()

Sources: [.github/pull_request_template.md:1-15](), [CONTRIBUTORS.md:1-57](), [CONTRIBUTING.md:106-116]()

## Contributors (`CONTRIBUTORS.md`)

Community contributions are tracked in `CONTRIBUTORS.md`. When adding your name to the **Community Contributors** section, maintain strict alphabetical sorting by first name [CONTRIBUTING.md:103-104](), [CONTRIBUTORS.md:17-57]().

Sources: [CONTRIBUTORS.md:1-60](), [CONTRIBUTING.md:103-104]()

---


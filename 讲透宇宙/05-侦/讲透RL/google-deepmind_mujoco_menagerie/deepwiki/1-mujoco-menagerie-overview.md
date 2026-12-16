<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_menagerie · page 1 MuJoCo Menagerie Overview · fetched 2026-11-13 -->

# MuJoCo Menagerie Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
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
- [shadow_hand/README.md](shadow_hand/README.md)
- [unitree_a1/README.md](unitree_a1/README.md)
- [unitree_go1/README.md](unitree_go1/README.md)
- [universal_robots_ur5e/README.md](universal_robots_ur5e/README.md)

</details>



MuJoCo Menagerie is a curated collection of high-quality robot models for the [MuJoCo](https://github.com/google-deepmind/mujoco) physics engine, maintained by Google DeepMind [README.md:20-22](). The repository addresses the challenge that simulator fidelity depends heavily on model design by providing robust, well-tested MJCF models that work reliably out of the box [README.md:24-28]().

For details on obtaining and loading models, see [Installation and Usage](#1.1). For information on model directory layouts and conventions, see [Model Organization and Structure](#1.2). For details on JAX-accelerated simulation variants, see [MJX Compatibility](#1.3).

Sources: [README.md:20-28]()

## Repository Architecture & Components

The repository integrates individual robot model directories, a standalone Python package (`python/`), build tooling, and automated CI test suites that ensure structural and physical validity [CHANGELOG.md:9-12](), [.github/workflows/build.yml:1-36]().

```mermaid
graph TD
    Repo["MuJoCo Menagerie Repo"] --> Models["Model Directories\ne.g., unitree_go2/"]
    Repo --> PyPkg["Python Package\npython/"]
    Repo --> Tooling["Tooling and Scripts\nbuild_registry.py"]
    Repo --> CI["CI Workflows\n.github/workflows/build.yml"]

    PyPkg --> Registry["registry.json"]
    Tooling --> Registry
    Models --> Registry
    CI --> TestSuite["pytest Simulation Suite"]
```
Sources: [README.md:60-86](), [.github/workflows/build.yml:1-36](), [CHANGELOG.md:9-12]()

Sources: [README.md:60-86](), [.github/workflows/build.yml:1-36](), [CHANGELOG.md:9-12]()

## Child Pages Overview

The documentation for MuJoCo Menagerie is organized into the following child pages:

- **1.1. Installation and Usage**: Covers local cloning, third-party `robot_descriptions` integration, the `mujoco-menagerie` PyPI package, cache management, and interactive scene viewing [README.md:92-111](), [python/DOC.md:3-95]().
- **1.2. Model Organization and Structure**: Details the standardized layout of model directories (`<model>.xml`, `scene.xml`, `assets/`, `LICENSE`, `README.md`, `CHANGELOG.md`), preview images, and MJCF styling conventions [README.md:60-91](), [CONTRIBUTING.md:59-92]().
- **1.3. MJX Compatibility**: Describes how MJX-optimized variants (`*_mjx.xml`, `scene_mjx.xml`) adapt models for JAX-based parallel simulation via primitive colliders, contact limits, and solver tuning [README.md:83-85](), [franka_emika_panda/README.md:48-59](), [anybotics_anymal_c/anymal_c_mjx.xml:1-29]().

Sources: [README.md:60-111](), [python/DOC.md:3-95](), [CONTRIBUTING.md:59-92]()

---


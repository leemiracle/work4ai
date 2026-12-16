<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_menagerie · page 8 Python Package and Repository Tooling · fetched 2026-11-13 -->

# Python Package and Repository Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/dynamixel_2r-dynamixel_2r.png](assets/dynamixel_2r-dynamixel_2r.png)
- [assets/franka_fr3_v2-fr3v2.png](assets/franka_fr3_v2-fr3v2.png)
- [assets/rainbow_robotics_rby1-rby1a_1.2.png](assets/rainbow_robotics_rby1-rby1a_1.2.png)
- [assets/robotiq_2f85_v4-2f85.png](assets/robotiq_2f85_v4-2f85.png)
- [assets/robotis_omy_3m-omy_3m.png](assets/robotis_omy_3m-omy_3m.png)
- [assets/robotstudio_so101-so101.png](assets/robotstudio_so101-so101.png)
- [assets/tetheria_aero_hand_open-right_hand.png](assets/tetheria_aero_hand_open-right_hand.png)
- [assets/trossen_wxai-wxai_follower.png](assets/trossen_wxai-wxai_follower.png)
- [build_registry.py](build_registry.py)
- [catalog.py](catalog.py)
- [generate_gallery.py](generate_gallery.py)
- [python/DOC.md](python/DOC.md)
- [python/tests/test_closure.py](python/tests/test_closure.py)
- [robotis_omy_3m/CHANGELOG.md](robotis_omy_3m/CHANGELOG.md)
- [robotis_omy_3m/LICENSE](robotis_omy_3m/LICENSE)
- [robotis_omy_3m/README.md](robotis_omy_3m/README.md)
- [robotis_omy_3m/assets/base_unit.stl](robotis_omy_3m/assets/base_unit.stl)
- [robotis_omy_3m/assets/link1.stl](robotis_omy_3m/assets/link1.stl)
- [robotis_omy_3m/assets/link2.stl](robotis_omy_3m/assets/link2.stl)
- [robotis_omy_3m/assets/link3.stl](robotis_omy_3m/assets/link3.stl)
- [robotis_omy_3m/assets/link4.stl](robotis_omy_3m/assets/link4.stl)

</details>



This wiki page provides an overview of the non-model code infrastructure in `mujoco_menagerie`. This includes the `mujoco-menagerie` Python package (`python/`), registry and gallery generation scripts (`build_registry.py`, `generate_gallery.py`, `catalog.py`), formatting and validation utilities (`format_xml.py`), testing frameworks (`test/`, `python/tests/`), and CI/release workflows (`Makefile`, `.github/workflows/`).

For deep technical details, please refer to the child pages:
- [mujoco_menagerie Python Package](#8.1)
- [Catalog, Registry and Gallery Generation](#8.2)
- [Testing Framework](#8.3)
- [CI, Formatting and Release Workflows](#8.4)

---

## Architecture and Tooling Overview

The repository combines model directories with a robust Python package ecosystem and automation scripts that validate assets, compile MJCF closures, render gallery thumbnails, and publish releases to PyPI.

```mermaid
graph TD
    subgraph "Natural Language / User Space"
        UserReq["User Requests Model"] --> PythonAPI["Python mm.load() API"]
        Contributor["Contributor Commit"] --> MakefileCmd["Makefile Commands"]
    end

    subgraph "Code Entity Space"
        PythonAPI --> PackageCore["mujoco_menagerie/__init__.py"]
        PackageCore --> ClosureFunc["_closure.py: closure() / assets_dict()"]
        ClosureFunc --> RegistryJSON["mujoco_menagerie/registry.json"]
        
        MakefileCmd --> BuildRegScript["build_registry.py"]
        MakefileCmd --> GenGalleryScript["generate_gallery.py"]
        BuildRegScript --> RegistryJSON
        GenGalleryScript --> CatalogPy["catalog.py: MODEL_MAP / PREVIEW_OVERRIDES"]
    end

    Sources: [python/DOC.md:1-122](), [Makefile:1-49](), [catalog.py:1-172]()
```

---

## 8.1 mujoco_menagerie Python Package

The `mujoco-menagerie` Python package located under `python/` provides programmatic access to all curated models, handling content-addressed caching, file closures, dependency tracking, and dynamic loading via `mujoco.MjSpec` [README.md:119-134](), [python/DOC.md:1-85]().

For detailed APIs (`mm.load()`, `mm.get()`, `mm.names()`, cache management, CLI commands, and error handling), see [mujoco_menagerie Python Package](#8.1).

Sources: [README.md:113-134](), [python/DOC.md:1-85]()

---

## 8.2 Catalog, Registry and Gallery Generation

Metadata management across the repository relies on shared catalog definitions and automated generation scripts:
- `catalog.py` defines model taxonomy (`ModelType`), display name overrides, and preview paths [catalog.py:23-167]().
- `build_registry.py` compiles model directory closures into content-addressed archives and generates `registry.json`.
- `generate_gallery.py` renders thumbnail previews using `mujoco` and injects categorized model tables directly into `README.md` [generate_gallery.py:1-45]().

```mermaid
graph TD
    subgraph "Catalog & Generation Scripts"
        Catalog["catalog.py: MODEL_MAP"] --> BuildReg["build_registry.py"]
        Catalog --> GenGal["generate_gallery.py"]
        ModelDirs["Model Directories (e.g., unitree_go2/)"] --> BuildReg
        ModelDirs --> GenGal
        BuildReg --> RegJSON["mujoco_menagerie/registry.json"]
        GenGal --> ReadmeGallery["README.md Gallery Tables"]
    end

    Sources: [catalog.py:74-147](), [generate_gallery.py:1-45](), [CHANGELOG.md:9-12]()
```

For full details on taxonomy, archive registries, and thumbnail generation, see [Catalog, Registry and Gallery Generation](#8.2).

Sources: [catalog.py:1-172](), [generate_gallery.py:1-45](), [CHANGELOG.md:9-12]()

---

## 8.3 Testing Framework

Repository validation is split across structural, simulation, and package tests:
- `test/model_test.py` and `model_dir_test.py` check MJCF compilation, keyframe stability, and directory-structure conformance.
- `python/tests/` verifies closure computation, asset dictionary collision detection, and package smoke tests [python/tests/test_closure.py:33-80]().

For details on test fixtures, isolation tests, and simulation stability checks, see [Testing Framework](#8.3).

Sources: [python/tests/test_closure.py:33-80](), [.github/workflows/build.yml:1-36]()

---

## 8.4 CI, Formatting and Release Workflows

Local development and continuous integration are orchestrated via a top-level `Makefile` and GitHub Actions workflows (`build.yml`, `pre-commit.yml`, `release.yml`) [.github/workflows/build.yml:1-36](), [.github/workflows/pre-commit.yml:1-21](), [Makefile:1-49]().

```mermaid
graph TD
    subgraph "Code Entity Space - Workflows & Targets"
        MakeInstall["Makefile: install / check / test / all"] --> PreCommit["pre-commit hooks"]
        PreCommit --> FormatXML["format_xml.py"]
        PreCommit --> LicenseCheck["regenerate_license.py"]
        
        GHBuild[".github/workflows/build.yml"] --> PytestRun["pytest -n auto"]
        GHPreCommit[".github/workflows/pre-commit.yml"] --> PreCommitRun["pre-commit run --all-files"]
        GHRelease[".github/workflows/release.yml"] --> PublishPyPI["PyPI Trusted Publisher"]
    end

    Sources: [Makefile:1-49](), [.github/workflows/build.yml:1-36](), [.github/workflows/pre-commit.yml:1-21]()
```

For detailed build targets, pre-commit integration rules, XML formatting enforcement (`format_xml.py`), and release pipelines, see [CI, Formatting and Release Workflows](#8.4).

Sources: [Makefile:1-49](), [.github/workflows/build.yml:1-36](), [.github/workflows/pre-commit.yml:1-21](), [CHANGELOG.md:17-27]()

---


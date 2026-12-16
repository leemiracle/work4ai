<!-- source: DeepWiki mcp.deepwiki.com · repo nicrusso7/rex-gym · page 6 Development and Packaging · fetched 2026-12-07 -->

# Development and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page covers the build system, package metadata, source distribution configuration, and PyPI publishing workflow for `rex-gym`. It explains how the project is structured as an installable Python package and how releases are built and deployed.

For information on the CLI command entry point that this package exposes, see [CLI Reference](#2). For the pinned runtime dependency requirements as they affect the training system, see [Training System](#5).

---

## Package Metadata

Package metadata is defined in [setup.py](), which uses `distutils.core.setup` alongside `setuptools.find_packages`.

| Field | Value |
|---|---|
| Package name | `rex_gym` |
| Current version | `0.2.7` |
| License | Apache 2.0 |
| Python version | 3.7 |
| Development status | Beta (classifier `4 - Beta`) |
| Author | Nicola Russo |
| Package discovery | `find_packages()` (auto-discovers all sub-packages) |

The `long_description` field is read directly from `README.md` at build time [setup.py:11-12](). The `install_requires` field is populated by reading `requirements.txt` at build time [setup.py:14-15](), so the two files are kept in sync by construction — there is no separate list maintained inside `setup.py`.

**Entry point registration.** The `rex-gym` shell command is wired to the `cli` object in `rex_gym/cli/entry_point.py` via the `console_scripts` entry point [setup.py:30-33]():

```
rex-gym = rex_gym.cli.entry_point:cli
```

When the package is installed, `pip` generates a platform-appropriate wrapper script so that `rex-gym` can be invoked directly from a terminal.

Sources: [setup.py:1-44]()

---

## Dependencies

All runtime dependencies are pinned with exact versions in [requirements.txt](). This same file is consumed by `setup.py` as `install_requires`, so `pip install rex_gym` installs exactly these versions.

| Package | Pinned Version | Role |
|---|---|---|
| `numpy` | 1.17.3 | Numerical arrays throughout environments and model |
| `pybullet` | 2.8.3 | Physics simulation engine |
| `gym` | 0.17.1 | OpenAI Gym base classes and registry |
| `tensorflow` | 1.15.5 | PPO training graph and policy inference |
| `tensorflow-probability` | 0.8 | Probability distributions used in PPO |
| `ruamel.yaml` | (unpinned) | Config serialization in the trainer |
| `click` | (unpinned) | CLI command and option parsing |

**Important:** `tensorflow==1.15.5` and `tensorflow-probability==0.8` must be compatible with each other. `numpy==1.17.3` is also constrained because later NumPy versions dropped APIs that TF 1.15 depends on. The pins in `requirements.txt` represent a known-working combination.

Sources: [requirements.txt:1-7](), [setup.py:14-15](), [setup.py:29]()

---

## Build Workflow

The `Makefile` defines three targets that form a linear release pipeline.

**Release pipeline diagram**

```mermaid
flowchart LR
    clean["clean\nrm -rf dist/\nrm -rf *.egg-info\nrm __pycache__"]
    sdist["sdist\ndepends on: clean\npython setup.py sdist\noutput: dist/*.tar.gz"]
    deploy["deploy\ndepends on: sdist\ntwine upload dist/*\ndestination: PyPI"]

    clean --> sdist --> deploy
```

Sources: [Makefile:1-10]()

### `make clean`

[Makefile:1-4]()

Removes three categories of build artifacts:
- `dist/` — source distribution archives
- `*.egg-info` — package metadata directories created by setuptools
- `__pycache__/`, `*.pyc`, `*.pyo` — Python bytecode caches

### `make sdist`

[Makefile:6-7]()

Runs `clean` first, then executes `python setup.py sdist`. This produces a `.tar.gz` source archive under `dist/`. The contents of the archive are governed by `MANIFEST.in` (see below).

### `make deploy`

[Makefile:9-10]()

Runs `sdist` first, then calls `twine upload dist/*` to publish all archives in `dist/` to PyPI. This requires `twine` to be installed and PyPI credentials to be configured (either via environment variables or `~/.pypirc`).

---

## Source Distribution Contents

`MANIFEST.in` controls which files are included in and excluded from the source distribution tarball.

[MANIFEST.in:1-5]()

| Directive | Effect |
|---|---|
| `include *.txt` | Includes `requirements.txt` and any other top-level `.txt` files |
| `recursive-include * *` | Includes all files in all subdirectories recursively |
| `prune .git` | Excludes the entire `.git` directory |
| `prune .idea` | Excludes JetBrains IDE project files |
| `prune images` | Excludes the `images/` directory (documentation screenshots) |

The `recursive-include * *` rule is broad by design. It ensures that non-Python assets — particularly the URDF files, STL meshes, CSV terrain files, PNG heightmaps, and TensorFlow policy checkpoints under `rex_gym/util/pybullet_data/` and `rex_gym/policies/` — are included in the source distribution. The `include_package_data=True` flag in `setup.py` [setup.py:34]() ensures these same assets are installed alongside the Python source files.

**File inclusion decision tree**

```mermaid
flowchart TD
    file["File in repo"]
    isgit["In .git/?"]
    isidea["In .idea/?"]
    isimages["In images/?"]
    istxt["Top-level *.txt?"]
    default["Covered by\nrecursive-include * *"]
    included["Included in sdist"]
    excluded["Excluded from sdist"]

    file --> isgit
    isgit -->|"yes"| excluded
    isgit -->|"no"| isidea
    isidea -->|"yes"| excluded
    isidea -->|"no"| isimages
    isimages -->|"yes"| excluded
    isimages -->|"no"| istxt
    istxt -->|"yes"| included
    istxt -->|"no"| default
    default --> included
```

Sources: [MANIFEST.in:1-5](), [setup.py:34]()

---

## Version Control Hygiene

`.gitignore` excludes the following from the repository:

| Pattern | Rationale |
|---|---|
| `/venv/` | Local virtual environment directory |
| `/.idea/` | JetBrains IDE project metadata |
| `*.egg-info` | setuptools build artifacts |
| `*.DS_Store` | macOS filesystem metadata |
| `/dist` | Built source distributions |
| `/__pycache__/` | Python bytecode cache |

The `/dist` entry means that after running `make sdist` or `make deploy`, the generated `dist/` directory will not be staged for commit. The `*.egg-info` pattern similarly keeps build-time metadata out of the repository.

Sources: [.gitignore:1-6]()

---

## Relationship Between Key Files

The diagram below maps the build-time relationships between configuration files and the roles they play during installation and release.

```mermaid
graph TD
    requirements["requirements.txt\n(pinned deps)"]
    setuppy["setup.py\nname, version, entry_points,\ninstall_requires, find_packages"]
    manifest["MANIFEST.in\ninclude/prune rules"]
    makefile["Makefile\nclean / sdist / deploy"]
    readme["README.md\nlong_description source"]

    setuppy -->|"open() at build time"| requirements
    setuppy -->|"open() at build time"| readme
    makefile -->|"python setup.py sdist"| setuppy
    makefile -->|"controls archive contents"| manifest
    makefile -->|"twine upload dist/*"| pypi["PyPI"]

    setuppy -->|"console_scripts entry_point"| entrypoint["rex_gym/cli/entry_point.py\ncli object"]
    setuppy -->|"find_packages()"| packages["All rex_gym.* sub-packages"]
```

Sources: [setup.py:1-44](), [requirements.txt:1-7](), [MANIFEST.in:1-5](), [Makefile:1-10]()
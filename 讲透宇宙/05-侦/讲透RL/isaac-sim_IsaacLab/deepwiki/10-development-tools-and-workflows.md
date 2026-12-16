<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacLab · page 10 Development Tools and Workflows · fetched 2026-11-13 -->

# Development Tools and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/_lib/stage-browser-demos.sh](.github/actions/_lib/stage-browser-demos.sh)
- [.github/scripts/backport.py](.github/scripts/backport.py)
- [.github/scripts/resolve_backport_conflicts.py](.github/scripts/resolve_backport_conflicts.py)
- [.github/workflows/backport-release-3.0.yml](.github/workflows/backport-release-3.0.yml)
- [.github/workflows/run-docker-ci.yml](.github/workflows/run-docker-ci.yml)
- [docs/source/_static/browser_demos/previews/microduck.jpg](docs/source/_static/browser_demos/previews/microduck.jpg)
- [docs/source/concepts/deformables.rst](docs/source/concepts/deformables.rst)
- [docs/source/concepts/visualization.rst](docs/source/concepts/visualization.rst)
- [docs/source/refs/contributing.rst](docs/source/refs/contributing.rst)
- [tools/docs/media/visualizers/capture_visualizer.py](tools/docs/media/visualizers/capture_visualizer.py)

</details>



This page provides a high-level overview of the contributor infrastructure, development tools, continuous integration, testing, benchmarking, documentation systems, and migration pathways for Isaac Lab. It serves as an orientation guide for contributors and maintainers, linking to detailed child pages for comprehensive instructions.

For details on specific workflows, see the child pages:
- Documentation System: [Documentation System](#10.1)
- Contributing & Agent Skills: [Contributing, Coding Style and Agent Skills](#10.2)
- CI/CD Pipelines: [CI/CD Pipelines](#10.3)
- Testing Infrastructure: [Testing Infrastructure](#10.4)
- Benchmarking & Performance: [Benchmarking and Performance](#10.5)
- Troubleshooting: [Known Issues and Troubleshooting](#10.6)
- Migration Guides: [Migration Guides](#10.7)
- Developer Utilities: [Developer Utilities and Editor Setup](#10.8)

---

## 1. Documentation System

Isaac Lab uses Sphinx with `sphinx-book-theme` and `sphinx_multiversion` to build multi-version API documentation and user guides from reStructuredText (`.rst`) and Markdown (`.md`) files [docs/source/refs/contributing.rst:106-115]().

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    Docs["DocumentationBuild"]
    Conf["ConfigurationSetup"]
  end

  subgraph "CodeEntitySpace"
    ConfPy["docs/conf.py"]
    RstFiles["docs/source/*.rst"]
    BuildScript[".github/actions/_lib/stage-browser-demos.sh"]
  end

  Docs --> ConfPy
  ConfPy --> RstFiles
  Conf --> BuildScript
```

For full details on building docs, extension setup, and media generation, see [Documentation System](#10.1).

Sources: [docs/source/refs/contributing.rst:106-115](), [.github/actions/_lib/stage-browser-demos.sh:1-65]()

---

## 2. Contributing, Coding Style and Agent Skills

Isaac Lab maintains strict code quality standards, automated linting via `ruff`, PR templates, and changelog management [docs/source/refs/contributing.rst:1-48](), [.github/PULL_REQUEST_TEMPLATE.md:43-55](). Contributor workflows and developer agent skills are located under `skills/developer/` [docs/source/refs/contributing.rst:4-10]().

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    ContributionWorkflow["ContributionWorkflow"]
    CodeQuality["CodeQualityEnforcement"]
  end

  subgraph "CodeEntitySpace"
    PRTemplate[".github/PULL_REQUEST_TEMPLATE.md"]
    ContributingRst["docs/source/refs/contributing.rst"]
    BackportScript[".github/scripts/backport.py"]
  end

  ContributionWorkflow --> PRTemplate
  ContributionWorkflow --> ContributingRst
  CodeQuality --> BackportScript
```

For step-by-step contribution guidelines, see [Contributing, Coding Style and Agent Skills](#10.2).

Sources: [docs/source/refs/contributing.rst:1-48](), [.github/PULL_REQUEST_TEMPLATE.md:43-55](), [.github/scripts/backport.py:1-50]()

---

## 3. CI/CD Pipelines

GitHub Actions workflows automate testing matrices, license checks, Docker image generation, and ECR artifact publishing. Config resolution handles multi-GPU runners and installation verification.

For workflow definitions and execution details, see [CI/CD Pipelines](#10.3).

Sources: [.github/workflows/backport-release-3.0.yml:37-46](), [.github/workflows/run-docker-ci.yml:23-31]()

---

## 4. Testing Infrastructure

The testing architecture relies on `pytest` suites orchestrated via `conftest.py`, featuring test subsets, timeout handlers, and rendering/golden-image comparison tests [docs/source/refs/contributing.rst:46-48]().

For running local test suites and environment configuration, see [Testing Infrastructure](#10.4).

Sources: [docs/source/refs/contributing.rst:46-48]()

---

## 5. Benchmarking and Performance

The `isaaclab.benchmark` package provides schema-driven performance capture, custom recorders, and metrics dispatch across physics backends and renderers [tools/docs/media/visualizers/capture_visualizer.py:1-36]().

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    Benchmarking["PerformanceBenchmarking"]
    MediaCapture["VisualizerMediaCapture"]
  end

  subgraph "CodeEntitySpace"
    CaptureVisualizer["tools/docs/media/visualizers/capture_visualizer.py"]
    BenchmarkPackage["isaaclab.benchmark"]
  end

  Benchmarking --> BenchmarkPackage
  MediaCapture --> CaptureVisualizer
```

For framework benchmark entrypoints and smoke testing, see [Benchmarking and Performance](#10.5).

Sources: [tools/docs/media/visualizers/capture_visualizer.py:1-36]()

---

## 6. Known Issues and Troubleshooting

Common installation pitfalls, rendering backend quirks, physics backend differences (PhysX vs. Newton), and asset import workarounds are documented to assist developers [docs/source/refs/contributing.rst:16-18]().

For practical guides and troubleshooting steps, see [Known Issues and Troubleshooting](#10.6).

Sources: [docs/source/refs/contributing.rst:16-18]()

---

## 7. Migration Guides

Guides cover upgrading projects to Isaac Lab 3.0 (including uv workspace adoption, CLI updates, and multi-backend APIs) as well as legacy transitions from OmniIsaacGymEnvs or Orbit [docs/source/concepts/deformables.rst:48-52]().

For version transition steps, see [Migration Guides](#10.7).

Sources: [docs/source/concepts/deformables.rst:48-52]()

---

## 8. Developer Utilities and Editor Setup

Includes configuration utilities, buffer management, VS Code workspace settings, template generation scripts, and extension dependency analyzers [tools/docs/media/visualizers/capture_visualizer.py:37-78]().

For environment setup and editor integrations, see [Developer Utilities and Editor Setup](#10.8).

Sources: [tools/docs/media/visualizers/capture_visualizer.py:37-78]()

---

## Summary of Child Pages

- [Documentation System](#10.1)
- [Contributing, Coding Style and Agent Skills](#10.2)
- [CI/CD Pipelines](#10.3)
- [Testing Infrastructure](#10.4)
- [Benchmarking and Performance](#10.5)
- [Known Issues and Troubleshooting](#10.6)
- [Migration Guides](#10.7)
- [Developer Utilities and Editor Setup](#10.8)

---


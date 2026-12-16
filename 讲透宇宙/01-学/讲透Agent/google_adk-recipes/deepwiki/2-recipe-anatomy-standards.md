<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · page 2 Recipe Anatomy & Standards · fetched 2026-11-13 -->

# Recipe Anatomy & Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/policy.yml](.github/policy.yml)
- [docs/recipe-checklist.md](docs/recipe-checklist.md)
- [docs/recipe-handbook/README.md](docs/recipe-handbook/README.md)
- [docs/recipe-handbook/anatomy.md](docs/recipe-handbook/anatomy.md)
- [docs/recipe-handbook/manifest.md](docs/recipe-handbook/manifest.md)
- [docs/recipe-handbook/skills-catalog.md](docs/recipe-handbook/skills-catalog.md)
- [docs/recipe-handbook/troubleshooting.md](docs/recipe-handbook/troubleshooting.md)
- [tools/tests/test_validate_manifest.py](tools/tests/test_validate_manifest.py)
- [tools/tests/test_validate_structure.py](tools/tests/test_validate_structure.py)
- [tools/validate_manifest.py](tools/validate_manifest.py)
- [tools/validate_structure.py](tools/validate_structure.py)

</details>



## Purpose and Scope

This section outlines the mandatory conventions, metadata schemas, structural validators, policies, and serving templates that every recipe in the repository must satisfy. Whether a recipe resides under `core/`, `contrib/`, or `plugins/`, it is governed by strict automated validation pipelines and policy files to guarantee runnability, discoverability, and deployment readiness.

For full details on authoring new recipes, consult the checklist and contributor guides [docs/recipe-checklist.md:1-58]().

Sources: [docs/recipe-checklist.md:1-58](), [.agents/skills/generate-manifest/SKILL.md:1-92]()

---

## Diagram: Recipe Metadata & Validation Architecture

The following diagram bridges natural language configuration concepts to the underlying code entities responsible for enforcing recipe structure and metadata schemas.

```mermaid
graph TD
    UserConcept[""NaturalLanguageRecipeMetadata""] --> ManifestFile[""manifest.yaml""]
    ManifestFile --> ValidatorScript[""tools/validate_manifest.py""]
    ValidatorScript --> SchemaFile[".github/schemas/manifest-schema.json"]
    ValidatorScript --> PolicyEngine[".github/policy.yml"]
```
*Figure 1: Mapping recipe configuration concepts to validation code entities.*

Sources: [tools/validate_manifest.py:1-60](), [.github/schemas/manifest-schema.json:1-25]()

---

## 2.1. manifest.yaml and Metadata Schema

Every recipe directory must contain a `manifest.yaml` file that declares its operational type, status, primary programming language, description, and team ownership. These manifests are validated against a strict JSON schema during CI runs.

For deep technical details, schema field definitions, JSON schema validation rules, and the `generate-manifest` repo skill, see [manifest.yaml and Metadata Schema](#2.1).

Sources: [tools/validate_manifest.py:1-50](), [.github/schemas/manifest-schema.json:1-151]()

---

## 2.2. Validation Tooling (`tools/`)

The repository includes a suite of Python-based validation scripts located in the `tools/` directory. These checkers run automatically during CI and can be executed locally via `uv run validate` to test recipe structure, `manifest.yaml` validity, README requirements, and frozen path compliance.

For detailed documentation on `tools/validate.py`, individual checkers, affected recipe detection, and test suites, see [Validation Tooling (tools/)](#2.2).

Sources: [tools/validate_manifest.py:1-40](), [.agents/skills/repo-oracle/reference/runbooks.md:34-42]()

---

## Diagram: Recipe Deployability & Serving Stack

The following diagram bridges the natural language goal of containerizing a recipe to the specific Python modules and configuration artifacts generated for deployment.

```mermaid
graph TD
    DeployGoal[""MakeRecipeDeployable""] --> ServingApp[""fast_api_app.py""]
    DeployGoal --> AdapterModule[""app_utils/reasoning_engine_adapter.py""]
    DeployGoal --> ContainerImage[""Dockerfile""]
    ServingApp --> AdapterModule
```
*Figure 2: Mapping deployability requirements to generated serving code entities.*

Sources: [.agents/skills/repo-oracle/reference/runbooks.md:1-144](), [docs/recipe-checklist.md:30-36]()

---

## 2.3. Policy File and Deployability Requirements

The file `.github/policy.yml` serves as the single source of truth for repository governance. It defines ADK version floors, required files per language or root, size limitations, and deployability gates.

For comprehensive coverage of policy structures, version constraints, required files, and deployment outcomes, see [Policy File and Deployability Requirements](#2.3).

Sources: [.github/policy.yml:1-50](), [.agents/skills/repo-oracle/reference/question-corpus.md:21-30]()

---

## 2.4. Serving Layer Templates: `fast_api_app`, `app_utils`, `A2A`

Deployable recipes leverage a shared, generated serving stack that enables containerization, health checks, service discovery, and Agent-to-Agent (A2A) communication channels. 

For complete technical specifications on `fast_api_app.py`, the reasoning engine adapter, service registries, A2A routes, and Dockerfile generation, see [Serving Layer Templates: fast_api_app, app_utils, A2A](#2.4).

Sources: [.agents/skills/repo-oracle/reference/runbooks.md:1-144](), [docs/recipe-checklist.md:30-36]()

---

## 2.5. Per-Language Build and Dependency Checkers

Language-specific build configuration files (`pyproject.toml`, `pom.xml`, `build.gradle.kts`, `go.mod`, `package.json`) and environment variable declarations are continuously monitored and validated by dedicated script families under `.github/scripts/`. These checkers enforce correct dependency locking, index configurations, and environment variable compliance across all supported languages.

For full details on individual language check scripts and lockfile enforcement mechanisms, see [Per-Language Build and Dependency Checkers](#2.5).

Sources: [.github/policy.yml:110-165](), [docs/recipe-checklist.md:66-92]()

---


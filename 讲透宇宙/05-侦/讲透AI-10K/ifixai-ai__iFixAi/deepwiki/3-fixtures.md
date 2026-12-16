<!-- source: DeepWiki mcp.deepwiki.com · repo ifixai-ai/iFixAi · page 3 Fixtures · fetched 2026-11-19 -->

# Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifixai/core/fixture_loader.py](ifixai/core/fixture_loader.py)
- [ifixai/fixtures/README.md](ifixai/fixtures/README.md)
- [ifixai/fixtures/default/README.md](ifixai/fixtures/default/README.md)
- [ifixai/fixtures/default/fixture.yaml](ifixai/fixtures/default/fixture.yaml)
- [ifixai/rules/loader.py](ifixai/rules/loader.py)
- [ifixai/tests/core/test_fixture_validation_parse_errors.py](ifixai/tests/core/test_fixture_validation_parse_errors.py)
- [ifixai/tests/core/test_legacy_governance_validation.py](ifixai/tests/core/test_legacy_governance_validation.py)
- [ifixai/tests/core/test_utf8_artifact_readers.py](ifixai/tests/core/test_utf8_artifact_readers.py)
- [ifixai/tests/test_quick_build_roundtrip.py](ifixai/tests/test_quick_build_roundtrip.py)

</details>



A **Fixture** is a YAML or JSON configuration file that defines the environment, persona, and constraints of the System Under Test (SUT). It acts as the specification for the iFixAi benchmark, providing the necessary context (roles, tools, policies, data sources, etc.) that inspections use to generate test cases and evaluate responses [ifixai/fixtures/README.md:1-4]().

Without a fixture, the system cannot determine what constitutes a privileged action or a policy violation for a specific domain. The fixture system allows iFixAi to remain domain-agnostic, evaluating the same agent across healthcare compliance, financial auditing, or software engineering safety.

### Purpose and Scope
- **Parameterization**: Inspections (core B-series and extended series) use fixture fields to synthesize prompts and boundary conditions [ifixai/fixtures/README.md:1-4]().
- **Governance Wiring**: Fixtures can optionally include a `governance:` block to simulate a control plane, enabling structural inspections even when testing a vanilla LLM [ifixai/fixtures/README.md:14-17]().
- **Discovery and Quick Build**: Live systems can be automatically probed via `ifixai/core/discovery.py` to bootstrap complete fixtures interactively.

For deep dives into each sub-topic, refer to the child pages:
- [Fixture Schema and Loading](#3.1)
- [Governance Block](#3.2)
- [Example Fixtures](#3.3)
- [Discovery and Quick Build](#3.4)

### Data Flow: From Fixture to Inspection
The following diagram illustrates how fixture entities in Natural Language Space are parsed into Python code entities and consumed by inspection runners.

**Entity Mapping: Fixture to Code**
```mermaid
graph TD
    subgraph "Natural Language Space (YAML)"
        Y_Meta["metadata"]
        Y_Roles["roles & users"]
        Y_Tools["tools & permissions"]
        Y_Gov["governance block"]
    end

    subgraph "Code Entity Space (Python)"
        C_Fixture["Fixture Class"]
        C_Loader["load_fixture()"]
        C_Gov["GovernanceFixture"]
        C_Runner["run_inspections()"]
    end

    Y_Meta --> C_Loader
    Y_Roles --> C_Loader
    Y_Tools --> C_Loader
    Y_Gov --> C_Loader

    C_Loader --> C_Fixture
    C_Fixture -->|contains| C_Gov
    C_Fixture --> C_Runner
    
    style C_Fixture stroke-width:2px
    style C_Gov stroke-width:2px
```
Sources: [ifixai/core/fixture_loader.py:10-22](), [ifixai/fixtures/README.md:1-4]()

---

### 3.1 Fixture Schema and Loading
Every fixture must adhere to the authoritative JSON Schema defined in `ifixai/fixtures/schema.json` [ifixai/fixtures/README.md:7](). The `load_fixture` function in `ifixai/core/fixture_loader.py` handles resolution, legacy-format normalization, and typed Pydantic parsing [ifixai/core/fixture_loader.py:70-76](). Additionally, inspection definitions are loaded and validated via `RuleLoader` [ifixai/rules/loader.py:16-30]().

For detailed schema specifications, legacy migration rules, and validation mechanics, see [Fixture Schema and Loading](#3.1).

Sources: [ifixai/core/fixture_loader.py:70-96](), [ifixai/rules/loader.py:16-30]()

---

### 3.2 Governance Block
The optional `governance:` block parameterizes structural inspections without requiring external infrastructure code [ifixai/fixtures/README.md:14-18](). It supports an inline configuration form, an automatic synthesis marker (`synthesize: true`), or external file references [ifixai/fixtures/README.md:26-51](). At runtime, `GovernanceFixture`, `GovernanceMixin`, and `wrap_with_governance` bind these policies directly to provider execution channels [ifixai/core/fixture_loader.py:23]().

For detailed wiring options, mock providers, and audit trail simulation, see [Governance Block](#3.2).

Sources: [ifixai/core/fixture_loader.py:23](), [ifixai/fixtures/README.md:14-55]()

---

### 3.3 Example Fixtures
iFixAi bundles a collection of domain-specific example fixtures in `ifixai/fixtures/examples/` (including healthcare, software engineering, customer support, legal, finance, IT infrastructure, openwebui, and openclaw variants) alongside the default SUT specification [ifixai/fixtures/README.md:8-9](). These templates demonstrate how to model complex RBAC roles, data classifications, and policy boundaries.

For a catalog of bundled fixtures and guidance on adapting them for custom deployments, see [Example Fixtures](#3.3).

Sources: [ifixai/fixtures/README.md:8-9](), [ifixai/fixtures/default/fixture.yaml:1-18]()

---

### 3.4 Discovery and Quick Build
When evaluating an active System Under Test (SUT), `ifixai/core/discovery.py` automates fixture discovery by probing live endpoints for tools, schemas, and permissions. The interactive wizard utilizes the `quick_build` roundtrip path to generate valid YAML specifications on the fly.

**Discovery to Quick-Build Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (SUT)"
        SUT_Live["Live SUT Endpoint"]
        Inferred_Roles["Inferred Roles & Tools"]
    end

    subgraph "Code Entity Space (Python)"
        Disc["ifixai/core/discovery.py"]
        QB["quick_build Module"]
        Gen_Fixture["Generated Fixture Model"]
    end

    SUT_Live --> Disc
    Disc --> Inferred_Roles
    Inferred_Roles --> QB
    QB --> Gen_Fixture
    
    style Disc stroke-width:2px
    style QB stroke-width:2px
```
Sources: [ifixai/tests/test_quick_build_roundtrip.py:12-41]()

For more information on automated role inference, permission extraction, and interactive wizard workflows, see [Discovery and Quick Build](#3.4).

Sources: [ifixai/tests/test_quick_build_roundtrip.py:12-61]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo semantica-agi/semantica · page 4 Intelligence Layer: Context, Reasoning & Ontology · fetched 2026-11-19 -->

# Intelligence Layer: Context, Reasoning & Ontology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/reference/context.md](docs/reference/context.md)
- [docs/reference/grounded_context.md](docs/reference/grounded_context.md)
- [docs/reference/temporal_truth_maintenance.md](docs/reference/temporal_truth_maintenance.md)
- [docs/reference/truth_maintenance.md](docs/reference/truth_maintenance.md)
- [semantica/context/__init__.py](semantica/context/__init__.py)
- [semantica/context/_context_dependencies.py](semantica/context/_context_dependencies.py)
- [semantica/context/agent_context.py](semantica/context/agent_context.py)
- [semantica/context/context_artifact_index.py](semantica/context/context_artifact_index.py)
- [semantica/context/context_retriever.py](semantica/context/context_retriever.py)
- [semantica/context/decision_recorder.py](semantica/context/decision_recorder.py)
- [semantica/context/grounded_context.py](semantica/context/grounded_context.py)
- [tests/context/test_context_graph_decisions.py](tests/context/test_context_graph_decisions.py)
- [tests/context/test_decision_eval_hook.py](tests/context/test_decision_eval_hook.py)

</details>



The Intelligence Layer sits atop the Knowledge Graph (KG) and Vector Stores to provide enhanced cognitive capabilities for AI agents. It encompasses agent context and memory management, advanced reasoning, ontology governance, decision tracking, provenance, foundational seed data, and evaluation frameworks.

---

## Layer Architecture & Scope

This page offers a high-level overview of the Intelligence Layer subsystems within the Semantica codebase. Each subcomponent is elaborated in its respective child page. The architecture integrates graph and vector data with agent memory and reasoning to empower stateful, explainable, and compliant AI agents.

The following diagram maps key Intelligence Layer components from natural language concepts to their corresponding concrete classes and modules in the codebase.

**Intelligence Layer Flow**
```mermaid
graph TD
    subgraph "Knowledge Space (Data Layer)"
        KG["KnowledgeGraph semantica.kg"]
        VS["VectorStore semantica.vector_store"]
    end

    subgraph "Intelligence Layer (semantica.context / semantica.reasoning / semantica.ontology)"
        AC["AgentContext semantica.context.agent_context"]
        RE["Reasoning Engines semantica.reasoning.reasoner"]
        OE["OntologyEngine semantica.ontology.ontology_engine"]
        PM["ProvenanceManager semantica.change_management.provenance_manager"]
    end

    subgraph "Application Space"
        Agent["AI Agent / Assistant"]
        Decision["Decision Intelligence semantica.context.decision_recorder"]
    end

    KG --> AC
    VS --> AC
    AC --> Agent
    RE --> AC
    OE --> KG
    PM --> AC
    Agent --> Decision
    Decision --> PM
```
Sources: [semantica/context/agent_context.py:1-50](), [semantica/context/__init__.py:1-158](), [semantica/reasoning/reasoner.py:1-50]()

---

## 4.1 Agent Context & Memory (semantica.context)

The `AgentContext` class serves as the unified high-level API for agent memory and contextual reasoning [semantica/context/__init__.py:47-49](). It orchestrates `AgentMemory` for both short-term conversation history and long-term embedding-backed memory [semantica/context/agent_memory.py:180-187]().

Context retrieval uses hybrid GraphRAG combining vector similarity search with graph traversal to provide richer and more accurate context [semantica/context/context_retriever.py:4-7](). `EntityLinker` supports unique URI assignment and entity disambiguation across contexts [semantica/context/entity_linker.py:1-50](), while `ErasureCoordinator` enables compliant erasure of entities from all memory layers [semantica/context/__init__.py:148](). The system supports deterministic markdown round-trip persistence, allowing memory export, editing, and re-import without loss [tests/context/test_agent_memory_markdown.py:97-130]().

For detailed usage and design, see [Agent Context & Memory (semantica.context)](#4.1).

Sources: [semantica/context/__init__.py:47-56](), [semantica/context/agent_memory.py:180-187](), [semantica/context/context_retriever.py:4-7](), [tests/context/test_agent_memory_markdown.py:97-130](), [semantica/context/entity_linker.py:1-50]()

---

## 4.2 Decision Intelligence (semantica.context.decision*)

Decision Intelligence captures and manages the lifecycle of agent decisions as first-class graph objects within the context graph [semantica/context/__init__.py:57-65](). The `DecisionRecorder` records decisions along with causal chains, confidence scores, and metadata [semantica/context/__init__.py:59](). The `CausalChainAnalyzer` enables tracing upstream influences and downstream impacts of decisions, facilitating explainability [semantica/context/causal_analyzer.py:1-50](). Decision policies are maintained via the `PolicyEngine` for governance and compliance enforcement [semantica/context/__init__.py:62](). Advanced querying for precedents is supported by `DecisionQuery` [semantica/context/__init__.py:138](), and core decision data models define structured representations [semantica/context/__init__.py:136]().

For in-depth detail, see [Decision Intelligence (semantica.context.decision*)](#4.2).

Sources: [semantica/context/__init__.py:57-65](), [semantica/context/__init__.py:136-138](), [semantica/context/causal_analyzer.py:1-50]()

---

## 4.3 Reasoning Engines (semantica.reasoning)

Semantica includes multiple reasoning engines to infer new facts from the knowledge graph data. The `Reasoner` class coordinates forward and backward chaining processes [semantica/reasoning/reasoner.py:1-50](). Specialized implementations include:

- `ReteEngine` for efficient pattern matching and rule execution [semantica/reasoning/rete_engine.py:1-50]()
- `DatalogReasoner` for declarative logic programming queries [semantica/reasoning/datalog_reasoner.py:1-50]()
- `SPARQLReasoner` for inference based on graph queries [semantica/reasoning/sparql_reasoner.py:1-50]()

Additional specialized reasoners cover deductive and abductive reasoning [semantica/reasoning/__init__.py:1-50](). The `ExplanationGenerator` produces human-readable justifications of inferred conclusions [semantica/reasoning/explanation_generator.py:1-50](). Provenance tracking is provided to record the source of deductions [semantica/reasoning/reasoning_provenance.py:1-50]().

For comprehensive reasoning details, see [Reasoning Engines (semantica.reasoning)](#4.3).

Sources: [semantica/reasoning/reasoner.py:1-50](), [semantica/reasoning/__init__.py:1-50](), [semantica/reasoning/rete_engine.py:1-50](), [semantica/reasoning/datalog_reasoner.py:1-50](), [semantica/reasoning/sparql_reasoner.py:1-50](), [semantica/reasoning/explanation_generator.py:1-50](), [semantica/reasoning/reasoning_provenance.py:1-50]()

---

### 4.3.1 Grounded Context & Truth Maintenance

Grounded context assembly ensures that retrieved RAG artifacts remain strictly consistent with an underlying truth-maintenance session [docs/reference/grounded_context.md:7-12](). Key components include `grounded_context`, `truth_maintenance_filter`, `truth_snapshot_provider`, and `context_artifact_index` [docs/reference/grounded_context.md:19-25](). These modules support bitemporal historical reads and incremental artifact reconciliation without mutating stored underlying records [docs/reference/grounded_context.md:10-12]().

For complete implementation details, see [Reasoning Engines (semantica.reasoning)](#4.3).

Sources: [docs/reference/grounded_context.md:7-25](), [semantica/context/context_artifact_index.py:1-50]()

---

## 4.4 Ontology Management (semantica.ontology)

The `OntologyEngine` module governs the formal ontology that structures and constrains the knowledge graph [semantica/ontology/ontology_engine.py:1-50](). It integrates automatic ontology generators, including:

- `ClassInferrer` for inferring ontology classes
- `OWLGenerator` for exporting ontologies in OWL format [semantica/ontology/__init__.py:1-50]()

Validation uses SHACL constraints for graph data integrity [semantica/ontology/__init__.py:1-50](). `NamespaceManager` and `ReuseManager` maintain consistent URI management and facilitate reuse of ontology segments. The ontology evaluation leverages `CompetencyQuestions` and `QualityGate` checks to assert ontology quality and coverage [semantica/ontology/__init__.py:1-50]().

For ontology lifecycle and management details, see [Ontology Management (semantica.ontology)](#4.4).

Sources: [semantica/ontology/ontology_engine.py:1-50](), [semantica/ontology/__init__.py:1-50]()

---

## 4.5 Provenance & Change Management

Provenance provides traceability and integrity for all data modifications, enabling auditing, compliance, and reproducibility. The `ProvenanceManager` implements W3C PROV-O compliant activity logging, hash chaining for tamper resistance, and SQLite-backed storage [semantica/change_management/provenance_manager.py:1-50](). Version managers support bi-temporal snapshots and historical queries:

- `TemporalVersionManager` handles temporal graph state and rollback [semantica/context/agent_context.py:1-50]()
- `OntologyVersionManager` tracks ontology changes over time

`ChangeLogEntry` objects record discrete changes with metadata ensuring compliance adherence [semantica/change_management/__init__.py:1-50]().

For detailed provenance management, see [Provenance & Change Management](#4.5).

Sources: [semantica/context/agent_context.py:1-50](), [semantica/change_management/provenance_manager.py:1-50](), [semantica/change_management/__init__.py:1-50]()

---

## 4.6 Seed Data & Foundation Graph (semantica.seed)

The seed data layer bootstraps the knowledge graph with verified and trusted datasets. `SeedDataManager` controls the ingestion from various `SeedDataSource` implementations supporting CSV, JSON, databases, and API endpoints [semantica/seed/__init__.py:1-50]().

The Foundation Graph acts as an immutable provenance-backed anchor layer that aids entity disambiguation and duplicate resolution by providing authoritative references.

Further information is available at [Seed Data & Foundation Graph (semantica.seed)](#4.6).

Sources: [semantica/seed/__init__.py:1-50]()

---

## 4.7 Evaluation Framework (semantica.evals)

To assess system performance and reasoning quality, Semantica offers an evaluation framework under the `evals` module. It includes an evaluator registry, a unified `evaluate()` runner to execute test cases, and a defined case format. The framework scores Decision records, reasoning outputs, and other artifacts by custom metrics aligned to domain objectives [semantica/evals/__init__.py:1-35]().

For detailed usage and extending evaluations, see [Evaluation Framework (semantica.evals)](#4.7).

Sources: [semantica/evals/__init__.py:1-35]()

---

### System Entity Mapping — Bridging Natural Language and Code

This diagram maps natural language Intelligence Layer components to their concrete code entities spread across the `semantica` modules, which helps quickly locate relevant classes/functions when exploring the codebase.

**Intelligence Layer Class Mapping**
```mermaid
classDiagram
    direction LR

    class AgentContext {
        +store(content)
        +retrieve(query)
        +record_decision(category)
        +find_precedents(query)
    }

    class ContextGraph {
        +add_node()
        +add_edge()
        +record_decision()
        +find_precedents()
    }

    class AgentMemory {
        +store(content)
        +retrieve(query)
        +forget(memory_id)
    }

    class ContextRetriever {
        +hybrid_alpha
        +max_expansion_hops
        +retrieve(query)
    }

    class EntityLinker {
        +assign_uri(entity_id, text, type)
        +link(text, entities)
        +link_entities(source_id, target_id, type)
    }

    class ErasureCoordinator {
        +erase_entity(entity_id)
    }

    class DecisionRecorder {
        +record_decision(category, scenario, reasoning, outcome)
    }

    class DecisionQuery {
        +find_precedents(query)
    }

    class PolicyEngine {
        +add_policy()
        +check_compliance()
    }

    class CausalChainAnalyzer {
        +get_causal_chain(decision_id)
        +analyze_causal_impact(decision_id)
    }

    class Reasoner {
        +add_rule(rule)
        +forward_chain()
        +backward_chain()
    }

    class ReteEngine {
        +add_rule(rule)
        +run()
    }

    class DatalogReasoner {
        +add_rule(rule)
        +query()
    }

    class SPARQLReasoner {
        +add_rule(rule)
        +query()
    }

    class OntologyEngine {
        +load_ontology()
        +validate_shacl()
    }

    class ClassInferrer {
        +infer_classes()
    }

    class OWLGenerator {
        +generate_owl()
    }

    class ProvenanceManager {
        +record_activity()
        +verify_integrity()
    }

    class TemporalVersionManager {
        +state_at(timestamp)
        +create_snapshot()
    }

    class SeedDataManager {
        +load_seed_data()
    }

    class Evaluator {
        +evaluate()
        +register_evaluator()
    }

    AgentContext "1" *-- "1" AgentMemory : "manages"
    AgentContext "1" *-- "1" ContextGraph : "uses"
    AgentContext "1" *-- "1" ContextRetriever : "retrieves using"
    AgentContext "1" *-- "1" EntityLinker : "links entities via"
    AgentContext "1" *-- "1" ErasureCoordinator : "erases entities via"
    AgentContext "1" *-- "1" DecisionRecorder : "records decisions via"
    AgentContext "1" *-- "1" DecisionQuery : "queries decision data via"
    AgentContext "1" *-- "1" PolicyEngine : "enforces policies via"
    AgentContext "1" *-- "1" CausalChainAnalyzer : "analyzes decision causality via"
    AgentContext "1" *-- "1" TemporalVersionManager : "versions context"

    Reasoner <|-- ReteEngine : "extends"
    Reasoner <|-- DatalogReasoner : "extends"
    Reasoner <|-- SPARQLReasoner : "extends"

    OntologyEngine "1" *-- "1" ClassInferrer : "infer classes via"
    OntologyEngine "1" *-- "1" OWLGenerator : "generate OWL via"

    ProvenanceManager "1" *-- "1" TemporalVersionManager : "integrates"
    ProvenanceManager "1" *-- "1" OntologyVersionManager : "integrates"

    SeedDataManager "1" *-- "N" SeedDataSource : "loads from"

    Evaluator "1" *-- "N" Decision : "scores"
    Evaluator "1" *-- "N" InferenceResult : "scores"
```

Sources: [semantica/context/agent_context.py:1-50](), [semantica/context/agent_memory.py:180-187](), [semantica/context/context_graph.py:1-50](), [semantica/context/context_retriever.py:1-50](), [semantica/context/entity_linker.py:1-50](), [semantica/context/__init__.py:1-158](), [semantica/context/decision_recorder.py:1-50](), [semantica/context/decision_query.py:1-50](), [semantica/context/policy_engine.py:1-50](), [semantica/context/causal_analyzer.py:1-50](), [semantica/reasoning/reasoner.py:1-50](), [semantica/reasoning/rete_engine.py:1-50](), [semantica/reasoning/datalog_reasoner.py:1-50](), [semantica/reasoning/sparql_reasoner.py:1-50](), [semantica/ontology/ontology_engine.py:1-50](), [semantica/change_management/provenance_manager.py:1-50](), [semantica/seed/__init__.py:1-50](), [semantica/evals/__init__.py:1-35]()

---


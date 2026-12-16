<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · page 6 Community Recipes (contrib/) · fetched 2026-11-13 -->

# Community Recipes (contrib/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/go/financial-advisor/.dockerignore](contrib/go/financial-advisor/.dockerignore)
- [contrib/go/financial-advisor/.env.example](contrib/go/financial-advisor/.env.example)
- [contrib/go/financial-advisor/Dockerfile](contrib/go/financial-advisor/Dockerfile)
- [contrib/go/financial-advisor/README.md](contrib/go/financial-advisor/README.md)
- [contrib/go/financial-advisor/agent.go](contrib/go/financial-advisor/agent.go)
- [contrib/go/financial-advisor/agent_test.go](contrib/go/financial-advisor/agent_test.go)
- [contrib/go/financial-advisor/data_analyst.go](contrib/go/financial-advisor/data_analyst.go)
- [contrib/go/financial-advisor/disclaimer.go](contrib/go/financial-advisor/disclaimer.go)
- [contrib/go/financial-advisor/execution_analyst.go](contrib/go/financial-advisor/execution_analyst.go)
- [contrib/go/financial-advisor/financial-advisor.webp](contrib/go/financial-advisor/financial-advisor.webp)
- [contrib/go/financial-advisor/go.mod](contrib/go/financial-advisor/go.mod)
- [contrib/python/brand-aligned-presentations/README.md](contrib/python/brand-aligned-presentations/README.md)
- [contrib/python/financial-advisor/README.md](contrib/python/financial-advisor/README.md)
- [contrib/python/multiformat-hybrid-rag/README.md](contrib/python/multiformat-hybrid-rag/README.md)
- [contrib/python/on-brand-genmedia/README.md](contrib/python/on-brand-genmedia/README.md)
- [core/python/cross-session-memory/README.md](core/python/cross-session-memory/README.md)
- [core/python/deep-search/README.md](core/python/deep-search/README.md)
- [core/python/oauth-user-consent-flow/README.md](core/python/oauth-user-consent-flow/README.md)
- [core/python/safety-plugins/README.md](core/python/safety-plugins/README.md)

</details>



## Purpose and Scope

The `contrib/` directory houses community-contributed and partner-built Agent Development Kit (ADK) recipes [contrib/README.md:1-6](). Unlike the atomic, focused building blocks found in `core/`, recipes in `contrib/` represent complete, end-to-end solutions designed for specific industry workflows or multi-agent architectures [contrib/README.md:8-11](). 

While Python remains the primary implementation language under `contrib/python/`, the catalog has expanded to include multi-language ports in Go, Java, Kotlin, and TypeScript (such as the multi-language Financial Advisor implementation) [contrib/go/financial-advisor/README.md:15-16](). Every recipe is self-contained, requiring its own configuration files, serving mechanisms, and a `manifest.yaml` declaring its metadata, language, and deployment readiness [.agents/skills/scaffold-python-recipe/resources/templates/manifest.yaml:5-20]().

```mermaid
graph TD
    Root[""contrib/""] --> Py[""contrib/python/""]
    Root --> Go[""contrib/go/""]
    Root --> Jv[""contrib/java/""]
    Root --> Kt[""contrib/kotlin/""]
    Root --> Ts[""contrib/typescript/""]
    Py --> FA[""financial-advisor/""]
    Go --> GoFA[""financial-advisor/""]
    Py --> BSO[""brand-search-optimization/""]
    Jv --> TF[""time-series-forecasting/""]
    Kt --> LA[""llm-auditor/""]
    
    subclass Py,Go,Jv,Kt,Ts catalog
```
*Sources: [contrib/README.md:1-6](), [contrib/go/financial-advisor/README.md:15-16](), [.agents/skills/scaffold-python-recipe/resources/templates/manifest.yaml:5-20]()*

---

## Catalog Organization & Multi-Language Ports

Community recipes bridge natural language domain requirements to concrete multi-language code entities and manifests.

```mermaid
graph TD
    NaturalLanguage[""Natural Language: Financial Advisor Domain""] --> Manifest[""Code Entity: manifest.yaml""]
    Manifest --> PyCode[""contrib/python/financial-advisor/agent.py""]
    Manifest --> GoCode[""contrib/go/financial-advisor/agent.go""]
    Manifest --> JavaCode[""contrib/java/time-series-forecasting/tools.yaml""]
    
    subclass PyCode,GoCode,JavaCode entities
```
*Sources: [contrib/go/financial-advisor/agent.go:1-35](), [.agents/skills/scaffold-python-recipe/resources/templates/manifest.yaml:5-20]()*

---

## 6.1 Financial Advisor Across Languages

The Financial Advisor recipe implements a multi-sub-agent financial architecture featuring specialized data, trading, risk, and execution analysts. It spans multiple language ecosystems including Python, Go, Java, Kotlin, and TypeScript, sharing consistent agent graphs, prompts, validation tests, and Docker container configurations [contrib/go/financial-advisor/README.md:1-21]().

For details, see [Financial Advisor Across Languages](#6.1).

*Sources: [contrib/go/financial-advisor/README.md:1-21]()*

---

## 6.2 Brand Search Optimization

The Brand Search Optimization recipe provides keyword discovery, automated search result analysis, and comparison sub-agents leveraging `browser_computer` and BigQuery connector tools, complete with container serving configurations and deployment manifests.

For details, see [Brand Search Optimization](#6.2).

*Sources: [contrib/README.md:1-12]()*

---

## 6.3 Content and Media Recipes

This category includes content-focused solutions such as `brand-aligned-presentations`, `on-brand-genmedia`, `staged-ui-widgets`, and the `agent-skills-tutorial`, highlighting specialized evaluation patterns, multi-agent pipelines, and build automation via Makefiles [contrib/python/brand-aligned-presentations/README.md:1-23](), [contrib/python/on-brand-genmedia/README.md:1-14]().

For details, see [Content and Media Recipes](#6.3).

*Sources: [contrib/python/brand-aligned-presentations/README.md:1-23](), [contrib/python/on-brand-genmedia/README.md:1-14]()*

---

## 6.4 Document, RAG and Finance Recipes

Covering enterprise control and document handling, this group includes multiformat hybrid RAG engines, high-volume document analyzers, small-business loan agents, the contrib LLM auditor (with critic/reviser loops), and retail product search and virtual try-on deployable recipes [contrib/python/multiformat-hybrid-rag/README.md:1-27]().

For details, see [Document, RAG and Finance Recipes](#6.4).

*Sources: [contrib/python/multiformat-hybrid-rag/README.md:1-27]()*

---

## 6.5 Java and Kotlin Recipes

The Java and Kotlin recipe catalog provides enterprise JVM implementations, including `contrib/java` time-series forecasting (featuring MCP Toolbox `tools.yaml` configurations and specialized forecasting agents) and `contrib/kotlin` LLM auditor implementations, adhering to strict Maven/Gradle conventions and CVE dependency pinning [contrib/java/README.md:1-10]().

For details, see [Java and Kotlin Recipes](#6.5).

*Sources: [contrib/java/README.md:1-10]()*

---


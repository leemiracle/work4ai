<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · page 2 Maven Build System and Dependencies · fetched 2026-11-13 -->

# Maven Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [.github/workflows/license-check.yml](.github/workflows/license-check.yml)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.github/workflows/secret-check.yml](.github/workflows/secret-check.yml)
- [CONTRIBUTING-zh.md](CONTRIBUTING-zh.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/chatbot/pom.xml](examples/chatbot/pom.xml)
- [examples/deepresearch/pom.xml](examples/deepresearch/pom.xml)
- [examples/documentation/pom.xml](examples/documentation/pom.xml)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/AgentsExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/AgentsExample.java)
- [pom.xml](pom.xml)
- [spring-ai-alibaba-agent-framework/pom.xml](spring-ai-alibaba-agent-framework/pom.xml)
- [spring-ai-alibaba-bom/pom.xml](spring-ai-alibaba-bom/pom.xml)
- [spring-ai-alibaba-studio/README.md](spring-ai-alibaba-studio/README.md)
- [spring-ai-alibaba-studio/agent-chat-ui/README.md](spring-ai-alibaba-studio/agent-chat-ui/README.md)
- [tools/linter/markdownlint/markdown_lint_config.yaml](tools/linter/markdownlint/markdown_lint_config.yaml)
- [tools/make/common.mk](tools/make/common.mk)
- [tools/make/java.mk](tools/make/java.mk)
- [tools/make/linter.mk](tools/make/linter.mk)
- [tools/make/tools.mk](tools/make/tools.mk)
- [tools/scripts/new-line-check.py](tools/scripts/new-line-check.py)

</details>



This document describes the Maven build system, dependency management, and build processes for the Spring AI Alibaba project. It covers the multi-module Maven structure, version management through the BOM (Bill of Materials), external dependencies, build plugins, and the complete build lifecycle.

For information about the overall project structure and module organization, see [Project Structure and Module Organization](#1.2). For details on how to build and test locally, see [Building and Testing Locally](#13.1).

## Maven Multi-Module Structure

Spring AI Alibaba uses a multi-module Maven project structure with a root aggregator POM that manages all child modules. The project follows Maven best practices for large-scale Java projects with centralized dependency and plugin management.

### Module Hierarchy

**Maven Module Dependency Graph**

```mermaid
graph TB
    RootPOM["com.alibaba.cloud.ai:spring-ai-alibaba<br/>artifactId: spring-ai-alibaba<br/>packaging: pom<br/>version: ${revision}"]
    
    BOM["com.alibaba.cloud.ai:spring-ai-alibaba-bom<br/>artifactId: spring-ai-alibaba-bom<br/>packaging: pom"]
    GraphCore["com.alibaba.cloud.ai:spring-ai-alibaba-graph-core<br/>artifactId: spring-ai-alibaba-graph-core<br/>packaging: jar"]
    AgentFW["com.alibaba.cloud.ai:spring-ai-alibaba-agent-framework<br/>artifactId: spring-ai-alibaba-agent-framework<br/>packaging: jar"]
    Studio["com.alibaba.cloud.ai:spring-ai-alibaba-studio<br/>artifactId: spring-ai-alibaba-studio<br/>packaging: jar"]
    Sandbox["com.alibaba.cloud.ai:spring-ai-alibaba-sandbox<br/>artifactId: spring-ai-alibaba-sandbox<br/>packaging: jar"]
    
    A2ANacos["spring-ai-alibaba-starter-a2a-nacos"]
    ConfigNacos["spring-ai-alibaba-starter-config-nacos"]
    GraphObs["spring-ai-alibaba-starter-graph-observation"]
    BuiltinNodes["spring-ai-alibaba-starter-builtin-nodes"]
    AgentScope["spring-ai-alibaba-starter-agentscope"]
    
    RootPOM --> BOM
    RootPOM --> GraphCore
    RootPOM --> AgentFW
    RootPOM --> Studio
    RootPOM --> Sandbox
    RootPOM --> A2ANacos
    RootPOM --> ConfigNacos
    RootPOM --> GraphObs
    RootPOM --> BuiltinNodes
    RootPOM --> AgentScope
    
    AgentFW -.depends on.-> GraphCore
```

**Module Declaration in Root POM**

The root POM declares all core modules and Spring Boot starters in the `<modules>` section:

Sources: [pom.xml:50-63]()

### Version Management with ${revision}

The project uses the Maven CI-friendly versions pattern with the `${revision}` property for centralized version management. All modules inherit the same version from the root POM.

```mermaid
graph LR
    RootPOM["Root pom.xml<br/>revision: 1.1.2.2"]
    FlattenPlugin["flatten-maven-plugin"]
    FlattenedPOM[".flattened-pom.xml<br/>resolved version"]
    
    RootPOM --> FlattenPlugin
    FlattenPlugin --> FlattenedPOM
    
    ChildModule1["Module 1<br/>version: ${revision}"]
    ChildModule2["Module 2<br/>version: ${revision}"]
    
    RootPOM -.inherits.-> ChildModule1
    RootPOM -.inherits.-> ChildModule2
```

**Version Property Definition**

The current project version is defined as `1.1.2.2`.

Sources: [pom.xml:88-89]()

## Bill of Materials (BOM) Module

The `spring-ai-alibaba-bom` module provides centralized dependency management for all Spring AI Alibaba artifacts. This allows consumers to import a single BOM and get consistent versions of all framework modules. For details, see [Bill of Materials and Version Management](#2.1).

### BOM Purpose and Usage

The BOM declares all Spring AI Alibaba modules in `<dependencyManagement>` using `${project.version}` to ensure version consistency.

**BOM Module Declaration**

Sources: [spring-ai-alibaba-bom/pom.xml:90-138]()

### Using the BOM in Consumer Projects

Consumer projects, such as the `chatbot` or `deepresearch` examples, import the BOM to manage Spring AI Alibaba dependencies.

**Example from DeepResearch project:**

Sources: [examples/deepresearch/pom.xml:53-61]()

## External Dependencies

Spring AI Alibaba integrates with multiple external frameworks and services. The root POM manages all external dependency versions through properties. For details, see [External Dependencies and Integration Points](#2.2).

### Core Framework Dependencies

| Dependency | Version Property | Purpose |
|------------|-----------------|---------|
| Spring AI | `spring-ai.version` (1.1.2) | Core AI abstractions |
| Spring AI Alibaba Extensions | `spring-ai-alibaba-extensions.version` (1.1.2.2) | DashScope integration |
| Spring Boot | `spring-boot.version` (3.5.8) | Application framework |
| SpringDoc OpenAPI | `springdoc-openapi.version` (2.8.8) | API documentation |
| MCP SDK | `mcp.version` (0.14.0) | Model Context Protocol |

Sources: [pom.xml:98-102](), [pom.xml:154]()

### LLM Provider SDKs

**LLM SDK Integration Points**

```mermaid
graph TB
    Framework["spring-ai-alibaba-agent-framework<br/>Depends on ChatModel interface"]
    
    DashScope["com.alibaba:dashscope-sdk-java<br/>version: 2.15.1<br/>Provides: DashScopeChatModel"]
    SpringAI["org.springframework.ai:spring-ai-client-chat"]
    
    Framework --> DashScope
    Framework --> SpringAI
    
    ChatModelInterface["org.springframework.ai.chat.model.ChatModel"]
    
    DashScope -.implements.-> ChatModelInterface
```

**DashScope SDK Configuration**

Sources: [pom.xml:104-105]()

### Service Integration Dependencies

| Category | Dependency | Version | Purpose |
|----------|-----------|---------|---------|
| Service Registry | Nacos 3 | `nacos3.version` (3.1.0) | Service discovery |
| Configuration | Spring Alibaba Nacos Config | `spring-alibaba-nacos-config.version` (2023.0.1.3) | Dynamic config |
| Caching | Redisson | `redission.version` (3.22.0) | Redis integration |
| Database | PostgreSQL | `postgresql.version` (42.4.4) | Checkpoint storage |
| Database | MySQL | `mysql.version` (9.2.0) | Checkpoint storage |
| Database | Oracle JDBC | `ojdbc.version` (23.9.0.25.07) | Checkpoint storage |

Sources: [pom.xml:107-140]()

## Build Plugins and Code Quality

The project enforces code quality and formatting standards through Maven plugins configured in the root POM. For details, see [Build Process and Code Quality](#2.3).

### Code Formatting and Style

The project uses `spring-javaformat-maven-plugin`, `spotless-maven-plugin`, and `maven-checkstyle-plugin` to maintain code quality.

**Checkstyle Configuration**

The project uses a custom checkstyle configuration. Style checks can be triggered via `mvn checkstyle:check`.

Sources: [pom.xml:160-161](), [tools/make/java.mk:43-46]()

### Compiler Plugin Configuration

The project requires Java 17 and uses the `-parameters` flag to preserve parameter names for Spring's reflection capabilities.

Sources: [pom.xml:92-96]()

## CI/CD Integration

The Maven build system is integrated with GitHub Actions for continuous integration.

### GitHub Actions Build Workflow

The main workflow `build-and-test.yml` includes jobs for formatting, style checking, and testing.

**CI Pipeline Overview**

```mermaid
graph TB
    GitHubEvent["GitHub Event<br/>push/pull_request"]
    
    FormatJob["Job: format<br/>mvn spring-javaformat:validate"]
    CheckstyleJob["Job: check-style<br/>mvn checkstyle:check"]
    TestJob["Job: test<br/>mvn test"]
    BuildJob["Job: build<br/>mvn package -DskipTests=true"]
    
    GitHubEvent --> FormatJob
    GitHubEvent --> CheckstyleJob
    
    FormatJob --> TestJob
    CheckstyleJob --> TestJob
    
    TestJob --> BuildJob
```

Sources: [.github/workflows/build-and-test.yml:33-66]()

## Build Lifecycle and Commands

The project provides a `mvnw` wrapper to ensure consistent Maven versions across environments.

### Common Commands

| Command | Purpose |
|---------|---------|
| `./mvnw clean package` | Full build and packaging |
| `./mvnw test` | Run all unit tests |
| `./mvnw spring-javaformat:apply` | Apply code formatting |
| `./mvnw checkstyle:check` | Run style checks |

Sources: [README.md:83](), [tools/make/java.mk:17-46]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · page 9 Studio and Chat UI · fetched 2026-11-13 -->

# Studio and Chat UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spring-ai-alibaba-studio/pom.xml](spring-ai-alibaba-studio/pom.xml)

</details>



The `spring-ai-alibaba-studio` module provides a visual interface for developing, testing, and interacting with Spring AI Alibaba agents. It consists of a Next.js-based chat interface and REST APIs that enable developers to quickly debug and demonstrate agent capabilities without writing custom UI code.

**Scope**: This page covers the Studio module structure, the Agent Chat UI frontend, REST API endpoints, and deployment strategies (embedded vs. standalone modes). For information about agent development and configuration, see [Agent Framework](#4). For details on building and packaging the project, see [Maven Build System and Dependencies](#2).

---

## Studio Architecture

The Studio module is organized into two primary components: server-side Java components providing REST APIs and a Next.js frontend application providing the user interface.

### Module Structure

The `spring-ai-alibaba-studio` module is defined at [spring-ai-alibaba-studio/pom.xml:1-169]() and has the following structure:

```
spring-ai-alibaba-studio/
├── src/
│   ├── main/
│   │   ├── java/          # Server-side Java code (REST APIs)
│   │   └── resources/
│   │       └── static/    # Embedded UI (built from agent-chat-ui)
│   └── test/
└── agent-chat-ui/         # Next.js frontend application
    ├── src/
    ├── public/
    ├── package.json
    └── .env.development   # Development configuration
```

**Module Structure Diagram**

```mermaid
graph TB
    subgraph "spring-ai-alibaba-studio Module"
        StudioPOM["spring-ai-alibaba-studio<br/>pom.xml"]
        
        subgraph "Server Components"
            JavaCode["Java REST APIs<br/>src/main/java"]
            StaticResources["Static Resources<br/>src/main/resources/static"]
            SpringBootWeb["spring-boot-starter-web"]
            AgentFramework["spring-ai-alibaba-agent-framework"]
        end
        
        subgraph "Client Components"
            NextJSApp["Next.js Application<br/>agent-chat-ui/"]
            UIBuild["Build Output<br/>agent-chat-ui/build"]
            EnvConfig[".env.development<br/>NEXT_PUBLIC_API_URL<br/>NEXT_PUBLIC_APP_NAME"]
        end
        
        subgraph "Build Pipeline"
            MavenResources["maven-resources-plugin<br/>copy-react-build"]
            SpringDoc["springdoc-openapi-maven-plugin<br/>openapi.yaml"]
        end
    end
    
    StudioPOM -->|configures| SpringBootWeb
    StudioPOM -->|depends on| AgentFramework
    JavaCode -->|uses| AgentFramework
    
    UIBuild -->|copied by| MavenResources
    MavenResources -->|to| StaticResources
    
    NextJSApp -->|builds to| UIBuild
    NextJSApp -->|configured by| EnvConfig
    
    JavaCode -->|documented by| SpringDoc
```

**Sources**: [spring-ai-alibaba-studio/pom.xml:1-169]()

### Key Dependencies

The Studio module declares the following core dependencies at [spring-ai-alibaba-studio/pom.xml:50-114]():

| Dependency | Purpose |
|------------|---------|
| `spring-ai-alibaba-agent-framework` | Provides agent runtime and execution capabilities |
| `spring-ai-alibaba-starter-dashscope` | DashScope LLM integration for testing |
| `spring-boot-starter-web` | REST API endpoints and embedded server |
| `spring-boot-configuration-processor` | Configuration metadata generation |
| `com.github.ben-manes.caffeine:caffeine` | Caching support |
| `jakarta.servlet:jakarta.servlet-api` | Servlet API (provided scope) |

For more details on components and deployment modes, see [Studio Architecture](#9.1).

**Sources**: [spring-ai-alibaba-studio/pom.xml:50-114]()

### Build Process

The build process integrates the Next.js frontend with the Spring Boot backend using two Maven plugins:

1. **springdoc-openapi-maven-plugin** ([spring-ai-alibaba-studio/pom.xml:118-136]()):
   - Generates OpenAPI specification at compile phase.
   - Output: `src/main/resources/openapi.yaml`.
   - API docs URL: `http://localhost:8080/v3/api-docs.yaml`.

2. **maven-resources-plugin** ([spring-ai-alibaba-studio/pom.xml:138-159]()):
   - Copies React build output from `ui/build` directory to `${project.build.outputDirectory}/static`.
   - Enables embedded UI mode by bundling frontend in the JAR.

**Sources**: [spring-ai-alibaba-studio/pom.xml:118-159]()

---

## Chat UI Components

The Agent Chat UI is a Next.js application located in the `agent-chat-ui/` directory. It provides a conversational interface for interacting with registered agents.

### Environment Configuration

The UI is configured through environment variables defined in `.env.development`:

| Variable | Purpose |
|----------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API base URL (e.g., `http://localhost:8080`) |
| `NEXT_PUBLIC_APP_NAME` | Agent name to invoke (e.g., `research_agent`) |
| `NEXT_PUBLIC_USER_ID` | User identifier for sessions |

For a detailed breakdown of the Next.js structure and pnpm deployment commands, see [Chat UI Components](#9.2).

**Sources**: [spring-ai-alibaba-studio/pom.xml:39-48]()

---

## Agent Chat API

The Studio module exposes REST API endpoints that the Chat UI communicates with. The API is documented via OpenAPI.

- **OpenAPI Spec**: Generated at [spring-ai-alibaba-studio/pom.xml:124-125]() to `src/main/resources/openapi.yaml`.
- **Endpoints**: Includes `ChatModelAPI` and `ChatClientAPI` for agent invocation and streaming.

For documentation on specific backend endpoints and OpenAPI generation, see [Agent Chat API](#9.3).

**Sources**: [spring-ai-alibaba-studio/pom.xml:118-136]()

---

## Deployment and Integration

The Studio supports two deployment modes: **embedded mode** (UI bundled with Spring Boot application) and **standalone mode** (separate Next.js server).

### Embedded Mode Setup

1. **Add Dependency**: Add `spring-ai-alibaba-studio` to your project [spring-ai-alibaba-studio/pom.xml:28]().
2. **Access**: Once the application starts, the UI is typically accessible at `/chatui/index.html`.

For guides on configuring custom agents like `simple_workflow` or `research_agent`, see [Deployment and Integration](#9.4).

**Sources**: [spring-ai-alibaba-studio/pom.xml:21-31]()

---

## Admin Platform

The **spring-ai-alibaba-admin** platform provides full AI Agent lifecycle management. Unlike the lightweight Studio module, the Admin platform is designed for enterprise-scale operations.

Key features include:
- **Prompt & Dataset Management**: Centralized storage and versioning.
- **Evaluator & Experiments**: Tools for testing agent performance.
- **Observability**: Integration with OpenTelemetry for traces.
- **Workflow Engine**: Visual orchestration of complex agent flows.

For details on Docker/Kubernetes deployment and knowledge base management, see [Admin Platform](#9.5).

**Admin to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["User Prompt Text"]
        AgentGoal["Agent Mission/Goal"]
    end

    subgraph "Admin Platform Entities"
        PromptVO["PromptVO (Nacos)"]
        Dataset["Dataset Management"]
        Observability["OpenTelemetry Traces"]
    end

    subgraph "Code Entity Space"
        ChatModelAPI["ChatModelAPI Controller"]
        ReactAgent["ReactAgent.java"]
        NacosConfig["NacosConfigService.java"]
        ObsStarter["starter-graph-observation"]
    end

    UserPrompt --> PromptVO
    PromptVO --> NacosConfig
    AgentGoal --> ReactAgent
    ReactAgent --> ChatModelAPI
    ChatModelAPI --> ObsStarter
    ObsStarter --> Observability
```

**Sources**: [spring-ai-alibaba-studio/pom.xml:1-169]()

---


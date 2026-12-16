<!-- source: DeepWiki mcp.deepwiki.com · repo langchain4j/langchain4j · page 6 Framework Integrations · fetched 2026-11-19 -->

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/embedding-models/azure-open-ai.md](docs/docs/integrations/embedding-models/azure-open-ai.md)
- [docs/docs/integrations/embedding-models/open-ai-official.md](docs/docs/integrations/embedding-models/open-ai-official.md)
- [docs/docs/integrations/embedding-models/open-ai.md](docs/docs/integrations/embedding-models/open-ai.md)
- [docs/docs/integrations/image-models/azure-dall-e.md](docs/docs/integrations/image-models/azure-dall-e.md)
- [docs/docs/integrations/image-models/dall-e.md](docs/docs/integrations/image-models/dall-e.md)
- [docs/docs/integrations/image-models/imagen.md](docs/docs/integrations/image-models/imagen.md)
- [docs/docs/integrations/image-models/open-ai-official.md](docs/docs/integrations/image-models/open-ai-official.md)
- [docs/docs/integrations/image-models/workers-ai.md](docs/docs/integrations/image-models/workers-ai.md)
- [docs/docs/integrations/language-models/azure-open-ai.md](docs/docs/integrations/language-models/azure-open-ai.md)
- [docs/docs/integrations/language-models/ollama.md](docs/docs/integrations/language-models/ollama.md)
- [docs/docs/integrations/language-models/open-ai-official.md](docs/docs/integrations/language-models/open-ai-official.md)
- [docs/docs/integrations/language-models/open-ai.md](docs/docs/integrations/language-models/open-ai.md)
- [docs/docs/integrations/language-models/openai-compatible.md](docs/docs/integrations/language-models/openai-compatible.md)
- [docs/docs/tutorials/ai-services.md](docs/docs/tutorials/ai-services.md)
- [docs/docs/tutorials/payara-micro-integration.md](docs/docs/tutorials/payara-micro-integration.md)
- [docs/docs/tutorials/rag.md](docs/docs/tutorials/rag.md)
- [docs/docs/tutorials/spring-boot-integration.md](docs/docs/tutorials/spring-boot-integration.md)

</details>



Framework integrations enable seamless use of LangChain4j within popular Java application frameworks. These integrations provide auto-configuration, dependency injection, and declarative APIs that align with each framework's conventions, eliminating boilerplate code and enabling rapid development of LLM-powered applications.

This page covers framework-specific integration modules. For core LangChain4j concepts like AI Services and tool calling, see [AI Services Framework](#2.3). For LLM provider integrations, see [LLM Provider Integrations](#4).

**Scope**: This page documents framework-specific features (auto-configuration, dependency injection, property-based configuration) for Spring Boot, Quarkus, Helidon, Micronaut, and Payara Micro. Core LangChain4j abstractions are covered in [Core Architecture](#2).

Sources: [docs/docs/intro.md:35-42](), [docs/docs/tutorials/spring-boot-integration.md:5-18]()

## Framework Integration Architecture

The following diagram illustrates how framework-specific "Starters" or "Extensions" bridge the gap between high-level application code and the underlying LangChain4j core entities.

**Bridging Natural Language to Code Entities**
```mermaid
graph TB
    subgraph "ApplicationSpace"
        USER["User Message: 'Check my booking'"]
        AIS["@AiService Interface Proxy"]
    end
    
    subgraph "FrameworkIntegrationLayer"
        SPRING["langchain4j-spring-boot-starter"]
        QUARKUS["quarkus-langchain4j"]
        PAYARA["MicroProfile Config / Jakarta EE"]
        AUTOCFG["AiService.java (Annotation Processing)"]
    end
    
    subgraph "CodeEntitySpace"
        CM["ChatModel (e.g., OpenAiChatModel)"]
        TOOL["@Tool (e.g., BookingTools.getBookingDetails)"]
        MEM["ChatMemory (e.g., MessageWindowChatMemory)"]
        RET["ContentRetriever"]
    end
    
    USER --> AIS
    AIS --> SPRING
    AIS --> QUARKUS
    AIS --> PAYARA
    
    SPRING --> AUTOCFG
    QUARKUS --> AUTOCFG
    AUTOCFG --> CM
    AUTOCFG --> TOOL
    AUTOCFG --> MEM
    AUTOCFG --> RET
    
    CM -.->|Processes| USER
    TOOL -.->|Logic| CM
```

Framework integrations sit between application code and LangChain4j core components. They provide auto-configuration classes or CDI producers that read framework-specific properties, instantiate provider implementations (like `OpenAiChatModel`), and register them as framework-managed beans. AI Services are discovered through classpath scanning and automatically wired with available components.

Sources: [docs/docs/tutorials/spring-boot-integration.md:121-125](), [docs/docs/tutorials/spring-boot-integration.md:140-148](), [docs/docs/tutorials/payara-micro-integration.md:7-10]()

## Spring Boot Integration

LangChain4j provides comprehensive Spring Boot integration, offering starters for LLM providers (e.g., OpenAI, Ollama), embedding stores, and a meta-starter for declarative AI Services with automatic component wiring. It supports both Spring Boot 3 and Spring Boot 4 via distinct artifact naming conventions [docs/docs/tutorials/spring-boot-integration.md:23-26]().

For a deep dive into configuration, bean injection patterns, and property-based setup, see the **[Spring Boot Integration](#6.1)** child page.

### Key Capabilities
- **Auto-configuration**: Automatically creates beans like `OpenAiChatModel` based on `application.properties` [docs/docs/tutorials/spring-boot-integration.md:47-57]().
- **Declarative AI Services**: Uses the `@AiService` annotation to turn interfaces into functional LLM clients managed as Spring beans [docs/docs/tutorials/spring-boot-integration.md:109-125]().
- **Automatic Tool Discovery**: Any Spring `@Component` or `@Service` with methods annotated with `@Tool` is automatically registered into the AI Service [docs/docs/tutorials/spring-boot-integration.md:149-171]().
- **Explicit Wiring**: Support for `wiringMode = EXPLICIT` when multiple models or components of the same type exist in the context [docs/docs/tutorials/spring-boot-integration.md:180-195]().

Sources: [docs/docs/tutorials/spring-boot-integration.md:12-171]()

## Other Frameworks and Extensions

Beyond Spring Boot, LangChain4j integrates with other modern Java stacks and provides extensions for specific language features or low-level customizations.

For details on these integrations, see **[Other Framework Integrations](#6.2)**.

### Quarkus and Jakarta EE
- **Quarkus**: Integration via the `quarkus-langchain4j` extension, providing CDI support, Dev Services, and optimized performance for native images [docs/docs/intro.md:66-66]().
- **Payara Micro / Jakarta EE**: Integration leveraging Jakarta EE and MicroProfile Config. Components like `OpenAiChatModel` are instantiated in JAX-RS resources using `@Inject` and `@PostConstruct` patterns [docs/docs/tutorials/payara-micro-integration.md:73-108]().
- **Helidon & Micronaut**: First-class integrations providing idiomatic configuration and dependency injection for their respective ecosystems [docs/docs/intro.md:38-40]().

### Kotlin and Observability
- **Kotlin Extensions**: Provides asynchronous non-blocking handling of chat interactions using Kotlin's coroutine capabilities and Flow adapters [docs/docs/intro.md:87-87]().
- **Observability**: Framework integrations simplify the attachment of listeners. Applications can listen for `AiServiceRegisteredEvent` in Spring to react when the framework initializes AI components [docs/docs/tutorials/spring-boot-integration.md:219-221]().

**Observability Event Flow**
```mermaid
sequenceDiagram
    participant App as "Spring/Quarkus App"
    participant AIS as "Assistant (@AiService)"
    participant L as "ChatModelListener"
    participant CM as "ChatModel (Code Entity)"

    App->>AIS: invoke chat(message)
    AIS->>L: onRequest(ChatModelRequestContext)
    AIS->>CM: chat(request)
    CM-->>AIS: ChatResponse
    AIS->>L: onResponse(ChatModelResponseContext)
    AIS-->>App: result String
```

Sources: [docs/docs/intro.md:87-87](), [docs/docs/tutorials/spring-boot-integration.md:217-221](), [docs/docs/tutorials/payara-micro-integration.md:7-10]()

## Document Processing

LangChain4j includes a modular document ingestion pipeline that can be integrated into any framework. This includes `DocumentLoader` implementations for various sources and `DocumentParser` implementations for different file formats.

For details on the ingestion pipeline, see **[Document Loaders and Parsers](#6.3)**.

### Integration Summary

| Framework / Tool | Primary Integration Module | Key Feature |
| :--- | :--- | :--- |
| **Spring Boot 3** | `langchain4j-spring-boot-starter` | Auto-configuration & `@AiService` [docs/docs/tutorials/spring-boot-integration.md:91-98]() |
| **Spring Boot 4** | `langchain4j-spring-boot4-starter` | Support for Spring Boot 4 ecosystem [docs/docs/tutorials/spring-boot-integration.md:100-107]() |
| **Quarkus** | `quarkus-langchain4j` | Native image support & CDI [docs/docs/intro.md:66-66]() |
| **Jakarta EE** | `langchain4j-core` | MicroProfile Config integration [docs/docs/tutorials/payara-micro-integration.md:7-10]() |
| **Easy RAG** | `langchain4j-easy-rag` | One-click RAG with Apache Tika [docs/docs/tutorials/rag.md:103-110]() |

For implementation details on Spring Boot, see [Spring Boot Integration](#6.1). For all other frameworks and technical customizations, see [Other Framework Integrations](#6.2). For document ingestion, see [Document Loaders and Parsers](#6.3).

---


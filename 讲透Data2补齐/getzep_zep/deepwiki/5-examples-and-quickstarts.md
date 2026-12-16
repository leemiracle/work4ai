<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/zep · page 5 Examples and Quickstarts · fetched 2026-11-22 -->

# Examples and Quickstarts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [examples/python/advanced.py](examples/python/advanced.py)
- [examples/python/requirements.txt](examples/python/requirements.txt)
- [examples/python/simple.py](examples/python/simple.py)

</details>



## Purpose and Scope

This page introduces the example applications and quickstart guides available in the Zep repository. These examples demonstrate practical integration patterns for using Zep's memory capabilities in AI applications. For detailed documentation on specific AI framework integrations, see [AI Framework Integrations](#4). For information about the Zep Cloud APIs used in these examples, see [Core Platform](#2).

The examples progress from basic API usage to advanced domain-specific implementations, covering:
- Basic client initialization and message handling
- Custom ontology definition for domain-specific knowledge graphs
- Multi-threaded conversation management
- Entity and relationship modeling

## Overview of Example Applications

The repository contains three primary categories of examples:

| Example Type | Location | Complexity | Key Features |
|-------------|----------|------------|--------------|
| Basic Python Example | `examples/python/simple.py` | Beginner | Client initialization, user creation, message threading |
| Advanced Python Example | `examples/python/advanced.py` | Intermediate | Custom ontology, entity/edge models, multi-session conversations |
| Agent Memory Demo | See [#5.2](#5.2) | Intermediate | Streamlit UI, side-by-side comparison, memory pre-population |
| Real Estate Quickstart | See [#5.3](#5.3) | Advanced | Domain-specific schema, property relationships, neighborhood modeling |

Sources: [examples/python/simple.py](), [examples/python/advanced.py]()

## Example Architecture Pattern

```mermaid
graph TB
    subgraph "Example Applications"
        SIMPLE["simple.py<br/>Basic Usage"]
        ADVANCED["advanced.py<br/>Custom Ontology"]
        AGENT["Agent Memory Example<br/>Streamlit UI"]
        REALESTATE["Real Estate Dashboard<br/>Domain Model"]
    end
    
    subgraph "Zep Python SDK"
        CLIENT["Zep client<br/>zep_cloud.client.Zep"]
        USER_API["client.user<br/>User Management"]
        THREAD_API["client.thread<br/>Thread Operations"]
        GRAPH_API["client.graph<br/>Ontology & Knowledge"]
    end
    
    subgraph "Data Models"
        MESSAGE["Message<br/>zep_cloud.types.Message"]
        ENTITY_MODEL["EntityModel<br/>Custom Entity Classes"]
        EDGE_MODEL["EdgeModel<br/>Custom Edge Classes"]
        ONTOLOGY["Ontology Schema<br/>entities + edges"]
    end
    
    subgraph "Zep Cloud Platform"
        USERS["User Service"]
        THREADS["Thread Service"]
        GRAPH_SVC["Graph Service"]
        TKG["Temporal Knowledge Graph"]
    end
    
    SIMPLE --> CLIENT
    ADVANCED --> CLIENT
    AGENT --> CLIENT
    REALESTATE --> CLIENT
    
    CLIENT --> USER_API
    CLIENT --> THREAD_API
    CLIENT --> GRAPH_API
    
    SIMPLE --> MESSAGE
    ADVANCED --> MESSAGE
    ADVANCED --> ENTITY_MODEL
    ADVANCED --> EDGE_MODEL
    ADVANCED --> ONTOLOGY
    
    USER_API --> USERS
    THREAD_API --> THREADS
    GRAPH_API --> GRAPH_SVC
    
    THREADS --> TKG
    GRAPH_SVC --> TKG
    USERS --> TKG
```

**Analysis**: All examples instantiate a `Zep` client from the Python SDK, which provides access to three primary APIs: `client.user` for identity management, `client.thread` for conversation storage, and `client.graph` for knowledge graph operations. Basic examples use the default ontology and simple `Message` objects. Advanced examples define custom `EntityModel` and `EdgeModel` classes to create domain-specific ontologies. All data flows into the Temporal Knowledge Graph backend in Zep Cloud.

Sources: [examples/python/simple.py:1-8](), [examples/python/advanced.py:1-12]()

## Example Data Flow

```mermaid
sequenceDiagram
    participant Example as "Example Script"
    participant SDK as "Zep SDK"
    participant UserAPI as "client.user"
    participant ThreadAPI as "client.thread"
    participant GraphAPI as "client.graph"
    participant Cloud as "Zep Cloud"
    
    Example->>SDK: "Zep(api_key=...)"
    SDK-->>Example: "client instance"
    
    opt Advanced Examples Only
        Example->>GraphAPI: "set_ontology(entities, edges)"
        GraphAPI->>Cloud: "Define custom schema"
    end
    
    Example->>UserAPI: "add(user_id, first_name, ...)"
    UserAPI->>Cloud: "Create user record"
    
    loop For Each Thread
        Example->>ThreadAPI: "create(thread_id, user_id)"
        ThreadAPI->>Cloud: "Initialize thread"
        
        loop For Each Message
            Example->>ThreadAPI: "add_messages(thread_id, [Message(...)])"
            ThreadAPI->>Cloud: "Store message"
            Cloud->>Cloud: "Extract entities & facts"
            Cloud->>Cloud: "Update knowledge graph"
        end
    end
    
    Cloud-->>Example: "Memory available for retrieval"
```

**Analysis**: The typical example flow begins with client initialization using an API key. Advanced examples optionally define custom ontologies via `client.graph.set_ontology()`. Next, a user is created with `client.user.add()`. Then, for each conversation thread, the example creates a thread with `client.thread.create()` and adds messages using `client.thread.add_messages()`. Zep Cloud automatically processes each message, extracting entities and relationships to build the temporal knowledge graph.

Sources: [examples/python/simple.py:8-28](), [examples/python/advanced.py:113-147]()

## Running the Examples

### Prerequisites

All examples require:

1. **API Key**: A valid Zep Cloud API key
2. **Environment Configuration**: Create a `.env` file with your API key
3. **Dependencies**: Install required packages

The environment configuration follows this pattern:

```
ZEP_API_KEY=your_zep_api_key_here
```

Sources: [.env.example:1-3]()

### Installation

The Python examples use a common set of dependencies managed through a requirements file:

| Dependency Category | Key Packages | Purpose |
|---------------------|-------------|---------|
| Core SDK | `zep-cloud==3.0.5` | Zep Cloud client library |
| Environment | `python-dotenv==1.1.1` | Configuration management |
| HTTP Client | `httpx==0.28.1`, `httpcore==1.0.9` | Underlying transport |
| Data Validation | `pydantic==2.11.7` | Schema validation |
| AI Frameworks | `langchain`, `openai`, `anthropic` | Optional integrations |

The requirements file includes both core dependencies and optional packages for extended examples.

Sources: [examples/python/requirements.txt:1-16]()

### Execution Pattern

All Python examples follow this execution pattern:

1. **Load Environment**: `load_dotenv(dotenv_path=find_dotenv())`
2. **Initialize Client**: `client = Zep(api_key=os.environ.get("ZEP_API_KEY"))`
3. **Configure Ontology** (optional): `client.graph.set_ontology()` or `client.graph.set_entity_types()`
4. **Create User**: `client.user.add(user_id=..., first_name=..., ...)`
5. **Process Threads**: Loop through conversation threads
6. **Add Messages**: `client.thread.add_messages(thread_id=..., messages=[Message(...)])`

Sources: [examples/python/simple.py:11-28](), [examples/python/advanced.py:11-163]()

## Basic vs. Advanced Examples

```mermaid
graph LR
    subgraph "simple.py - Basic Pattern"
        S_INIT["Client Init<br/>line 8"]
        S_EMPTY["Empty Ontology<br/>lines 17-19"]
        S_USER["User Creation<br/>lines 21-28"]
        S_THREAD["Simple Threads<br/>lines 30-43"]
        S_MSG["Basic Messages<br/>lines 54-55"]
    end
    
    subgraph "advanced.py - Advanced Pattern"
        A_INIT["Client Init<br/>line 12"]
        A_ENTITIES["Custom Entities<br/>Person, Destination<br/>lines 16-65"]
        A_EDGES["Custom Edges<br/>Visits, StaysAt<br/>lines 67-111"]
        A_ONTO["Set Ontology<br/>lines 113-147"]
        A_USER["User Creation<br/>lines 158-163"]
        A_THREAD["Complex Threads<br/>4 Sessions<br/>lines 165-250"]
        A_MSG["Rich Messages<br/>lines 261-262"]
    end
    
    S_INIT --> S_EMPTY
    S_EMPTY --> S_USER
    S_USER --> S_THREAD
    S_THREAD --> S_MSG
    
    A_INIT --> A_ENTITIES
    A_ENTITIES --> A_EDGES
    A_EDGES --> A_ONTO
    A_ONTO --> A_USER
    A_USER --> A_THREAD
    A_THREAD --> A_MSG
```

**Analysis**: The basic example (`simple.py`) uses an empty ontology via `client.graph.set_entity_types(entities={})` and demonstrates simple shoe shopping conversations. The advanced example (`advanced.py`) defines five custom entity types (`Person`, `Destination`, `Accommodation`, `Experience`, `TravelService`) and five edge types (`Visits`, `StaysAt`, `Participates`, `Books`, `Recommends`), then demonstrates complex travel planning scenarios across four conversation sessions with multiple participants.

Sources: [examples/python/simple.py:17-43](), [examples/python/advanced.py:16-147]()

## Custom Ontology Pattern

The advanced example demonstrates how to define domain-specific schemas:

```mermaid
graph TD
    subgraph "Entity Models - EntityModel Subclasses"
        PERSON["Person<br/>lines 16-24<br/>person_name, age<br/>relationship_to_user"]
        DEST["Destination<br/>lines 26-34<br/>destination_name<br/>country, best_season"]
        ACCOM["Accommodation<br/>lines 36-44<br/>accommodation_name<br/>star_rating, nightly_rate"]
        EXP["Experience<br/>lines 46-54<br/>experience_name<br/>duration, price_per_person"]
        SERVICE["TravelService<br/>lines 56-64<br/>service_name<br/>service_type, rating"]
    end
    
    subgraph "Edge Models - EdgeModel Subclasses"
        VISITS["Visits<br/>lines 67-74<br/>visit_purpose<br/>visit_frequency"]
        STAYS["StaysAt<br/>lines 76-83<br/>check_in_date<br/>check_out_date"]
        PART["Participates<br/>lines 85-92<br/>participation_date<br/>group_size"]
        BOOKS["Books<br/>lines 94-101<br/>booking_date<br/>confirmation_code"]
        REC["Recommends<br/>lines 103-110<br/>recommendation_reason<br/>confidence_level"]
    end
    
    subgraph "Ontology Registration"
        ONTO_CALL["client.graph.set_ontology()<br/>lines 113-147"]
        ENT_DICT["entities dict<br/>lines 114-120"]
        EDGE_DICT["edges dict<br/>lines 121-146"]
        SOURCE_TARGET["EntityEdgeSourceTarget<br/>Defines valid connections"]
    end
    
    PERSON --> ENT_DICT
    DEST --> ENT_DICT
    ACCOM --> ENT_DICT
    EXP --> ENT_DICT
    SERVICE --> ENT_DICT
    
    VISITS --> EDGE_DICT
    STAYS --> EDGE_DICT
    PART --> EDGE_DICT
    BOOKS --> EDGE_DICT
    REC --> EDGE_DICT
    
    ENT_DICT --> ONTO_CALL
    EDGE_DICT --> ONTO_CALL
    SOURCE_TARGET --> EDGE_DICT
```

**Analysis**: Custom entities inherit from `EntityModel` and define attributes using Pydantic `Field` descriptors with types like `EntityText` and `EntityInt`. Custom edges inherit from `EdgeModel` and define relationship attributes. The `client.graph.set_ontology()` call at line 113 registers both entities and edges, with each edge definition including valid source-target pairs via `EntityEdgeSourceTarget` objects.

Sources: [examples/python/advanced.py:16-147]()

## Message Threading Pattern

Both examples demonstrate multi-threaded conversation management:

```mermaid
graph TB
    subgraph "simple.py - 2 Threads"
        T1["Thread 1<br/>Adidas preference<br/>lines 31-35"]
        T2["Thread 2<br/>Switch to Puma<br/>lines 36-42"]
    end
    
    subgraph "advanced.py - 4 Threads"
        AT1["Thread 1: Italy Trip<br/>With wife Maria<br/>Spicy food preference<br/>lines 167-186"]
        AT2["Thread 2: Thailand<br/>With friend Jake<br/>Diving & culture<br/>lines 188-209"]
        AT3["Thread 3: Singapore<br/>With colleague Amanda<br/>Business travel<br/>lines 211-226"]
        AT4["Thread 4: Mexico<br/>Family reunion<br/>Changed food preference<br/>lines 228-249"]
    end
    
    subgraph "Thread Creation Loop"
        LOOP["for thread in threads<br/>lines 45-55 (simple)<br/>lines 252-262 (advanced)"]
        UUID["uuid.uuid4().hex[:4]<br/>Generate thread ID"]
        CREATE["client.thread.create()<br/>thread_id, user_id"]
        ADD["client.thread.add_messages()<br/>Message objects"]
    end
    
    T1 --> LOOP
    T2 --> LOOP
    AT1 --> LOOP
    AT2 --> LOOP
    AT3 --> LOOP
    AT4 --> LOOP
    
    LOOP --> UUID
    UUID --> CREATE
    CREATE --> ADD
```

**Analysis**: The basic example contains 2 conversation threads showing preference changes (Adidas → Puma). The advanced example contains 4 detailed conversation sessions: (1) Italy culinary tour with spouse and spicy food preference, (2) Thailand adventure with friend combining diving and culture, (3) Singapore business trip with colleague, (4) Mexico family reunion showing a changed food preference (no longer likes spicy). Each thread is created with a unique ID and populated with `Message` objects containing role, name, and content.

Sources: [examples/python/simple.py:30-55](), [examples/python/advanced.py:165-262]()

## Entity Field Types

The advanced example demonstrates Pydantic field types for entity attributes:

| Field Type | Python Import | Example Usage | Purpose |
|-----------|---------------|---------------|---------|
| `EntityText` | `from zep_cloud.external_clients.ontology` | `person_name: EntityText = Field(description=...)` | Text/string attributes |
| `EntityInt` | `from zep_cloud.external_clients.ontology` | `age: EntityInt = Field(description=...)` | Integer attributes |
| `Field` | `from pydantic` | `Field(description="...", default=None)` | Attribute metadata |

All entity and edge attributes use the Pydantic `Field` descriptor to provide descriptions that guide Zep's knowledge extraction process. The `default=None` pattern allows flexible entity creation without requiring all attributes.

Sources: [examples/python/advanced.py:6-24]()

## Key Learning Progression

The examples are designed to teach Zep integration in progressive stages:

1. **simple.py**: Learn client initialization, user creation, basic threading, and message handling with default ontology
2. **advanced.py**: Learn custom ontology definition, complex entity/edge modeling, and multi-session conversation patterns
3. **Agent Memory Example** (see [#5.2](#5.2)): Learn interactive UI development, memory visualization, and pre-population
4. **Real Estate Quickstart** (see [#5.3](#5.3)): Learn domain-specific schema design, relationship modeling, and practical application

Each example builds on concepts from the previous one, demonstrating progressively more sophisticated Zep usage patterns.

Sources: [examples/python/simple.py](), [examples/python/advanced.py]()

---


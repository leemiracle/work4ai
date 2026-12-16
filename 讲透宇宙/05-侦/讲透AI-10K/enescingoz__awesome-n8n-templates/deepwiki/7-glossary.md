<!-- source: DeepWiki mcp.deepwiki.com · repo enescingoz/awesome-n8n-templates · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json](Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json)
- [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json](Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json)
- [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json](OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json)
- [README-es.md](README-es.md)
- [README-fr.md](README-fr.md)
- [README-ja.md](README-ja.md)
- [README-ko.md](README-ko.md)
- [README.md](README.md)

</details>



This page provides definitions for the technical terms, platform-specific concepts, and architectural patterns found within the `awesome-n8n-templates` repository.

## Purpose and Scope

The glossary is designed to assist onboarding engineers in understanding the intersection of the n8n automation platform, Large Language Model (LLM) integrations, and the specific implementation choices made in these templates. It bridges high-level automation concepts with specific JSON node configurations and external service dependencies.

---

## Core n8n Platform Concepts

Terms related to the underlying execution engine used by all templates in this repository.

| Term | Definition |
| :--- | :--- |
| **Node** | The fundamental building block of an n8n workflow. Each node performs a specific action (e.g., `n8n-nodes-base.httpRequest`) or triggers the workflow [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:53-55](). |
| **Workflow** | A directed graph of nodes that automates a specific process. Workflows are stored as `.json` files in this repository [README.md:71-72](). |
| **Credential** | Encapsulated authentication data (API keys, OAuth2) required by nodes to interact with external services like Gmail or Slack [README.md:73](). |
| **Trigger** | A specialized node that starts a workflow based on an event (e.g., `n8n-nodes-base.manualTrigger` or `n8n-nodes-base.scheduleTrigger`) [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:12-13](). |

### Data Flow Architecture

The following diagram illustrates how data typically moves from a Trigger to an Action node within the templates.

**Workflow Execution Logic**
```mermaid
graph TD
    subgraph "n8n_Runtime"
        Trigger["n8n-nodes-base.manualTrigger"] -->|"$json_Payload"| Transform["n8n-nodes-base.set"]
        Transform -->|"$input.first().json"| Action["n8n-nodes-base.httpRequest"]
        Action -->|"$json.data"| Parser["n8n-nodes-base.code"]
    end
    
    subgraph "External_Entity_Space"
        Action -.->|HTTP_POST| API["Ollama_API_Endpoint"]
        API -.->|JSON_Response| Action
    end
```
**Sources:** [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:6-66](), [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:10-50]()

---

## AI & Machine Learning Terminology

Specific terms used in the AI-native templates (OpenAI, Ollama, LangChain).

### RAG (Retrieval-Augmented Generation)
A pattern where an LLM is provided with external data (retrieved from a vector store or document) to improve the accuracy and relevance of its response [README.md:98]().

### Local LLM (Ollama)
Several templates utilize **Ollama**, an open-source tool that allows running LLMs (like `llama3:8b`) locally.
* **Implementation:** These templates use the `n8n-nodes-base.httpRequest` node to communicate with the Ollama API at `http://localhost:11434/api/generate` [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:45-48]().
* **Parameters:** Often includes `temperature` (randomness) and `num_predict` (max tokens) [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:48-48]().

### Prompt Engineering Patterns
* **System Prompting:** Defining the "persona" of the AI (e.g., "You are a professional blog researcher") [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:48-48]().
* **Output Constraining:** Instructing the AI to return specific formats, usually "ONLY valid JSON" to facilitate parsing by subsequent nodes [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:48-48]().

---

## Integration Patterns

Standardized methods for connecting disparate systems.

### Human-in-the-Loop (HITL)
A design pattern where an automation pauses for human approval or editing before completing a final action (e.g., drafting an email but not sending it) [README-ja.md:122]().

### Chain of Thought / Multi-Step Pipelines
Workflows that break a complex task into sequential AI calls to improve quality.
* **Example:** The Blog Writer Pipeline uses four distinct stages: Research, Outline, Draft, and Edit [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:53-106]().

**Multi-Step AI Pipeline Diagram**
```mermaid
sequenceDiagram
    participant T as manualTrigger
    participant S as n8n-nodes-base.set
    participant R as Research_Node
    participant O as Outline_Node
    participant D as Draft_Node
    participant E as Edit_Node

    T->>S: Input Topic/Tone
    S->>R: Request Key Points
    R->>O: Provide Research Data
    O->>D: Provide Detailed Outline
    D->>E: Provide Raw Draft
    E->>S: Return Publication-Ready Markdown
```
**Sources:** [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:139-170]()

---

## Template-Specific Vocabulary

| Term | Context | Code Reference |
| :--- | :--- | :--- |
| **Classification** | Categorizing incoming data (e.g., SPAM vs. URGENT) using LLMs. | [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:42-42]() |
| **Parsing** | Extracting specific fields from an LLM's text response using JavaScript. | [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:59-59]() |
| **Brand Voice** | A configuration parameter used to steer AI tone in social media templates. | [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:23-26]() |
| **Vector Store** | Databases like Pinecone or Supabase used for storing document embeddings for RAG. | [README.md:99]() |

**Sources:**
* [README.md:1-110]()
* [README-ja.md:1-125]()
* [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:1-112]()
* [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:1-143]()
* [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:1-184]()
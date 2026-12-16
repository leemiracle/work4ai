<!-- source: DeepWiki mcp.deepwiki.com · repo leon-ai/leon · page 3 Skill System · fetched 2026-11-19 -->

# Skill System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/src/core/index.ts](server/src/core/index.ts)
- [server/src/core/llm-manager/llm-provider.ts](server/src/core/llm-manager/llm-provider.ts)
- [server/src/core/llm-manager/llm-providers/groq-llm-provider.ts](server/src/core/llm-manager/llm-providers/groq-llm-provider.ts)
- [server/src/core/llm-manager/llm-providers/local-llm-provider.ts](server/src/core/llm-manager/llm-providers/local-llm-provider.ts)
- [server/src/core/llm-manager/persona.ts](server/src/core/llm-manager/persona.ts)
- [server/src/core/stt/stt.ts](server/src/core/stt/stt.ts)
- [server/src/core/tcp-client.ts](server/src/core/tcp-client.ts)
- [server/src/core/tts/tts.ts](server/src/core/tts/tts.ts)
- [server/src/helpers/skill-domain-helper.ts](server/src/helpers/skill-domain-helper.ts)
- [server/src/pre-check.ts](server/src/pre-check.ts)
- [server/src/schemas/global-data-schemas.ts](server/src/schemas/global-data-schemas.ts)
- [server/src/schemas/skill-schemas.ts](server/src/schemas/skill-schemas.ts)
- [server/src/schemas/voice-config-schemas.ts](server/src/schemas/voice-config-schemas.ts)
- [skills/utilities/speed_test/skill.json](skills/utilities/speed_test/skill.json)

</details>



The Skill System is Leon's modular architecture for extending functionality through discrete, domain-organized capabilities. Built on TypeScript schema validation and bridge-based execution, this system enables developers to add new functionalities without modifying the core codebase. For detailed implementation guides, see [Skill Architecture](#3.1), [Node.js Bridge](#3.2), [Python Bridge](#3.3), [Widget System](#3.4), and [Skill Examples](#3.5).

## Overview

Skills are schema-validated units of functionality organized into domains, executing through bridge SDKs and supporting rich interactions via widgets and memory persistence. The system is built around the `SkillDomainHelper` class and validated through comprehensive schema checking.

**Schema-Based Architecture**
```mermaid
graph TD
    subgraph "Schema Validation Layer"
        domainSchemaObject["domainSchemaObject"]
        skillSchemaObject["skillSchemaObject"] 
        skillConfigSchemaObject["skillConfigSchemaObject"]
    end
    
    subgraph "Domain Organization"
        SkillDomainHelper["SkillDomainHelper.getSkillDomains()"]
        getSkillInfo["SkillDomainHelper.getSkillInfo()"]
        getSkillConfig["SkillDomainHelper.getSkillConfig()"]
    end
    
    subgraph "Execution Layer"
        SkillBridges["SkillBridges.NodeJS | SkillBridges.Python"]
        actionExists["SkillDomainHelper.actionExists()"]
        runAction["bridge.run(action)"]
    end
    
    domainSchemaObject --> SkillDomainHelper
    skillSchemaObject --> getSkillInfo
    skillConfigSchemaObject --> getSkillConfig
    
    SkillDomainHelper --> SkillBridges
    getSkillConfig --> actionExists
    actionExists --> runAction
```

**Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Processing"
        userUtterance["User Utterance"]
        nluProcessing["NLU Intent Recognition"]
        actionRecognition["LLM Action Recognition"]
    end
    
    subgraph "Skill System Core"
        validateSchema["validateSchema() pre-check"]
        skillDomains["Map<string, SkillDomain>"]
        skillExecution["Skill Action Execution"]
        bridgeSDK["Bridge SDK (nodejs/python)"]
    end
    
    subgraph "Response Generation"
        actionResponse["Action Response"]
        widgetRendering["Widget Rendering"]
        memoryPersistence["Memory Persistence"]
    end
    
    userUtterance --> nluProcessing
    nluProcessing --> actionRecognition
    actionRecognition --> validateSchema
    validateSchema --> skillDomains
    skillDomains --> skillExecution
    skillExecution --> bridgeSDK
    bridgeSDK --> actionResponse
    actionResponse --> widgetRendering
    actionResponse --> memoryPersistence
```

Sources:
- [server/src/schemas/skill-schemas.ts:129-173]()
- [server/src/helpers/skill-domain-helper.ts:40-99]()
- [server/src/pre-check.ts:207-271]()
- [server/src/core/llm-manager/persona.ts:134-139]()

## Domain Organization and Skill Structure

Skills are organized using the `SkillDomainHelper` class which manages hierarchical domain structures validated through TypeScript schemas.

**Domain Discovery and Management**
```mermaid
graph TD
    subgraph "SkillDomainHelper Operations"
        SKILLS_PATH["/skills directory"]
        getSkillDomains["getSkillDomains(): Map<string, SkillDomain>"]
        getSkillInfo["getSkillInfo(domain, skill): SkillSchema"]
        getSkillConfig["getSkillConfig(configPath, lang): SkillConfigWithGlobalEntities"]
        getSkillMemory["getSkillMemory(domain, skill, memory): Record<string, unknown>"]
    end
    
    subgraph "Schema Types"
        DomainSchema["DomainSchema: {name: string}"]
        SkillSchema["SkillSchema: {name, bridge, version, description, author}"]
        SkillConfigSchema["SkillConfigSchema: {variables, actions, answers, entities, resolvers}"]
    end
    
    subgraph "Bridge Integration"
        SkillBridges["SkillBridges.NodeJS | SkillBridges.Python | null"]
        actionExists["actionExists(lang, 'domain.skill.action'): boolean"]
    end
    
    SKILLS_PATH --> getSkillDomains
    getSkillDomains --> DomainSchema
    getSkillDomains --> SkillSchema
    getSkillConfig --> SkillConfigSchema
    SkillSchema --> SkillBridges
    SkillConfigSchema --> actionExists
```

**File Structure and Schema Validation**
```mermaid
graph TD
    subgraph "Directory Structure"
        skillsPath["skills/{domain}/{skill}/"]
        domainJson["domain.json: DomainSchema"]
        skillJson["skill.json: SkillSchema"] 
        configDir["config/{lang}.json: SkillConfigSchema"]
        memoryDir["memory/{name}.json: Skill Memory"]
        srcDir["src/: Implementation Files"]
    end
    
    subgraph "Validation Process"
        validateSchema["validateSchema() in pre-check.ts"]
        domainValidation["Domain Schema Validation"]
        skillValidation["Skill Schema Validation"]
        configValidation["Config Schema Validation"]
    end
    
    skillsPath --> domainJson
    skillsPath --> skillJson
    skillsPath --> configDir
    skillsPath --> memoryDir
    skillsPath --> srcDir
    
    domainJson --> domainValidation
    skillJson --> skillValidation
    configDir --> configValidation
    validateSchema --> domainValidation
    validateSchema --> skillValidation
    validateSchema --> configValidation
```

### Schema-Defined Configuration Structure

| Schema Component | Type Definition | Purpose |
|------------------|----------------|---------|
| `DomainSchema` | `{name: string}` | Domain metadata |
| `SkillSchema` | `{name, bridge, version, description, author}` | Skill metadata and bridge assignment |
| `SkillConfigSchema` | `{variables, actions, answers, entities, resolvers}` | Language-specific skill configuration |
| `SkillBridgeSchema` | `SkillBridges.NodeJS \| Python \| null` | Bridge type for execution |

Sources:
- [server/src/helpers/skill-domain-helper.ts:15-32]()
- [server/src/schemas/skill-schemas.ts:129-316]()
- [server/src/pre-check.ts:212-271]()
- [skills/utilities/speed_test/skill.json:1-11]()

## Skill Execution Framework

The execution framework integrates NLU processing, LLM-based action recognition, and bridge-based skill execution with comprehensive validation and memory management.

**Core Execution Pipeline**
```mermaid
sequenceDiagram
    participant User
    participant BRAIN as "BRAIN (core/brain/brain)"
    participant LLM_MANAGER as "LLM_MANAGER"
    participant SkillDomainHelper as "SkillDomainHelper"
    participant PYTHON_TCP_CLIENT as "PYTHON_TCP_CLIENT"
    participant Bridge as "Bridge SDK"
    participant Action as "Action.run()"
    participant Memory as "SkillDomainHelper.getSkillMemory()"
    participant SOCKET_SERVER as "SOCKET_SERVER"
    
    User->>BRAIN: "Input utterance"
    BRAIN->>LLM_MANAGER: "Action recognition + NER"
    LLM_MANAGER-->>BRAIN: "Classified action + entities"
    
    BRAIN->>SkillDomainHelper: "actionExists(lang, 'domain.skill.action')"
    SkillDomainHelper-->>BRAIN: "boolean"
    
    alt Valid Action
        BRAIN->>Bridge: "Execute skill action"
        Bridge->>Action: "run({lang, utterance, entities, resolvers, slots})"
        
        opt Memory Access
            Action->>Memory: "getSkillMemory(domain, skill, memory)"
            Memory-->>Action: "Record<string, unknown>"
        end
        
        opt Widget Response
            Action->>Action: "leon.answer({key, data, widget})"
        end
        
        Action-->>Bridge: "Response object"
        Bridge-->>BRAIN: "Formatted response"
        BRAIN->>SOCKET_SERVER: "Emit answer/widget events"
        SOCKET_SERVER-->>User: "Response display"
    end
```

**Skill Resolution and Validation**
```mermaid
graph TD
    subgraph "Pre-execution Validation"
        preCheck["validateSchema() in pre-check.ts"]
        domainDiscovery["SkillDomainHelper.getSkillDomains()"]
        skillValidation["Skill schema validation"]
        configValidation["Config schema validation"]
    end
    
    subgraph "Runtime Execution"
        actionLookup["SkillDomainHelper.actionExists()"]
        bridgeSelection["Bridge type from SkillSchema.bridge"]
        contextBuilding["Build execution context"]
        actionExecution["Bridge SDK action execution"]
    end
    
    subgraph "Response Processing"
        memoryOperations["Memory read/write operations"]
        widgetGeneration["Widget component generation"]
        answerFormatting["Answer formatting and delivery"]
    end
    
    preCheck --> domainDiscovery
    domainDiscovery --> skillValidation
    skillValidation --> configValidation
    configValidation --> actionLookup
    actionLookup --> bridgeSelection
    bridgeSelection --> contextBuilding
    contextBuilding --> actionExecution
    actionExecution --> memoryOperations
    actionExecution --> widgetGeneration
    memoryOperations --> answerFormatting
    widgetGeneration --> answerFormatting
```

Sources:
- [server/src/helpers/skill-domain-helper.ts:238-271]()
- [server/src/core/index.ts:40-87]()
- [server/src/pre-check.ts:208-271]()
- [server/src/core/llm-manager/persona.ts:134-139]()

## Action Types and Entity Configuration

Leon supports multiple action types and entity recognition systems defined through the skill configuration schema.

**Action Type System**
```mermaid
graph TD
    subgraph "SkillConfigSchema Action Types"
        logicAction["type: 'logic' - Business logic via code execution"]
        dialogAction["type: 'dialog' - Template responses without code"]
    end
    
    subgraph "Action Configuration"
        actionConfig["actions: Record<string, ActionConfig>"]
        utteranceSamples["utterance_samples: string[] - NLU training data"]
        answers["answers: Array<answerTypes> - Response templates"]
        slots["slots: Array<SlotConfig> - Information gathering"]
        loops["loop: LoopConfig - Continuous action execution"]
    end
    
    subgraph "Entity Types"
        enumEntity["skillCustomEnumEntityType - Bag of words + synonyms"]
        regexEntity["skillCustomRegexEntityType - Regex pattern matching"]
        trimEntity["skillCustomTrimEntityType - Conditional text extraction"]
        llmEntity["skillCustomLLMEntityType - LLM-based JSON schema extraction"]
    end
    
    logicAction --> actionConfig
    dialogAction --> actionConfig
    actionConfig --> utteranceSamples
    actionConfig --> answers
    actionConfig --> slots
    actionConfig --> loops
    
    actionConfig --> enumEntity
    actionConfig --> regexEntity
    actionConfig --> trimEntity
    actionConfig --> llmEntity
```

**Entity Configuration Examples**

| Entity Type | Schema Definition | Use Case |
|-------------|------------------|----------|
| `enum` | `{type: 'enum', name: string, options: Record<string, {synonyms: string[]}>}` | Predefined vocabulary with synonyms |
| `regex` | `{type: 'regex', name: string, regex: string}` | Pattern-based extraction |
| `trim` | `{type: 'trim', name: string, conditions: TrimCondition[]}` | Conditional text parsing |
| `llm` | `{type: 'llm', schema: JsonSchema}` | LLM-powered structured extraction |

**Action Execution Context**
```mermaid
graph TD
    subgraph "Action Runtime"
        bridgeSDK["Bridge SDK"]
        actionParams["ActionParams: {lang, utterance, entities, resolvers, slots}"]
        skillMemory["SkillDomainHelper.getSkillMemory()"]
        leonAnswer["leon.answer({key, data, widget})"]
    end
    
    subgraph "Configuration Resolution"
        getSkillConfig["getSkillConfig(configPath, lang)"]
        globalEntities["GlobalEntitySchema integration"]
        resolverResolution["Resolver value conversion"]
        slotFilling["Slot-based information gathering"]
    end
    
    bridgeSDK --> actionParams
    getSkillConfig --> globalEntities
    globalEntities --> resolverResolution
    resolverResolution --> slotFilling
    actionParams --> skillMemory
    slotFilling --> leonAnswer
```

Sources:
- [server/src/schemas/skill-schemas.ts:12-127]()
- [server/src/schemas/skill-schemas.ts:174-311]()
- [server/src/helpers/skill-domain-helper.ts:163-204]()
- [server/src/schemas/global-data-schemas.ts:4-55]()

## Memory System

The Memory System allows skills to store and retrieve persistent data:

```mermaid
graph TD
    Skill["Skill Action"] --> CreateMemory["new Memory({name, defaultMemory})"]
    CreateMemory --> ReadOperation["memory.read()"]
    CreateMemory --> WriteOperation["memory.write(data)"]
    CreateMemory --> ClearOperation["memory.clear()"]
    
    ReadOperation --> MemoryFile["JSON file in skill's memory directory"]
    WriteOperation --> MemoryFile
    ClearOperation --> MemoryFile
    
    CrossSkillMemory["Cross-Skill Memory Access:\nnew Memory({name: 'domain:skill:memoryName'})"] --> ReadOnlyAccess["Read-only access to other skill's memory"]
```

Sources:
- [bridges/nodejs/src/sdk/memory.ts:11-100]()
- [skills/utilities/timer/src/lib/memory.ts:11-55]()

A skill can:
1. Create memory objects with a name and default value
2. Read from memory files
3. Write to memory files
4. Access other skills' memory (read-only) using `domain:skill:memoryName` syntax

## Widget System

The Widget System enables skills to create rich, interactive UI components for responses:

```mermaid
graph TD
    ActionFunction["Action Function"] --> CreateWidget["Create Widget with params"]
    CreateWidget --> RenderWidget["widget.render() → WidgetComponent"]
    RenderWidget --> ReturnWidget["Return in leon.answer({widget})"]
    
    ReturnWidget --> ClientReceivesWidget["Client receives widget definition"]
    ClientReceivesWidget --> ClientRendersWidget["Client renders React component"]
    
    ClientRendersWidget --> UserInteracts["User interacts with widget"]
    UserInteracts --> EventTriggered["Event triggered"]
    EventTriggered --> ServerReceivesEvent["Server receives event"]
    ServerReceivesEvent --> SkillHandlesEvent["Skill handles event"]
```

Sources:
- [skills/utilities/timer/src/widgets/timer-widget.ts:13-53]() 
- [skills/utilities/timer/src/actions/set_timer.ts:26-35]()
- [app/src/js/chatbot.js:195-242]()
- [server/src/core/http-server/api/fetch-widget/get.ts:9-126]()

Widgets:
1. Are created with parameters that control their appearance and behavior
2. Can define supported events that communicate back to the server
3. Are rendered in the client using Aurora UI components
4. Can be fetched and updated via HTTP endpoints

## Skill Endpoints

For more complex interactions, skills can define HTTP endpoints that the client can call directly:

```mermaid
graph TD
    Client["Client"] --> HTTPRequest["HTTP Request to /api/action/{domain}/{skill}/{action}"]
    HTTPRequest --> SkillEndpoint["Skill Endpoint Handler"]
    SkillEndpoint --> ActionExecution["Action Execution"]
    ActionExecution --> Response["Response to Client"]
```

Sources:
- [core/skills-endpoints.json:1-295]()

These endpoints allow direct communication with skills for stateful interactions like:
- Game state management (Akinator, Guess the Number)
- To-do list operations
- Multi-turn conversations

## Development Workflow

To create a new skill:

1. Create appropriate directories in the skills folder
2. Define configuration in `config/{lang}.json`
3. Implement actions in `src/actions/{action}.ts`
4. Optionally create widgets in `src/widgets/{widget}.ts`
5. Optionally use memory for persistence

The skill will then be automatically integrated into Leon's NLU system based on the utterance samples defined in the configuration.

Sources:
- [skills/tsconfig.json]()
- [bridges/nodejs/tsconfig.json]()
- [tsconfig.json]()

---


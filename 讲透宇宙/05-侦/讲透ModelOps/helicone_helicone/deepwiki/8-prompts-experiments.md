<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 8 Prompts & Experiments · fetched 2026-11-28 -->

# Prompts & Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bifrost/app/blog/blogs/best-langsmith-alternatives/src.mdx](bifrost/app/blog/blogs/best-langsmith-alternatives/src.mdx)
- [bifrost/app/blog/blogs/open-source-monitoring-for-openai/src.mdx](bifrost/app/blog/blogs/open-source-monitoring-for-openai/src.mdx)
- [bifrost/app/components/templates/pricing/RequestLogTableV2.tsx](bifrost/app/components/templates/pricing/RequestLogTableV2.tsx)
- [bifrost/components/templates/pricing/featureTable.tsx](bifrost/components/templates/pricing/featureTable.tsx)
- [examples/qawolf/examples.ts](examples/qawolf/examples.ts)
- [web/components/shared/ProBlockerComponents/ProFeatureDialog.tsx](web/components/shared/ProBlockerComponents/ProFeatureDialog.tsx)
- [web/components/shared/ProBlockerComponents/ProFeatureWrapper.tsx](web/components/shared/ProBlockerComponents/ProFeatureWrapper.tsx)
- [web/components/shared/helicone/FeatureUpgradeCard.tsx](web/components/shared/helicone/FeatureUpgradeCard.tsx)
- [web/components/templates/datasets/datasetsPage.tsx](web/components/templates/datasets/datasetsPage.tsx)
- [web/components/templates/organization/plan/MigrateGrowthToPro.tsx](web/components/templates/organization/plan/MigrateGrowthToPro.tsx)
- [web/components/templates/organization/plan/freeBillingPage.tsx](web/components/templates/organization/plan/freeBillingPage.tsx)
- [web/components/templates/organization/plan/proBillingPage.tsx](web/components/templates/organization/plan/proBillingPage.tsx)
- [web/components/templates/pricing/contactCTA.tsx](web/components/templates/pricing/contactCTA.tsx)
- [web/components/templates/pricing/featureTable.tsx](web/components/templates/pricing/featureTable.tsx)
- [web/components/templates/pricing/pricingCompare.tsx](web/components/templates/pricing/pricingCompare.tsx)
- [web/components/templates/pricing/upgradeToProCTA.tsx](web/components/templates/pricing/upgradeToProCTA.tsx)
- [web/components/templates/prompts/experiments/table/experimentsPage.tsx](web/components/templates/prompts/experiments/table/experimentsPage.tsx)
- [web/components/templates/prompts/id/promptChatRow.tsx](web/components/templates/prompts/id/promptChatRow.tsx)
- [web/components/templates/prompts/id/promptPlayground.tsx](web/components/templates/prompts/id/promptPlayground.tsx)
- [web/components/templates/prompts/promptsPage.tsx](web/components/templates/prompts/promptsPage.tsx)
- [web/components/templates/requests/UnauthorizedView.tsx](web/components/templates/requests/UnauthorizedView.tsx)

</details>



This document covers Helicone's prompt management and experimentation system, which enables users to create, version, test, and compare LLM prompts and their outputs. The system supports both UI-based prompt creation and code-based imports, along with A/B testing capabilities through experiments.

For information about the testing playground interface, see [Testing Playground](#9). For dataset management used in experiments, see [Sessions & Tracing](#7).

## Overview

The Prompts & Experiments system consists of two main components:

- **Prompts**: Template management for LLM requests with variable substitution and versioning
- **Experiments**: A/B testing framework for comparing different prompts, models, and parameters

## Prompt Management Architecture

```mermaid
graph TB
    UI["PromptsPage"] --> CreatePrompt["useCreatePrompt hook"]
    UI --> PromptList["usePrompts hook"]
    
    CreatePrompt --> JawnAPI["Jawn Backend API"]
    PromptList --> JawnAPI
    
    JawnAPI --> PostgresPrompts[("PostgreSQL - Prompts Table")]
    JawnAPI --> PromptVersions[("PostgreSQL - Prompt Versions")]
    
    PromptPlayground["PromptPlayground"] --> MessageRenderer["MessageRendererComponent"]
    PromptPlayground --> ModelSelect["MODEL_LIST selection"]
    
    MessageRenderer --> PromptChatRow["PromptChatRow[]"]
    PromptChatRow --> VariableExtraction["Variable Extraction"]
    
    CodeImport["hpf template strings"] --> PromptHeaders["Helicone-Prompt-Id header"]
    PromptHeaders --> WorkerProxy["Worker Proxy"]
    WorkerProxy --> JawnAPI
    
    FreeTier["FreeTierLimitWrapper"] --> ProUpgrade["Pro Feature Blocking"]
```

**Sources:** [web/components/templates/prompts/promptsPage.tsx:1-361](), [web/components/templates/prompts/id/promptPlayground.tsx:1-344](), [web/components/templates/prompts/id/promptChatRow.tsx:1-766]()

## Core Prompt Data Model

```mermaid
erDiagram
    PROMPTS {
        string id PK
        string user_defined_id
        int major_version
        timestamp created_at
        json metadata
        string organization_id
    }
    
    PROMPT_VERSIONS {
        string id PK
        string prompt_id FK
        json template
        string model
        int version_number
        timestamp created_at
    }
    
    REQUESTS {
        string id PK
        string prompt_id FK
        json request_body
        json response_body
        timestamp created_at
    }
    
    EXPERIMENTS {
        string id PK
        string name
        string original_prompt_version FK
        timestamp created_at
        json metadata
    }
    
    PROMPTS ||--o{ PROMPT_VERSIONS : "has versions"
    PROMPTS ||--o{ REQUESTS : "generates"
    PROMPT_VERSIONS ||--o{ EXPERIMENTS : "used in"
```

**Sources:** [web/components/templates/prompts/promptsPage.tsx:245-273](), [web/components/templates/prompts/experiments/table/experimentsPage.tsx:228-275]()

## Prompt Creation and Editing

### UI-Based Prompt Creation

The system supports creating prompts directly through the web interface:

```mermaid
sequenceDiagram
    participant User
    participant PromptsPage
    participant CreatePrompt
    participant PromptPlayground
    participant JawnAPI
    
    User->>PromptsPage: Click "New Prompt"
    PromptsPage->>CreatePrompt: handleCreatePrompt()
    CreatePrompt->>JawnAPI: POST /v1/prompts
    Note over CreatePrompt: Creates base template with gpt-4o-mini
    JawnAPI-->>CreatePrompt: Returns prompt.id
    CreatePrompt->>PromptPlayground: Navigate to /prompts/{id}
    
    User->>PromptPlayground: Edit messages
    PromptPlayground->>MessageRenderer: Update prompt content
    MessageRenderer->>VariableExtraction: Extract {{variables}}
    VariableExtraction-->>MessageRenderer: Convert to helicone-prompt-input tags
    
    User->>PromptPlayground: Save changes
    PromptPlayground->>JawnAPI: PUT /v1/prompts/{id}
```

**Sources:** [web/components/templates/prompts/promptsPage.tsx:58-87](), [web/components/templates/prompts/id/promptPlayground.tsx:48-341]()

### Code-Based Prompt Import

Prompts can be imported from application code using the `hpf` template function:

```mermaid
graph LR
    AppCode["Application Code"] --> HPF["hpf template string"]
    HPF --> Variables["${{variable}} syntax"]
    Variables --> HeliconeHeader["Helicone-Prompt-Id header"]
    
    HeliconeHeader --> Worker["Worker Proxy"]
    Worker --> RequestCapture["Request Capture"]
    RequestCapture --> PromptRegistry["Prompt Registry"]
    
    PromptRegistry --> UIDisplay["UI Prompt Display"]
    UIDisplay --> ReadOnly["View-only in UI"]
```

The import syntax shown in the UI:
```typescript
import { hpf } from "@helicone/prompts";

const chatCompletion = await openai.chat.completions.create({
  messages: [{
    role: "user",
    content: hpf`Write a story about ${{ scene }}`,
  }],
  model: "gpt-4o-mini",
}, {
  headers: {
    "Helicone-Prompt-Id": "prompt_story",
  },
});
```

**Sources:** [web/components/templates/prompts/promptsPage.tsx:136-167]()

## Variable System

### Variable Extraction and Substitution

```mermaid
graph TB
    UserInput["User types: {{username}} said hello"] --> RegexMatch["Regex: /\{\{([^}]+)\}\}/g"]
    RegexMatch --> VariableList["variables: ['username']"]
    
    VariableList --> HeliconeTag["<helicone-prompt-input key='username' />"]
    HeliconeTag --> StoredPrompt["Stored Prompt Template"]
    
    RuntimeInput["Runtime Input: {username: 'John'}"] --> Substitution["replaceTemplateVariables()"]
    StoredPrompt --> Substitution
    Substitution --> FinalPrompt["Final: John said hello"]
    
    FinalPrompt --> LLMRequest["LLM API Request"]
```

The variable extraction logic handles both formats:
- `{{variable_name}}` - Double braces for UI
- `<helicone-prompt-input key="variable_name" />` - XML tags for storage

**Sources:** [web/components/templates/prompts/id/promptChatRow.tsx:476-516](), [web/components/templates/prompts/id/promptPlayground.tsx:60-110]()

## Prompt Playground Interface

### Message Management

```mermaid
graph TB
    PromptPlayground --> MessageList["currentChat: PromptMessage[]"]
    MessageList --> MessageRenderer["MessageRendererComponent"]
    
    MessageRenderer --> ChatRows["PromptChatRow components"]
    ChatRows --> RoleSelector["RoleButton (system/user/assistant)"]
    ChatRows --> ContentEditor["MarkdownEditor"]
    ChatRows --> FileUpload["AddFileButton (images)"]
    
    ContentEditor --> VariableDetection["extractVariables()"]
    VariableDetection --> VariableTags["Variable badge display"]
    
    PlaygroundActions["Playground Actions"] --> AddMessage["Add Message button"]
    PlaygroundActions --> ModelSelection["MODEL_LIST dropdown"]
    PlaygroundActions --> SavePrompt["Save prompt button"]
```

### Model Selection and Testing

The playground supports multiple LLM providers through the `MODEL_LIST` configuration:

```mermaid
graph LR
    ModelSelect["Model Selection"] --> OpenAI["OpenAI models"]
    ModelSelect --> Anthropic["Anthropic models"] 
    ModelSelect --> Others["Other providers"]
    
    SelectedModel["Selected Model"] --> PromptObject["PromptObject creation"]
    PromptObject --> APICall["Test API call"]
    APICall --> ResponseDisplay["Response rendering"]
```

**Sources:** [web/components/templates/prompts/id/promptPlayground.tsx:134-341](), [web/components/templates/prompts/id/promptChatRow.tsx:223-766]()

## Experiments System

### Experiment Creation Workflow

```mermaid
sequenceDiagram
    participant User
    participant ExperimentsPage
    participant StartFromPromptDialog
    participant JawnAPI
    participant ExperimentView
    
    User->>ExperimentsPage: Click "Start new experiment"
    ExperimentsPage->>ExperimentsPage: Show dropdown menu
    
    alt Start from scratch
        User->>ExperimentsPage: Select "Start from scratch"
        ExperimentsPage->>JawnAPI: POST /v2/experiment/create/empty
        JawnAPI-->>ExperimentsPage: Return experimentId
        ExperimentsPage->>ExperimentView: Navigate to /experiments/{id}
    else Start from prompt
        User->>ExperimentsPage: Select "Start from prompt"
        ExperimentsPage->>StartFromPromptDialog: Open dialog
        User->>StartFromPromptDialog: Select prompt
        StartFromPromptDialog->>JawnAPI: POST /v2/experiment/create/from-prompt
        JawnAPI-->>StartFromPromptDialog: Return experimentId
        StartFromPromptDialog->>ExperimentView: Navigate to /experiments/{id}
    end
```

### Experiment Data Management

```mermaid
graph TB
    ExperimentsPage --> ExperimentHooks["useExperimentTables hook"]
    ExperimentHooks --> JawnAPI["Jawn API"]
    
    JawnAPI --> ExperimentsList["experiments array"]
    ExperimentsList --> TableDisplay["ThemedTable display"]
    
    TableDisplay --> ExperimentRow["Individual experiment rows"]
    ExperimentRow --> ExperimentName["name field"]
    ExperimentRow --> CreatedAt["created_at timestamp"]
    ExperimentRow --> DeleteAction["Delete button"]
    
    DeleteAction --> DeleteMutation["deleteExperiment.mutateAsync()"]
    DeleteMutation --> ConfirmDialog["Delete confirmation dialog"]
```

**Sources:** [web/components/templates/prompts/experiments/table/experimentsPage.tsx:39-281]()

## Free Tier Integration

### Feature Limiting

```mermaid
graph TB
    FeatureAccess["Feature Access Check"] --> FreeTierLimit["useFeatureLimit('prompts')"]
    FreeTierLimit --> PromptCount["Current prompt count"]
    
    PromptCount --> CanCreate{"canCreate?"}
    CanCreate -->|true| EnableFeatures["Enable creation buttons"]
    CanCreate -->|false| ShowBanner["FreeTierLimitBanner"]
    
    ShowBanner --> UpgradePrompt["Upgrade to Pro messaging"]
    UpgradePrompt --> ProDialog["UpgradeProDialog"]
    
    EnableFeatures --> WrapperCheck["FreeTierLimitWrapper"]
    WrapperCheck --> ButtonStates["Button enabled/disabled states"]
```

The system enforces limits on:
- Number of prompts (free tier limit)
- Number of experiments (free tier limit)
- Advanced features requiring Pro subscription

**Sources:** [web/components/templates/prompts/promptsPage.tsx:52-178](), [web/components/templates/prompts/experiments/table/experimentsPage.tsx:53-192]()

## Integration with LLM Gateway

### Request Flow with Prompts

```mermaid
sequenceDiagram
    participant App["User Application"]
    participant Worker["Worker Proxy"]
    participant Jawn["Jawn Backend"]
    participant PromptDB["Prompt Database"]
    participant LLM["LLM Provider"]
    
    App->>Worker: Request with Helicone-Prompt-Id
    Worker->>Jawn: Log prompt usage
    Jawn->>PromptDB: Record prompt execution
    
    Worker->>LLM: Forward request to provider
    LLM-->>Worker: Return response
    Worker-->>App: Return response
    
    Worker->>Jawn: Log complete request/response
    Jawn->>PromptDB: Update prompt metrics
```

### Prompt Metadata Storage

Prompts store metadata indicating their creation source:
- `metadata.createdFromUi: true` - Created in UI (editable)
- `metadata.createdFromUi: false/undefined` - Created from code (read-only)

This determines the permission level shown in the UI with appropriate badges and editing capabilities.

**Sources:** [web/components/templates/prompts/promptsPage.tsx:284-320]()

## API Integration Points

### Key Hooks and Services

- `usePrompts()` - Fetches prompt list
- `useCreatePrompt()` - Creates new prompts  
- `useExperimentTables()` - Manages experiment data
- `useFeatureLimit()` - Enforces tier limits

### Backend Endpoints

- `POST /v1/prompts` - Create prompt
- `GET /v1/prompts` - List prompts
- `PUT /v1/prompts/{id}` - Update prompt
- `POST /v2/experiment/create/empty` - Create blank experiment
- `POST /v2/experiment/create/from-prompt` - Create experiment from prompt

**Sources:** [web/services/hooks/prompts/prompts.ts](), [web/components/templates/prompts/experiments/table/experimentsPage.tsx:76-84]()

---


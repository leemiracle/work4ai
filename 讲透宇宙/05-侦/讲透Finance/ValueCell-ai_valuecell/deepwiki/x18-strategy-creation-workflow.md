<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Strategy Creation Workflow · fetched 2026-11-12 -->

# Strategy Creation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/app/agent/components/strategy-items/modals/create-strategy-modal.tsx](frontend/src/app/agent/components/strategy-items/modals/create-strategy-modal.tsx)
- [frontend/src/app/agent/components/strategy-items/modals/strategy-detail-modal.tsx](frontend/src/app/agent/components/strategy-items/modals/strategy-detail-modal.tsx)
- [frontend/src/app/rank/board.tsx](frontend/src/app/rank/board.tsx)
- [frontend/src/app/rank/components/strategy-remote-modal.tsx](frontend/src/app/rank/components/strategy-remote-modal.tsx)
- [frontend/src/components/ui/alert.tsx](frontend/src/components/ui/alert.tsx)
- [frontend/src/components/valuecell/modal/copy-strategy-modal.tsx](frontend/src/components/valuecell/modal/copy-strategy-modal.tsx)
- [frontend/src/components/valuecell/modal/login-modal.tsx](frontend/src/components/valuecell/modal/login-modal.tsx)
- [frontend/src/lib/api-client.ts](frontend/src/lib/api-client.ts)

</details>



## Purpose and Scope

This page documents the frontend user interface workflow for creating and duplicating trading strategies in ValueCell. It covers the multi-step modal forms, validation schemas, and API integration for strategy creation. For information about strategy execution and runtime behavior, see [Strategy Agent and Runtime](#3.4.1). For viewing and managing existing strategies, see [Strategy List and Details](#4.3.3). For monitoring strategy performance, see [Portfolio Views and Monitoring](#4.3.2).

---

## Overview

ValueCell provides two primary workflows for creating trading strategies:

1. **Create New Strategy**: A three-step wizard that guides users through configuring AI models, exchange connections, and trading parameters
2. **Duplicate Existing Strategy**: Pre-fills the creation wizard with configuration from an existing strategy (either owned by the user or from the public leaderboard)

Both workflows use the same underlying form infrastructure and validation schemas, culminating in a call to the `/strategies/agent/create` API endpoint.

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `CreateStrategyModal` | [frontend/src/app/agent/components/strategy-items/modals/create-strategy-modal.tsx]() | Main three-step creation wizard |
| `CopyStrategyModal` | [frontend/src/components/valuecell/modal/copy-strategy-modal.tsx]() | Duplication workflow with prompt editing |
| `StrategyRemoteModal` | [frontend/src/app/rank/components/strategy-remote-modal.tsx]() | View and duplicate strategies from leaderboard |
| `StrategyDetailModal` | [frontend/src/app/agent/components/strategy-items/modals/strategy-detail-modal.tsx]() | View and duplicate user's own strategies |

**Sources:** [frontend/src/app/agent/components/strategy-items/modals/create-strategy-modal.tsx:1-265](), [frontend/src/components/valuecell/modal/copy-strategy-modal.tsx:1-274]()

---

## Strategy Creation Modal Architecture

The following diagram shows the component hierarchy and state flow for the strategy creation workflow:

### Component Structure and State Flow

```mermaid
graph TB
    subgraph "CreateStrategyModal Component"
        ModalState["Modal State<br/>{open, currentStep, error}"]
        
        subgraph "Step 1 Components"
            Form1["form1: useAppForm<br/>aiModelSchema"]
            AIModelForm["AIModelForm<br/>Provider, Model, API Key"]
        end
        
        subgraph "Step 2 Components"
            Form2["form2: useAppForm<br/>exchangeSchema"]
            ExchangeForm["ExchangeForm<br/>Trading Mode, Exchange, Credentials"]
        end
        
        subgraph "Step 3 Components"
            Form3["form3: useAppForm<br/>tradingStrategySchema"]
            TradingStrategyForm["TradingStrategyForm<br/>Name, Capital, Symbols, Prompt"]
        end
        
        StepIndicator["StepIndicator<br/>Visual progress"]
        DialogFooter["DialogFooter<br/>Back/Next/Confirm buttons"]
    end
    
    subgraph "External Dependencies"
        GetModelProviderDetail["useGetModelProviderDetail<br/>Fetch available models"]
        GetStrategyPrompts["useGetStrategyPrompts<br/>Fetch prompt templates"]
        GetStrategyList["useGetStrategyList<br/>Name conflict detection"]
        CreateStrategy["useCreateStrategy<br/>POST /strategies/agent/create"]
    end
    
    subgraph "Validation Schemas"
        aiModelSchema["aiModelSchema<br/>provider, model_id, api_key"]
        exchangeSchema["exchangeSchema<br/>trading_mode, exchange_id, credentials"]
        tradingStrategySchema["tradingStrategySchema<br/>strategy_name, initial_capital, etc"]
    end
    
    Form1 -->|"Validates with"| aiModelSchema
    Form2 -->|"Validates with"| exchangeSchema
    Form3 -->|"Validates with"| tradingStrategySchema
    
    Form1 -->|"onSubmit: setCurrentStep(2)"| ModalState
    Form2 -->|"onSubmit: Generate name, setCurrentStep(3)"| ModalState
    Form3 -->|"onSubmit: Create strategy payload"| CreateStrategy
    
    AIModelForm -->|"Controlled by"| Form1
    ExchangeForm -->|"Controlled by"| Form2
    TradingStrategyForm -->|"Controlled by"| Form3
    
    Form1 -->|"Queries based on provider"| GetModelProviderDetail
    Form3 -->|"Loads templates"| GetStrategyPrompts
    Form2 -->|"Uses for name generation"| GetStrategyList
    
    CreateStrategy -->|"Success: resetAll()"| ModalState
    CreateStrategy -->|"Error: setError(msg)"| ModalState
    
    ModalState -->|"Controls visibility"| StepIndicator
    ModalState -->|"Enables/disables buttons"| DialogFooter
```

**Sources:** [frontend/src/app/agent/components/strategy-items/modals/create-strategy-modal.tsx:47-164](), [frontend/src/hooks/use-form.ts]()

---

## Step-by-Step Workflow

### Step 1: AI Model Configuration

The first step collects LLM provider configuration. Users select a provider (OpenRouter, Google, DeepSeek, etc.), which triggers a query to fetch available models for that provider. The user then selects a specific model and optionally provides an API key override.

**Form State:**

```typescript
{
  provider: string,       // e.g., "openrouter", "google"
  model_id: string,       // e.g., "anthropic/claude-3.5-sonnet"
  api_key: string         // Optional override
}
```

**Validation:** The form validates against `aiModelSchema` before allowing progression to Step 2. On successful submission, the modal advances to the next step via `setCurrentStep(2)`.

**Data Flow:**

```mermaid
sequenceDiagram
    participant User
    participant AIModelForm
    participant form1
    participant GetModelProviderDetail
    participant aiModelSchema
    
    User->>AIModelForm: Select provider
    AIModelForm->>form1: Update provider value
    form1->>GetModelProviderDetail: Query models for provider
    GetModelProviderDetail-->>AIModelForm: Return model options
    
    User->>AIModelForm: Select model_id
    User->>AIModelForm: Enter API key (optional)
    User->>AIModelForm: Click "Next"
    
    AIModelForm->>form1: handleSubmit()
    form1->>aiModelSchema: Validate form values
    
    alt Validation passes
        aiModelSchema-->>form1: Valid
        form1->>form1: onSubmit callback
        form1->>User: Advance to Step 2
    else Validation fails
        aiModelSchema-->>form1: Errors
        form1-->>AIModelForm: Display validation errors
    end
```

**Sources:** [frontend/src/app/agent/components/strategy-items/modals/create-strategy-modal.tsx:66-83](), [frontend/src/components/valuecell/form/ai-model-form.tsx](), [frontend/src/constants/schema.ts]()

---

### Step 2: Exchange Configuration

The second step configures the exchange connection. Users choose between live trading (real exchange) and virtual trading (paper simulation). For live trading, they select an exchange (Binance, OKX, etc.) and provide API credentials. For virtual trading, exchange selection is skipped.

**Form State:**

```typescript
{
  trading_mode: "live" | "virtual",
  exchange_id: string,          // Only for live mode
  api_key: string,              // Only for live mode
  secret_key: string,           // Only for live mode
  passphrase: string,           // Optional, exchange-specific
  wallet_address: string,       // For on-chain exchanges
  private_key: string           // For on-chain exchanges
}
```

**Automatic Strategy Naming:**

On successful validation, Step 2's `onSubmit` callback generates a unique strategy name by combining the model name and exchange name. It checks against existing strategies to avoid conflicts:

```typescript
const modelName = modelProviderDetail?.models.find(m => m.model_id === modelId)?.model_name || modelId;
const exchangeName = trading_mode === "virtual" 
  ? "Virtual" 
  : EXCHANGE_OPTIONS.find(ex => ex.value === exchange_id)?.label || exchange_id;

const baseName = `${modelName}-${exchangeName}`;
let newName = baseName;
let counter = 1;

while (strategies.some(s => s.strategy_name === newName)) {
  newName = `${baseName}-${counter}`;
  counter++;
}

form3.setFieldValue("strategy_name", newName);
```

**Sources:** [frontend/src/app/agent/components/strategy-items/modals/create-strategy-modal.tsx:85-123](), [frontend/src/components/valuecell/form/exchange-form.tsx](), [frontend/src/constants/schema.ts]()

---

### Step 3: Trading Strategy Configuration

The final step collects trading-specific parameters and allows the user to review/modify the auto-generated strategy name.

**Form State:**

```typescript
{
  strategy_type: "PromptBasedStrategy",    // Currently only option
  strategy_name: string,                    // Pre-filled from Step 2
  initial_capital: number,                  // Default: 1000
  max_leverage: number,                     // Default: 2
  decide_interval: number,                  // Seconds between decisions, default: 60
  symbols: string[],                        // Trading pairs, default: TRADING_SYMBOLS
  template_id: string                       // Prompt template selection
}
```

**Prompt Template Selection:**

Users select from pre-defined prompt templates fetched via `useGetStrategyPrompts()`. The selected template's ID is included in the final payload, which the backend uses to instantiate the strategy's decision-making logic.

**Final Submission:**

On clicking "Confirm", the form aggregates all three steps into a single payload and calls `createStrategy`:

```typescript
const payload = {
  llm_model_config: form1.state.values,
  exchange_config: form2.state.values,
  trading_config: value
};

const { code, msg } = await createStrategy(payload);
if (code !== 0) {
  setError(msg);
  return;
}

tracker.send("use", { agent_name: "StrategyAgent" });
resetAll();
```

**Sources:** [frontend/src/app/agent/components/strategy-items/modals/create-strategy-modal.tsx:126-164](), [frontend/src/components/valuecell/form/trading-strategy-form.tsx](), [frontend/src/constants/schema.ts](), [frontend/src/constants/agent.ts:1-10]()

---

## Strategy Duplication Workflow

ValueCell supports duplicating strategies from two sources:

1. **Public Leaderboard**: Via `StrategyRemoteModal`, users can view top-performing strategies and duplicate their configurations
2. **User's Own Strategies**: Via `StrategyDetailModal`, users can duplicate their own strategies

### Duplication Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        Leaderboard["Leaderboard<br/>RankBoard component"]
        StrategyList["Strategy List<br/>TradeStrategyGroup"]
    end
    
    subgraph "Detail Modals"
        RemoteModal["StrategyRemoteModal<br/>View public strategy"]
        DetailModal["StrategyDetailModal<br/>View own strategy"]
    end
    
    subgraph "Copy Modal"
        CopyModal["CopyStrategyModal<br/>3-step wizard with pre-filled values"]
        
        CopyForm1["form1: Pre-filled<br/>provider, model_id"]
        CopyForm2["form2: Pre-filled<br/>trading_mode, exchange_id"]
        CopyForm3["form3: Pre-filled + Editable<br/>prompt_name, prompt, strategy_name"]
    end
    
    subgraph "API Calls"
        CreatePrompt["createStrategyPrompt<br/>POST /strategies/prompts"]
        CreateStrat["createStrategy<br/>POST /strategies/agent/create"]
    end
    
    Leaderboard -->|"Click View"| RemoteModal
    StrategyList -->|"Click Duplicate"| DetailModal
    
    RemoteModal -->|"Click Duplicate<br/>Pre-fill config"| CopyModal
    DetailModal -->|"Click Duplicate<br/>Pre-fill config"| CopyModal
    
    CopyModal --> CopyForm1
    CopyModal --> CopyForm2
    CopyModal --> CopyForm3
    
    CopyForm3 -->|"First create prompt copy"| CreatePrompt
    CreatePrompt -->|"Returns template_id"| CreateStrat
    CreateStrat -->|"Create strategy with new prompt"| CopyModal
```

**Sources:** [frontend/src/components/valuecell/modal/copy-strategy-modal.tsx:1-274](), [frontend/src/app/rank/components/strategy-remote-modal.tsx:1-170](), [frontend/src/app/agent/components/strategy-items/modals/strategy-detail-modal.tsx:1-177]()

---

### Copy vs Create: Key Differences

The `CopyStrategyModal` differs from `CreateStrategyModal` in two important ways:

**1. Pre-filled Form Values:**

When opened via `copyStrategyModalRef.current?.open(data)`, all three forms are initialized with data from the source strategy:

```typescript
open: (data) => {
  setOpen(true);
  setDefaultValues(data);  // Stores pre-fill data
}
```

**2. Prompt Creation Workflow:**

Unlike `CreateStrategyModal` which references an existing `template_id`, `CopyStrategyModal` allows users to edit the prompt text directly. On submission, it first creates a new prompt template, then uses that template's ID for the strategy:

```typescript
const { prompt_name, prompt, ...rest } = value;

// Step 1: Create a new prompt template
const { data: { id: template_id } } = await createStrategyPrompt({
  name: `${prompt_name} Copy`,
  content: prompt,
});

// Step 2: Create strategy with new template_id
const payload = {
  llm_model_config: form1.state.values,
  exchange_config: form2.state.values,
  trading_config: { ...rest, template_id },
};

const { code, msg } = await createStrategy(payload);
```

This two-step process ensures that duplicated strategies have independent prompt configurations, allowing users to customize cloned strategies without affecting the original.

**Sources:** [frontend/src/components/valuecell/modal/copy-strategy-modal.tsx:143-167](), [frontend/src/components/valuecell/form/copy-strategy-form.tsx]()

---

## Form Management and Validation

### useAppForm Hook

All three forms in both creation and duplication workflows use the `useAppForm` hook, which wraps Tanstack Form with custom validation logic. Each form declares:

- **defaultValues**: Initial form state
- **validators**: Validation schema (executed on submit)
- **onSubmit**: Success callback (advances to next step or submits to API)

**Example Form Configuration:**

```typescript
const form2 = useAppForm({
  defaultValues: {
    trading_mode: "live" as "live" | "virtual",
    exchange_id: "okx",
    api_key: "",
    secret_key: "",
    passphrase: "",
    wallet_address: "",
    private_key: "",
  },
  validators: {
    onSubmit: exchangeSchema,
  },
  onSubmit: () => {
    // Generate strategy name
    // Advance to Step 3
    setCurrentStep(3);
  },
});
```

**Sources:** [frontend/src/hooks/use-form.ts](), [frontend/src/app/agent/components/strategy-items/modals/create-strategy-modal.tsx:85-123]()

---

### Validation Schemas

Validation is performed using schema objects defined in [frontend/src/constants/schema.ts](). These schemas define required fields, type constraints, and conditional validation rules:

| Schema | Purpose | Key Validations |
|--------|---------|-----------------|
| `aiModelSchema` | Step 1 validation | `provider` (required), `model_id` (required), `api_key` (optional) |
| `exchangeSchema` | Step 2 validation | `trading_mode` (required), conditional `exchange_id` and credentials for live mode |
| `tradingStrategySchema` | Step 3 validation (create) | `strategy_name` (required, unique), `initial_capital` (>0), `max_leverage` (>=1), `symbols` (non-empty), `template_id` (required) |
| `copyTradingStrategySchema` | Step 3 validation (copy) | Same as above, plus `prompt_name` and `prompt` (for custom prompt creation) |

**Conditional Validation Example:**

The `exchangeSchema` enforces different requirements based on `trading_mode`:

- **Virtual mode**: Only `trading_mode` is required
- **Live mode**: Requires `exchange_id`, `api_key`, and `secret_key`

**Sources:** [frontend/src/constants/schema.ts]()

---

## Navigation and State Management

### Step Navigation

The modal's `currentStep` state controls which form is visible. Users navigate between steps using:

- **Next button**: Validates current form and advances on success
- **Back button**: Returns to previous step without validation
- **Cancel button**: (Step 1 only) Closes modal and resets all forms

**Navigation Logic:**

```typescript
<Button
  type="button"
  onClick={async () => {
    switch (currentStep) {
      case 1:
        await form1.handleSubmit();  // Validates → advances on success
        break;
      case 2:
        await form2.handleSubmit();
        break;
      case 3:
        await form3.handleSubmit();  // Submits to API
    }
  }}
>
  {currentStep === 3 ? "Confirm" : "Next"}
</Button>
```

**Sources:** [frontend/src/app/agent/components/strategy-items/modals/create-strategy-modal.tsx:228-256]()

---

### Error Handling

API errors are captured and displayed in an alert component at the bottom of the modal:

```typescript
const { mutateAsync: createStrategy, isPending: isCreatingStrategy } = useCreateStrategy();

const { code, msg } = await createStrategy(payload);
if (code !== 0) {
  setError(msg);  // Display error, do not close modal
  return;
}

// Success path
resetAll();  // Closes modal and resets all forms
```

The error persists until the user attempts a new submission or closes the modal. The submit button shows a loading spinner while `isCreatingStrategy` is true.

**Sources:** [frontend/src/app/agent/components/strategy-items/modals/create-strategy-modal.tsx:139-164](), [frontend/src/components/ui/alert.tsx:1-67]()

---

## API Integration

### Strategy Creation Endpoint

Both `CreateStrategyModal` and `CopyStrategyModal` call the same backend endpoint via `useCreateStrategy()`:

**Endpoint:** `POST /strategies/agent/create`

**Payload Structure:**

```typescript
{
  llm_model_config: {
    provider: string,
    model_id: string,
    api_key?: string
  },
  exchange_config: {
    trading_mode: "live" | "virtual",
    exchange_id?: string,
    api_key?: string,
    secret_key?: string,
    passphrase?: string,
    wallet_address?: string,
    private_key?: string
  },
  trading_config: {
    strategy_type: "PromptBasedStrategy",
    strategy_name: string,
    initial_capital: number,
    max_leverage: number,
    decide_interval: number,
    symbols: string[],
    template_id: string
  }
}
```

**Response:**

```typescript
{
  code: number,     // 0 for success, non-zero for error
  msg: string,      // Error message if code !== 0
  data: Strategy    // Created strategy object
}
```

**Sources:** [frontend/src/api/strategy.ts](), [frontend/src/lib/api-client.ts:20-24]()

---

### Prompt Creation Endpoint (Copy Only)

`CopyStrategyModal` additionally calls `useCreateStrategyPrompt()` before creating the strategy:

**Endpoint:** `POST /strategies/prompts`

**Payload:**

```typescript
{
  name: string,      // Prompt template name
  content: string    // Prompt text
}
```

**Response:**

```typescript
{
  code: number,
  msg: string,
  data: {
    id: string,      // Template ID used in trading_config
    name: string,
    content: string
  }
}
```

**Sources:** [frontend/src/components/valuecell/modal/copy-strategy-modal.tsx:143-150](), [frontend/src/api/strategy.ts]()

---

## Integration with Strategy Runtime

Once the strategy creation API call succeeds, the backend initiates the following sequence (documented in detail in [Strategy Agent and Runtime](#3.4.1)):

1. **Strategy Persistence**: Save strategy configuration to SQLite
2. **Runtime Initialization**: Instantiate `StrategyRuntime` with the provided configuration
3. **Component Assembly**: Initialize `Portfolio`, `Features`, `Composer`, and `ExecutionGateway`
4. **Decision Loop Start**: Begin periodic decision cycles at the configured `decide_interval`

The frontend receives confirmation via the API response and updates the strategy list, allowing users to monitor the newly created strategy in [Portfolio Views and Monitoring](#4.3.2).

**Sources:** [frontend/src/app/agent/components/strategy-items/modals/create-strategy-modal.tsx:146-153]()

---


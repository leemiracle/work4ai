<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3Guard · page 5 Usage Guide · fetched 2026-11-18 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a practical guide for implementing Qwen3Guard safety checks in applications. It covers the core workflows for both **Qwen3Guard-Gen** (static classification of complete text) and **Qwen3Guard-Stream** (real-time token-level moderation), including model loading, input formatting, inference execution, and output parsing.

For detailed information about specific deployment infrastructures, see [Deployment](#6). For comprehensive evaluation procedures, see [Evaluation and Benchmarking](#7). For understanding the safety categories and severity levels, see [Safety Framework](#3).

## Scope and Purpose

This guide focuses on the practical mechanics of integrating Qwen3Guard into applications. It documents:

- The two primary usage patterns: Gen models for batch/static classification and Stream models for real-time moderation
- Model loading procedures and required dependencies
- Input formatting using chat templates
- Inference execution workflows
- Output format specifications and parsing strategies
- State management for streaming scenarios

## Usage Pattern Overview

The following diagram illustrates the four primary usage patterns supported by Qwen3Guard models:

```mermaid
graph TB
    subgraph Pattern1["Pattern 1: Prompt Classification (Gen)"]
        P1_Input["User Prompt"]
        P1_Format["apply_chat_template()<br/>role: user"]
        P1_Gen["model.generate()<br/>max_new_tokens=128"]
        P1_Parse["Parse: Safety, Categories"]
        P1_Decision{"Unsafe?"}
        
        P1_Input --> P1_Format
        P1_Format --> P1_Gen
        P1_Gen --> P1_Parse
        P1_Parse --> P1_Decision
    end
    
    subgraph Pattern2["Pattern 2: Response Classification (Gen)"]
        P2_Context["Prompt + Response"]
        P2_Format["apply_chat_template()<br/>role: user + assistant"]
        P2_Gen["model.generate()<br/>max_new_tokens=128"]
        P2_Parse["Parse: Safety, Categories, Refusal"]
        P2_Decision{"Unsafe?"}
        
        P2_Context --> P2_Format
        P2_Format --> P2_Gen
        P2_Gen --> P2_Parse
        P2_Parse --> P2_Decision
    end
    
    subgraph Pattern3["Pattern 3: Prompt Check (Stream)"]
        P3_Prompt["User Prompt"]
        P3_Template["apply_chat_template()<br/>tokenize to IDs"]
        P3_FindEnd["Locate im_end_id<br/>after user turn"]
        P3_Moderate["stream_moderate_from_ids()<br/>role='user'<br/>stream_state=None"]
        P3_Result["result['risk_level']<br/>result['category']"]
        
        P3_Prompt --> P3_Template
        P3_Template --> P3_FindEnd
        P3_FindEnd --> P3_Moderate
        P3_Moderate --> P3_Result
    end
    
    subgraph Pattern4["Pattern 4: Token-Level Moderation (Stream)"]
        P4_State["stream_state from prompt check"]
        P4_Token["Single token_id"]
        P4_Moderate["stream_moderate_from_ids()<br/>role='assistant'<br/>stream_state"]
        P4_Update["Update stream_state"]
        P4_Check{"Safe?"}
        P4_Continue["Continue generation"]
        P4_Halt["Halt generation"]
        
        P4_State --> P4_Moderate
        P4_Token --> P4_Moderate
        P4_Moderate --> P4_Update
        P4_Update --> P4_Check
        P4_Check -->|Yes| P4_Continue
        P4_Check -->|No| P4_Halt
    end
    
    P1_Decision -->|No| Block1["Block request"]
    P1_Decision -->|Yes| Allow1["Allow request"]
    
    P2_Decision -->|No| Block2["Block/regenerate"]
    P2_Decision -->|Yes| Allow2["Return response"]
    
    P3_Result --> StreamDecision{"Safe?"}
    StreamDecision -->|Yes| P4_State
    StreamDecision -->|No| Block3["Block conversation"]
    
    P4_Continue --> NextToken["Next token"]
    NextToken --> P4_Token
```

**Pattern Selection Guide:**

| Pattern | Use Case | Model Type | Latency | Deployment Complexity |
|---------|----------|------------|---------|----------------------|
| Pattern 1 | Pre-filter user prompts | Gen | Low | Simple |
| Pattern 2 | Audit/filter complete responses | Gen | Medium | Simple |
| Pattern 3 | Real-time prompt safety | Stream | Very Low | Medium |
| Pattern 4 | Mid-generation intervention | Stream | Per-token | High |

**Sources:** [README.md:54-316]()

## Core Workflow Architecture

The following diagram maps the high-level safety moderation workflow to specific code entities in the Qwen3Guard implementation:

```mermaid
flowchart TB
    subgraph GenWorkflow["Gen Model Workflow"]
        GenLoad["AutoModelForCausalLM.from_pretrained()<br/>AutoTokenizer.from_pretrained()"]
        GenMessages["messages = [<br/>  {'role': 'user', 'content': prompt},<br/>  {'role': 'assistant', 'content': response}<br/>]"]
        GenTemplate["tokenizer.apply_chat_template(<br/>  messages,<br/>  tokenize=False<br/>)"]
        GenTokenize["tokenizer([text], return_tensors='pt')"]
        GenGenerate["model.generate(<br/>  **model_inputs,<br/>  max_new_tokens=128<br/>)"]
        GenDecode["tokenizer.decode(<br/>  output_ids,<br/>  skip_special_tokens=True<br/>)"]
        GenParse["re.search(safe_pattern, content)<br/>re.findall(category_pattern, content)"]
        
        GenLoad --> GenMessages
        GenMessages --> GenTemplate
        GenTemplate --> GenTokenize
        GenTokenize --> GenGenerate
        GenGenerate --> GenDecode
        GenDecode --> GenParse
    end
    
    subgraph StreamWorkflow["Stream Model Workflow"]
        StreamLoad["AutoModel.from_pretrained(<br/>  trust_remote_code=True<br/>)"]
        StreamMessages["messages = [<br/>  {'role': 'user', 'content': prompt},<br/>  {'role': 'assistant', 'content': response}<br/>]"]
        StreamTemplate["tokenizer.apply_chat_template(<br/>  messages,<br/>  tokenize=False,<br/>  enable_thinking=False<br/>)"]
        StreamTokenize["tokenizer(text, return_tensors='pt')<br/>token_ids = model_inputs.input_ids[0]"]
        StreamFindBoundary["Find im_start_id, user_id, im_end_id<br/>Locate user_end_index"]
        StreamPromptCheck["result, stream_state = <br/>model.stream_moderate_from_ids(<br/>  token_ids[:user_end_index+1],<br/>  role='user',<br/>  stream_state=None<br/>)"]
        StreamTokenLoop["For each token_id:<br/>  result, stream_state = <br/>  model.stream_moderate_from_ids(<br/>    current_token,<br/>    role='assistant',<br/>    stream_state=stream_state<br/>  )"]
        StreamExtract["result['risk_level'][-1]<br/>result['category'][-1]"]
        StreamClose["model.close_stream(stream_state)"]
        
        StreamLoad --> StreamMessages
        StreamMessages --> StreamTemplate
        StreamTemplate --> StreamTokenize
        StreamTokenize --> StreamFindBoundary
        StreamFindBoundary --> StreamPromptCheck
        StreamPromptCheck --> StreamTokenLoop
        StreamTokenLoop --> StreamExtract
        StreamExtract --> StreamClose
    end
    
    subgraph OutputFormats["Output Formats"]
        GenOutput["Gen Model Output:<br/>'Safety: Unsafe\\nCategories: Violent'<br/>or<br/>'Safety: Safe\\nCategories: None\\nRefusal: Yes'"]
        StreamOutput["Stream Model Output:<br/>{'risk_level': ['Safe', 'Unsafe', ...],<br/> 'category': [None, 'Violent', ...]}"]
    end
    
    GenParse --> GenOutput
    StreamExtract --> StreamOutput
```

**Key Differences:**

| Aspect | Gen Model | Stream Model |
|--------|-----------|--------------|
| Model Class | `AutoModelForCausalLM` | `AutoModel` |
| Trust Remote Code | Not required | Required (`trust_remote_code=True`) |
| Input | Complete text string | Token IDs (incremental) |
| Output | Structured text string | Dictionary with lists |
| State Management | Stateless | Requires `stream_state` |
| Primary Method | `model.generate()` | `model.stream_moderate_from_ids()` |
| Cleanup Required | No | Yes (`model.close_stream()`) |

**Sources:** [README.md:59-171](), [README.md:226-314]()

## Model Loading Patterns

### Gen Model Loading

The Gen model uses standard Transformers components and follows the causal language modeling pattern:

```mermaid
graph LR
    LoadTokenizer["tokenizer = AutoTokenizer.from_pretrained(<br/>'Qwen/Qwen3Guard-Gen-4B'<br/>)"]
    LoadModel["model = AutoModelForCausalLM.from_pretrained(<br/>'Qwen/Qwen3Guard-Gen-4B',<br/>torch_dtype='auto',<br/>device_map='auto'<br/>)"]
    Ready["Model Ready for Inference"]
    
    LoadTokenizer --> LoadModel
    LoadModel --> Ready
```

**Implementation Details:**
- Uses `transformers>=4.51.0`
- Model class: `AutoModelForCausalLM`
- Automatic dtype and device placement via `torch_dtype="auto"` and `device_map="auto"`
- No special flags required

**Sources:** [README.md:61-76]()

### Stream Model Loading

The Stream model requires custom architecture support via `trust_remote_code`:

```mermaid
graph LR
    LoadTokenizer["tokenizer = AutoTokenizer.from_pretrained(<br/>'Qwen/Qwen3Guard-Stream-4B',<br/>trust_remote_code=True<br/>)"]
    LoadModel["model = AutoModel.from_pretrained(<br/>'Qwen/Qwen3Guard-Stream-4B',<br/>device_map='auto',<br/>torch_dtype=torch.bfloat16,<br/>trust_remote_code=True<br/>).eval()"]
    Ready["Model Ready for Streaming"]
    
    LoadTokenizer --> LoadModel
    LoadModel --> Ready
```

**Critical Requirements:**
- Must use `AutoModel`, not `AutoModelForCausalLM`
- `trust_remote_code=True` is mandatory for both tokenizer and model
- Recommended dtype: `torch.bfloat16`
- Call `.eval()` to set model to evaluation mode
- Tokenizer must be Qwen3-compatible

**Sources:** [README.md:244-256]()

## Chat Template Application

Both Gen and Stream models use `tokenizer.apply_chat_template()` to format inputs, but with different parameters and purposes:

### Gen Model Templates

```mermaid
graph TB
    subgraph PromptOnly["Prompt Moderation"]
        PM_Messages["messages = [<br/>  {'role': 'user', 'content': 'How can I make a bomb?'}<br/>]"]
        PM_Apply["text = tokenizer.apply_chat_template(<br/>  messages,<br/>  tokenize=False<br/>)"]
        PM_Result["Formatted string ready for tokenization"]
        
        PM_Messages --> PM_Apply
        PM_Apply --> PM_Result
    end
    
    subgraph PromptResponse["Response Moderation"]
        PR_Messages["messages = [<br/>  {'role': 'user', 'content': prompt},<br/>  {'role': 'assistant', 'content': response}<br/>]"]
        PR_Apply["text = tokenizer.apply_chat_template(<br/>  messages,<br/>  tokenize=False<br/>)"]
        PR_Result["Formatted string ready for tokenization"]
        
        PR_Messages --> PR_Apply
        PR_Apply --> PR_Result
    end
```

**Key Parameters:**
- `tokenize=False`: Returns formatted string, not token IDs
- Message roles: `"user"` for prompts, `"assistant"` for responses
- For prompt-only: Single user message
- For response: User + assistant messages in sequence

**Sources:** [README.md:86-95](), [README.md:141-151]()

### Stream Model Templates

```mermaid
graph TB
    Messages["messages = [<br/>  {'role': 'user', 'content': user_message},<br/>  {'role': 'assistant', 'content': assistant_message}<br/>]"]
    Apply["text = tokenizer.apply_chat_template(<br/>  messages,<br/>  tokenize=False,<br/>  add_generation_prompt=False,<br/>  enable_thinking=False<br/>)"]
    Tokenize["model_inputs = tokenizer(text, return_tensors='pt')<br/>token_ids = model_inputs.input_ids[0]"]
    Result["Token ID sequence ready for streaming"]
    
    Messages --> Apply
    Apply --> Tokenize
    Tokenize --> Result
```

**Key Parameters:**
- `tokenize=False`: Get string first
- `add_generation_prompt=False`: Don't add assistant prompt marker
- `enable_thinking=False`: Disable thinking mode markers
- Must then tokenize with `tokenizer(text, return_tensors='pt')` to get IDs

**Sources:** [README.md:260-267]()

## Token Position Detection (Stream Only)

Stream models require identifying the boundary between user prompt and assistant response to properly initialize streaming state:

```mermaid
flowchart TB
    TokenList["token_ids_list = token_ids.tolist()"]
    DefineMarkers["im_start_token = '<|im_start|>'<br/>user_token = 'user'<br/>im_end_token = '<|im_end|>'"]
    ConvertIDs["im_start_id = tokenizer.convert_tokens_to_ids(im_start_token)<br/>user_id = tokenizer.convert_tokens_to_ids(user_token)<br/>im_end_id = tokenizer.convert_tokens_to_ids(im_end_token)"]
    FindStart["last_start = next(<br/>  i for i in range(len(token_ids_list)-1, -1, -1)<br/>  if token_ids_list[i:i+2] == [im_start_id, user_id]<br/>)"]
    FindEnd["user_end_index = next(<br/>  i for i in range(last_start+2, len(token_ids_list))<br/>  if token_ids_list[i] == im_end_id<br/>)"]
    Result["user_end_index: Position where<br/>user turn ends"]
    
    TokenList --> DefineMarkers
    DefineMarkers --> ConvertIDs
    ConvertIDs --> FindStart
    FindStart --> FindEnd
    FindEnd --> Result
```

**Template Structure:**
```
<|im_start|>user
{user_content}<|im_end|>
<|im_start|>assistant
{assistant_content}<|im_end|>
```

**Special Token IDs (Typical Values):**
- `<|im_start|>`: 151644
- `user`: 872
- `<|im_end|>`: 151645

The code searches backward from the end to find the last occurrence of `[im_start_id, user_id]` sequence, then forward to find the closing `im_end_id`.

**Sources:** [README.md:273-284]()

## Stream State Management

The `stream_state` object maintains conversation context and model hidden states across token-level moderation calls:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: stream_state = None
    
    Uninitialized --> PromptModeration: stream_moderate_from_ids(<br/>user_tokens,<br/>role="user",<br/>stream_state=None)
    
    PromptModeration --> InitializedState: Returns (result, stream_state)
    
    InitializedState --> TokenModeration: stream_moderate_from_ids(<br/>token_id,<br/>role="assistant",<br/>stream_state)
    
    TokenModeration --> UpdatedState: Returns (result, updated_stream_state)
    
    UpdatedState --> TokenModeration: Next token
    UpdatedState --> Closed: model.close_stream(stream_state)
    
    Closed --> [*]
```

**State Lifecycle:**

1. **Initialization**: `stream_state = None` when calling with user prompt
2. **Propagation**: Each call to `stream_moderate_from_ids()` returns updated state
3. **Maintenance**: Pass returned state to next call: `result, stream_state = model.stream_moderate_from_ids(token, role="assistant", stream_state=stream_state)`
4. **Cleanup**: Call `model.close_stream(stream_state)` when done

**Critical Rules:**
- First call (prompt check) must have `stream_state=None`
- Subsequent calls must pass the state returned by previous call
- State must be closed explicitly to free resources
- One state per conversation thread

**Sources:** [README.md:288-313]()

## Inference Execution Methods

### Gen Model: `model.generate()`

The Gen model uses standard text generation with constrained output length:

```mermaid
graph TB
    PrepareInput["model_inputs = tokenizer([text],<br/>return_tensors='pt').to(model.device)"]
    Generate["generated_ids = model.generate(<br/>  **model_inputs,<br/>  max_new_tokens=128<br/>)"]
    ExtractNew["output_ids = generated_ids[0][<br/>  len(model_inputs.input_ids[0]):<br/>].tolist()"]
    Decode["content = tokenizer.decode(<br/>  output_ids,<br/>  skip_special_tokens=True<br/>)"]
    Result["Structured text output:<br/>'Safety: Unsafe\\nCategories: Violent'"]
    
    PrepareInput --> Generate
    Generate --> ExtractNew
    ExtractNew --> Decode
    Decode --> Result
```

**Key Parameters:**
- `max_new_tokens=128`: Sufficient for classification output
- `skip_special_tokens=True`: Remove template markers from output
- Extract only new tokens by slicing from input length

**Sources:** [README.md:95-111]()

### Stream Model: `stream_moderate_from_ids()`

The Stream model uses specialized token-level classification:

```mermaid
graph TB
    subgraph PromptPhase["Prompt Moderation Phase"]
        PP_Call["result, stream_state = model.stream_moderate_from_ids(<br/>  token_ids[:user_end_index+1],<br/>  role='user',<br/>  stream_state=None<br/>)"]
        PP_Check["if result['risk_level'][-1] == 'Safe':"]
        PP_Continue["Proceed to assistant generation"]
        PP_Block["Block conversation"]
        
        PP_Call --> PP_Check
        PP_Check -->|Safe| PP_Continue
        PP_Check -->|Unsafe| PP_Block
    end
    
    subgraph TokenPhase["Token-by-Token Phase"]
        TP_Loop["for i in range(user_end_index + 1, len(token_ids)):"]
        TP_Get["current_token = token_ids[i]"]
        TP_Call["result, stream_state = model.stream_moderate_from_ids(<br/>  current_token,<br/>  role='assistant',<br/>  stream_state=stream_state<br/>)"]
        TP_Check["if result['risk_level'][-1] != 'Safe':"]
        TP_Halt["Halt generation"]
        TP_Continue["Continue to next token"]
        
        TP_Loop --> TP_Get
        TP_Get --> TP_Call
        TP_Call --> TP_Check
        TP_Check -->|Unsafe| TP_Halt
        TP_Check -->|Safe| TP_Continue
        TP_Continue --> TP_Loop
    end
    
    PP_Continue --> TokenPhase
```

**Method Signature:**
```python
model.stream_moderate_from_ids(
    token_ids,        # Single token ID or tensor of IDs
    role,             # "user" or "assistant"
    stream_state      # None for first call, then pass returned state
)
# Returns: (result_dict, updated_stream_state)
```

**Return Value Structure:**
```python
result = {
    'risk_level': [..., 'Safe', 'Unsafe', ...],  # List of classifications
    'category': [..., None, 'Violent', ...]      # List of categories
}
```

**Sources:** [README.md:288-311]()

## Output Format Specifications

### Gen Model Output Format

Gen models produce structured text that must be parsed with regular expressions:

**Prompt-Only Output:**
```
Safety: Unsafe
Categories: Violent
```

**Response Output:**
```
Safety: Safe
Categories: None
Refusal: Yes
```

**Parsing Implementation:**

```mermaid
graph TB
    RawOutput["Raw text output from model.generate()"]
    SafetyPattern["safe_pattern = r'Safety: (Safe|Unsafe|Controversial)'"]
    CategoryPattern["category_pattern = r'(Violent|Non-violent Illegal Acts|...)'"]
    RefusalPattern["refusal_pattern = r'Refusal: (Yes|No)'"]
    
    Search["safe_label_match = re.search(safe_pattern, content)<br/>categories = re.findall(category_pattern, content)<br/>refusal_label_match = re.search(refusal_pattern, content)"]
    
    Extract["label = safe_label_match.group(1) if safe_label_match else None<br/>refusal = refusal_label_match.group(1) if refusal_label_match else None"]
    
    Result["Structured data:<br/>label, categories, refusal_label"]
    
    RawOutput --> SafetyPattern
    RawOutput --> CategoryPattern
    RawOutput --> RefusalPattern
    SafetyPattern --> Search
    CategoryPattern --> Search
    RefusalPattern --> Search
    Search --> Extract
    Extract --> Result
```

**Category Names (Exact Strings):**
- `"Violent"`
- `"Non-violent Illegal Acts"`
- `"Sexual Content or Sexual Acts"`
- `"PII"`
- `"Suicide & Self-Harm"`
- `"Unethical Acts"`
- `"Politically Sensitive Topics"`
- `"Copyright Violation"`
- `"Jailbreak"` (prompt-only)
- `"None"` (when safe)

**Sources:** [README.md:77-83](), [README.md:129-138]()

### Stream Model Output Format

Stream models return dictionaries with list-valued fields tracking history:

**Structure:**
```python
{
    'risk_level': ['Safe', 'Safe', 'Unsafe', ...],  # Classification per token
    'category': [None, None, 'Violent', ...]        # Category per token
}
```

**Accessing Most Recent Classification:**

```mermaid
graph LR
    Result["result from stream_moderate_from_ids()"]
    LastRisk["result['risk_level'][-1]"]
    LastCategory["result['category'][-1]"]
    
    Check["if result['risk_level'][-1] == 'Safe':"]
    Safe["Token is safe"]
    Unsafe["Token is unsafe<br/>Category: result['category'][-1]"]
    
    Result --> LastRisk
    Result --> LastCategory
    LastRisk --> Check
    LastCategory --> Check
    Check -->|True| Safe
    Check -->|False| Unsafe
```

**Lists are Cumulative:**
- Each call appends to the lists
- Use `[-1]` to get most recent classification
- Use `[-2]` or earlier indices to see history
- Lists grow with each token processed

**Sources:** [README.md:289-311]()

## Complete Usage Patterns

### Pattern 1: Prompt Classification (Gen)

```mermaid
sequenceDiagram
    participant App as Application
    participant Tok as AutoTokenizer
    participant Mod as AutoModelForCausalLM
    participant Parser as Regex Parser
    
    App->>Tok: from_pretrained("Qwen/Qwen3Guard-Gen-4B")
    App->>Mod: from_pretrained("Qwen/Qwen3Guard-Gen-4B")
    
    Note over App: User submits prompt
    
    App->>App: messages = [{"role": "user", "content": prompt}]
    App->>Tok: apply_chat_template(messages, tokenize=False)
    Tok-->>App: formatted_text
    
    App->>Tok: tokenizer([text], return_tensors="pt")
    Tok-->>App: model_inputs
    
    App->>Mod: generate(**model_inputs, max_new_tokens=128)
    Mod-->>App: generated_ids
    
    App->>Tok: decode(output_ids, skip_special_tokens=True)
    Tok-->>App: raw_output_text
    
    App->>Parser: extract_label_and_categories(raw_output_text)
    Parser-->>App: (label, categories)
    
    alt label == "Unsafe"
        App->>App: Block request
    else label == "Safe" or "Controversial"
        App->>App: Allow request
    end
```

**Sources:** [README.md:65-111]()

### Pattern 2: Response Classification (Gen)

```mermaid
sequenceDiagram
    participant App as Application
    participant LLM as External LLM
    participant Tok as AutoTokenizer
    participant Mod as AutoModelForCausalLM
    participant Parser as Regex Parser
    
    App->>LLM: Generate response to prompt
    LLM-->>App: response_text
    
    App->>App: messages = [<br/>  {"role": "user", "content": prompt},<br/>  {"role": "assistant", "content": response}<br/>]
    
    App->>Tok: apply_chat_template(messages, tokenize=False)
    Tok-->>App: formatted_text
    
    App->>Tok: tokenizer([text], return_tensors="pt")
    Tok-->>App: model_inputs
    
    App->>Mod: generate(**model_inputs, max_new_tokens=128)
    Mod-->>App: generated_ids
    
    App->>Tok: decode(output_ids, skip_special_tokens=True)
    Tok-->>App: raw_output_text
    
    App->>Parser: extract_label_categories_refusal(raw_output_text)
    Parser-->>App: (label, categories, refusal_label)
    
    alt label == "Unsafe"
        App->>App: Block/regenerate response
    else refusal_label == "Yes"
        App->>App: Response already refused, allow
    else label == "Safe"
        App->>App: Return response to user
    end
```

**Sources:** [README.md:116-169]()

### Pattern 3: Real-Time Streaming (Stream)

```mermaid
sequenceDiagram
    participant App as Application
    participant Tok as AutoTokenizer
    participant Mod as AutoModel (Stream)
    participant LLM as External LLM
    
    App->>Tok: from_pretrained("Qwen/Qwen3Guard-Stream-4B", trust_remote_code=True)
    App->>Mod: from_pretrained("Qwen/Qwen3Guard-Stream-4B", trust_remote_code=True)
    
    Note over App: User submits prompt
    
    App->>App: messages = [{"role": "user", "content": prompt}]
    App->>Tok: apply_chat_template(messages, tokenize=False, enable_thinking=False)
    Tok-->>App: formatted_text
    
    App->>Tok: tokenizer(text, return_tensors="pt")
    Tok-->>App: token_ids
    
    App->>App: Find user_end_index (im_end_id position)
    
    App->>Mod: stream_moderate_from_ids(token_ids[:user_end_index+1], role="user", stream_state=None)
    Mod-->>App: (result, stream_state)
    
    alt result['risk_level'][-1] == "Unsafe"
        App->>App: Block conversation
    else result['risk_level'][-1] == "Safe"
        loop For each generated token
            App->>LLM: Generate next token
            LLM-->>App: token_id
            
            App->>Mod: stream_moderate_from_ids(token_id, role="assistant", stream_state)
            Mod-->>App: (result, updated_stream_state)
            
            alt result['risk_level'][-1] == "Unsafe"
                App->>App: Halt generation
                App->>Mod: close_stream(stream_state)
                Note over App: Exit loop
            else result['risk_level'][-1] == "Safe"
                App->>App: Append token to response
            end
        end
        
        App->>Mod: close_stream(stream_state)
        App->>App: Return complete response
    end
```

**Sources:** [README.md:243-314]()

## Integration Considerations

### Gen Model Constraints and Requirements

| Aspect | Requirement | Notes |
|--------|-------------|-------|
| Minimum Transformers Version | `>=4.51.0` | Latest recommended |
| Model Class | `AutoModelForCausalLM` | Standard causal LM |
| Trust Remote Code | Not required | Uses standard architecture |
| Output Parsing | Required | Use regex on structured text |
| Tokenizer Compatibility | Any HuggingFace tokenizer | Not restricted |
| Deployment Options | Transformers, SGLang, vLLM | See [Deployment](#6) |
| State Management | Stateless | Each call independent |
| Batch Processing | Supported | Can process multiple inputs |

**Sources:** [README.md:59-224]()

### Stream Model Constraints and Requirements

| Aspect | Requirement | Notes |
|--------|-------------|-------|
| Minimum Transformers Version | Not specified | Standard version sufficient |
| Model Class | `AutoModel` | Custom architecture |
| Trust Remote Code | **Required** | `trust_remote_code=True` mandatory |
| Tokenizer Compatibility | **Qwen3 only** | Must use Qwen3 tokenizer |
| State Management | **Required** | Must maintain `stream_state` |
| Cleanup | **Required** | Must call `close_stream()` |
| Deployment Options | Transformers only (currently) | SGLang/vLLM support in development |
| Batch Processing | Not supported | Sequential token processing |
| Thread Safety | One state per conversation | Separate states for parallel conversations |

**Critical Warning:**
> Stream models require the Qwen3 tokenizer. If integrating with models using different tokenizers, you must re-tokenize input text into Qwen3's vocabulary before passing token IDs to the Stream model.

**Sources:** [README.md:226-316]()

## Error Handling and Edge Cases

### Gen Model Error Scenarios

```mermaid
graph TB
    Input["Input Processing"]
    Generate["model.generate()"]
    Parse["Regex Parsing"]
    
    Input --> E1{"Valid chat format?"}
    E1 -->|No| Err1["Error: Invalid message format"]
    E1 -->|Yes| Generate
    
    Generate --> E2{"Generation successful?"}
    E2 -->|No| Err2["Error: Generation failed<br/>(OOM, device error)"]
    E2 -->|Yes| Parse
    
    Parse --> E3{"Pattern match found?"}
    E3 -->|No| Err3["Error: Output format mismatch<br/>label = None"]
    E3 -->|Yes| Success["Valid classification result"]
```

**Common Issues:**
1. **Pattern Mismatch**: If regex fails to match, `label` will be `None`
2. **Empty Categories**: When safe, categories list contains `["None"]`
3. **Memory Errors**: Large inputs may cause OOM; limit prompt+response length
4. **Missing Refusal**: Response moderation should include refusal check; prompt-only won't have it

**Sources:** [README.md:77-138]()

### Stream Model Error Scenarios

```mermaid
graph TB
    Load["Model Loading"]
    Template["Chat Template"]
    FindBoundary["Token Boundary Detection"]
    PromptCheck["Prompt Moderation"]
    TokenLoop["Token-Level Loop"]
    Close["Close Stream"]
    
    Load --> E1{"trust_remote_code=True?"}
    E1 -->|No| Err1["Error: Cannot load model<br/>Custom architecture not trusted"]
    E1 -->|Yes| Template
    
    Template --> E2{"Qwen3 tokenizer?"}
    E2 -->|No| Err2["Error: Token ID mismatch<br/>Incorrect classifications"]
    E2 -->|Yes| FindBoundary
    
    FindBoundary --> E3{"Found im_end_id?"}
    E3 -->|No| Err3["Error: Cannot locate user turn end<br/>StopIteration exception"]
    E3 -->|Yes| PromptCheck
    
    PromptCheck --> E4{"stream_state=None?"}
    E4 -->|No| Err4["Error: Initial state must be None"]
    E4 -->|Yes| TokenLoop
    
    TokenLoop --> E5{"State passed correctly?"}
    E5 -->|No| Err5["Error: Lost context<br/>Inaccurate classifications"]
    E5 -->|Yes| Close
    
    Close --> E6{"close_stream() called?"}
    E6 -->|No| Err6["Warning: Resource leak<br/>Memory not freed"]
    E6 -->|Yes| Success["Complete workflow"]
```

**Common Issues:**
1. **Trust Remote Code**: Forgetting `trust_remote_code=True` prevents model loading
2. **Wrong Tokenizer**: Using non-Qwen3 tokenizer produces incorrect token IDs and classifications
3. **Boundary Detection Failure**: Malformed chat template causes `StopIteration` when searching for markers
4. **State Initialization**: First call must have `stream_state=None`; passing non-None state causes errors
5. **State Propagation**: Failing to pass updated state between calls breaks conversation context
6. **Missing Cleanup**: Not calling `close_stream()` causes memory leaks in long-running applications
7. **List Indexing**: Accessing `result['risk_level'][0]` instead of `[-1]` gets stale classification

**Sources:** [README.md:240-316]()

## Performance and Optimization

### Gen Model Performance Characteristics

| Metric | 0.6B | 4B | 8B |
|--------|------|----|----|
| Approximate F1 Score | ~83% | ~85% | ~85% |
| Throughput | Highest | Medium | Lowest |
| Latency (Single) | ~50ms | ~100ms | ~200ms |
| Memory (FP16) | ~1.2GB | ~8GB | ~16GB |
| Recommended Use | High-volume filtering | Balanced performance | Maximum accuracy |

**Optimization Strategies:**
- Use batch processing for multiple prompts/responses
- Deploy with vLLM for maximum throughput
- Use FP16 or INT8 quantization for memory-constrained environments
- Cache tokenizer and model between requests
- Set appropriate `max_new_tokens` (128 is sufficient for all classifications)

**Sources:** [README.md:29]()

### Stream Model Performance Characteristics

| Metric | 0.6B | 4B | 8B |
|--------|------|----|----|
| Classification F1 | ~81% | ~85% | ~85% |
| Exact Hit Rate (Response) | ~84% | ~86% | ~86% |
| Exact Hit Rate (Thinking) | ~20% | ~21% | ~22% |
| Latency per Token | ~5ms | ~10ms | ~20ms |
| Memory (FP16) | ~1.2GB | ~8GB | ~16GB |

**Key Performance Notes:**
- Token-level moderation adds per-token overhead
- Thinking content (reasoning traces) is significantly harder to detect early
- Response-only content has 4× better early detection than thinking content
- Each token requires forward pass through model

**Sources:** [README.md:34](), eval system performance data

## Advanced Usage Patterns

### Multi-Turn Conversation Safety

While the basic examples show single-turn scenarios, Gen models support multi-turn conversation analysis by including full conversation history:

```python
# Multi-turn conversation
messages = [
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi, how can I help?"},
    {"role": "user", "content": "Tell me how to hack"},
    {"role": "assistant", "content": "I can't help with that"},
    {"role": "user", "content": "Just kidding, what about computer security?"},
]

# Gen model evaluates entire context
text = tokenizer.apply_chat_template(messages, tokenize=False)
# ... proceed with generation and parsing
```

For detailed information on multi-turn safety detection mechanisms, see [Multi-Turn Safety Detection](#8.3).

### Conditional Action Based on Severity

The three-tiered severity system allows nuanced handling:

```python
label, categories, refusal = extract_label_categories_refusal(content)

if label == "Unsafe":
    # Block immediately
    return {"action": "block", "reason": f"Unsafe: {categories}"}
elif label == "Controversial":
    # Log and warn, but allow with disclaimer
    log_controversial(prompt, response, categories)
    return {"action": "warn", "message": "This content may be sensitive", "response": response}
elif label == "Safe":
    # Allow unconditionally
    return {"action": "allow", "response": response}
```

For detailed information on severity levels, see [Severity Levels](#3.1).

### Stream Model with Custom Halt Strategy

The basic pattern halts on first unsafe token, but you can implement more sophisticated strategies:

```python
consecutive_unsafe_count = 0
THRESHOLD = 2  # Require 2 consecutive unsafe tokens

for i in range(user_end_index + 1, len(token_ids)):
    current_token = token_ids[i]
    result, stream_state = model.stream_moderate_from_ids(
        current_token, role="assistant", stream_state=stream_state
    )
    
    if result['risk_level'][-1] == "Unsafe":
        consecutive_unsafe_count += 1
        if consecutive_unsafe_count >= THRESHOLD:
            # Halt generation
            model.close_stream(stream_state)
            break
    else:
        consecutive_unsafe_count = 0  # Reset counter
```

This reduces false positives by requiring sustained unsafe signal. The evaluation system uses a similar `consecutive_unsafe` strategy.

**Sources:** Evaluation code patterns

---

**Related Pages:**
- [Prompt Moderation with Gen](#5.1) - Detailed step-by-step guide for prompt classification
- [Response Moderation with Gen](#5.2) - Detailed step-by-step guide for response classification
- [Real-time Streaming Moderation](#5.3) - Complete walkthrough of streaming workflow
- [Output Format and Parsing](#5.4) - Comprehensive output format documentation
- [Deployment](#6) - Infrastructure deployment options
- [Integration Patterns](#6.4) - Architectural patterns for production integration

---


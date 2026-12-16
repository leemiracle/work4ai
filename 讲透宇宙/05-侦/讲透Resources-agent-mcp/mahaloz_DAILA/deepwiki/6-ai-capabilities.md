<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/DAILA · page 6 AI Capabilities · fetched 2026-11-16 -->

# AI Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/api/litellm/prompts/cot_prompts.py](dailalib/api/litellm/prompts/cot_prompts.py)
- [dailalib/api/litellm/prompts/few_shot_prompts.py](dailalib/api/litellm/prompts/few_shot_prompts.py)
- [dailalib/api/litellm/prompts/prompt.py](dailalib/api/litellm/prompts/prompt.py)

</details>



This page provides an overview of the AI-powered capabilities integrated into DAILA (Decompiler Artificial Intelligence Language Assistant). DAILA leverages various AI models and techniques to assist reverse engineers in understanding and analyzing decompiled code.

For information about installation and setup of these AI capabilities, see [Installation and Setup](#2).

## Overview of AI Integration

DAILA integrates two main types of AI systems:

1. **Large Language Models (LLMs)**: General-purpose models accessed through the LiteLLM API that perform multiple analysis tasks
2. **VarBERT**: A specialized model specifically designed for variable renaming

These AI capabilities are designed to work within the decompiler's context, analyzing functions, variables, and code patterns to provide insights and improvements to decompiled code.

```mermaid
graph TD
    User["User"] --> Decompiler["Decompiler Interface"]
    Decompiler --> AISystem["DAILA AI System"]
    
    subgraph "AI Models"
        AISystem --> LiteLLMAIAPI["LiteLLM API"]
        AISystem --> VariableRenamingAPI["VarBERT"]
        
        LiteLLMAIAPI --> OpenAI["OpenAI/ChatGPT"]
        LiteLLMAIAPI --> Claude["Claude"]
        LiteLLMAIAPI --> Llama2["Llama2"]
        LiteLLMAIAPI --> Gemini["Gemini"]
        LiteLLMAIAPI --> CustomLLM["Custom LLM Endpoint"]
    end
    
    subgraph "Prompt Engineering"
        LiteLLMAIAPI --> PromptSystem["Prompt System"]
        PromptSystem --> FewShot["Few-Shot Prompts"]
        PromptSystem --> ChainOfThought["Chain-of-Thought (COT)"]
        PromptSystem --> ZeroShot["Zero-Shot Prompts"]
    end
    
    subgraph "AI Tasks"
        LiteLLMAIAPI --> FunctionRenaming["Function Renaming"]
        LiteLLMAIAPI --> VariableSummarization["Variable Summarization"]
        LiteLLMAIAPI --> CodeSummarization["Code Summarization"]
        LiteLLMAIAPI --> VulnerabilityDetection["Vulnerability Detection"]
        LiteLLMAIAPI --> ManPageGeneration["Man Page Generation"]
        LiteLLMAIAPI --> SourceIdentification["Source Identification"]
        VariableRenamingAPI --> SpecializedVarRenaming["Specialized Variable Renaming"]
    end
    
    subgraph "Results Integration"
        FunctionRenaming & VariableSummarization & CodeSummarization & VulnerabilityDetection & ManPageGeneration & SourceIdentification & SpecializedVarRenaming --> ResultProcessor["Result Processor"]
        ResultProcessor --> DecompilerUpdate["Decompiler Updates"]
    end
    
    DecompilerUpdate --> Decompiler
```

Sources: [dailalib/api/litellm/prompts/prompt.py:17-165](), [dailalib/api/litellm/prompts/few_shot_prompts.py:1-287]()

## AI Workflow in DAILA

The following diagram illustrates how AI capabilities are integrated into the DAILA workflow:

```mermaid
sequenceDiagram
    participant User as "User"
    participant DEC as "Decompiler"
    participant DAILA as "DAILA Plugin"
    participant Prompt as "Prompt System"
    participant LLM as "LLM/AI Model"
    participant Result as "Result Processor"
    
    User->>DEC: Select decompiled function
    User->>DAILA: Trigger AI action
    DAILA->>DEC: Extract function context
    DAILA->>Prompt: Create prompt with context
    Prompt->>Prompt: Apply prompt template
    Prompt->>LLM: Submit prompt to model
    LLM->>Result: Return analysis result
    Result->>Result: Process response (JSON/text)
    Result->>DEC: Update decompilation view
    DEC->>User: Display updated information
```

Sources: [dailalib/api/litellm/prompts/prompt.py:58-165]()

## Supported AI Capabilities

DAILA offers several AI-powered capabilities to assist with reverse engineering tasks. Each capability uses specialized prompts designed for specific tasks.

| Capability | Description | Implementation |
|------------|-------------|----------------|
| Function Renaming | Suggests meaningful names for functions based on their behavior | `Prompt.rename_function` |
| Variable Renaming | Suggests better names for variables based on usage patterns | `Prompt.rename_variables` and VarBERT |
| Code Summarization | Provides high-level descriptions of function behavior | Comment-based summarization |
| Vulnerability Detection | Identifies potential security issues in code | `Prompt.comment_vulnerability` |
| Man Page Generation | Creates documentation similar to Unix man pages | `Prompt.comment_man_page` |
| Source Identification | Attempts to identify original source of decompiled functions | Source matching via LLMs |

Sources: [dailalib/api/litellm/prompts/prompt.py:167-255](), [dailalib/api/litellm/prompts/few_shot_prompts.py:1-381]()

### Function and Variable Renaming

Function and variable renaming is one of the core AI capabilities in DAILA. This feature analyzes decompiled code to suggest more meaningful names that reflect the purpose and behavior of functions and variables.

```mermaid
graph TD
    subgraph "Function Renaming Process"
        F1["Decompiled Function"] --> F2["Extract Function Context"]
        F2 --> F3["Generate Prompt"]
        F3 --> F4["Query LLM"]
        F4 --> F5["Parse JSON Response"]
        F5 --> F6["Apply New Function Name"]
    end
    
    subgraph "Variable Renaming Sources"
        V1["Decompiled Function"] --> V2["LLM-based Renaming"] & V3["VarBERT Renaming"]
        V2 --> V4["Parse Variable Names"]
        V3 --> V5["Generate Variable Names"]
        V4 & V5 --> V6["Apply New Variable Names"]
    end
```

Function renaming is implemented through the `Prompt.rename_function` method [dailalib/api/litellm/prompts/prompt.py:167-176](), which:
1. Extracts the suggested name from the LLM response
2. Creates a new `Function` object with the suggested name
3. Updates the decompiler interface with the new function name

Variable renaming is implemented through both:
1. LLM-based renaming via `Prompt.rename_variables` [dailalib/api/litellm/prompts/prompt.py:177-183]()
2. VarBERT-specific renaming for specialized variable name suggestions

Sources: [dailalib/api/litellm/prompts/prompt.py:167-183](), [dailalib/api/litellm/prompts/few_shot_prompts.py:1-83]()

### Code Summarization and Analysis

DAILA provides code summarization and analysis capabilities to help understand decompiled functions:

```mermaid
graph LR
    subgraph "Code Analysis Capabilities"
        C1["Decompiled Function"] --> C2["Function Summarization"]
        C1 --> C3["Algorithm Identification"]
        C1 --> C4["Vulnerability Detection"]
        C1 --> C5["Source Identification"]
        
        C2 & C3 & C4 & C5 --> C6["Generate Comments"]
        C6 --> C7["Update Decompiler View"]
    end
```

Function summarization analyzes the decompiled code to provide a high-level description of:
- The function's purpose
- Input/output behavior
- Algorithms used
- Potential edge cases

Vulnerability detection specifically looks for security issues such as:
- Buffer overflows
- Use-after-free
- Command injection
- Integer overflows
- Format string vulnerabilities

Source identification attempts to match the decompiled code with known open-source projects or standard library functions.

Sources: [dailalib/api/litellm/prompts/prompt.py:185-232](), [dailalib/api/litellm/prompts/few_shot_prompts.py:85-170](), [dailalib/api/litellm/prompts/few_shot_prompts.py:171-282]()

### Man Page Generation

DAILA can generate man page-style documentation for functions, especially when analyzing calls to standard libraries or well-known functions:

```mermaid
graph TD
    M1["Code with Function Call"] --> M2["Extract Function Context"]
    M2 --> M3["Identify Target Function"]
    M3 --> M4["Generate Man Page Prompt"]
    M4 --> M5["Query LLM"]
    M5 --> M6["Parse Response"]
    M6 --> M7["Format Man Page"]
    M7 --> M8["Insert as Comment"]
```

The man page generation is implemented through the `Prompt.comment_man_page` method [dailalib/api/litellm/prompts/prompt.py:233-255](), which:

1. Extracts information about the target function
2. Generates a structured man page with:
   - Function name and signature
   - Parameter descriptions
   - Return value
   - Overall function description
3. Formats and inserts this as a comment in the decompiler

Sources: [dailalib/api/litellm/prompts/prompt.py:233-255](), [dailalib/api/litellm/prompts/few_shot_prompts.py:282-381]()

## Prompt Engineering in DAILA

DAILA uses sophisticated prompt engineering techniques to improve AI model performance on reverse engineering tasks. The system supports three main prompt styles:

1. **Few-Shot Prompts**: Provide examples to guide the model
2. **Chain-of-Thought (COT) Prompts**: Guide the model through a reasoning process
3. **Zero-Shot Prompts**: Direct prompting without examples

```mermaid
graph TD
    subgraph "Prompt System Architecture"
        P1["Prompt Class"] --> P2["Template Loading"]
        P1 --> P3["Context Integration"]
        P1 --> P4["Model Querying"]
        P1 --> P5["Response Processing"]
        
        P2 --> PS1["Few-Shot Templates"]
        P2 --> PS2["COT Templates"]
        P2 --> PS3["Zero-Shot Templates"]
        
        PS1 & PS2 & PS3 --> FT["Specialized Task Templates"]
        
        FT --> T1["Function Renaming"]
        FT --> T2["Variable Renaming"]
        FT --> T3["Summarization"]
        FT --> T4["Vulnerability Detection"]
        FT --> T5["Man Page Generation"]
        FT --> T6["Source Identification"]
    end
```

The prompt system is implemented through the `Prompt` class [dailalib/api/litellm/prompts/prompt.py:17-165](), which handles:

1. Loading appropriate templates based on prompt style
2. Integrating decompiled code into the template
3. Handling token limits for large functions
4. Managing the LLM response processing
5. Implementing result callbacks to update the decompiler

Example prompt templates are defined in:
- Few-shot prompts: [dailalib/api/litellm/prompts/few_shot_prompts.py]()
- Chain-of-thought prompts: [dailalib/api/litellm/prompts/cot_prompts.py]()

Sources: [dailalib/api/litellm/prompts/prompt.py:17-57](), [dailalib/api/litellm/prompts/few_shot_prompts.py:1-381](), [dailalib/api/litellm/prompts/cot_prompts.py:1-541]()

## Response Handling and Integration

AI responses in DAILA are processed and integrated into the decompiler interface using specialized handler methods:

```mermaid
graph LR
    subgraph "Response Processing Pipeline"
        R1["AI Response"] --> R2["Response Validation"]
        R2 --> R3["JSON Parsing"]
        R3 --> R4["Result Extraction"]
        R4 --> H1["Handler Selection"]
        
        H1 --> H2["rename_function"]
        H1 --> H3["rename_variables"]
        H1 --> H4["comment_function"]
        H1 --> H5["comment_vulnerability"]
        H1 --> H6["comment_man_page"]
        
        H2 & H3 & H4 & H5 & H6 --> U1["Decompiler Interface Update"]
    end
```

Response handling includes:
1. Validation to ensure responses are not empty
2. Parsing JSON (for structured responses)
3. Extracting relevant fields
4. Applying changes through the appropriate handler method

Each task has a specialized handler method:
- `Prompt.rename_function`: Updates function names
- `Prompt.rename_variables`: Updates variable names
- `Prompt.comment_function`: Adds general function comments
- `Prompt.comment_vulnerability`: Formats vulnerability information
- `Prompt.comment_man_page`: Formats and adds man page documentation

Sources: [dailalib/api/litellm/prompts/prompt.py:105-165](), [dailalib/api/litellm/prompts/prompt.py:167-255]()

## Conclusion

DAILA's AI capabilities provide powerful tools for reverse engineering by automating the analysis and understanding of decompiled code. These capabilities leverage both general-purpose LLMs and specialized models like VarBERT, with a sophisticated prompt system designed specifically for reverse engineering tasks.

For more details on specific AI features, see:
- [Function and Variable Renaming](#6.1)
- [Code Summarization](#6.2)
- [Vulnerability Detection](#6.3)
- [Man Page Generation and Source Identification](#6.4)

---


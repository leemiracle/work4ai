<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · extra page Adding New Memory Managers · fetched 2026-11-19 -->

# Adding New Memory Managers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lightmem/factory/memory_manager/deepseek.py](src/lightmem/factory/memory_manager/deepseek.py)
- [src/lightmem/factory/memory_manager/factory.py](src/lightmem/factory/memory_manager/factory.py)
- [src/lightmem/factory/memory_manager/ollama.py](src/lightmem/factory/memory_manager/ollama.py)

</details>



This document provides a step-by-step guide for implementing and registering new memory manager backends in LightMem. Memory managers are responsible for using LLM backends to extract structured memories from conversational text and update existing memories through consolidation.

**Scope**: This page covers the technical implementation of custom memory manager classes and their registration with `MemoryManagerFactory`. For configuration of existing memory managers, see [Memory Manager Configuration](#4.4). For the conceptual role of memory managers in the processing pipeline, see [Memory Processing Pipeline](#3.2).

---

## Memory Manager Role in LightMem

Memory managers are the LLM-powered components that transform raw conversational text into structured `MemoryEntry` objects. They operate at two critical stages in the memory lifecycle:

**Title: Memory Manager Integration Points**

```mermaid
flowchart TB
    Messages["Conversation Messages<br/>(from buffers)"]
    Extract["meta_text_extract()"]
    MemEntries["List[MemoryEntry]"]
    
    OldMems["Existing Memories"]
    Update["offline_update_all_entries()"]
    UpdatedMems["Consolidated Memories"]
    
    Messages --> Extract
    Extract --> MemEntries
    
    OldMems --> Update
    Update --> UpdatedMems
    
    subgraph "Memory Manager Interface"
        Extract
        Update
    end
    
    style Extract fill:#f9f9f9
    style Update fill:#f9f9f9
```

**Sources**: [src/lightmem/factory/memory_manager/ollama.py:111-196](), [src/lightmem/factory/memory_manager/deepseek.py:104-189]()

| Operation | Method | Purpose |
|-----------|--------|---------|
| **Extraction** | `meta_text_extract()` | Convert conversational messages into structured metadata (categories, entities, facts) |
| **Consolidation** | Memory manager methods called by update logic | Merge similar memories, resolve conflicts, update facts |
| **Generation** | `generate_response()` | Core LLM invocation with configurable parameters |

---

## Implementation Requirements

All memory manager implementations must provide two essential methods and follow a specific initialization pattern.

### Required Class Structure

**Title: Memory Manager Class Architecture**

```mermaid
classDiagram
    class BaseMemoryManagerConfig {
        +str model
        +float temperature
        +int max_tokens
        +float top_p
        +Optional~str~ api_key
    }
    
    class CustomManager {
        +BaseMemoryManagerConfig config
        +__init__(config)
        +generate_response(messages, response_format, tools, ...)
        +meta_text_extract(system_prompt, extract_list, messages_use)
        -_parse_response(response, tools)
    }
    
    class MemoryManagerFactory {
        +Dict~str,str~ _MODEL_MAPPING
        +from_config(config)
    }
    
    BaseMemoryManagerConfig --> CustomManager
    MemoryManagerFactory ..> CustomManager : creates
```

**Sources**: [src/lightmem/factory/memory_manager/ollama.py:14-16](), [src/lightmem/factory/memory_manager/deepseek.py:11-18](), [src/lightmem/factory/memory_manager/factory.py:6-14]()

### Method 1: `__init__(self, config: BaseMemoryManagerConfig)`

The constructor must accept a `BaseMemoryManagerConfig` instance and initialize the LLM client.

```python
def __init__(self, config: BaseMemoryManagerConfig):
    self.config = config
    # Initialize your LLM client here
    # Validate required configuration parameters
```

**Common initialization patterns**:
- Validate required fields (model name, API keys)
- Set default values for optional parameters
- Initialize the underlying LLM client library
- Configure base URLs and endpoints

**Sources**: [src/lightmem/factory/memory_manager/ollama.py:15-21](), [src/lightmem/factory/memory_manager/deepseek.py:12-18]()

### Method 2: `generate_response()`

This method handles individual LLM API calls with support for structured outputs and tool calling.

**Signature**:
```python
def generate_response(
    self,
    messages: List[Dict[str, str]],
    response_format: Optional[Dict[str, str]] = None,
    tools: Optional[List[Dict]] = None,
    tool_choice: str = "auto",
    **kwargs
) -> Optional[str]:
```

**Parameters**:
| Parameter | Type | Purpose |
|-----------|------|---------|
| `messages` | `List[Dict[str, str]]` | Conversation history with 'role' and 'content' keys |
| `response_format` | `Optional[Dict]` | JSON schema for structured output (e.g., `{"type": "json_object"}`) |
| `tools` | `Optional[List[Dict]]` | Tool definitions for function calling (OpenAI format) |
| `tool_choice` | `str` | Tool selection strategy: "auto", "required", "none" |
| `**kwargs` | | Backend-specific parameters |

**Return value**: Raw string response or tool-augmented dictionary depending on whether tools are used.

**Sources**: [src/lightmem/factory/memory_manager/ollama.py:55-109](), [src/lightmem/factory/memory_manager/deepseek.py:50-102]()

### Method 3: `meta_text_extract()`

This is the primary interface for memory extraction, handling batched processing of conversation segments.

**Signature**:
```python
def meta_text_extract(
    self,
    system_prompt: str,
    extract_list: List[List[List[Dict]]],
    messages_use: Literal["user_only", "assistant_only", "hybrid"] = "user_only"
) -> List[Optional[Dict]]:
```

**Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| `system_prompt` | `str` | Instructions for metadata extraction (provided by LightMem core) |
| `extract_list` | `List[List[List[Dict]]]` | Three-level nested structure: [API calls [topic segments [messages]]] |
| `messages_use` | `Literal` | Which message roles to include: "user_only", "assistant_only", or "hybrid" |

**Return structure**: Each element is a dictionary with:
```python
{
    "input_prompt": List[Dict],      # Messages sent to LLM
    "output_prompt": str,            # Raw LLM response
    "cleaned_result": List[Dict]     # Parsed memory entries
}
```

**Implementation pattern**:

**Title: meta_text_extract Data Flow**

```mermaid
flowchart TD
    Input["extract_list<br/>List[List[List[Dict]]]"]
    
    Concat["concatenate_messages()<br/>Filter by role & format"]
    
    Parallel["ThreadPoolExecutor<br/>max_workers=min(5, len)"]
    
    Process["process_segment_wrapper()<br/>Per API call"]
    
    GenResp["generate_response()<br/>System + user prompts"]
    
    Clean["clean_response()<br/>Parse JSON structure"]
    
    Output["List[Dict]<br/>Results with metadata"]
    
    Input --> Concat
    Concat --> Parallel
    Parallel --> Process
    Process --> GenResp
    GenResp --> Clean
    Clean --> Output
    
    style Parallel fill:#f9f9f9
    style Clean fill:#f9f9f9
```

**Sources**: [src/lightmem/factory/memory_manager/ollama.py:111-196](), [src/lightmem/factory/memory_manager/deepseek.py:104-189]()

**Key implementation details**:

1. **Message concatenation** ([ollama.py:131-152]()):
   - Filter messages by role based on `messages_use` parameter
   - Format as: `{sequence_number}.{role}: {content}`
   - Separate multiple topic segments with `--- Topic N ---` markers

2. **Parallel processing** ([ollama.py:154-194]()):
   - Use `ThreadPoolExecutor` with max 5 workers
   - Each worker processes one API call (which may contain multiple topic segments)
   - Handle exceptions gracefully, returning empty structure on failure

3. **Response cleaning** ([ollama.py:173]()):
   - Use `clean_response()` utility from `lightmem.memory.utils`
   - Parses JSON and extracts memory entry structures

---

## Factory Registration

Once your memory manager class is implemented, register it with `MemoryManagerFactory` to make it available throughout LightMem.

### Step 1: Add to `_MODEL_MAPPING`

Edit [src/lightmem/factory/memory_manager/factory.py:7-14]() to add your backend:

```python
_MODEL_MAPPING: Dict[str, str] = {
    "deepseek": "lightmem.factory.memory_manager.deepseek.DeepseekManager",
    "openai": "lightmem.factory.memory_manager.openai.OpenaiManager",
    "transformers": "lightmem.factory.memory_manager.transformers.TransformersManager",
    "ollama": "lightmem.factory.memory_manager.ollama.OllamaManager",
    "vllm": "lightmem.factory.memory_manager.vllm.VllmManager",
    "vllm_offline": "lightmem.factory.memory_manager.vllm_offline.VllmOfflineManager",
    "your_backend": "lightmem.factory.memory_manager.your_backend.YourBackendManager",  # Add this
}
```

**Mapping format**: `"config_key": "fully.qualified.module.path.ClassName"`

**Sources**: [src/lightmem/factory/memory_manager/factory.py:7-14]()

### Step 2: Factory Instantiation Flow

**Title: MemoryManagerFactory.from_config() Process**

```mermaid
flowchart TD
    Config["MemoryManagerConfig<br/>model_name + configs"]
    
    Factory["MemoryManagerFactory.from_config()"]
    
    Lookup["_MODEL_MAPPING[model_name]"]
    
    Split["rsplit('.', 1)<br/>module_path, class_name"]
    
    Import["import_module(module_path)"]
    
    GetClass["getattr(module, class_name)"]
    
    Instantiate["manager_class(config.configs)"]
    
    Instance["Memory Manager Instance"]
    
    Config --> Factory
    Factory --> Lookup
    Lookup --> Split
    Split --> Import
    Import --> GetClass
    GetClass --> Instantiate
    Instantiate --> Instance
    
    Lookup -->|Not found| Error1["ValueError:<br/>Unsupported model"]
    Import -->|Failed| Error2["ImportError:<br/>Module not found"]
    GetClass -->|Failed| Error3["ImportError:<br/>Class not found"]
    Instantiate -->|Failed| Error4["ValueError:<br/>Instantiation failed"]
```

**Sources**: [src/lightmem/factory/memory_manager/factory.py:16-61]()

The factory uses dynamic imports to instantiate your class:
1. Looks up class path in `_MODEL_MAPPING` using `config.model_name`
2. Splits the path to separate module from class name
3. Dynamically imports the module
4. Gets the class from the module
5. Instantiates with `config.configs` (a `BaseMemoryManagerConfig`)

---

## Configuration Integration

### Creating Backend-Specific Config

Extend `BaseMemoryManagerConfig` to add backend-specific parameters:

```python
from lightmem.configs.memory_manager.base_config import BaseMemoryManagerConfig
from typing import Optional

class YourBackendConfig(BaseMemoryManagerConfig):
    """Configuration for Your Backend memory manager."""
    
    # Inherited from BaseMemoryManagerConfig:
    # - model: str
    # - temperature: float
    # - max_tokens: int
    # - top_p: float
    # - api_key: Optional[str]
    
    # Add backend-specific fields:
    custom_endpoint: Optional[str] = None
    special_parameter: int = 42
```

### Configuration Usage Pattern

In your manager's `__init__`:

```python
def __init__(self, config: BaseMemoryManagerConfig):
    self.config = config
    
    # Validate required fields
    if not self.config.model:
        raise ValueError("Model name is required")
    
    # Use configuration values
    self.client = YourClient(
        model=self.config.model,
        temperature=self.config.temperature,
        max_tokens=self.config.max_tokens,
        api_key=self.config.api_key,
        # Backend-specific parameters
        endpoint=getattr(self.config, 'custom_endpoint', None)
    )
```

**Sources**: [src/lightmem/factory/memory_manager/ollama.py:15-21](), [src/lightmem/factory/memory_manager/deepseek.py:12-18]()

### JSON Configuration File

Users can then configure your backend in their config JSON:

```json
{
  "memory_manager": {
    "model_name": "your_backend",
    "configs": {
      "model": "your-model-v1",
      "temperature": 0.7,
      "max_tokens": 4096,
      "api_key": "your-api-key",
      "custom_endpoint": "https://api.yourservice.com"
    }
  }
}
```

---

## Complete Implementation Example

**Title: Memory Manager Implementation Checklist**

```mermaid
flowchart TD
    Start["Start Implementation"]
    
    File["Create file:<br/>src/lightmem/factory/<br/>memory_manager/<br/>your_backend.py"]
    
    Class["Define YourBackendManager class"]
    
    Init["Implement __init__():<br/>- Accept config<br/>- Initialize client<br/>- Validate parameters"]
    
    GenResp["Implement generate_response():<br/>- Accept messages<br/>- Support response_format<br/>- Support tools<br/>- Parse response"]
    
    Extract["Implement meta_text_extract():<br/>- Concatenate messages<br/>- Parallel processing<br/>- Call generate_response()<br/>- Clean results"]
    
    Register["Add to _MODEL_MAPPING<br/>in factory.py"]
    
    Test["Test instantiation<br/>via from_config()"]
    
    Done["Complete"]
    
    Start --> File
    File --> Class
    Class --> Init
    Init --> GenResp
    GenResp --> Extract
    Extract --> Register
    Register --> Test
    Test --> Done
```

### Minimal Template

```python
# src/lightmem/factory/memory_manager/your_backend.py

import concurrent.futures
from typing import List, Dict, Optional, Literal, Any

from lightmem.configs.memory_manager.base_config import BaseMemoryManagerConfig
from lightmem.memory.utils import clean_response


class YourBackendManager:
    def __init__(self, config: BaseMemoryManagerConfig):
        """Initialize the memory manager with configuration."""
        self.config = config
        
        if not self.config.model:
            raise ValueError("Model is required for YourBackend")
        
        # Initialize your LLM client
        self.client = self._initialize_client()
    
    def _initialize_client(self):
        """Initialize and return the LLM client."""
        # Your client initialization logic
        pass
    
    def _parse_response(self, response, tools):
        """
        Process the response based on whether tools are used.
        
        Returns:
            str: Plain text response if tools is None
            dict: {"content": str, "tool_calls": [...]} if tools provided
        """
        if tools:
            return {
                "content": response.content,
                "tool_calls": self._extract_tool_calls(response)
            }
        else:
            return response.content
    
    def generate_response(
        self,
        messages: List[Dict[str, str]],
        response_format: Optional[Dict[str, str]] = None,
        tools: Optional[List[Dict]] = None,
        tool_choice: str = "auto",
    ) -> Optional[str]:
        """Generate a response using the LLM."""
        params = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
            "top_p": self.config.top_p,
        }
        
        if response_format:
            params["response_format"] = response_format
        if tools:
            params["tools"] = tools
            params["tool_choice"] = tool_choice
        
        # Make API call
        response = self.client.chat(**params)
        
        return self._parse_response(response, tools)
    
    def meta_text_extract(
        self,
        system_prompt: str,
        extract_list: List[List[List[Dict]]],
        messages_use: Literal["user_only", "assistant_only", "hybrid"] = "user_only"
    ) -> List[Optional[Dict]]:
        """Extract metadata from conversation segments."""
        if not extract_list:
            return []
        
        def concatenate_messages(segment: List[Dict], messages_use: str) -> str:
            """Format messages based on role filter."""
            role_filter = {
                "user_only": {"user"},
                "assistant_only": {"assistant"},
                "hybrid": {"user", "assistant"}
            }
            
            if messages_use not in role_filter:
                raise ValueError(f"Invalid messages_use: {messages_use}")
            
            allowed_roles = role_filter[messages_use]
            lines = []
            
            for msg in segment:
                if msg.get("role") in allowed_roles:
                    seq_id = msg["sequence_number"]
                    role = msg["role"]
                    content = msg.get("content", "")
                    lines.append(f"{seq_id}.{role}: {content}")
            
            return "\n".join(lines)
        
        max_workers = min(len(extract_list), 5)
        
        def process_api_call(api_call_segments: List[List[Dict]]) -> Dict[str, Any]:
            """Process one API call containing multiple topic segments."""
            try:
                # Concatenate all topic segments
                user_prompt_parts = []
                for idx, topic_segment in enumerate(api_call_segments, start=1):
                    topic_text = concatenate_messages(topic_segment, messages_use)
                    user_prompt_parts.append(f"--- Topic {idx} ---\n{topic_text}")
                
                user_prompt = "\n".join(user_prompt_parts)
                
                # Create messages
                messages = [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
                
                # Generate response
                raw_response = self.generate_response(
                    messages=messages,
                    response_format={"type": "json_object"}
                )
                
                # Clean and parse
                cleaned_result = clean_response(raw_response)
                
                return {
                    "input_prompt": messages,
                    "output_prompt": raw_response,
                    "cleaned_result": cleaned_result
                }
            
            except Exception as e:
                print(f"Error processing API call: {e}")
                return {
                    "input_prompt": [],
                    "output_prompt": "",
                    "cleaned_result": []
                }
        
        # Parallel processing
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            try:
                results = list(executor.map(process_api_call, extract_list))
            except Exception as e:
                print(f"Error in parallel processing: {e}")
                results = [None] * len(extract_list)
        
        return results
```

**Sources**: [src/lightmem/factory/memory_manager/ollama.py:14-196](), [src/lightmem/factory/memory_manager/deepseek.py:11-189]()

---

## Testing Your Implementation

After registration, test your memory manager:

```python
from lightmem import LightMemory

config = {
    "memory_manager": {
        "model_name": "your_backend",
        "configs": {
            "model": "your-model-v1",
            "temperature": 0.7,
            "max_tokens": 2048
        }
    },
    # ... other config sections
}

# Initialize LightMemory with your backend
memory = LightMemory.from_config(config)

# Test memory addition
result = memory.add_memory(
    messages=[
        {"role": "user", "content": "Test message"}
    ]
)

# Verify memories were extracted
retrieved = memory.retrieve("test")
print(f"Retrieved {len(retrieved)} memories")
```

**Verification checklist**:
- [ ] Factory successfully instantiates your manager
- [ ] `generate_response()` returns expected format
- [ ] `meta_text_extract()` produces valid memory entries
- [ ] Parallel processing completes without errors
- [ ] Error handling returns empty structures on failures

**Sources**: [src/lightmem/factory/memory_manager/factory.py:16-61]()

---

## Common Implementation Patterns

### Error Handling

Both reference implementations use consistent error handling:

```python
try:
    # Process segment
    result = self.generate_response(...)
except Exception as e:
    print(f"Error processing: {e}")
    return {
        "input_prompt": [],
        "output_prompt": "",
        "cleaned_result": []
    }
```

**Key principle**: Return empty but structurally valid results on failures to prevent pipeline crashes.

**Sources**: [src/lightmem/factory/memory_manager/ollama.py:179-186](), [src/lightmem/factory/memory_manager/deepseek.py:174-180]()

### Parallel Processing Limits

Both implementations limit concurrent workers to 5:

```python
max_workers = min(len(extract_list), 5)
```

This prevents overwhelming API rate limits while maintaining reasonable throughput.

**Sources**: [src/lightmem/factory/memory_manager/ollama.py:154](), [src/lightmem/factory/memory_manager/deepseek.py:147]()

### Response Format Handling

Support both plain text and JSON structured outputs:

```python
if response_format:
    params["response_format"] = response_format  # e.g., {"type": "json_object"}
```

LightMem's extraction prompts require JSON responses, so ensure your backend supports structured output.

**Sources**: [src/lightmem/factory/memory_manager/deepseek.py:93-94](), [src/lightmem/factory/memory_manager/ollama.py:92]()

---


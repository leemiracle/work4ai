<!-- source: DeepWiki mcp.deepwiki.com · repo Doriandarko/kimi-writer · page 8 Advanced Usage · fetched 2026-11-12 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- kimi-writer.py

</details>



This document covers advanced operational topics for the Kimi Writing Agent, including recovery mechanisms, token management strategies, handling interruptions, and optimizing long-running creative writing tasks. For detailed information about the recovery system internals, see [Recovery Mode Deep Dive](#8.1). For monitoring and debugging features, see [Monitoring and Debugging](#8.2).

## Recovery System Architecture

The Kimi Writing Agent implements a multi-tiered recovery system that ensures no work is lost, even during interruptions or when reaching operational limits. The system creates timestamped context summaries that can be used to resume work from any saved state.

### Recovery Trigger Points

The system creates recovery checkpoints at three distinct trigger points:

| Trigger Type | Frequency/Condition | Implementation | Filename Pattern |
|-------------|---------------------|----------------|------------------|
| **Auto-Backup** | Every 50 iterations | [kimi-writer.py:264-277]() | `.context_summary_YYYYMMDD_HHMMSS.md` |
| **Manual Interrupt** | User presses Ctrl+C | [kimi-writer.py:486-502]() | `.context_summary_YYYYMMDD_HHMMSS.md` |
| **Max Iterations** | Iteration count reaches 300 | [kimi-writer.py:510-529]() | `.context_summary_YYYYMMDD_HHMMSS.md` |

All context summaries are saved in the active project folder under `output/project_name/` with a hidden file prefix (`.`) and timestamp suffix.

**Sources:** [kimi-writer.py:30-34](), [kimi-writer.py:264-277](), [kimi-writer.py:486-502](), [kimi-writer.py:510-529]()

### Recovery Flow Diagram

```mermaid
flowchart TB
    subgraph "Entry Points"
        CLI["kimi-writer.py::main()"]
        ARGS["argparse<br/>--recover flag"]
    end
    
    subgraph "Recovery Mode Detection"
        GET_INPUT["get_user_input()"]
        CHECK{args.recover<br/>is set?}
        LOAD["load_context_from_file(file_path)"]
        FRESH["Fresh start<br/>args.prompt or interactive"]
    end
    
    subgraph "Context Loading"
        FILE[".context_summary_*.md<br/>in output/project_name/"]
        READ["open(file_path, 'r')<br/>content = f.read()"]
        WRAPPED["[RECOVERED CONTEXT]<br/>content<br/>[END RECOVERED CONTEXT]"]
    end
    
    subgraph "Message History Initialization"
        SYSPROMPT["get_system_prompt()"]
        MESSAGES["messages = []<br/>List[Dict[str, Any]]"]
        RECOVERY_MSG["role: 'user'<br/>content: wrapped context"]
        FRESH_MSG["role: 'user'<br/>content: prompt"]
    end
    
    subgraph "Execution Loop"
        LOOP["for iteration in range(1, 301)"]
        API["client.chat.completions.create()"]
        TOOLS["Tool execution"]
    end
    
    CLI --> GET_INPUT
    ARGS --> GET_INPUT
    GET_INPUT --> CHECK
    
    CHECK -->|"Yes"| LOAD
    CHECK -->|"No"| FRESH
    
    LOAD --> FILE
    FILE --> READ
    READ --> WRAPPED
    
    SYSPROMPT --> MESSAGES
    WRAPPED --> RECOVERY_MSG
    FRESH --> FRESH_MSG
    
    RECOVERY_MSG --> MESSAGES
    FRESH_MSG --> MESSAGES
    
    MESSAGES --> LOOP
    LOOP --> API
    API --> TOOLS
    
    style FILE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MESSAGES fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CHECK fill:#ffe6e6,stroke:#333,stroke-width:2px
```

**Recovery Process Details:**

1. **Detection**: The `get_user_input()` function checks for `--recover` flag via argparse
2. **Loading**: `load_context_from_file()` reads the entire summary file as a string
3. **Wrapping**: Content is wrapped in special markers: `[RECOVERED CONTEXT]...[END RECOVERED CONTEXT]`
4. **Injection**: Wrapped content becomes a user message prepended with "Please continue the work from where we left off"
5. **Continuation**: Agent receives full context and continues autonomous operation

**Sources:** [kimi-writer.py:37-54](), [kimi-writer.py:57-116](), [kimi-writer.py:199-215]()

## Token Management and Auto-Compression

The system enforces a hard limit of 200,000 tokens (defined as `TOKEN_LIMIT` constant) with automatic compression triggered at 180,000 tokens (90% threshold, defined as `COMPRESSION_THRESHOLD`).

### Token Estimation and Compression Decision Flow

```mermaid
flowchart TB
    subgraph "Pre-Iteration Check"
        ITER["Iteration N/300"]
        EST["estimate_token_count(base_url, api_key, model, messages)"]
        DISPLAY["Display: tokens/200,000 (X%)"]
    end
    
    subgraph "Compression Decision"
        CHECK{token_count >= 180000?}
        COMPRESS["compress_context_impl(messages, client, model, keep_recent=10)"]
        SKIP["Continue to API call"]
    end
    
    subgraph "Compression Execution"
        SEGMENT["Segment messages into chunks"]
        SUMMARIZE["Call LLM to summarize each chunk"]
        REDUCE["Replace old messages with summaries"]
        SAVE["Save .context_summary_*.md"]
        UPDATE["messages = compressed_messages"]
    end
    
    subgraph "Backup Check"
        BACKUP_CHECK{iteration % 50 == 0?}
        BACKUP["compress_context_impl(keep_recent=len(messages))"]
        BACKUP_SAVE["Save backup summary"]
        CONTINUE["Continue"]
    end
    
    subgraph "Post-Compression"
        RECOUNT["Re-estimate token count"]
        PRINT["Print tokens saved"]
        PROCEED["Proceed to API call"]
    end
    
    ITER --> EST
    EST --> DISPLAY
    DISPLAY --> CHECK
    
    CHECK -->|"Yes: >= 180K"| COMPRESS
    CHECK -->|"No: < 180K"| SKIP
    
    COMPRESS --> SEGMENT
    SEGMENT --> SUMMARIZE
    SUMMARIZE --> REDUCE
    REDUCE --> SAVE
    SAVE --> UPDATE
    UPDATE --> RECOUNT
    RECOUNT --> PRINT
    PRINT --> BACKUP_CHECK
    
    SKIP --> BACKUP_CHECK
    
    BACKUP_CHECK -->|"Yes"| BACKUP
    BACKUP_CHECK -->|"No"| CONTINUE
    
    BACKUP --> BACKUP_SAVE
    BACKUP_SAVE --> PROCEED
    CONTINUE --> PROCEED
    
    style CHECK fill:#ffe6e6,stroke:#333,stroke-width:2px
    style COMPRESS fill:#fff4cc,stroke:#333,stroke-width:2px
    style BACKUP_CHECK fill:#e6f3ff,stroke:#333,stroke-width:2px
```

**Sources:** [kimi-writer.py:237-262](), [kimi-writer.py:264-277](), [tools/compression.py]()

### Compression Behavior

The `compress_context_impl()` function implements intelligent context reduction:

- **Keep Recent Messages**: The `keep_recent` parameter preserves the N most recent messages (default: 10)
- **Summarization Strategy**: Older messages are grouped and summarized via LLM calls
- **System Prompt Preservation**: System prompt always retained in position 0
- **Recovery File Creation**: Every compression saves a timestamped summary file

When compression is triggered automatically (threshold reached), `keep_recent=10` ensures the agent maintains immediate context while reducing token count. During backups and manual saves, `keep_recent=len(messages)` preserves all messages in the summary file without reducing the active message history.

**Sources:** [tools/compression.py:42-131](), [kimi-writer.py:242-258]()

## Interruption Handling

The system gracefully handles interruptions via keyboard interrupt (Ctrl+C) with automatic context preservation.

### Graceful Shutdown Flow

```mermaid
stateDiagram-v2
    [*] --> Running: Agent executing
    
    Running --> KeyboardInterrupt: User presses Ctrl+C
    
    KeyboardInterrupt --> SaveContext: Catch exception
    
    state SaveContext {
        [*] --> CallCompress: compress_context_impl()
        CallCompress --> CheckSuccess: compression_result
        CheckSuccess --> GetPath: summary_file exists
        GetPath --> PrintInstructions: Print recovery command
        PrintInstructions --> [*]
    }
    
    SaveContext --> Exit: sys.exit(0)
    
    Exit --> [*]
    
    note right of KeyboardInterrupt
        Exception caught at
        kimi-writer.py:486
    end note
    
    note right of CallCompress
        keep_recent=len(messages)
        preserves all messages
    end note
```

**Implementation Details:**

The interruption handler is implemented as a try-except block wrapping the API call and tool execution:

```python
except KeyboardInterrupt:
    print("\n\n⚠️  Interrupted by user. Saving context...")
    try:
        compression_result = compress_context_impl(
            messages=messages,
            client=client,
            model=MODEL_NAME,
            keep_recent=len(messages)  # Keep all messages
        )
        if compression_result.get("summary_file"):
            print(f"✓ Context saved to: {compression_result['summary_file']}")
            print(f"\nTo resume, run:")
            print(f"  python kimi-writer.py --recover {compression_result['summary_file']}")
    except:
        pass
    sys.exit(0)
```

Key behaviors:
- **No Data Loss**: All messages are preserved in the summary file
- **User Guidance**: Recovery command is printed to console
- **Silent Failure**: If context saving fails, exits quietly without error
- **Clean Exit**: Uses `sys.exit(0)` for normal termination

**Sources:** [kimi-writer.py:486-502]()

## Long-Running Task Strategies

For complex creative writing projects that may require extended autonomous operation, consider these strategies:

### Iteration Budget Planning

The system enforces a maximum of 300 iterations (`MAX_ITERATIONS`). Estimate iteration requirements:

| Task Type | Estimated Iterations | Strategy |
|-----------|---------------------|----------|
| Short story (1-5K words) | 20-50 iterations | Single session |
| Novella (20-50K words) | 50-150 iterations | Single session with monitoring |
| Novel (80-120K words) | 150-300 iterations | May require recovery |
| Multi-volume series | 300+ iterations | Plan for multiple recovery cycles |

When approaching 250 iterations, monitor progress closely and be prepared to use recovery mode.

**Sources:** [kimi-writer.py:30](), [README.md:99-105]()

### Monitoring Active Sessions

Real-time metrics are displayed at each iteration:

```
──────────────────────────────────────────────────────────────
Iteration 147/300
──────────────────────────────────────────────────────────────
📊 Current tokens: 156,234/200,000 (78.1%)
```

Monitor these indicators:
- **Token percentage > 85%**: Compression will trigger within 1-3 iterations
- **Iteration count > 250**: Consider manual checkpoint before continuing
- **Tool call frequency decreasing**: Task may be nearing completion

**Sources:** [kimi-writer.py:232-239](), [README.md:166-170]()

### Backup Verification

Context summaries are automatically created every 50 iterations. Verify backup creation:

```bash
# List recent backups in project folder
ls -lah output/your_project_name/.context_summary_*

# Example output:
-rw-r--r-- 1 user user  45K Jan  7 14:30 .context_summary_20250107_143022.md
-rw-r--r-- 1 user user  52K Jan  7 15:15 .context_summary_20250107_151542.md
```

Each backup file contains:
- Complete conversation history summary
- All tool execution results
- Current project state
- Timestamp of creation

**Sources:** [kimi-writer.py:264-277](), [tools/compression.py:114-130]()

### Recovery Best Practices

When resuming work via `--recover` flag:

1. **Use Most Recent Summary**: Always recover from the latest timestamped file
2. **Verify Project State**: Check `output/project_name/` for generated files before resuming
3. **Monitor Initial Iterations**: Agent may need 2-3 iterations to reorient after recovery
4. **Context Continuity**: Recovered context includes full task history; agent maintains awareness

Example recovery workflow:

```bash
# 1. Find latest backup
ls -t output/my_novel/.context_summary_* | head -n 1

# 2. Resume with explicit path
python kimi-writer.py --recover output/my_novel/.context_summary_20250107_151542.md

# 3. Monitor first few iterations for coherence
# Agent output: "🔄 Recovery mode: Continuing from previous context"
```

**Sources:** [kimi-writer.py:90-93](), [kimi-writer.py:204-209](), [README.md:78-84]()

## Advanced Configuration Options

### Environment Variables

Beyond the required `MOONSHOT_API_KEY`, additional configuration is available:

| Variable | Default | Purpose |
|----------|---------|---------|
| `MOONSHOT_API_KEY` | (required) | API authentication |
| `MOONSHOT_BASE_URL` | `https://api.moonshot.ai/v1` | API endpoint override |

Set custom base URL for proxy or alternative endpoints:

```bash
# In .env file
MOONSHOT_API_KEY=sk-...
MOONSHOT_BASE_URL=https://custom-proxy.example.com/v1
```

**Sources:** [kimi-writer.py:175-181](), [env.example]()

### Model Parameters

The system uses fixed parameters optimized for `kimi-k2-thinking`:

```python
# From kimi-writer.py:283-289
stream = client.chat.completions.create(
    model="kimi-k2-thinking",
    messages=messages,
    max_tokens=65536,      # 64K tokens per response
    tools=tools,
    temperature=1.0,       # Optimized for this model
    stream=True,
)
```

These parameters are hardcoded and cannot be overridden without modifying source code:
- **max_tokens**: 65,536 (64K) - maximum response length per iteration
- **temperature**: 1.0 - creativity/randomness setting
- **stream**: True - enables real-time output

**Sources:** [kimi-writer.py:283-290](), [README.md:210-216]()

### Customizing Constants

System limits are defined as module-level constants in [kimi-writer.py:29-34]():

```python
MAX_ITERATIONS = 300
TOKEN_LIMIT = 200000
COMPRESSION_THRESHOLD = 180000  # 90% of TOKEN_LIMIT
MODEL_NAME = "kimi-k2-thinking"
BACKUP_INTERVAL = 50
```

To modify these limits, edit the constants directly:
- **MAX_ITERATIONS**: Increase for longer-running tasks (be aware of API costs)
- **COMPRESSION_THRESHOLD**: Lower to compress more aggressively (e.g., 160000 for 80%)
- **BACKUP_INTERVAL**: Adjust backup frequency (e.g., 25 for more frequent backups)

**Warning**: Changing `TOKEN_LIMIT` beyond the model's actual context window (200K) will cause API errors.

**Sources:** [kimi-writer.py:29-34]()

## System Monitoring and Debugging

For detailed information about real-time monitoring features, reasoning stream output, content stream visualization, and tool call progress indicators, see [Monitoring and Debugging](#8.2).

For comprehensive understanding of the recovery system internals, context summary structure, and advanced recovery scenarios, see [Recovery Mode Deep Dive](#8.1).

**Sources:** [README.md:157-173](), [kimi-writer.py:232-389]()

---


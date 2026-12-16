<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 12 CLI Tools · fetched 2026-11-19 -->

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/distilations/math_finetunes.jsonl](examples/distilations/math_finetunes.jsonl)
- [examples/distilations/three_digit_mul.py](examples/distilations/three_digit_mul.py)
- [examples/distilations/three_digit_mul_dispatch.py](examples/distilations/three_digit_mul_dispatch.py)
- [instructor/cli/usage.py](instructor/cli/usage.py)
- [instructor/client.py](instructor/client.py)
- [instructor/distil.py](instructor/distil.py)
- [instructor/hooks.py](instructor/hooks.py)
- [instructor/validators.py](instructor/validators.py)
- [tests/llm/test_openai/test_hooks.py](tests/llm/test_openai/test_hooks.py)

</details>



The Instructor CLI provides command-line tools for monitoring OpenAI API usage and managing fine-tuning jobs. The primary CLI module is the usage tracker, which displays detailed cost and usage statistics from the OpenAI API.

The CLI system is built using the Typer framework and Rich library for formatted terminal output.

## Architecture Overview

The usage tracking CLI is implemented in [instructor/cli/usage.py:1-178]() as a standalone Typer application:

```mermaid
graph TB
    subgraph "CLI Entry Point"
        UsageApp["usage.py::app<br/>typer.Typer()"]
    end
    
    subgraph "Command Implementation"
        ListCommand["list() command<br/>@app.command()"]
    end
    
    subgraph "Core Functions"
        FetchUsage["fetch_usage(date)<br/>async HTTP call"]
        GetUsage["get_usage_for_past_n_days(n)<br/>parallel fetching"]
        CalculateCost["calculate_cost()<br/>model pricing"]
        GroupAndSum["group_and_sum_by_date_and_snapshot()<br/>aggregation"]
    end
    
    subgraph "External APIs"
        OpenAIAPI["api.openai.com/v1/usage<br/>Usage API endpoint"]
    end
    
    subgraph "Output"
        RichTable["rich.table.Table<br/>formatted display"]
        RichConsole["rich.console.Console"]
    end
    
    UsageApp --> ListCommand
    ListCommand --> GetUsage
    GetUsage --> FetchUsage
    FetchUsage --> OpenAIAPI
    ListCommand --> GroupAndSum
    GroupAndSum --> CalculateCost
    GroupAndSum --> RichTable
    RichTable --> RichConsole
```

Sources: [instructor/cli/usage.py:1-178]()

## Command Structure

The CLI implements a simple command structure for usage monitoring:

```mermaid
flowchart TD
    InstructorCLI["instructor usage"]
    InstructorCLI --> ListCmd["list<br/>instructor/cli/usage.py::list()"]
    
    ListCmd --> NOption["--n DAYS<br/>typer.Option(0)"]
    
    ListCmd --> AsyncFetch["asyncio.run()<br/>get_usage_for_past_n_days()"]
    AsyncFetch --> DisplayTable["group_and_sum_by_date_and_snapshot()<br/>console.print()"]
```

Sources: [instructor/cli/usage.py:167-173]()
</old_str>

<old_str>
## Usage Tracking Implementation

The usage tracking system in [instructor/cli/usage.py:1-178]() provides detailed cost analysis and usage monitoring for OpenAI API consumption.

### Data Fetching Architecture

The system uses asynchronous HTTP requests to fetch usage data from OpenAI's API:

```mermaid
graph TB
    subgraph "Async Data Pipeline"
        GetUsage["get_usage_for_past_n_days(n_days)"]
        GetUsage --> TaskList["List[Awaitable[dict]]"]
        TaskList --> DateLoop["for i in range(n_days)"]
        DateLoop --> CreateTask["fetch_usage(date)"]
        CreateTask --> TaskList
        TaskList --> GatherTasks["asyncio.gather(*tasks)"]
    end
    
    subgraph "HTTP Layer"
        FetchUsage["fetch_usage(date)"]
        FetchUsage --> SessionCreate["aiohttp.ClientSession()"]
        SessionCreate --> GetRequest["session.get(url, headers)"]
        GetRequest --> APIEndpoint["api.openai.com/v1/usage?date=YYYY-MM-DD"]
        APIEndpoint --> JSONResponse["await resp.json()"]
    end
    
    subgraph "Authentication"
        APIKey["OPENAI_API_KEY<br/>os.environ.get()"]
        Headers["Authorization: Bearer {api_key}"]
        APIKey --> Headers
        Headers --> GetRequest
    end
    
    GatherTasks --> AllData["all_data: list[dict]"]
```

Sources: [instructor/cli/usage.py:23-47]()

### Cost Calculation System

The cost calculator uses a comprehensive pricing table for different OpenAI models:

**Cost Calculation Flow**

```mermaid
graph TB
    subgraph "Cost Calculation"
        CalcCost["calculate_cost()<br/>instructor/cli/usage.py:103-116"]
        CalcCost --> GetCost["get_model_cost(snapshot_id)"]
        GetCost --> ModelCosts["MODEL_COSTS dict<br/>instructor/cli/usage.py:51-77"]
    end
    
    subgraph "Model Types"
        ModelCosts --> ChatModels["Chat Models<br/>{'prompt': float, 'completion': float}"]
        ModelCosts --> EmbedModels["Embedding Models<br/>float (single price)"]
    end
    
    subgraph "Price Calculation"
        ChatModels --> PromptCost["prompt_cost = cost['prompt'] * n_context_tokens"]
        ChatModels --> CompletionCost["completion_cost = cost['completion'] * n_generated_tokens"]
        PromptCost --> TotalCost["total_cost"]
        CompletionCost --> TotalCost
        
        EmbedModels --> EmbedCost["cost * (n_context_tokens + n_generated_tokens)"]
        EmbedCost --> TotalCost
    end
```

Sources: [instructor/cli/usage.py:51-116]()

### Pricing Table

The `MODEL_COSTS` dictionary contains per-token pricing for OpenAI models:

| Model Family | Prompt Price (per 1K tokens) | Completion Price (per 1K tokens) |
|--------------|----------------------------|--------------------------------|
| `gpt-4o` | $0.005 | $0.015 |
| `gpt-4-turbo` | $0.01 | $0.03 |
| `gpt-4` | $0.03 | $0.06 |
| `gpt-4-32k` | $0.06 | $0.12 |
| `gpt-3.5-turbo` | $0.0005 | $0.0015 |
| `gpt-3.5-turbo-16k` | $0.0030 | $0.0040 |
| `text-embedding-3-small` | $0.00002 | N/A (single price) |
| `text-embedding-3-large` | $0.00013 | N/A (single price) |
| `text-embedding-ada-002` | $0.00010 | N/A (single price) |

The `get_model_cost()` function also handles model name prefixes for version-specific pricing. For example, any model starting with `gpt-4o` will use the `gpt-4o` pricing.

Sources: [instructor/cli/usage.py:51-100]()

### Data Aggregation and Display

The aggregation system groups usage data by date and model, calculating totals and costs:

```mermaid
graph TB
    subgraph "Aggregation Pipeline"
        GroupFunc["group_and_sum_by_date_and_snapshot()<br/>instructor/cli/usage.py:119-164"]
        GroupFunc --> SummaryDict["defaultdict[date][snapshot_id]<br/>{'total_requests': 0,<br/>'total_tokens': 0,<br/>'total_cost': 0.0}"]
    end
    
    subgraph "Data Processing"
        UsageLoop["for usage in usage_data"]
        UsageLoop --> ExtractDate["date = datetime.fromtimestamp()<br/>.strftime('%Y-%m-%d')"]
        UsageLoop --> ExtractModel["snapshot_id = usage['snapshot_id']"]
        UsageLoop --> AccumRequests["summary[date][snapshot_id]['total_requests'] += n_requests"]
        UsageLoop --> AccumTokens["summary[date][snapshot_id]['total_tokens'] += n_generated_tokens"]
        UsageLoop --> CalcCost["cost = calculate_cost()"]
        CalcCost --> AccumCost["summary[date][snapshot_id]['total_cost'] += cost"]
    end
    
    subgraph "Table Generation"
        TableCreate["Table(title='Usage Summary')"]
        TableCreate --> AddColumns["add_column('Date')<br/>add_column('Model')<br/>add_column('Total Requests')<br/>add_column('Total Cost ($)')"]
        AddColumns --> SortDates["sorted(dates, reverse=True)"]
        SortDates --> SortModels["sorted(models, reverse=True)"]
        SortModels --> AddRows["table.add_row()"]
    end
    
    SummaryDict --> TableCreate
```

Sources: [instructor/cli/usage.py:119-164]()

### Command Usage

The `list` command is the primary entry point for usage tracking:

```bash
# Display current day usage
instructor usage list

# Display last 7 days of usage
instructor usage list --n 7

# Display last 30 days of usage
instructor usage list --n 30
```

The command implementation at [instructor/cli/usage.py:167-173]() is straightforward:

1. Parse the `--n` option (defaults to 0 for current day)
2. Call `asyncio.run(get_usage_for_past_n_days(n))` to fetch data
3. Call `group_and_sum_by_date_and_snapshot(all_data)` to aggregate and format
4. Print the Rich table using `console.print(table)`

### Output Format

The command outputs a formatted Rich table with the following columns:

| Column | Type | Description |
|--------|------|-------------|
| Date | `str` | Usage date in YYYY-MM-DD format (sorted descending) |
| Model | `str` | OpenAI model snapshot ID (sorted descending) |
| Total Requests | `int` | Number of API requests made |
| Total Cost ($) | `float` | Total cost in USD (formatted to 2 decimal places) |

Example output:
```
                 Usage Summary by Date, Snapshot, and Cost
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ Date       ┃ Model                     ┃ Total Requests ┃ Total Cost ($) ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ 2023-09-04 │ gpt-4-0613                │             44 │           0.68 │
│ 2023-09-04 │ gpt-3.5-turbo-16k-0613    │            195 │           0.84 │
└────────────┴───────────────────────────┴────────────────┴────────────────┘
```

Sources: [instructor/cli/usage.py:145-162]()
</old_str>
<new_str>
## Jobs Management

The instructor CLI also provides fine-tuning job management capabilities through `instructor jobs` commands. These commands interface with OpenAI's fine-tuning API for creating and monitoring training jobs. The jobs CLI is documented separately and provides functionality for job creation, monitoring, and cancellation.

## Jobs and Fine-tuning Management

The `instructor jobs` command group provides comprehensive fine-tuning job management through the `jobs.py` module. The system uses the OpenAI fine-tuning API with enhanced monitoring and status display capabilities.

### Command Implementation

Jobs management is implemented through four main functions:

| Function | Command | Purpose |
|----------|---------|---------|
| `watch()` | `list` | Monitor job status with live updates |
| `create_from_file()` | `create-from-file` | Upload and create job in one step |
| `create_from_id()` | `create-from-id` | Create job from existing file ID |
| `cancel()` | `cancel` | Cancel running fine-tuning job |

### Job Status Monitoring

The `watch()` function implements live monitoring using Rich library components:

```mermaid
graph TD
    WatchFunction["watch()"]
    WatchFunction --> GetJobs["get_jobs(limit)"]
    WatchFunction --> GenerateTable["generate_table()"]
    WatchFunction --> LiveUpdate["Rich Live() display"]
    
    GetJobs --> OpenAIJobs["client.fine_tuning.jobs.list()"]
    GenerateTable --> StatusEmojis["Status emoji mapping"]
    GenerateTable --> RichTable["Rich Table with columns"]
    
    StatusEmojis --> Running["⏳ running"]
    StatusEmojis --> Succeeded["✅ succeeded"]
    StatusEmojis --> Failed["❌ failed"]
    StatusEmojis --> Cancelled["🚫 cancelled"]
```

### Job Creation Workflow

The `create_from_file()` function implements a complete upload-and-train workflow:

1. File upload with `client.files.create()`
2. Status monitoring with `get_file_status()`
3. Job creation with `client.fine_tuning.jobs.create()`
4. Automatic monitoring transition to `watch()`

### Hyperparameter Configuration

Both creation functions support hyperparameter configuration through the `Hyperparameters` type:

```python
hyperparameters_dict: Hyperparameters = {}
if n_epochs is not None:
    hyperparameters_dict["n_epochs"] = n_epochs
if batch_size is not None:
    hyperparameters_dict["batch_size"] = batch_size
if learning_rate_multiplier is not None:
    hyperparameters_dict["learning_rate_multiplier"] = learning_rate_multiplier
```

Sources: [instructor/cli/jobs.py:83-243](), [instructor/cli/jobs.py:24-66](), [docs/cli/finetune.md:19-108]()

## Files Management

The `instructor files` command group provides comprehensive file management capabilities through the `files.py` module. The system interfaces with OpenAI's Files API for upload, download, deletion, and status monitoring operations.

### File Operations Implementation

File management is implemented through five main functions:

| Function | Command | OpenAI API Call |
|----------|---------|-----------------|
| `upload()` | `upload` | `client.files.create()` |
| `download()` | `download` | `client.files.download()` |
| `delete()` | `delete` | `client.files.delete()` |
| `status()` | `status` | `client.files.retrieve()` |
| `list()` | `list` | `client.files.list()` |

### File Status Monitoring

The `upload()` function implements automatic status monitoring:

```mermaid
graph TD
    UploadFunction["upload()"]
    UploadFunction --> CreateFile["client.files.create()"]
    UploadFunction --> MonitorStatus["Status monitoring loop"]
    
    CreateFile --> FileResponse["FileObject response"]
    FileResponse --> FileId["file_id extraction"]
    
    MonitorStatus --> GetFileStatus["get_file_status()"]
    GetFileStatus --> FileRetrieve["client.files.retrieve()"]
    FileRetrieve --> StatusCheck["status == 'processed'"]
    
    StatusCheck --> Success["Upload complete"]
    StatusCheck --> Wait["time.sleep(poll)"]
    Wait --> MonitorStatus
```

### File Table Generation

The `generate_file_table()` function creates formatted output using Rich components:

```python
def generate_file_table(files: list[openai.types.FileObject]) -> Table:
    table = Table(title="OpenAI Files")
    table.add_column("File ID", style="dim")
    table.add_column("Size (bytes)", justify="right")
    table.add_column("Creation Time")
    table.add_column("Filename")
    table.add_column("Purpose")
```

### File Purpose Types

The system supports different file purposes using `Literal` types:

- `"fine-tune"`: For fine-tuning training data
- `"assistants"`: For assistant file attachments

Sources: [instructor/cli/files.py:53-123](), [instructor/cli/files.py:19-38](), [instructor/cli/files.py:48-50]()

## Usage Tracking and Monitoring

The `instructor usage` command provides API usage monitoring capabilities for cost tracking and optimization. The system displays detailed usage statistics broken down by date, model, and cost metrics.

### Usage Display Format

The usage command outputs tabular data with the following structure:

| Column | Description |
|--------|-------------|
| Date | Usage date (YYYY-MM-DD format) |
| Snapshot ID | Model snapshot identifier |
| Total Requests | Number of API calls made |
| Total Cost ($) | Dollar amount spent |

### Usage Command Options

```bash
instructor usage list [--n DAYS]
```

The `--n` parameter controls the number of days of historical data to display:
- Default: Current day usage
- `--n 3`: Last 3 days of usage
- `--n 7`: Last week of usage

### Usage Data Examples

Example output showing multi-model usage:

```
                 Usage Summary by Date, Snapshot, and Cost
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ Date       ┃ Snapshot ID               ┃ Total Requests ┃ Total Cost ($) ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ 2023-09-04 │ gpt-4-0613                │             44 │           0.68 │
│ 2023-09-04 │ gpt-3.5-turbo-16k-0613    │            195 │           0.84 │
│ 2023-09-04 │ text-embedding-ada-002-v2 │            276 │           0.00 │
│ 2023-09-04 │ gpt-4-32k-0613            │            328 │          49.45 │
└────────────┴───────────────────────────┴────────────────┴────────────────┘
```

Sources: [docs/cli/usage.md:1-62](), [docs/cli/usage.md:29-49]()

## Batch Commands

The CLI tools support batch processing operations for handling large-scale fine-tuning and file management tasks. Batch operations are integrated into the existing command structure and provide enhanced efficiency for bulk operations.

### Batch File Operations

The files commands support batch operations through automated processing:

```mermaid
graph TD
    BatchUpload["Batch file upload"]
    BatchUpload --> FileLoop["Iterate through files"]
    FileLoop --> UploadFile["upload() for each file"]
    UploadFile --> MonitorStatus["Status monitoring"]
    MonitorStatus --> NextFile["Process next file"]
    NextFile --> FileLoop
    
    BatchMonitor["Batch status monitoring"]
    BatchMonitor --> StatusLoop["Check all file statuses"]
    StatusLoop --> GetFileStatus["get_file_status()"]
    GetFileStatus --> UpdateDisplay["Update table display"]
    UpdateDisplay --> StatusLoop
```

### Batch Job Management

The jobs command supports batch job operations:

```mermaid
graph TD
    BatchJobs["Batch job management"]
    BatchJobs --> JobCreation["Multiple job creation"]
    BatchJobs --> JobMonitoring["Concurrent job monitoring"]
    
    JobCreation --> CreateFromFile["create_from_file()"]
    JobCreation --> CreateFromId["create_from_id()"]
    
    JobMonitoring --> Watch["watch() with extended limit"]
    JobMonitoring --> GetJobs["get_jobs() with pagination"]
    Watch --> GenerateTable["generate_table() with all jobs"]
```

### Batch Processing Features

- **Concurrent file uploads**: Multiple files can be processed simultaneously
- **Bulk job creation**: Create multiple fine-tuning jobs from a batch of files
- **Aggregate monitoring**: Monitor multiple jobs and files in a single interface
- **Error handling**: Robust error handling for batch operations

Sources: [instructor/cli/jobs.py:74-100](), [instructor/cli/files.py:41-45]()

## Implementation Details

The CLI system implements a modular architecture using industry-standard libraries for command-line interface, formatting, and API integration:

### Core Dependencies

```mermaid
graph TD
    subgraph "Framework Stack"
        Typer["typer\nCLI framework"]
        Rich["rich\nTerminal formatting"]
        OpenAI["openai\nAPI client"]
        Time["time\nStatus polling"]
        Datetime["datetime\nTimestamp handling"]
    end
    
    subgraph "Module Implementation"
        JobsModule["jobs.py"]
        FilesModule["files.py"]
        Console["Console()"]
        Client["OpenAI()"]
    end
    
    subgraph "Key Classes"
        TyperApp["typer.Typer()"]
        RichTable["rich.table.Table"]
        RichLive["rich.live.Live"]
        RichConsole["rich.console.Console"]
    end
    
    Typer --> JobsModule
    Typer --> FilesModule
    Rich --> Console
    Rich --> RichTable
    Rich --> RichLive
    OpenAI --> Client
```

### CLI Application Structure

Each CLI module follows a consistent pattern:

```python
# Module initialization pattern
from openai import OpenAI
import typer
from rich.console import Console

client = OpenAI()
app = typer.Typer()
console = Console()
```

### Error Handling Integration

The CLI tools integrate with the instructor exception system:

| Exception Type | Usage in CLI |
|---------------|--------------|
| `InstructorError` | Base exception handling |
| `IncompleteOutputException` | Job completion errors |
| `ValidationError` | File validation failures |
| `ProviderError` | OpenAI API errors |

Sources: [instructor/cli/jobs.py:1-17](), [instructor/cli/files.py:1-16](), [instructor/exceptions.py:6-89]()

## Command Reference

### Jobs Commands

| Command | Function | Parameters | Options |
|---------|----------|------------|---------|
| `instructor jobs list` | `watch()` | `limit`, `poll`, `screen` | Monitor job status with live updates |
| `instructor jobs create-from-file` | `create_from_file()` | `file`, `model`, `poll` | `--n-epochs`, `--batch-size`, `--learning-rate-multiplier`, `--validation-file`, `--model-suffix` |
| `instructor jobs create-from-id` | `create_from_id()` | `id`, `model` | `--n-epochs`, `--batch-size`, `--learning-rate-multiplier`, `--validation-file-id` |
| `instructor jobs cancel` | `cancel()` | `id` | Cancel running fine-tuning job |

### Files Commands

| Command | Function | Parameters | Options |
|---------|----------|------------|---------|
| `instructor files upload` | `upload()` | `filepath` | `--purpose`, `--poll` |
| `instructor files download` | `download()` | `file_id`, `output` | Download to specified path |
| `instructor files delete` | `delete()` | `file_id` | Permanent file deletion |
| `instructor files status` | `status()` | `file_id` | Monitor file processing status |
| `instructor files list` | `list()` | None | Display all files in table format |

### Usage Commands

| Command | Function | Parameters | Options |
|---------|----------|------------|---------|
| `instructor usage list` | Usage monitoring | None | `--n` (number of days) |

Sources: [instructor/cli/jobs.py:83-243](), [instructor/cli/files.py:53-123](), [docs/cli/usage.md:29-35]()

## Error Handling

The CLI tools implement comprehensive error handling across all operations:

### Exception Handling Patterns

```mermaid
graph TD
    CLIOperation["CLI Operation"]
    CLIOperation --> TryBlock["try-except block"]
    TryBlock --> OpenAIError["OpenAI API errors"]
    TryBlock --> FileError["File system errors"]
    TryBlock --> ValidationError["Validation errors"]
    
    OpenAIError --> APIException["API authentication/rate limits"]
    FileError --> FileNotFound["File not found"]
    FileError --> PermissionError["Permission denied"]
    ValidationError --> DataValidation["Invalid data format"]
    
    APIException --> ConsoleLog["console.log() error message"]
    FileNotFound --> ConsoleLog
    PermissionError --> ConsoleLog
    DataValidation --> ConsoleLog
```

### Error Types and Handling

| Error Category | Implementation | Example |
|---------------|---------------|---------|
| **Job Cancellation** | `cancel()` function | `console.log(f"[bold red]Error cancelling job {id}: {e}")` |
| **File Deletion** | `delete()` function | `console.log(f"[bold red]Error deleting file {file_id}: {e}")` |
| **Upload Failures** | Status monitoring loop | Continuous polling until `status == "processed"` |
| **API Authentication** | OpenAI SDK propagation | Automatic error propagation from `OpenAI()` client |

### Rich Console Integration

Error messages use Rich formatting for enhanced readability:

```python
# Error message formatting pattern
console.log(f"[bold red]Error message: {error_details}")
```

Sources: [instructor/cli/jobs.py:235-241](), [instructor/cli/files.py:94-100](), [instructor/exceptions.py:6-89]()

## Extending the CLI

The CLI is designed to be a light wrapper around the OpenAI API. As noted in the documentation, it's not meant to be a complete implementation of all API features. Contributors are encouraged to add functionality by implementing additional commands or enhancing existing ones.

To contribute to the CLI tools, follow these general steps:

1. Identify a missing feature or improvement
2. Implement using the Typer framework
3. Add proper documentation
4. Submit a pull request to the repository

Sources: [docs/cli/finetune.md:151-153](), [docs/cli/usage.md:59-61]()

---


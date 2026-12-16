<!-- source: DeepWiki mcp.deepwiki.com · repo CERT-Polska/drakvuf-sandbox · page 4 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.rst](docs/index.rst)
- [docs/regression_testing.rst](docs/regression_testing.rst)
- [docs/sandbox_development.rst](docs/sandbox_development.rst)
- [docs/usage/integration.rst](docs/usage/integration.rst)
- [docs/usage/upgrading.rst](docs/usage/upgrading.rst)
- [drakrun/analyzer/postprocessing/indexer.py](drakrun/analyzer/postprocessing/indexer.py)
- [drakrun/analyzer/postprocessing/plugins/__init__.py](drakrun/analyzer/postprocessing/plugins/__init__.py)
- [drakrun/analyzer/postprocessing/plugins/build_process_tree.py](drakrun/analyzer/postprocessing/plugins/build_process_tree.py)
- [drakrun/analyzer/postprocessing/plugins/index_logs.py](drakrun/analyzer/postprocessing/plugins/index_logs.py)
- [drakrun/analyzer/postprocessing/process_tree.py](drakrun/analyzer/postprocessing/process_tree.py)
- [drakrun/web/analysis.py](drakrun/web/analysis.py)
- [drakrun/web/app.py](drakrun/web/app.py)

</details>



This guide provides instructions for using DRAKVUF Sandbox as an end user to analyze malware samples. It covers how to submit samples, interpret the results, and use both the web interface and API. For installation and setup instructions, see [Installation and Setup](#3), and for details on configuring the system, refer to [Configuration](#3.1).

## Submitting Samples

DRAKVUF Sandbox provides two primary methods for submitting samples for analysis: via the web interface or through the REST API.

### Using the Web Interface

The web interface provides a straightforward way to submit samples for analysis:

1. Open your browser and navigate to the DRAKVUF Sandbox web interface.
2. Click on the "Upload Sample" button.
3. Select the file you want to analyze from your local system.
4. Optionally, you can provide:
   - A specific filename to use during analysis
   - A custom timeout value (in seconds)
   - A start command to execute the sample
   - Specific DRAKVUF plugins to enable
5. Click "Submit" to start the analysis.

```mermaid
sequenceDiagram
    participant "User" as user
    participant "Web UI" as web
    participant "API Server" as api
    participant "Analysis Worker" as worker
    
    user ->> web: Upload file
    web ->> api: POST /upload
    api ->> worker: Enqueue analysis task
    api -->> web: Return task_uid
    web -->> user: Display analysis status
    
    Note over worker: Analysis running
    
    user ->> web: Check analysis status
    web ->> api: GET /status/task_uid
    api -->> web: Return analysis status
    web -->> user: Display updated status
    
    Note over worker: Analysis complete
    
    user ->> web: View analysis results
    web ->> api: Multiple requests for data
    api -->> web: Return analysis artifacts
    web -->> user: Display analysis results
```

Sources: [drakrun/web/app.py:52-107](), [docs/index.rst:5-9]()

### Using the REST API

For automated submission or integration with other tools, you can use the REST API directly:

```
POST /upload
```

The endpoint accepts a multipart form with the following parameters:
- `file`: The sample file to analyze (required)
- `timeout`: Maximum analysis time in seconds (optional)
- `file_name`: Filename to use during analysis (optional)
- `start_command`: Command to execute the sample (optional)
- `plugins`: JSON array of DRAKVUF plugins to enable (optional)

The API returns a JSON object with the task identifier that can be used to track the analysis:

```json
{
  "task_uid": "f6b3ab0e-ceb6-4bde-8567-5e4e69c7f9c9"
}
```

Sources: [drakrun/web/app.py:52-107]()

## Tracking Analysis Progress

After submitting a sample, you can track its progress using the task identifier.

### Via Web Interface

The web interface automatically tracks the progress of your submissions. You can:

1. View the list of all submitted analyses
2. See the current status of each analysis (queued, running, completed, or failed)
3. Access detailed results once the analysis is completed

### Via REST API

To check the status of an analysis programmatically:

```
GET /status/<task_uid>
```

The response includes:
- Analysis status (queued, started, finished, failed)
- File information
- Analysis options
- Timestamps for when the analysis started and finished

Example response:

```json
{
  "id": "f6b3ab0e-ceb6-4bde-8567-5e4e69c7f9c9",
  "status": "finished",
  "substatus": null,
  "file": {
    "name": "suspicious_file.exe",
    "type": "PE32 executable for MS Windows",
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  },
  "options": {
    "timeout": 300
  },
  "vm_id": 1,
  "time_started": "2023-08-01T12:34:56.789123",
  "time_finished": "2023-08-01T12:39:56.789123"
}
```

Sources: [drakrun/web/app.py:133-141]()

## Retrieving Analysis Results

DRAKVUF Sandbox provides rich analysis results that include behavioral data, logs, memory dumps, and more.

### Analysis Results Overview

```mermaid
graph TD
    subgraph "Analysis Results"
        metad["Metadata"]
        logs["Logs"]
        process["Process Tree"]
        dumps["Memory Dumps"]
        pcap["Network Traffic"]
        graph["Process Graph"]
    end
    
    analysis["Analysis ID"] --> metad
    analysis --> logs
    analysis --> process
    analysis --> dumps
    analysis --> pcap
    analysis --> graph
    
    subgraph "Log Types"
        procmon["Process Monitor"]
        filetracer["File Operations"]
        syscall["System Calls"]
        regmon["Registry Operations"]
        apimon["API Calls"]
        tlsmon["TLS Communications"]
    end
    
    logs --> procmon
    logs --> filetracer
    logs --> syscall
    logs --> regmon
    logs --> apimon
    logs --> tlsmon
```

Sources: [drakrun/web/analysis.py:1-73](), [drakrun/analyzer/postprocessing/plugins/__init__.py:1-41]()

### Via Web Interface

The web interface presents analysis results in an organized manner:

1. **Metadata** - Basic information about the sample and analysis
2. **Process Tree** - Hierarchical view of processes created during analysis
3. **Logs** - Detailed logs from different DRAKVUF plugins
4. **Network Traffic** - PCAP files and TLS session keys
5. **Memory Dumps** - Extracted memory dumps
6. **Behavioral Graph** - Visual representation of process relationships

### Via REST API

#### Metadata

```
GET /metadata/<task_uid>
```

Returns basic information about the analysis, including sample properties and timestamps.

#### Process Tree

```
GET /processed/<task_uid>/process_tree
```

Returns the process hierarchy observed during analysis.

#### Logs

```
GET /logs/<task_uid>/<log_type>
```

Returns logs from a specific DRAKVUF plugin. Available log types include:
- `procmon` - Process monitoring
- `filetracer` - File operations
- `regmon` - Registry operations
- `apimon` - API calls
- `tlsmon` - TLS communications

For filtered logs based on process ID or other criteria:

```
GET /logs/<task_uid>/<log_type>/process/<seqid>?filter=<value>
```

#### Memory Dumps

```
GET /dumps/<task_uid>
```

Returns a ZIP archive containing memory dumps from the analysis.

#### Network Traffic

```
GET /pcap_dump/<task_uid>
```

Returns a ZIP archive containing the PCAP file and TLS session keys for Wireshark analysis.

#### Process Graph

```
GET /graph/<task_uid>
```

Returns a DOT graph file representing process relationships.

Sources: [drakrun/web/app.py:144-237](), [drakrun/web/analysis.py:13-66]()

## Understanding Analysis Results

### Process Tree

The process tree provides a hierarchical view of all processes created during the analysis. It includes:

- Sequential ID (used for correlation in logs)
- Process ID (PID)
- Process name
- Command line arguments
- Parent-child relationships
- Timestamps for creation and termination

Example structure:

```json
[
  {
    "seqid": 0,
    "pid": 4,
    "procname": "System",
    "args": [],
    "ts_from": 0.0,
    "ts_to": null,
    "evtid_from": 0,
    "evtid_to": null,
    "children": [
      {
        "seqid": 1,
        "pid": 324,
        "procname": "C:\\Windows\\System32\\svchost.exe",
        "args": ["svchost.exe", "-k", "LocalService"],
        "ts_from": 1598123456.789,
        "ts_to": null,
        "evtid_from": 123,
        "evtid_to": null,
        "children": []
      }
    ]
  }
]
```

Sources: [drakrun/analyzer/postprocessing/process_tree.py:1-237](), [drakrun/analyzer/postprocessing/plugins/build_process_tree.py:1-18]()

### Logs

DRAKVUF logs provide detailed information about the sample's behavior. Each plugin focuses on a specific aspect:

- **procmon** - Process creation and termination
- **filetracer** - File system operations
- **regmon** - Registry operations
- **apimon** - Windows API calls
- **syscall** - System calls
- **tlsmon** - TLS communications

The logs are indexed to allow efficient filtering based on process ID or specific operations. The indexing system maps log entries to the corresponding processes in the process tree.

Sources: [drakrun/analyzer/postprocessing/indexer.py:1-95](), [drakrun/analyzer/postprocessing/plugins/index_logs.py:1-32]()

### Network Traffic

Network traffic captured during analysis is provided in two forms:

1. **PCAP File** - Standard packet capture file that can be opened with Wireshark or similar tools
2. **TLS Session Keys** - If TLS communications were detected, session keys are provided to allow decryption in Wireshark

Sources: [drakrun/web/app.py:187-204]()

### Memory Dumps

Memory dumps represent the extracted memory of processes during analysis. These can be useful for:

- Extracting unpacked malware
- Identifying encrypted payloads
- Finding configuration data
- Performing further static analysis

Sources: [drakrun/web/app.py:207-213]()

### Behavioral Graph

The behavioral graph (in DOT format) provides a visual representation of the relationships between processes, files, registry keys, and network connections observed during analysis. This can be visualized using tools like Graphviz.

Sources: [drakrun/web/app.py:222-228]()

## Advanced Usage

### Filtering Logs by Process

To focus on specific processes in the logs, you can use the process filtering capability:

```
GET /logs/<task_uid>/<log_type>/process/<seqid>?filter=<method>
```

Where:
- `<seqid>` is the sequential ID of the process from the process tree
- `<method>` is the specific operation type to filter by (e.g., "NtCreateFile", "NtWriteFile")

Multiple filters can be applied by including the filter parameter multiple times:

```
GET /logs/<task_uid>/<log_type>/process/<seqid>?filter=NtCreateFile&filter=NtWriteFile
```

Sources: [drakrun/web/app.py:162-184]()

### Integration with Other Tools

DRAKVUF Sandbox can be integrated with other security tools and workflows. For details on integrating with the Karton analysis pipeline or building custom integrations, see [Karton Integration](#4.3).

Sources: [docs/usage/integration.rst:1-82]()

## API Reference Overview

```mermaid
graph LR
    subgraph "Sample Submission"
        upload["/upload"]
    end
    
    subgraph "Analysis Management"
        list["/list"]
        status["/status/{task_uid}"]
    end
    
    subgraph "Results Retrieval"
        metadata["/metadata/{task_uid}"]
        processed["/processed/{task_uid}/{which}"]
        logs["/logs/{task_uid}/{log_type}"]
        process_logs["/logs/{task_uid}/{log_type}/process/{seqid}"]
        pcap["/pcap_dump/{task_uid}"]
        dumps["/dumps/{task_uid}"]
        graph["/graph/{task_uid}"]
    end
    
    user["User/System"] --> upload
    user --> list
    user --> status
    user --> metadata
    user --> processed
    user --> logs
    user --> process_logs
    user --> pcap
    user --> dumps
    user --> graph
```

For a complete API reference, including request parameters, response formats, and example usage, see [API Reference](#4.2).

Sources: [drakrun/web/app.py:1-248]()

## Troubleshooting

### Common Issues

1. **Analysis Status Stuck at "Running"**
   - This could indicate that the analysis VM has crashed or is unresponsive
   - Check system logs for errors
   - Restart the drakrun service if necessary

2. **Missing Results**
   - Some results may not be present if the corresponding plugin was not enabled
   - Verify that the required plugins were enabled during submission

3. **Empty or Incomplete Logs**
   - Some malware may employ anti-analysis techniques
   - Try adjusting the timeout or enabling additional plugins

For more detailed troubleshooting information, see [Troubleshooting](#3).

Sources: [docs/usage/troubleshooting.rst]() (referenced in [docs/index.rst:19]())

---


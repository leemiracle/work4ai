<!-- source: DeepWiki mcp.deepwiki.com · repo Datalux/Osintgram · page 6 Output System · fetched 2026-11-19 -->

# Output System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [output/dont_delete_this_folder.txt](output/dont_delete_this_folder.txt)
- [src/Osintgram.py](src/Osintgram.py)

</details>



## Overview

The Output System in Osintgram manages how data is presented to users and saved to storage. It handles console display, text file creation, JSON data exports, and media downloads from Instagram. This component is responsible for transforming the raw data retrieved from Instagram into readable, shareable formats.

For information about the Osintgram core functionality, see [Osintgram Class](#4.1).

Sources: [src/Osintgram.py:31-35](), [main.py:23-27]()

## Architecture

The Output System is integrated into the Osintgram class and interacts with multiple commands to produce various types of output.

### Output System Architecture Diagram

```mermaid
flowchart TD
    Command["Command Execution"]
    DataCollection["Data Collection"]
    OutputSystem["Output System"]
    
    Command --> DataCollection
    DataCollection --> OutputSystem
    
    subgraph "Output Types"
        ConsoleOutput["Console Output"]
        FileOutput["Text File Output"]
        JsonOutput["JSON Export"]
        MediaOutput["Media Downloads"]
    end
    
    OutputSystem --> ConsoleOutput
    OutputSystem --> FileOutput
    OutputSystem --> JsonOutput
    OutputSystem --> MediaOutput
    
    OutputConfig["Output Configuration
    - writeFile: boolean
    - jsonDump: boolean
    - output_dir: string"] --> OutputSystem
```

Sources: [src/Osintgram.py:31-35](), [src/Osintgram.py:1074-1096]()

### Data Flow Diagram

```mermaid
flowchart TD
    CommandInvocation["Command Invocation
    From main.py"] --> OsintgramMethod["Osintgram Method
    (e.g., get_followers)"]
    
    OsintgramMethod --> InstagramAPI["Instagram API Request"]
    InstagramAPI --> RawData["Raw Data Response"]
    RawData --> Formatting["Data Formatting
    (e.g., PrettyTable)"]
    
    Formatting --> OutputDecision["Output Decision"]
    
    OutputDecision -->|"Always"| Console["Console Output
    (via printcolors)"]
    
    OutputDecision -->|"if writeFile=True"| TextFile["Text File
    output/target_command.txt"]
    
    OutputDecision -->|"if jsonDump=True"| JsonFile["JSON File
    output/target_command.json"]
    
    OutputDecision -->|"if media command"| MediaFile["Media File
    output/target_*.jpg/.mp4"]
```

Sources: [src/Osintgram.py:38-49](), [src/Osintgram.py:165-175](), [src/Osintgram.py:306-312]()

## Output Configuration

Osintgram provides two main configuration options for the output system:

1. **File Output** - Controls whether command results are saved as text files
2. **JSON Export** - Controls whether data is exported in JSON format

These options can be toggled through commands or command-line arguments:

| Setting | Command | CLI Flag | Description |
|---------|---------|----------|-------------|
| File Output | `FILE=y` / `FILE=n` | `-f` / `--file` | Save output to text files |
| JSON Export | `JSON=y` / `JSON=n` | `-j` / `--json` | Export data as JSON files |
| Output Directory | N/A | `-o` / `--output` | Specify custom output directory |

Sources: [main.py:23-27](), [main.py:113-116](), [main.py:187-194](), [src/Osintgram.py:1074-1096]()

## Output Types

### Console Output

All command results are displayed in the console by default. Osintgram uses:

- **Colored output** via `printcolors.py` for emphasis and readability
- **Tabular data** via `PrettyTable` for structured information
- **Progress indicators** for long-running commands

Example of console output formatting:

```mermaid
flowchart LR
    Data["Raw Data"] --> Format["Format<br>(PrettyTable)"]
    Format --> ColorHandler["printcolors.py"]
    ColorHandler --> Terminal["Terminal Display"]
```

Sources: [src/Osintgram.py:141-146](), [src/Osintgram.py:93-106](), [src/Osintgram.py:702-713]()

### Text File Output

When file output is enabled (`writeFile = True`), command results are saved to text files in the output directory. The naming convention follows `output_dir/target_username/command_name.txt`.

The file content mirrors what is displayed in the console, including formatted tables from PrettyTable.

#### Text File Output Example

```
# Example file path: output/instagram_user/followers.txt

+----------+------------+------------+
| ID       | Username   | Full Name  |
+----------+------------+------------+
| 12345678 | user1      | User One   |
| 23456789 | user2      | User Two   |
+----------+------------+------------+
```

Sources: [src/Osintgram.py:165-169](), [src/Osintgram.py:366-370](), [src/Osintgram.py:432-435]()

### JSON Export

When JSON export is enabled (`jsonDump = True`), structured data is saved in JSON format. This provides a machine-readable format for further analysis or integration with other tools.

#### JSON Export Example

```json
{
  "followers": [
    {
      "id": "12345678",
      "username": "user1",
      "full_name": "User One"
    },
    {
      "id": "23456789",
      "username": "user2",
      "full_name": "User Two"
    }
  ]
}
```

Sources: [src/Osintgram.py:172-175](), [src/Osintgram.py:372-376](), [src/Osintgram.py:437-441]()

### Media Downloads

For commands that retrieve media (`photos`, `propic`, `stories`), the output system downloads and saves files to the output directory. Media files include:

- Profile pictures (`.jpg`)
- User photos (`.jpg`)
- Stories (`.jpg` or `.mp4`)

The file naming convention typically follows: `output_dir/target_username_[media_id].extension`

Sources: [src/Osintgram.py:847-916](), [src/Osintgram.py:917-945](), [src/Osintgram.py:946-973]()

## Output Directory Structure

```mermaid
flowchart TD
    OutputRoot["output/"] --> TargetDir["target_username/"]
    
    TargetDir --> TextFiles["Text Files
    - target_followers.txt
    - target_info.txt
    - etc."]
    
    TargetDir --> JsonFiles["JSON Files
    - target_followers.json
    - target_info.json
    - etc."]
    
    TargetDir --> MediaFiles["Media Files
    - target_propic.jpg
    - target_12345.jpg
    - target_67890.mp4
    - etc."]
```

Sources: [src/Osintgram.py:60-63]()

## Implementation Details

### Output Directory Initialization

The output directory is initialized during the creation of an Osintgram instance and when setting a target:

```python
# In __init__
self.output_dir = output_dir or self.output_dir

# In setTarget
self.output_dir = self.output_dir + "/" + str(self.target)
Path(self.output_dir).mkdir(parents=True, exist_ok=True)
```

This ensures that each target has its own subdirectory for output files.

Sources: [src/Osintgram.py:38-39](), [src/Osintgram.py:62-63]()

### Writing to Files

Osintgram uses a consistent pattern for writing to text files:

```python
if self.writeFile:
    file_name = self.output_dir + "/" + self.target + "_command.txt"
    file = open(file_name, "w")
    file.write(str(output_data))
    file.close()
```

This pattern appears in almost all command methods that produce output.

Sources: [src/Osintgram.py:165-169](), [src/Osintgram.py:215-232](), [src/Osintgram.py:254-258]()

### JSON Export Pattern

Similarly, JSON exports follow a consistent pattern:

```python
if self.jsonDump:
    json_data['key'] = data_list
    json_file_name = self.output_dir + "/" + self.target + "_command.json"
    with open(json_file_name, 'w') as f:
        json.dump(json_data, f)
```

Each command that supports JSON export structures its data before serialization.

Sources: [src/Osintgram.py:172-175](), [src/Osintgram.py:226-229](), [src/Osintgram.py:261-267]()

### Media Download Implementation

Media downloads use `urllib.request.urlretrieve()` to fetch files from Instagram:

```python
url = item["image_versions2"]["candidates"][0]["url"]
photo_id = item["id"]
end = self.output_dir + "/" + self.target + "_" + photo_id + ".jpg"
urllib.request.urlretrieve(url, end)
```

Different media types (profile pictures, photos, stories) have specialized download handling.

Sources: [src/Osintgram.py:887-890](), [src/Osintgram.py:932-935](), [src/Osintgram.py:961-968]()

## Console Output Formatting

The output system uses different formatting techniques for different types of data:

| Data Type | Formatting Method | Example Commands |
|-----------|-------------------|------------------|
| User Info | Colored text | `info` |
| Lists | PrettyTable | `followers`, `followings` |
| Statistics | Colored counters | `likes`, `comments` |
| Progress | Inline counters | `photos`, `captions` |

The `printcolors.py` module provides color-coded output for different types of information:

```python
pc.printout("[ID] ", pc.GREEN)
pc.printout(str(data['pk']) + '\n')
```

Sources: [src/Osintgram.py:517-520](), [src/Osintgram.py:702-713](), [src/Osintgram.py:620-621]()

## Integration with Command System

```mermaid
flowchart LR
    Command["Command Input
    main.py"] --> CommandDispatcher["Command Dispatcher
    commands dictionary"]
    
    CommandDispatcher --> OsintgramMethod["Osintgram Method
    (e.g., get_followers)"]
    
    OsintgramMethod --> DataProcessing["Data Processing"]
    
    DataProcessing --> OutputSystem["Output System"]
    
    OutputSystem --> Console["Console Output"]
    OutputSystem --> Files["File Output"]
    OutputSystem --> JSON["JSON Export"]
    OutputSystem --> Media["Media Download"]
    
    OutputFlags["Output Flags
    writeFile, jsonDump"] --> OutputSystem
```

Sources: [main.py:125-153](), [main.py:185-194]()

## Usage Examples

### Enabling File Output

To enable saving results to text files:

```
FILE=y
```

This sets the `writeFile` flag to `True` in the Osintgram class.

### Enabling JSON Export

To enable exporting data as JSON:

```
JSON=y
```

This sets the `jsonDump` flag to `True` in the Osintgram class.

### Command Line Arguments

When running Osintgram, you can specify output options via command-line arguments:

```
python3 main.py username -f -j -o custom_output_dir
```

This enables both file output and JSON export, with a custom output directory.

Sources: [main.py:23-27](), [main.py:113-116](), [main.py:187-194]()

---


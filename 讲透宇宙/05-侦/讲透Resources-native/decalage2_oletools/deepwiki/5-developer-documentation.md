<!-- source: DeepWiki mcp.deepwiki.com · repo decalage2/oletools · page 5 Developer Documentation · fetched 2026-11-16 -->

# Developer Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [oletools/doc/Contribute.html](oletools/doc/Contribute.html)
- [oletools/doc/Contribute.md](oletools/doc/Contribute.md)
- [oletools/doc/olebrowse.html](oletools/doc/olebrowse.html)
- [oletools/doc/olemeta.html](oletools/doc/olemeta.html)
- [oletools/doc/rtfobj.html](oletools/doc/rtfobj.html)
- [tests/__init__.py](tests/__init__.py)
- [tests/rtfobj/__init__.py](tests/rtfobj/__init__.py)
- [tests/rtfobj/test_issue_185.py](tests/rtfobj/test_issue_185.py)
- [tests/test-data/rtfobj/issue_185.rtf.zip](tests/test-data/rtfobj/issue_185.rtf.zip)
- [tests/test_utils/testdata_reader.py](tests/test_utils/testdata_reader.py)

</details>



This document provides essential resources for developers working with the python-oletools codebase. It covers the testing framework, API integration patterns, and development workflow. This documentation is intended for those who want to contribute to the oletools project or integrate the tools into their own applications.

For information about using individual tools as end-users, please refer to the [Overview](#1) page and the documentation for specific tools.

## Development Environment Setup

### Prerequisites

To develop with oletools, you need:

- Python (2.7, 3.5-3.8, PyPy, or PyPy3 as indicated in the Travis configuration)
- Git for version control
- Pip for package management

### Setting Up for Development

1. Clone the repository:
   ```bash
   git clone https://github.com/decalage2/oletools.git
   cd oletools
   ```

2. Install in development mode:
   ```bash
   pip install -e .
   ```

3. Run the tests to verify your setup:
   ```bash
   python setup.py test
   ```

**Development Workflow Diagram**

```mermaid
flowchart TD
    subgraph "Development Workflow"
        Clone["Clone Repository"] --> DevInstall["Install in Development Mode"]
        DevInstall --> RunTests["Run Tests"]
        RunTests --> WritingCode["Write Code/Tests"]
        WritingCode --> VerifyTests["Verify with Tests"]
        VerifyTests --> CreatePR["Create Pull Request"]
    end
    
    subgraph "Continuous Integration"
        CreatePR --> TravisCI["Travis CI"]
        TravisCI --> TestsPassing{"Tests Passing?"}
        TestsPassing -->|Yes| MergePR["Merge PR"]
        TestsPassing -->|No| FixIssues["Fix Issues"]
        FixIssues --> VerifyTests
    end
```

Sources: [.travis.yml:1-21](), [oletools/doc/Contribute.md:1-16]()

## Testing Framework

The oletools project uses a custom testing framework, with special handling for potentially malicious test samples. Because some test files could trigger antivirus alerts, they are stored in encrypted zip files within the repository.

### Test Data Handling

The core of the testing utility is the `testdata_reader` module, which provides functions to safely access test files:

- `read(relative_path)`: Reads contents of an unencrypted test file
- `read_encrypted(relative_path, filename=None)`: Reads contents from an encrypted zip file
- `get_path_from_root(relative_path)`: Converts a path relative to test data directory to an absolute path
- `decrypt_sample(relpath)`: Context manager that temporarily decrypts a sample for testing

**Testing Framework Flow**

```mermaid
flowchart TD
    subgraph "Test Execution Flow"
        Test["Test Case"] --> FileNeeded["Test Needs Sample File"]
        FileNeeded --> IsEncrypted{"Is file encrypted (.zip)?"}
        IsEncrypted -->|Yes| DecryptSample["decrypt_sample(relpath)"]
        IsEncrypted -->|No| ReadFile["read(relative_path)"]
        DecryptSample --> TempFile["Temporary Decrypted File"]
        TempFile --> RunTest["Run Test on File"]
        ReadFile --> RunTest
        RunTest --> Assertions["Test Assertions"]
        Assertions --> Cleanup["Clean Up Temporary Files"]
    end
```

Sources: [tests/test_utils/testdata_reader.py:1-129]()

### Test File Example

Here's an example of how a test case uses the `testdata_reader`:

```python
# Example from tests/rtfobj/test_issue_185.py
def test_skip_space_after_bin_control_word(self):
    data = testdata_reader.read_encrypted(join('rtfobj', 'issue_185.rtf.zip'))
    rtfp = rtfobj.RtfObjParser(data)
    rtfp.parse()
    objects = rtfp.objects
    self.assertTrue(len(objects) == 1)
```

Sources: [tests/rtfobj/test_issue_185.py:1-18]()

### Test Data Organization

The test data is organized by tool, with potentially malicious samples encrypted in zip files with password 'infected-test' (defined in `testdata_reader.py`).

```mermaid
flowchart TD
    subgraph "Test Data Structure"
        TestData["tests/test-data/"] --> ToolDirs["Tool-specific directories"]
        ToolDirs --> OleVBA["olevba/"]
        ToolDirs --> RTFObj["rtfobj/"]
        ToolDirs --> MSODDE["msodde/"]
        ToolDirs --> Others["..."]
    end
    
    subgraph "File Types"
        OleVBA --> VBASamples["VBA Macro Samples"]
        OleVBA --> EncryptedVBA["Encrypted Samples (.zip)"]
        RTFObj --> RTFSamples["RTF Samples"]
        RTFObj --> EncryptedRTF["Encrypted RTF (.rtf.zip)"]
        RTFObj --> Issue185["issue_185.rtf.zip"]
    end
```

Sources: [tests/test-data/rtfobj/issue_185.rtf.zip:1-5](), [tests/test_utils/testdata_reader.py:16-17]()

## API Architecture

The oletools package provides a comprehensive API for analyzing various types of Office files. Each tool in the suite is designed as a standalone module that can be imported and used programmatically.

### Core API Components

```mermaid
flowchart TD
    subgraph "API Components"
        App["Application"] --> OletoolsAPI["oletools API"]
        
        OletoolsAPI --> CoreTools["Core Analysis Tools"]
        CoreTools --> OleVBA["olevba.VBA_Parser"]
        CoreTools --> OleID["oleid.OleID"]
        CoreTools --> MRaptor["mraptor.MacroRaptor"]
        CoreTools --> MSODDE["msodde.process_file"]
        CoreTools --> OleObj["oleobj.find_ole_objects"]
        CoreTools --> RTFObj["rtfobj.RtfObjParser"]
        
        OletoolsAPI --> UtilityModules["Utility Modules"]
        UtilityModules --> FTGuess["ftguess.fileheader"]
        UtilityModules --> CLSIDLookup["common.clsid.lookup"]
        UtilityModules --> LogHelper["log_helper"]
    end
    
    subgraph "Analysis Results"
        OleVBA --> VBAMacros["VBA Macros and Analysis"]
        OleID --> SecurityIndicators["Security Indicators"]
        MRaptor --> MaliciousCode["Malicious Code Detection"]
        MSODDE --> DDELinks["DDE Links"]
        OleObj --> EmbeddedObjects["Embedded Objects"]
        RTFObj --> RTFObjects["RTF Objects"]
    end
```

### Core Tools API

#### olevba

The main class is `VBA_Parser`, which provides methods to extract and analyze VBA macros from Office files:

```python
from oletools import olevba

vba_parser = olevba.VBA_Parser('filename.doc')
if vba_parser.detect_vba_macros():
    # Analyze the macros
    results = vba_parser.analyze_macros()
    for kw_type, keyword, description in results:
        print(f'{kw_type}: {keyword} - {description}')
vba_parser.close()
```

#### oleid

The `OleID` class identifies security indicators in Office files:

```python
from oletools import oleid

oid = oleid.OleID('filename.doc')
indicators = oid.check()
for i in indicators:
    print(f'{i.name}: {i.value} - {i.description}')
```

#### rtfobj

The `RtfObjParser` class parses RTF files and extracts embedded objects:

```python
from oletools import rtfobj

with open('filename.rtf', 'rb') as f:
    data = f.read()
rtf_parser = rtfobj.RtfObjParser(data)
rtf_parser.parse()
for obj in rtf_parser.objects:
    print(f"Object at index {obj.start}: {obj.format}, class {obj.class_name}")
```

## Integration Patterns

When integrating oletools into your applications, there are several common patterns to consider:

### 1. Command Line Integration

You can call oletools command-line tools from your application:

```python
import subprocess

def scan_file_with_olevba(filename):
    try:
        result = subprocess.run(['olevba', filename], 
                               capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Error: {e.stderr}"
```

### 2. Direct API Integration

Import and use the oletools modules directly:

```python
from oletools import olevba, mraptor

def scan_for_malicious_macros(filename):
    results = {'macros': False, 'suspicious': False, 'details': []}
    
    try:
        vba_parser = olevba.VBA_Parser(filename)
        if vba_parser.detect_vba_macros():
            results['macros'] = True
            # Use MacroRaptor to check if macros are suspicious
            m = mraptor.MacroRaptor(filename)
            m.scan()
            results['suspicious'] = m.suspicious
            results['details'] = list(vba_parser.analyze_macros())
        vba_parser.close()
    except Exception as e:
        results['error'] = str(e)
    
    return results
```

### 3. Multi-Tool Analysis Pipeline

Chain multiple oletools together for comprehensive analysis:

```mermaid
flowchart LR
    subgraph "Security Analysis Pipeline"
        Input["Input File"] --> FileType["File Type Detection\n(ftguess)"]
        FileType --> OleID["Security Indicators\n(oleid)"]
        
        OleID -->|"Has Macros"| OleVBA["Extract VBA\n(olevba)"]
        OleVBA --> MRaptor["Malicious Macro Detection\n(mraptor)"]
        
        OleID -->|"Has Objects"| ObjectExtraction["Extract Objects\n(oleobj/rtfobj)"]
        
        OleID -->|"Has DDE Links"| MSODDE["DDE Analysis\n(msodde)"]
        
        MRaptor --> Report["Security Report"]
        ObjectExtraction --> Report
        MSODDE --> Report
    end
```

## GUI Development with oletools

The oletools package includes a simple GUI tool `olebrowse` that demonstrates how to create a graphical interface using Tkinter:

```python
# Basic structure for creating a GUI with oletools
import tkinter as tk
from oletools import olevba

def analyze_file():
    filename = filedialog.askopenfilename(
        filetypes=[("Office files", "*.doc;*.xls;*.ppt;*.docm;*.xlsm;*.pptm")])
    if filename:
        try:
            vba_parser = olevba.VBA_Parser(filename)
            results = vba_parser.analyze_macros()
            # Display results in the GUI
            for kw_type, keyword, description in results:
                result_text.insert(tk.END, f"{kw_type}: {keyword} - {description}\n")
            vba_parser.close()
        except Exception as e:
            result_text.insert(tk.END, f"Error: {str(e)}\n")

# Create the main window
root = tk.Tk()
root.title("oletools Analyzer")

# Add GUI elements
analyze_button = tk.Button(root, text="Analyze File", command=analyze_file)
analyze_button.pack(pady=10)

result_text = tk.Text(root)
result_text.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

root.mainloop()
```

Sources: [oletools/doc/olebrowse.html:1-217]()

## Contributing to oletools

The oletools project welcomes contributions. For detailed guidelines on contributing, see the [Contributing Guide](#1.2).

Key points for contributors:

1. Report issues on the [GitHub issue page](https://github.com/decalage2/oletools/issues)
2. Fork the repository and create a pull request for code contributions
3. Follow the existing code style and documentation patterns
4. Add appropriate tests for any new functionality
5. Ensure all tests pass before submitting a pull request

Sources: [oletools/doc/Contribute.md:1-16](), [oletools/doc/Contribute.html:1-200]()

## API Examples

### Example 1: Processing RTF Files for Embedded Objects

```python
from oletools import rtfobj
import sys

def extract_rtf_objects(filename):
    with open(filename, 'rb') as f:
        data = f.read()
    
    parser = rtfobj.RtfObjParser(data)
    parser.parse()
    
    print(f"Found {len(parser.objects)} embedded objects:")
    
    for index, obj in enumerate(parser.objects):
        print(f"Object #{index+1}:")
        print(f"  Class name: {obj.class_name}")
        print(f"  Size: {len(obj.rawdata)} bytes")
        print(f"  Format: {obj.format}")
        
        # Save the object to a file
        output_filename = f"object_{index}_{obj.format}.bin"
        with open(output_filename, 'wb') as f:
            f.write(obj.rawdata)
        print(f"  Saved to: {output_filename}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} rtf_file")
        sys.exit(1)
    
    extract_rtf_objects(sys.argv[1])
```

Sources: [oletools/doc/rtfobj.html:268-281]()

### Example 2: Extracting Metadata from OLE Files

```python
from oletools import olemeta
import sys

def display_metadata(filename):
    meta = olemeta.OleMetadata(filename)
    meta.parse()
    
    print(f"Metadata for {filename}:")
    print(f"  Title: {meta.title}")
    print(f"  Author: {meta.author}")
    print(f"  Creation Date: {meta.create_time}")
    print(f"  Last Modified By: {meta.last_saved_by}")
    print(f"  Last Modified: {meta.last_saved_time}")
    print(f"  Company: {meta.company}")
    print(f"  Comments: {meta.comments}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} ole_file")
        sys.exit(1)
    
    display_metadata(sys.argv[1])
```

Sources: [oletools/doc/olemeta.html:1-200]()

## Conclusion

This developer documentation provides the essential information needed to work with the oletools codebase, both as a contributor and as a developer integrating oletools into other applications. The testing framework, API architecture, and integration patterns described here should help you understand how to effectively use and extend the oletools package.

For more detailed documentation on specific tools, please refer to their individual documentation pages linked from the [Overview](#1).

---


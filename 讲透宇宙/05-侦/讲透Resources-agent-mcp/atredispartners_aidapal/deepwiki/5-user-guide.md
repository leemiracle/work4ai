<!-- source: DeepWiki mcp.deepwiki.com · repo atredispartners/aidapal · page 5 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [idapal.py](idapal.py)
- [idapal_qt_interface.py](idapal_qt_interface.py)

</details>



This guide provides detailed instructions for using the aiDAPal plugin for IDA Pro. aiDAPal enhances reverse engineering workflows by leveraging locally-running Large Language Models (LLMs) to suggest meaningful function names, detailed comments, and semantically appropriate variable names.

For information about installation and setup requirements, see [Installation and Setup](#1.1).

## Basic Usage Workflow

```mermaid
flowchart LR
    A["Navigate to Target in IDA Pro"] --> B["Right-click for Context Menu"]
    B --> C["Select aiDAPal Analysis Option"]
    C --> D["Wait for LLM Processing"]
    D --> E["Review Suggestions Dialog"]
    E --> F{"Accept Changes?"}
    F -->|"Yes"| G["Apply to IDA Database"]
    F -->|"No"| H["Discard Changes"]
```

Sources: [idapal.py:112-130](), [README.md:40-52]()

## Analysis Options

aiDAPal offers three analysis options through the context menu in IDA Pro:

### Function Analysis

Function analysis is available in the Hex-Rays pseudocode view and offers two modes:

1. **Full Function** - Analyzes the entire function at the cursor position
   - Right-click in a function and select `aiDAPal/[model]/Full Function`
   - The plugin extracts the complete function code and provides context from data references

2. **Selection** - Analyzes only the selected code snippet 
   - Select code in the pseudocode view, right-click, and select `aiDAPal/[model]/Selection`
   - Useful for targeting specific sections of large functions

### Data Analysis

Data analysis examines references to data elements across the binary:

- Available in the disassembly view
- Right-click on a data element and select `aiDAPal/[model]/Data`
- The plugin collects references to this data from functions throughout the binary

```mermaid
flowchart TD
    A["aiDAPal Context Menu"] --> B["Function Analysis"]
    A --> C["Data Analysis"]
    
    B --> D["Full Function Analysis"]
    B --> E["Selection Analysis"]
    
    D --> F["Extracts Complete Function"]
    E --> G["Extracts Selected Code"]
    C --> H["Extracts Data References"]
    
    F --> I["LLM Processing"]
    G --> I
    H --> I
    
    I --> J["Results UI Dialog"]
```

Sources: [idapal.py:206-271](), [README.md:40-46]()

## Understanding the Results Dialog

After analysis completes, aiDAPal displays a results dialog with three main sections:

1. **Function Name Widget** - Suggests a meaningful name for the function
2. **Comment Widget** - Provides a detailed explanation of the function's purpose
3. **Variable Widget** - Offers improved names for local variables

Each suggestion has a checkbox that allows you to accept or reject it individually:

```mermaid
sequenceDiagram
    participant User
    participant UI as "aiDAPalUIForm"
    participant FNW as "FunctionNameWidget"
    participant CW as "CommentWidget"
    participant VW as "VariableWidget"
    participant IDA as "IDA Database"
    
    UI->>FNW: Display function name suggestion
    UI->>CW: Display comment suggestion
    UI->>VW: Display variable name suggestions
    
    User->>FNW: Toggle checkbox (accept/reject)
    User->>CW: Toggle checkbox (accept/reject)
    User->>VW: Toggle checkboxes (accept/reject)
    
    User->>UI: Click "Accept" button
    
    UI->>FNW: Get function name state
    UI->>CW: Get comment state
    UI->>VW: Get variable states
    
    UI->>IDA: Update accepted function name
    UI->>IDA: Update accepted comment
    UI->>IDA: Update accepted variable names
```

Sources: [idapal_qt_interface.py:20-151](), [idapal_qt_interface.py:152-286]()

## Detailed Usage Steps

### Function Analysis Steps

1. Open your binary in IDA Pro and navigate to a function in the Hex-Rays pseudocode view
2. Right-click in the function (or on a code selection) to open the context menu
3. Navigate to `aiDAPal/[model]/Full Function` (or `Selection` if you've selected code)
4. Wait for the analysis to complete (processing time depends on your hardware)
5. In the results dialog:
   - Review the suggested function name
   - Read the proposed detailed comment
   - Examine the suggested variable name changes
6. Toggle checkboxes to accept/reject specific suggestions
7. Click "Accept" to apply checked changes or "Cancel" to discard all

When you accept changes:
- Function names are updated using the format `[suggested_name]_[address]`
- Comments are applied as function comments
- Variable names are renamed in the decompiled view

Example workflow:

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Plugin as "aiDAPal Plugin"
    participant Ollama as "Ollama API"
    participant UI as "Results Dialog"
    
    User->>IDA: Navigate to function
    User->>IDA: Right-click in pseudocode view
    User->>Plugin: Select "Full Function"
    
    Plugin->>Plugin: Extract function code
    Plugin->>Plugin: Get data reference context
    Plugin->>Ollama: Send for LLM analysis
    Ollama->>Plugin: Return analysis results
    
    Plugin->>UI: Display results dialog
    User->>UI: Review suggestions
    User->>UI: Toggle checkboxes as needed
    User->>UI: Click Accept
    
    UI->>IDA: Update function name
    UI->>IDA: Update function comment
    UI->>IDA: Update variable names
    IDA->>User: Display updated function view
```

Sources: [idapal.py:204-236](), [idapal_qt_interface.py:225-275]()

### Data Analysis Steps

1. Navigate to a data element in the disassembly view
2. Right-click on the data element to open the context menu
3. Select `aiDAPal/[model]/Data`
4. Wait for the analysis to complete
5. Review the suggestions in the results dialog
6. Toggle checkboxes to accept/reject specific suggestions
7. Click "Accept" to apply checked changes or "Cancel" to discard all

When you accept changes:
- Data names are updated in the IDA database
- Comments are applied to the data element

Sources: [idapal.py:241-271](), [idapal.py:132-183]()

## Managing Context

aiDAPal automatically gathers context from data references in functions. You can also manually add context using these functions from the IDA Python console:

```python
# Add specific context information
aidapal_add_context("IMPORTANT_CONSTANT defines the encryption key")

# View all manually added context
print(aidapal_get_context())
```

This additional context will be included in subsequent analyses, helping the LLM produce more accurate results.

Sources: [idapal.py:35-50](), [idapal.py:185-203]()

## UI Components in Detail

The aiDAPal results dialog contains three main widgets, each handling a different aspect of the analysis:

| Widget Type | Purpose | User Interaction |
|-------------|---------|------------------|
| FunctionNameWidget | Displays suggested function name | Single checkbox to accept/reject |
| CommentWidget | Shows detailed function comment | Single checkbox with scrollable text area |
| VariableWidget | Lists variable rename suggestions | Multiple checkboxes (one per variable) |

Each widget has its own checkbox control that allows you to selectively apply changes:

```mermaid
classDiagram
    class aiDAPalUIForm {
        +ida_pal_results
        +current_func
        +current_data
        +PopulateForm()
        +get_variable_states()
        +get_comment_state()
        +get_function_name_state()
        +on_accept_clicked()
        +do_update()
        +on_cancel_clicked()
    }
    
    class FunctionNameWidget {
        +accepted
        +accepted_state_change()
    }
    
    class CommentWidget {
        +accepted
        +accepted_state_change()
    }
    
    class VariableWidget {
        +accepted
        +checkboxes[]
        +accepted_state_change()
        +get_states()
    }
    
    aiDAPalUIForm --> FunctionNameWidget
    aiDAPalUIForm --> CommentWidget
    aiDAPalUIForm --> VariableWidget
```

Sources: [idapal_qt_interface.py:20-151](), [idapal_qt_interface.py:152-286]()

## Tips for Effective Use

1. **Start small**: Begin with simpler functions to get familiar with the quality of results
2. **Use selective analysis**: For complex functions, analyze specific sections using the Selection option
3. **Add relevant context**: Use `aidapal_add_context()` to provide domain-specific information
4. **Review suggestions carefully**: Always verify the semantic correctness of suggested names
5. **Use iteratively**: Apply changes incrementally and continue analysis based on new insights

## Troubleshooting

If you encounter issues with aiDAPal:

1. **Check Ollama service**:
   - Ensure Ollama is running (`ollama list` should show the aidapal model)
   - Verify the URL in [idapal.py:30-31]() matches your Ollama setup

2. **View processing logs**:
   - Check the IDA Pro Output window for detailed log messages
   - Look for specific error messages related to the API connection

3. **Ensure correct view**:
   - Function analysis requires the Hex-Rays pseudocode view
   - Data analysis requires the disassembly view

4. **Check decompiler**:
   - The Hex-Rays decompiler must be available and functioning

Sources: [idapal.py:22-25](), [README.md:9-38]()

## Results Interpretation

The quality of aiDAPal's suggestions depends on several factors:

- Complexity of the code being analyzed
- Quality and quantity of available context
- Clarity of the decompiled pseudocode

Remember that while the LLM is fine-tuned for reverse engineering tasks, its suggestions should always be verified by the analyst. The tool enhances rather than replaces human expertise.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo HackUnderway/SearchPhone · page 4 Output & Reporting · fetched 2026-11-19 -->

# Output & Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [search_phone.py](search_phone.py)

</details>



SearchPhone is designed to provide actionable intelligence through multi-format reporting. Once the `PhoneOSINT` engine completes its data acquisition phase, it processes the aggregated results for three primary consumption methods: interactive terminal display, structured JSON data for integration, and professional PDF reports for documentation.

The reporting logic is orchestrated within the `analyze_phone()` method [search_phone.py:326-364](), which triggers the display and export functions after all concurrent searches have finished.

### Reporting Architecture Overview

The following diagram illustrates how the `PhoneOSINT` class transitions from raw data collection to the final output formats.

**Data Flow to Output Entities**
```mermaid
graph TD
    subgraph "Data Aggregation"
        [PhoneOSINT.results] --> |"Dictionary"| [Report Orchestrator]
    end

    subgraph "Output Modules"
        [Report Orchestrator] --> [display_results]
        [Report Orchestrator] --> [export_results]
        [Report Orchestrator] --> [export_pdf]
    end

    subgraph "Persistence & UI"
        [display_results] --> [Terminal/Stdout]
        [export_results] --> ["reports/phone_*.json"]
        [export_pdf] --> ["reports/phone_*.pdf"]
    end

    [Terminal/Stdout] -.-> |"colorama"| [UI Rendering]
    ["reports/phone_*.json"] -.-> |"json.dump"| [Disk Storage]
    ["reports/phone_*.pdf"] -.-> |"fpdf2"| [PDF Document]
```
**Sources:** [search_phone.py:60-68](), [search_phone.py:355-364](), [search_phone.py:388-390]()

---

### Terminal Output & Display
The primary interface for SearchPhone is the command-line terminal. The tool uses the `colorama` library to provide a color-coded, readable summary of the findings.

*   **Real-time Feedback:** As `ThreadPoolExecutor` processes tasks, the terminal displays status updates for each engine (e.g., Google, GitHub, Hudson Rock) [search_phone.py:345-353]().
*   **Structured Layout:** The `display_results()` method organizes data into logical sections: Basic Information, Carrier Details, and Search Engine Hits [search_phone.py:366-435]().
*   **Visual Indicators:** Uses `Fore.GREEN` for positive hits, `Fore.RED` for errors, and `Fore.CYAN` for headers [search_phone.py:9-9](), [search_phone.py:367-375]().

For details on terminal styling and the summary logic, see **[Terminal Output & Display](#4.1)**.

**Sources:** [search_phone.py:9-9](), [search_phone.py:366-435]()

---

### JSON Report Export
For technical users who need to ingest OSINT data into other tools or databases, SearchPhone automatically generates a structured JSON file for every successful search.

*   **Naming Convention:** Files are saved in the `reports/` directory using the pattern `phone_{number}_{timestamp}.json` via the `get_filename()` helper [search_phone.py:461-465]().
*   **Schema:** The export includes a metadata envelope (timestamp, target phone) and the complete `self.results` dictionary containing raw API responses [search_phone.py:467-478]().
*   **Persistence:** The `reports/` directory is created at runtime if it does not exist [search_phone.py:72-73]().

For details on the JSON schema and directory management, see **[JSON Report Export](#4.2)**.

**Sources:** [search_phone.py:72-73](), [search_phone.py:461-478]()

---

### PDF Report Generation
SearchPhone includes a professional reporting module that generates PDF documents suitable for formal investigations.

*   **Engine:** Powered by the `fpdf2` library [search_phone.py:19-22]().
*   **Sanitization:** Includes a `clean_text()` helper to strip emojis and incompatible UTF-8 characters that would otherwise crash the PDF generation process [search_phone.py:483-485]().
*   **Graceful Fallback:** If `fpdf2` is not installed, the tool sets `PDF_AVAILABLE = False` and continues operation without crashing, notifying the user via the terminal [search_phone.py:18-25]().

For details on the PDF layout and the `FPDF` implementation, see **[PDF Report Generation](#4.3)**.

**Sources:** [search_phone.py:18-25](), [search_phone.py:480-575]()

---

### Persistence & Hygiene
SearchPhone maintains a strict separation between code and generated data. The `.gitignore` file ensures that while the `reports/` folder structure is tracked (via `.gitkeep`), the actual sensitive reports and environment secrets are never committed to version control.

| Entity | Path | Git Policy |
| :--- | :--- | :--- |
| **JSON/PDF Reports** | `reports/*` | Ignored [ .gitignore:11 ]() |
| **Directory Marker** | `reports/.gitkeep` | Tracked [ .gitignore:12 ]() |
| **Secrets** | `.env` | Ignored [ .gitignore:4 ]() |

**Sources:** [.gitignore:4-12]()

---


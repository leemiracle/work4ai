<!-- source: DeepWiki mcp.deepwiki.com · repo HackUnderway/SearchPhone · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [example.env](example.env)
- [requirements.txt](requirements.txt)
- [search_phone.py](search_phone.py)

</details>



This page provides definitions for codebase-specific terms, OSINT (Open Source Intelligence) jargon, and technical abbreviations used throughout the **SearchPhone** project. It serves as a reference for onboarding engineers to understand how these concepts are mapped to the implementation.

## Technical Terms & OSINT Jargon

### E.164
The international telephone numbering plan that ensures each device on the PSTN has a globally unique number. SearchPhone uses this format as the primary key for lookups.
*   **Implementation:** The `validate_phone` method uses `phonenumbers.format_number` with `phonenumbers.PhoneNumberFormat.E164` to normalize inputs [search_phone.py:75-90]().

### Infostealer Intelligence
A category of OSINT focused on data exfiltrated by malware (stealers) such as RedLine or Raccoon. SearchPhone queries the Hudson Rock Cavalier API to identify if a phone number is linked to compromised credentials or infected machines.
*   **Implementation:** Handled by the `check_hudsonrock` method [search_phone.py:120-160]().

### OSINT (Open Source Intelligence)
The practice of collecting and analyzing data from publicly available sources. SearchPhone automates this by aggregating data from Google, GitHub, Reddit, and DuckDuckGo.
*   **Implementation:** The `PhoneOSINT` class orchestrates these searches [search_phone.py:51-68]().

### Parallel Processing (Concurrency)
To minimize latency when querying multiple APIs, SearchPhone executes network requests simultaneously rather than sequentially.
*   **Implementation:** Utilizes `concurrent.futures.ThreadPoolExecutor` with a `max_workers=6` limit within the `analyze_phone` method [search_phone.py:380-410]().

---

## API & Integration Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Numverify** | A REST API providing carrier and line type (mobile/landline) validation. | `check_numverify` [search_phone.py:94-118]() |
| **SerpAPI** | A proxy service used to scrape Google Search results without being blocked. | `search_google` [search_phone.py:162-198]() |
| **Hudson Rock** | A cybercrime intelligence platform used here to check for malware compromises. | `check_hudsonrock` [search_phone.py:120-160]() |
| **libphonenumber** | Google's common Java, C++, and JavaScript library for parsing/formatting phone numbers. | `phonenumbers` import [search_phone.py:12-13]() |

---

## Code Entity Mapping

The following diagrams bridge the gap between high-level OSINT concepts and the specific Python entities in the codebase.

### Data Flow: From Input to Result Object
This diagram shows how a raw input string is transformed into the `self.results` dictionary schema.

```mermaid
graph TD
    "Input String" --> "validate_phone()"
    subgraph "Normalization Phase"
        "validate_phone()" --> "[phonenumbers.parse]"
        "[phonenumbers.parse]" --> "E.164 Format"
    end
    "E.164 Format" --> "analyze_phone()"
    subgraph "Data Acquisition (ThreadPoolExecutor)"
        "analyze_phone()" --> "check_numverify()"
        "analyze_phone()" --> "check_hudsonrock()"
        "analyze_phone()" --> "search_google()"
        "analyze_phone()" --> "search_github()"
    end
    "check_numverify()" --> "self.results['numverify']"
    "check_hudsonrock()" --> "self.results['hudsonrock']"
    "search_google()" --> "self.results['google']"
    "search_github()" --> "self.results['github']"
    
    style "self.results['numverify']" stroke-dasharray: 5 5
    style "self.results['hudsonrock']" stroke-dasharray: 5 5
```
**Sources:** [search_phone.py:60-68](), [search_phone.py:75-92](), [search_phone.py:380-410]()

### Reporting & Sanitization Logic
This diagram illustrates the transition from raw API data to a persistent PDF report, highlighting the sanitization required for the `fpdf2` library.

```mermaid
graph LR
    subgraph "Data Persistence"
        "self.results" --> "export_results()"
        "export_results()" --> "JSON File"
        "self.results" --> "export_pdf()"
    end
    
    subgraph "PDF Generation Pipeline"
        "export_pdf()" --> "clean_text()"
        "clean_text()" --> "FPDF.cell()"
        "FPDF.cell()" --> "PDF File"
    end

    subgraph "Sanitization"
        "clean_text()" -- "Removes Emojis" --> "Latin-1 Compatible String"
    end
```
**Sources:** [search_phone.py:428-442](), [search_phone.py:444-550](), [search_phone.py:445-449]()

---

## Technical Abbreviations

*   **API**: Application Programming Interface. Used to communicate with Numverify, SerpAPI, GitHub, and Hudson Rock.
*   **ASCII**: American Standard Code for Information Interchange. Used for the tool's branding in the terminal [search_phone.py:33-49]().
*   **JSON**: JavaScript Object Notation. The primary format for exporting gathered data [search_phone.py:428-442]().
*   **PDF**: Portable Document Format. The format used for generating final OSINT reports via the `fpdf2` library [search_phone.py:444-550]().
*   **UTF-8**: Unicode Transformation Format – 8-bit. The encoding used for web responses, which is sanitized to Latin-1 for PDF generation [search_phone.py:445-449]().

**Sources:** [search_phone.py:33-49](), [search_phone.py:428-442](), [search_phone.py:444-550](), [search_phone.py:445-449](), [README.md:33-38]()
<!-- source: DeepWiki mcp.deepwiki.com · repo sethblack/python-seo-analyzer · page 5 Output and Reporting · fetched 2026-11-17 -->

# Output and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyseoanalyzer/templates/index.html](pyseoanalyzer/templates/index.html)
- [test.py](test.py)
- [tests/test_analyzer.py](tests/test_analyzer.py)
- [tests/test_page.py](tests/test_page.py)

</details>



This document covers the output formats, report structures, and reporting mechanisms used by the python-seo-analyzer tool. It explains how analysis results are formatted, rendered, and delivered to users through various output channels.

For information about running the analysis itself, see [Core Components](#3). For API details on the `analyze` function, see [Python API](#4.1).

## Output Formats

The python-seo-analyzer supports two primary output formats: JSON and HTML. The format selection determines how analysis results are presented and consumed.

### JSON Output Format

JSON is the default and primary output format, designed for programmatic consumption and integration with other tools. The `analyze` function in [pyseoanalyzer/analyzer.py]() returns a structured dictionary that can be serialized to JSON.

```mermaid
flowchart TD
    subgraph "JSON Output Generation"
        analyze["analyze()"]
        website["Website.crawled_pages"]
        pages["page.as_dict()"]
        keywords["Website.wordcount/bigrams/trigrams"]
        duplicates["Website.content_hashes"]
    end
    
    subgraph "JSON Structure"
        json_output["JSON Output"]
        pages_array["pages[]"]
        keywords_array["keywords[]"] 
        duplicates_array["duplicate_pages[]"]
        metadata["total_time, errors"]
    end
    
    analyze --> json_output
    website --> pages_array
    pages --> pages_array
    keywords --> keywords_array
    duplicates --> duplicates_array
    analyze --> metadata
    
    json_output --> pages_array
    json_output --> keywords_array
    json_output --> duplicates_array
    json_output --> metadata
```

*Sources: [tests/test_analyzer.py:67-85](), [pyseoanalyzer/analyzer.py]()*

### HTML Output Format

HTML output provides a web-based, interactive report suitable for human consumption. The HTML format is generated using Jinja2 templates that render the same underlying JSON data structure.

```mermaid
flowchart LR
    subgraph "HTML Generation Pipeline"
        json_data["JSON Output"]
        jinja_env["Jinja2.Environment"]
        template_loader["FileSystemLoader"]
        html_template["templates/index.html"]
        rendered_html["Rendered HTML"]
    end
    
    subgraph "Template Components"
        bootstrap["Bootstrap CSS/JS"]
        jquery["jQuery"]
        page_table["Page Analysis Table"]
        keyword_table["Keyword Analysis Table"]
        error_display["Error Display"]
    end
    
    json_data --> jinja_env
    template_loader --> jinja_env
    html_template --> jinja_env
    jinja_env --> rendered_html
    
    html_template --> bootstrap
    html_template --> jquery
    html_template --> page_table
    html_template --> keyword_table
    html_template --> error_display
```

*Sources: [test.py:44-55](), [pyseoanalyzer/templates/index.html]()*

## Report Structure

### JSON Report Schema

The JSON output follows a consistent schema with the following top-level structure:

| Field | Type | Description |
|-------|------|-------------|
| `pages` | Array | Individual page analysis results |
| `keywords` | Array | Keyword frequency analysis |
| `duplicate_pages` | Array | Groups of pages with identical content |
| `total_time` | Number | Analysis execution time in seconds |
| `errors` | Array | Error messages encountered during analysis |

*Sources: [tests/test_analyzer.py:68-85]()*

### Page Analysis Results

Each page in the `pages` array contains the following structure returned by the `as_dict()` method of the Page class:

```mermaid
graph TB
    subgraph "Page Analysis Data Flow"
        page_obj["Page Object"]
        analyze_page["Page.analyze()"]
        content_extraction["Content Extraction"]
        seo_analysis["SEO Analysis"]
        llm_analysis["LLM Analysis (Optional)"]
        as_dict["Page.as_dict()"]
    end
    
    subgraph "Page Output Fields"
        url["url"]
        title["title"] 
        description["description"]
        word_count["word_count"]
        content_hash["content_hash"]
        warnings["warnings[]"]
        links["links[]"]
        keywords["keywords{}"]
        llm_data["llm_analysis{}"]
    end
    
    page_obj --> analyze_page
    analyze_page --> content_extraction
    analyze_page --> seo_analysis
    analyze_page --> llm_analysis
    analyze_page --> as_dict
    
    as_dict --> url
    as_dict --> title
    as_dict --> description
    as_dict --> word_count
    as_dict --> content_hash
    as_dict --> warnings
    as_dict --> links
    as_dict --> keywords
    as_dict --> llm_data
```

*Sources: [tests/test_analyzer.py:22-34](), [tests/test_page.py:33-43]()*

### Keyword Analysis Results

Keywords are extracted from the Website's aggregated word frequency data and filtered based on occurrence thresholds:

```mermaid
graph LR
    subgraph "Keyword Processing"
        wordcount["Website.wordcount"]
        bigrams["Website.bigrams"]
        trigrams["Website.trigrams"]
        filter["Count > 4 Filter"]
        sort["Sort by Count DESC"]
        keyword_output["keywords[]"]
    end
    
    wordcount --> filter
    bigrams --> filter
    trigrams --> filter
    filter --> sort
    sort --> keyword_output
    
    subgraph "Keyword Entry"
        word_field["word"]
        count_field["count"]
    end
    
    keyword_output --> word_field
    keyword_output --> count_field
```

*Sources: [tests/test_analyzer.py:172-199]()*

### Duplicate Page Detection

Duplicate pages are identified by comparing content hashes and grouped for reporting:

| Field | Type | Description |
|-------|------|-------------|
| `duplicate_pages` | Array of Arrays | Each sub-array contains URLs with identical content |
| Content Hash | String | Used internally to group identical pages |

*Sources: [tests/test_analyzer.py:92-135]()*

## Report Generation Process

### CLI Report Generation

The `test.py` script demonstrates the complete report generation workflow:

```mermaid
flowchart TD
    subgraph "CLI Report Generation"
        args["argparse Arguments"]
        analyze_call["analyze(site, sitemap)"]
        format_check["output_format Check"]
        json_path["JSON Path"]
        html_path["HTML Path"]
        disk_output["Disk Output"]
        console_output["Console Output"]
    end
    
    subgraph "HTML Generation"
        jinja_env["Environment + FileSystemLoader"]
        template["templates/index.html"]
        render["template.render(result)"]
    end
    
    args --> analyze_call
    analyze_call --> format_check
    format_check -->|"json"| json_path
    format_check -->|"html"| html_path
    
    html_path --> jinja_env
    jinja_env --> template
    template --> render
    
    json_path --> disk_output
    html_path --> disk_output
    json_path --> console_output
    html_path --> console_output
```

*Sources: [test.py:40-61]()*

### Template Processing

The HTML template uses Jinja2 for dynamic content rendering:

| Template Section | Purpose | Data Source |
|------------------|---------|-------------|
| Total Time Display | Shows analysis duration | `result['total_time']` |
| Error Display | Lists encountered errors | `result['errors']` |
| Page Analysis Table | Interactive page details | `result['pages']` |
| Keyword Analysis Table | Sortable keyword frequencies | `result['keywords']` |

*Sources: [pyseoanalyzer/templates/index.html:27-106]()*

## Output Customization

### Disk vs Console Output

The CLI supports both file output and console output through the `-d/--disk` parameter:

```mermaid
graph LR
    subgraph "Output Routing"
        disk_param["--disk Parameter"]
        json_format["JSON Format"]
        html_format["HTML Format"]
        file_json["test.json"]
        file_html["test.html"]
        console["stdout"]
    end
    
    disk_param -->|"y"| file_json
    disk_param -->|"y"| file_html
    disk_param -->|"n"| console
    
    json_format --> file_json
    json_format --> console
    html_format --> file_html
    html_format --> console
```

*Sources: [test.py:29-61]()*

### Interactive HTML Features

The HTML template includes JavaScript functionality for enhanced user experience:

- **Collapsible Page Details**: Click to expand/collapse page-specific warnings and metadata
- **Sortable Tables**: Click column headers to sort keyword analysis results
- **Navigation Links**: Quick jump navigation between report sections
- **External Links**: Direct links to analyzed pages for verification

*Sources: [pyseoanalyzer/templates/index.html:110-153]()*

### LLM Analysis Integration

When LLM analysis is enabled, additional fields are included in the page output:

| Field | Content | Availability |
|-------|---------|--------------|
| `llm_analysis` | AI-generated insights and recommendations | When `run_llm_analysis=True` |
| `summary` | Page content summary | Included in LLM analysis |

*Sources: [tests/test_page.py:33-43]()*

---


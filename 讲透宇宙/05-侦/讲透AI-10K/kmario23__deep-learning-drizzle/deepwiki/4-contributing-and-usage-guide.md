<!-- source: DeepWiki mcp.deepwiki.com · repo kmario23/deep-learning-drizzle · page 4 Contributing and Usage Guide · fetched 2026-11-19 -->

# Contributing and Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [markdown2html_py/README.md](markdown2html_py/README.md)
- [markdown2html_py/markdown2html.py](markdown2html_py/markdown2html.py)

</details>



This document provides instructions on how to contribute to the Deep Learning Drizzle repository and use the markdown-to-HTML conversion system. It covers how to add or update educational resources in the collection and how to generate the HTML output for web presentation.

## Repository Structure and Components

The Deep Learning Drizzle repository is designed with a simple structure that enables easy contribution and maintenance. The system consists of a content file containing the resource collection (README.md) and a conversion mechanism that transforms this content into a formatted HTML page.

### Core Components Diagram

```mermaid
flowchart TD
    subgraph "Content Files"
        README["README.md - Resource Collection"]
    end

    subgraph "Conversion Components"
        script["markdown2html.py - Conversion Script"]
        head["html_head.txt - HTML Header"]
        foot["html_foot.txt - HTML Footer"]
        fa["fontawesome-animations.txt - Icon Animations"]
    end

    subgraph "Output"
        index["index.html - Web Presentation"]
    end

    README --> script
    head --> script
    foot --> script
    fa --> script
    script --> index
```

Sources: [markdown2html_py/markdown2html.py:7-25]()

## Resource Collection Structure

The resources in the collection are organized into 14 topic categories, each containing a table of educational resources. The README.md file follows a consistent structure with each topic section featuring:

1. A section header with descriptive emojis
2. A table of resources with standardized columns

### Resource Organization Diagram

```mermaid
flowchart TD
    README["README.md"]
    Title["Repository Title"]
    Quote["Introductory Quote"]
    TOC["Table of Contents"]
    
    Categories[/"14 Topic Categories"/]
    
    ResourceTable["Resource Table Structure"]
    Entry["Entry Format"]

    README --> Title
    README --> Quote
    README --> TOC
    README --> Categories
    
    Categories --> ResourceTable
    ResourceTable --> Entry
    
    Entry -->|"Column 1"| SN["Serial Number"]
    Entry -->|"Column 2"| CN["Course Name"]
    Entry -->|"Column 3"| UI["University/Instructor"]
    Entry -->|"Column 4"| CW["Course Webpage"]
    Entry -->|"Column 5"| VL["Video Lectures"]
    Entry -->|"Column 6"| YR["Year"]
```

Sources: [markdown2html_py/README.md:10-24](), [markdown2html_py/README.md:31-40]()

## Adding New Resources

To add new resources to the collection, you'll need to:

1. Identify the appropriate topic category
2. Add a new entry to the corresponding table following the established format

### Resource Entry Format

Each entry in a resource table follows this format:

| Column | Content | Format | Example |
|--------|---------|--------|---------|
| 1 | Serial Number | `\| N. \|` | `\| 42. \|` |
| 2 | Course Name | `\| **Course Title** \|` | `\| **Deep Learning** \|` |
| 3 | University/Instructor | Plain text | `\| Stanford University \|` |
| 4 | Course Webpage | Markdown link(s) | `\| [CS229](http://cs229.stanford.edu/) \|` |
| 5 | Video Lectures | Markdown link(s) | `\| [YouTube-Lectures](https://youtube.com/...) \|` |
| 6 | Year | Year or range | `\| 2021 \|` |

### Adding a New Entry Example

To add a new entry:

1. Locate the appropriate category section in README.md
2. Find the most recent entry in the table
3. Add your new entry as the next row, following the established format
4. Increment the serial number from the previous entry
5. Ensure that all column separators (`|`) are properly aligned

```
| 81. | **New Course Title** | Instructor, University | [Course-Page](https://example.edu/course) | [YouTube-Lectures](https://youtube.com/playlist) | 2023 |
```

Sources: [markdown2html_py/README.md:31-40](), [markdown2html_py/README.md:130-132]()

## Updating Existing Resources

To update an existing resource:

1. Locate the resource entry in the relevant topic table
2. Modify the specific fields that need updating
3. Ensure that you maintain the proper Markdown formatting
4. Preserve the table structure with correctly aligned column separators

When updating links or adding additional resources to a cell, use the `<br/>` tag to separate multiple links:

```
| 5. | **Machine Learning** | John Doe, University | [Course-Page](https://example.edu/course) <br/> [Slides](https://example.edu/slides) | [YouTube-Lectures](https://youtube.com/playlist) | 2022 |
```

Sources: [markdown2html_py/README.md:33-34]()

## Conversion Process

After making changes to the README.md file, you'll need to run the conversion script to generate the updated HTML output. The script processes the markdown content and transforms it into a formatted HTML page with navigation elements and consistent styling.

### Conversion Workflow Diagram

```mermaid
flowchart LR
    update["Update README.md"]
    install["Install Dependencies"]
    run["Run markdown2html.py"]
    view["View index.html"]
    
    update --> install
    install --> run
    run --> view
    
    subgraph "Conversion Process Details"
        direction TB
        readFiles["Read Input Files"]
        parseMarkdown["Parse Markdown Content"]
        processHeadings["Process Section Headings"]
        processTables["Convert Resource Tables"]
        processLinks["Process Links"]
        generateHTML["Generate HTML Output"]
        
        readFiles --> parseMarkdown
        parseMarkdown --> processHeadings
        processHeadings --> processTables
        processTables --> processLinks
        processLinks --> generateHTML
    end
    
    run --> readFiles
```

Sources: [markdown2html_py/markdown2html.py:7-25](), [markdown2html_py/markdown2html.py:190-658]()

### Running the Conversion Script

To run the conversion script:

1. Ensure you have the Python dependencies installed:
   ```
   pip install pyemojify markdown lxml
   ```

2. Run the Python script from the repository root:
   ```
   python markdown2html_py/markdown2html.py
   ```

3. The script will generate or update the `index.html` file with your changes

Sources: [markdown2html_py/markdown2html.py:1-5](), [markdown2html_py/markdown2html.py:190-658]()

## HTML Conversion Process Details

The markdown2html.py script processes the README.md content, converting it into a well-formatted HTML page with navigation elements and consistent styling. Understanding how the conversion works can help when troubleshooting formatting issues.

### Markdown Processing Flow

```mermaid
flowchart TD
    README["README.md Input"]
    ParseSection["Parse Section Header"]
    DetectTable["Detect Table Content"]
    CollectRows["Collect Table Rows"]
    ConvertTable["Convert Table to HTML"]
    AddNavigation["Add Navigation Elements"]
    FinalHTML["Generate index.html"]
    
    README --> ParseSection
    ParseSection --> DetectTable
    DetectTable --> CollectRows
    CollectRows --> ConvertTable
    ConvertTable --> AddNavigation
    AddNavigation --> FinalHTML
    
    subgraph "Table Processing"
        direction LR
        TableStart["Table Start Marker"]
        TableRows["Process Table Rows"]
        TableEnd["Table End Marker"]
        
        TableStart --> TableRows --> TableEnd
    end
    
    DetectTable --> TableStart
    TableEnd --> ConvertTable
```

Sources: [markdown2html_py/markdown2html.py:211-274](), [markdown2html_py/markdown2html.py:284-301]()

The conversion script uses a state machine approach to process the content, tracking its position in the document using the "heavy minus" markers (`heavy_minus_tracker`) to identify section boundaries.

### Key Content Processing Functions

The script includes several key functions for processing different content types:

| Function | Purpose |
|----------|---------|
| `table_topic_emoji_processor` | Processes emoji codes in topic headers |
| `parse_markdown_url` | Extracts URL and text from markdown links |
| `convert_markdown_url2html` | Converts markdown links to HTML links |
| `add_navigation_button` | Creates navigation buttons for each section |
| `replace_github_url_with_webpage_url` | Updates GitHub URLs with page-internal links |

Sources: [markdown2html_py/markdown2html.py:84-109](), [markdown2html_py/markdown2html.py:132-186]()

## Contribution Guidelines

To maintain consistency in the resource collection, follow these guidelines when adding or updating resources:

### Content Quality Guidelines

1. **Relevance**: Only add resources directly related to machine learning and artificial intelligence.
2. **Quality**: Include only high-quality educational resources, preferably from reputable institutions or instructors.
3. **Accessibility**: Resources should be freely accessible whenever possible.
4. **Completeness**: Provide all required information for each entry (all six columns).

### Formatting Guidelines

1. **Table Structure**: Maintain the existing table structure and alignment.
2. **Link Format**: Use standard Markdown link format: `[Text](URL)`.
3. **Multiple Links**: Separate multiple links in a single cell with `<br/>`.
4. **Course Names**: Enclose course names in double asterisks for bold formatting.
5. **Section Headers**: Preserve emoji usage in section headers.

Sources: [markdown2html_py/README.md:27-40](), [markdown2html_py/README.md:130-132]()

## Troubleshooting

### Common Issues

1. **Table Formatting Issues**: If tables don't render correctly, check for:
   - Missing or misaligned column separators (`|`)
   - Inconsistent number of columns
   - Missing header row or separator row

2. **Script Execution Errors**: If the conversion script fails, check for:
   - Missing required dependencies (pyemojify, markdown, lxml)
   - Missing support files (html_head.txt, html_foot.txt, fontawesome-animations.txt)
   - Syntax errors in the markdown content

3. **Navigation Issues**: If navigation links don't work, check for:
   - Changes to section headers that affect anchor IDs
   - Missing or changed HTML IDs in the conversion script

Sources: [markdown2html_py/markdown2html.py:189-192](), [markdown2html_py/markdown2html.py:211-274]()

## Conclusion

By following this guide, you can effectively contribute to the Deep Learning Drizzle repository, adding and updating educational resources in a consistent format. The markdown-to-HTML conversion system enables the generation of a well-formatted HTML presentation that makes the resource collection easily accessible to users.

For more information about the technical implementation of the conversion system, refer to the [Technical Implementation](#3) page.
<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-gpt-image-2 · extra page Raycast Snippet Integration · fetched 2026-11-19 -->

# Raycast Snippet Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_es-ES.md](README_es-ES.md)
- [README_ja-JP.md](README_ja-JP.md)
- [README_ko-KR.md](README_ko-KR.md)

</details>



The **Raycast Snippet Integration** is a specialized feature within the GPT Image 2 Prompt Library designed to facilitate rapid iteration and customization of AI image prompts directly from the user's workflow. By utilizing Raycast's dynamic argument syntax, prompts can be transformed into parameterized templates that allow for real-time adjustments without manual text editing.

## The Raycast Friendly Badge

Prompts that have been optimized for use with Raycast are identified in the repository and gallery by a specific badge. This badge signifies that the prompt contains dynamic placeholders compatible with Raycast's snippet engine.

| Badge | Meaning |
| :--- | :--- |
| `Raycast Friendly` | Indicates the prompt uses `{argument}` syntax for parameterization. |

Sources: [README.md:1-100]() (Standard badge patterns used in README)

## Dynamic Argument Syntax

The integration relies on the `{argument name='' default=''}` syntax. When a user triggers a Raycast snippet containing this syntax, Raycast prompts the user to input values for each named argument before pasting the final expanded prompt into the target application.

### Implementation Logic
The data flow for dynamic arguments moves from the prompt definition in the CMS to the generated Markdown files, and finally into the user's Raycast environment.

1.  **Definition**: Prompts are stored in Payload CMS with the curly brace syntax embedded in the `content` or `translatedContent` fields [scripts/sync-approved-to-cms.ts:1-50]().
2.  **Generation**: The `generate-readme.ts` script fetches these prompts and writes them into the 16 localized README files [scripts/generate-readme.ts:100-150]().
3.  **Consumption**: Users copy the prompt text into a Raycast Snippet. Raycast automatically parses any text matching the `{argument}` pattern.

### Syntax Breakdown
-   `name`: The label shown in the Raycast input field.
-   `default`: The fallback value if the user leaves the field blank.

## Data Flow Diagram: Prompt Parameterization

The following diagram illustrates how a parameterized prompt moves from the codebase/CMS into a functional Raycast snippet.

"Raycast Integration Flow"
```mermaid
graph TD
    subgraph "CMS & Script Space"
        A["Payload CMS (Prompt Record)"] -- "content field" --> B["generate-readme.ts"]
        B -- "Template String" --> C["README.md"]
    end

    subgraph "User Environment"
        C -- "Manual Copy" --> D["Raycast Snippets Store"]
        D -- "Snippet Trigger" --> E["Raycast UI Input Modal"]
        E -- "User Input (e.g., 'Apple Vision Pro')" --> F["Final Prompt Expansion"]
    end

    subgraph "Code Entities"
        B1["fetchPromptsByCategory()"]
        B2["generateMarkdown()"]
    end

    B --- B1
    B --- B2
```
Sources: [scripts/generate-readme.ts:40-120](), [scripts/sync-approved-to-cms.ts:80-130]()

## Parameterized Prompt Examples

Parameterized prompts are particularly useful for complex layouts where only the subject needs to change while the stylistic and structural JSON remains constant.

### Example: VR Headset Exploded View
This prompt uses dynamic arguments to swap the product name and the primary color scheme.

**Template:**
```json
{
  "type": "exploded_view",
  "subject": "{product_name default='VR Headset'}",
  "style": "industrial_design_schematic",
  "color_palette": "{color default='cyan and white'}",
  "ui_overlay": {
    "product_card": {
      "title": "{product_name default='VR Headset'}"
    }
  }
}
```

### Example: Social Media Post
This allows for rapid testing of different "hooks" or "headlines" within a pre-defined visual style.

**Template:**
`A {style default='cyberpunk'} portrait of a character holding a sign that says "{text default='HELLO WORLD'}", high contrast, 8k.`

## System Entity Mapping

This diagram bridges the gap between the natural language prompt concepts and the specific TypeScript entities that handle them during the automation pipeline.

"Entity Mapping: Prompt to Code"
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["Prompt Title"]
        P2["Dynamic Argument"]
        P3["Category Tag"]
    end

    subgraph "Code Entity Space (TypeScript)"
        E1["Prompt Interface (scripts/generate-readme.ts)"]
        E2["FIELD_NAME_MAP (scripts/sync-approved-to-cms.ts)"]
        E3["PromptCategory Type (Payload CMS)"]
    end

    P1 --> E1
    P2 --> E2
    P3 --> E3

    E1 -- "maps to" --> C1["prompt.title"]
    E2 -- "parses" --> C2["issue.body"]
    E3 -- "filters" --> C3["getLocalePrefix()"]
```
Sources: [scripts/generate-readme.ts:15-35](), [scripts/sync-approved-to-cms.ts:25-45]()

## Usage Instructions for Developers

To contribute a Raycast-friendly prompt:
1.  **Issue Submission**: When creating a new prompt via the [GitHub Issue Template](https://github.com/YouMind-OpenLab/awesome-gpt-image-2/issues/new?template=submit-prompt.yml), include the `{argument}` syntax directly in the prompt field [docs/CONTRIBUTING.md]().
2.  **Validation**: The `sync-approved-to-cms.ts` script parses the issue body. Ensure that curly braces are not escaped so the CMS stores the raw template string [scripts/sync-approved-to-cms.ts:140-160]().
3.  **README Update**: Once the `update-readme.yml` workflow runs, the prompt will appear in the READMEs, ready for users to copy into Raycast [README.md:12-12]().

Sources: [scripts/sync-approved-to-cms.ts:135-170](), [README.md:12-12]()

---


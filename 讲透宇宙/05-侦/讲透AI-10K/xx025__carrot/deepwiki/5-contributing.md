<!-- source: DeepWiki mcp.deepwiki.com · repo xx025/carrot · page 5 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details how to contribute to the carrot repository, which serves as a comprehensive directory of free ChatGPT mirror sites and various AI tools. The contribution process is designed to be straightforward, allowing users to submit new AI tools, report issues with existing entries, or suggest improvements to the repository.

## Why Contribute

The carrot repository aims to maintain an up-to-date, comprehensive list of AI tools and resources for the community. By contributing, you help:

- Keep the directory current with new AI tools
- Ensure existing links remain functional
- Improve categorization and descriptions
- Enhance the overall usability of the resource

## Contribution Methods

There are two primary methods to contribute to the carrot repository:

### 1. GitHub Issues

The main method for contributing is through GitHub issues, which allows you to submit new sites, report failed links, or suggest improvements.

```mermaid
flowchart TD
    A["Visit GitHub Repository<br>github.com/xx025/carrot"] --> B["Click 'Issues' Tab"]
    B --> C["Click 'New Issue' Button"]
    C --> D["Choose Issue Type"]
    D --> E1["New Site Suggestion"]
    D --> E2["Report Failed Site"]
    D --> E3["General Feedback"]
    E1 --> F1["Provide Site Information"]
    E2 --> F2["Provide Error Details"]
    E3 --> F3["Describe Suggestion/Feedback"]
    F1 --> G["Submit Issue"]
    F2 --> G
    F3 --> G
    G --> H["Maintainer Review"]
    H --> I["Changes Implemented in README.md"]
```

Sources: [README.md:10-10](), [README.md:1930-1932]()

### 2. Recommendation Form

For sites you wish to add to the "Recommended" section, you can use the dedicated QQ document form.

```mermaid
flowchart LR
    A["Access QQ Document<br>Link in Repository Footer"] --> B["Complete Recommendation Form"]
    B --> C["Submit Recommendation"]
    C --> D["Maintainer Review"]
    D --> E["Site Added to Recommended Section<br>if Approved"]
```

Sources: [README.md:1932-1932]()

## Contribution Guidelines

### What to Include When Suggesting a New Site

When suggesting a new AI tool or site, include the following information to ensure a complete submission:

```mermaid
flowchart TD
    A["New Site Submission"] --> B["Essential Information"]
    B --> B1["Site URL"]
    B --> B2["Site Name"]
    B --> B3["Brief Description"]
    B --> B4["Suggested Category"]
    
    A --> C["Access Classification"]
    C --> C1["Access Type:<br>Free/Login Required/International Network"]
    C --> C2["Update Status:<br>Recent Update or Standard"]
    C --> C3["Quality Assessment:<br>Recommended or Standard"]
    
    A --> D["Additional Notes"]
    D --> D1["Special Features"]
    D --> D2["Limitations"]
```

Sources: [README.md:18-24](), [README.md:52-54]()

### Understanding the Site Classification System

The repository uses a consistent tagging system to classify AI tools:

| Tag | Meaning |
|-----|---------|
| 🆕 | Recently updated |
| ⭐ | Recommended |
| 😄 | Free to use |
| 🔑 | Requires login or password |
| ✈️ | Requires international network access |

Your contribution should include suggestions for the appropriate tags based on the site's characteristics.

Sources: [README.md:52-54]()

### Site Categories

When suggesting a new site, consider which of the following categories it best fits into:

```mermaid
flowchart TD
    A["AI Tool Categories"] --> B["ChatGPT Sites"]
    A --> C["AI Painting Sites"]
    A --> D["Domestic AI Large Models"]
    A --> E["Foreign AI Large Models"]
    A --> F["Office Tools"]
    A --> G["AI Programming Tools"]
    A --> H["AI Life Tools"]
    A --> I["ChatGPT Applications"]
    A --> J["AI Navigation Sites"]
    
    B --> B1["Mirror sites and ChatGPT alternatives"]
    C --> C1["AI image generation tools"]
    D --> D1["Chinese language models"]
    E --> E1["Non-Chinese language models"]
    F --> F1["Productivity and document tools"]
    G --> G1["Code generation and programming assistants"]
    H --> H1["General lifestyle AI tools"]
    I --> I1["Applications built on top of ChatGPT"]
    J --> J1["Directories and listings of AI tools"]
```

Sources: [README.md:58-1883]()

## Contribution Review Process

Once you submit a contribution, it goes through the following review process:

```mermaid
flowchart LR
    A["Contribution Submitted"] --> B["Initial Review by Maintainers"]
    B --> C1["Approved"]
    B --> C2["Needs Additional Information"]
    B --> C3["Rejected"]
    
    C1 --> D1["Added to README.md"]
    C2 --> D2["Maintainer Requests More Details"]
    D2 --> E["Contributor Provides Information"]
    E --> B
    
    D1 --> F["Site Appears in Repository"]
    F --> G["Periodic Verification of Site Status"]
```

Sources: [README.md:1930-1934]()

## Example of a Good Contribution

Here's an example of what a good site submission in a GitHub issue might look like:

```
Site URL: https://example-ai-tool.com
Site Name: Example AI Assistant
Brief Description: Free chatbot with support for multiple languages and document analysis
Suggested Category: ChatGPT Sites
Access Type: Free to use, no login required
Special Features: Supports document upload and analysis
```

## Site Entry Format

Sites in the repository are formatted in HTML tables with the following structure:

| # | Icon | Name | Description | Link |
|---|------|------|-------------|------|
| Number | Site favicon | Site name linked to URL | Brief description | Quick link |

The repository maintainers will handle the formatting and favicon inclusion when adding your suggested site.

Sources: [README.md:18-24]()

## Best Practices for Contributors

1. **Check for duplicates**: Before submitting, search the repository to ensure the site isn't already listed.
2. **Test the site**: Verify the site is functional before submitting.
3. **Be descriptive**: Provide a clear, concise description of the site's purpose and features.
4. **Use appropriate tags**: Suggest the correct classification tags for your submission.
5. **Provide complete information**: Include all necessary details to make the review process efficient.

## Getting Help

If you have questions about the contribution process, you can:

1. Review this documentation
2. Open a GitHub issue with your question
3. Check existing issues for similar questions

## Conclusion

Your contributions help maintain the carrot repository as a valuable resource for the AI community. Whether you're submitting new sites, reporting issues, or suggesting improvements, your efforts help keep this directory comprehensive and up-to-date.

Thank you for contributing to the Free ChatGPT Site List!
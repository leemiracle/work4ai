<!-- source: DeepWiki mcp.deepwiki.com · repo google/deepdream · page 5 License and Contribution · fetched 2026-11-19 -->

# License and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the licensing framework governing the Google DeepDream repository and outlines guidelines for contributing to and sharing work derived from this project. It specifies which licenses apply to different components of the repository and explains the requirements for compliance when using, modifying, or distributing these components.

## License Structure Overview

The Google DeepDream repository employs a dual licensing approach, with separate licenses for code and visual content:

```mermaid
flowchart TD
    subgraph "DeepDream Repository Components"
        code["Code Components<br>dream.ipynb"]
        images["Image Components<br>flowers.jpg<br>sky1024px.jpg"]
    end

    subgraph "License Framework"
        apache["Apache License 2.0"]
        cc["Creative Commons<br>Attribution-ShareAlike 3.0"]
    end

    code --> apache
    images --> cc
```

Sources: [LICENSE:1-5]()

## Code License: Apache License 2.0

All code within the repository is licensed under the Apache License 2.0. This is a permissive free software license that allows users to:

- Use the code for any purpose
- Modify the code
- Distribute the original or modified versions
- Sublicense and/or sell copies

### Key Requirements

When using or modifying code from this repository, you must:

1. Include a copy of the Apache License 2.0
2. Add clear notices stating that you changed the files (if applicable)
3. Retain all copyright, patent, trademark, and attribution notices from the source form

### License Application

The Apache License 2.0 specifically applies to:
- The main implementation file (`dream.ipynb`)
- Any other code elements in the repository

```mermaid
graph TD
    subgraph "Apache License 2.0 Application"
        direction LR
        apache_license["Apache License 2.0"]
        code_file["dream.ipynb"]
        
        apache_license -->|"Governs"| code_file
    end
    
    subgraph "Key Permissions"
        direction TB
        use["Use"]
        modify["Modify"]
        distribute["Distribute"]
        sublicense["Sublicense"]
    end
    
    apache_license -->|"Grants"| use
    apache_license -->|"Grants"| modify
    apache_license -->|"Grants"| distribute
    apache_license -->|"Grants"| sublicense
```

Sources: [LICENSE:7-207]()

## Image License: Creative Commons Attribution-ShareAlike 3.0

All images and derivatives in the repository are licensed under Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0). This license allows users to:

- Share — copy and redistribute the material in any medium or format
- Adapt — remix, transform, and build upon the material for any purpose, even commercially

### Key Requirements

When using or adapting images from this repository, you must:

1. **Attribution** — You must give appropriate credit, provide a link to the license, and indicate if changes were made
2. **ShareAlike** — If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original

### Original Image Attribution

The sky image used in the repository is originally by Mohammed Tawsif Salam, sourced from Wikipedia. When using derivatives of this image, proper attribution should be maintained.

### License Application

The CC BY-SA 3.0 specifically applies to:
- Sample images (`flowers.jpg`, `sky1024px.jpg`)
- Any derivative images generated using the DeepDream algorithm

```mermaid
graph TD
    subgraph "Creative Commons License Application"
        direction LR
        cc_license["CC BY-SA 3.0"]
        sample_images["Sample Images<br>flowers.jpg<br>sky1024px.jpg"]
        derivative_images["Derivative Images<br>Generated with DeepDream"]
        
        cc_license -->|"Governs"| sample_images
        cc_license -->|"Governs"| derivative_images
    end
    
    subgraph "Attribution Requirements"
        direction TB
        credit["Credit Original Author"]
        link_license["Link to License"]
        indicate_changes["Indicate Changes"]
    end
    
    cc_license -->|"Requires"| credit
    cc_license -->|"Requires"| link_license
    cc_license -->|"Requires"| indicate_changes
    cc_license -->|"Requires"| share_alike["Use Same License for Derivatives"]
```

Sources: [LICENSE:221-517]()

## Contribution Guidelines

While the repository does not explicitly outline formal contribution processes, sharing and building upon the DeepDream concept is encouraged.

### Sharing Your Results

If you create images using the DeepDream code, you are encouraged to:

1. Share them on social platforms using the **#deepdream** hashtag
2. Ensure proper attribution of the original code and its authors
3. Apply the appropriate license to your contributions

```mermaid
sequenceDiagram
    participant User
    participant Repository as "DeepDream Repository"
    participant SocialMedia as "Social Media Platforms"
    
    User->>Repository: Clone repository
    User->>Repository: Run dream.ipynb
    Repository->>User: Generate dream-like images
    User->>User: Apply appropriate attribution
    User->>SocialMedia: Share with #deepdream hashtag
    Note over User,SocialMedia: Maintain CC BY-SA 3.0 license for images
```

Sources: [README.md:10]()

### Repository Authors

The DeepDream repository was created by the following authors from Google:

- Alexander Mordvintsev (moralex@google.com)
- Michael Tyka (@mtyka)
- Christopher Olah (colah@google.com)

When referring to the original work, it is appropriate to credit these authors.

Sources: [README.md:12-14]()

## License Compliance Table

| Component | License | Key Requirements |
|-----------|---------|------------------|
| Code (`dream.ipynb`) | Apache License 2.0 | Include license copy, state changes, retain notices |
| Sample Images | CC BY-SA 3.0 | Attribution, ShareAlike |
| Generated Images | CC BY-SA 3.0 | Attribution to original authors, ShareAlike |

## Related Wiki Pages

For technical implementation details of the DeepDream algorithm, see [Technical Implementation](#2).

For usage instructions on how to run the notebook, see [Usage Guide](#3).

Sources: [LICENSE:1-5](), [README.md:10]()
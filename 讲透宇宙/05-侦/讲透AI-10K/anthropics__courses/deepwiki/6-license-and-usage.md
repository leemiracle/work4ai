<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/courses · page 6 License and Usage · fetched 2026-11-19 -->

# License and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the licensing terms, permitted usage, and restrictions that apply to the Anthropic courses repository. It explains how you can legally use, share, and adapt the educational materials while respecting copyright and attribution requirements.

## License Overview

The Anthropic courses repository is licensed under the **Creative Commons Attribution-NonCommercial 4.0 International Public License** (CC BY-NC 4.0). This license governs all content contained within the repository, including educational materials, code examples, and documentation.

```mermaid
flowchart TD
    A["Anthropic Courses Repository"] --> B["CC BY-NC 4.0 License"]
    B --> C["Attribution Requirement"]
    B --> D["NonCommercial Restriction"]
    B --> E["Share-Alike Not Required"]
    B --> F["Modification Permitted"]

    C --> G["Must credit Anthropic"]
    C --> H["Must indicate changes"]
    C --> I["Must link to license"]

    D --> J["Personal use"]
    D --> K["Educational use"]
    D --> L["Research use"]
    D --> M["No commercial use"]
```

**Title: License Components and Requirements**

Sources: [LICENSE:1-407]()

## What You Can Do

Under the CC BY-NC 4.0 license, you are permitted to:

1. **Use the materials** for personal learning, educational purposes, and non-commercial research
2. **Share the materials** with others for non-commercial purposes
3. **Adapt the materials** by modifying, transforming, or building upon them for non-commercial purposes
4. **Use the materials in any medium or format**, whether now known or created in the future
5. **Make technical modifications** necessary to use the materials with different technologies

```mermaid
flowchart LR
    A["Users"] --> B["Permitted Actions"]
    
    B --> C["Use"]
    B --> D["Share"]
    B --> E["Adapt"]
    
    C --> C1["Personal Learning"]
    C --> C2["Academic Teaching"]
    C --> C3["Non-profit Training"]
    
    D --> D1["Distribute to Students"]
    D --> D2["Share with Colleagues"]
    D --> D3["Include in Non-commercial Presentations"]
    
    E --> E1["Create Derivative Works"]
    E --> E2["Translate Materials"]
    E --> E3["Expand Examples"]
```

**Title: Permitted Usage Pathways**

Sources: [LICENSE:144-156](), [LICENSE:175-190]()

## Restrictions

The following restrictions apply to the usage of materials in this repository:

1. **No Commercial Use**: You cannot use the materials primarily for commercial advantage or monetary compensation
2. **No Additional Restrictions**: You cannot apply legal terms or technological measures that legally restrict others from doing anything the license permits

### Commercial Use Definition

The license defines "NonCommercial" as "not primarily intended for or directed towards commercial advantage or monetary compensation." For clarity, this means you cannot:

- Sell the materials or derivative works
- Use the materials in commercial training programs that charge fees
- Include the materials in commercial products or services

Sources: [LICENSE:116-122](), [LICENSE:151-155]()

## Attribution Requirements

When sharing or adapting the materials, you must provide appropriate attribution by:

1. Identifying Anthropic as the creator of the materials
2. Including a copyright notice
3. Including a notice that refers to the CC BY-NC 4.0 license
4. Providing a link to the license
5. Indicating if you have modified the materials

This attribution should be provided in a reasonable manner based on the medium and context in which you are sharing the materials.

### Attribution Example

```
This material is adapted from Anthropic's courses repository 
(https://github.com/anthropics/courses), licensed under CC BY-NC 4.0 
(https://creativecommons.org/licenses/by-nc/4.0/).
Modifications: [describe your changes if applicable]
```

Sources: [LICENSE:227-267]()

## Course-Specific Usage

The repository contains five educational courses that are all subject to the same license terms:

| Course Name | Purpose | Usage Context |
|-------------|---------|---------------|
| API Fundamentals | Teaching essentials of working with Claude SDK | Learning API interactions, parameters, etc. |
| Prompt Engineering Tutorial | Step-by-step guide to key prompting techniques | Learning prompt engineering principles |
| Real World Prompting | Complex real-world prompt applications | Applying techniques to realistic scenarios |
| Prompt Evaluations | Writing production prompt evaluations | Quality measurement for prompt systems |
| Tool Use | Implementation of tool use in workflows | Extending Claude's capabilities |

All examples use Claude 3 Haiku by default to keep API costs down for learners, but you may substitute other Claude models as needed.

Sources: [README.md:3-11]()

## Course Repository Structure

The relationship between the different courses and their licensing is illustrated below:

```mermaid
graph TD
    A["Anthropic Courses Repository"] --> B["LICENSE File"]
    A --> C["Course Materials"]
    
    B --> B1["CC BY-NC 4.0"]
    
    C --> D["API Fundamentals"]
    C --> E["Prompt Engineering Tutorial"]
    C --> F["Real World Prompting"]
    C --> G["Prompt Evaluations"]
    C --> H["Tool Use"]
    
    B1 --> D
    B1 --> E
    B1 --> F
    B1 --> G
    B1 --> H
    
    D --> D1["Code Examples"]
    D --> D2["Documentation"]
    D --> D3["Tutorials"]
    
    E --> E1["Interactive Exercises"]
    E --> E2["Technique Guides"]
    
    F --> F1["Case Studies"]
    F --> F2["Practical Applications"]
    
    G --> G1["Evaluation Methods"]
    G --> G2["Quality Metrics"]
    
    H --> H1["Integration Patterns"]
    H --> H2["Implementation Examples"]
```

**Title: Repository Structure and License Application**

Sources: [README.md:3-11](), [LICENSE:104-113]()

## Modifying and Adapting Materials

You are allowed to modify and adapt the materials from this repository, with the following conditions:

1. Your adaptations must also be shared under non-commercial terms
2. You must clearly indicate that you've modified the original materials
3. You cannot use Anthropic's name or logo in a way that suggests endorsement of your adaptations
4. Your modifications must not substantially alter the educational intent of the materials

When sharing your adaptations, make sure to respect the attribution requirements outlined above.

Sources: [LICENSE:251-252](), [LICENSE:269-271]()

## Disclaimer and Liability

The materials in this repository are provided "as-is" and "as-available" without warranties of any kind. Anthropic makes no representations or warranties concerning the materials, including their accuracy, fitness for a particular purpose, or non-infringement.

Anthropic will not be liable for any losses, costs, expenses, or damages arising from the use of these materials.

Sources: [LICENSE:299-323]()

## Term and Termination

The license applies for the term of the copyright and similar rights licensed. However, if you fail to comply with the license terms, your rights under this license terminate automatically.

If your right to use the materials has terminated and you cure the violation within 30 days of discovery, your rights are reinstated automatically.

Sources: [LICENSE:326-352]()

## Additional Resources

For more information about:

- Learning to use Claude with the materials: see [API Fundamentals](#2)
- Practical prompt engineering techniques: see [Prompt Engineering Techniques](#3)
- How to evaluate prompts: see [Prompt Evaluations](#4)
- Real-world applications: see [Real World Applications](#5)

Sources: [README.md:3-11]()
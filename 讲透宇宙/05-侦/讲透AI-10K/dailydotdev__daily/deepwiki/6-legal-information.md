<!-- source: DeepWiki mcp.deepwiki.com · repo dailydotdev/daily · page 6 Legal Information · fetched 2026-11-19 -->

# Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides essential information about the licensing and legal considerations for the daily.dev project. Understanding these legal aspects is crucial for users, contributors, and developers who wish to interact with or build upon the daily.dev codebase.

## License Overview

The daily.dev repository is licensed under the GNU Affero General Public License version 3.0 (AGPL-3.0). This license was specifically chosen to maintain the open-source nature of the project while ensuring that modifications to the code remain available to the community.

```mermaid
flowchart TD
    subgraph "daily.dev Project"
        MainRepo["Main Repository\n(daily)"]
        AppsRepo["Frontend Monorepo\n(apps)"]
        DocsRepo["Documentation\n(docs)"]
        ActionRepo["GitHub Action\n(action-devcard)"]
    end
    
    License["GNU Affero General\nPublic License v3.0"]
    
    MainRepo --> License
    AppsRepo --> License
    DocsRepo --> License
    ActionRepo --> License
    
    License --> Permissions["Permissions:\n- Use\n- Modify\n- Distribute\n- Patent Rights"]
    License --> Conditions["Conditions:\n- License & Copyright Notice\n- State Changes\n- Disclose Source\n- Network Use is Distribution\n- Same License"]
    License --> Limitations["Limitations:\n- Liability\n- Warranty"]
```

Sources: [README.md:143-143](), [LICENSE:1-662]()

## AGPL-3.0 License Explained

The GNU Affero General Public License version 3.0 is a copyleft license that requires anyone who distributes the code or a derivative work to make the source available under the same license. The key distinguishing feature of the AGPL compared to other GPL licenses is the "network use" provision.

### Key Features of AGPL-3.0

| Feature | Description | Relevant License Section |
|---------|-------------|--------------------------|
| Freedom to Use | Users can run the software for any purpose | Section 2 |
| Freedom to Study | Users can study how the program works | Sections 1-2 |
| Freedom to Modify | Users can modify the software | Sections 2, 5 |
| Freedom to Share | Users can distribute copies | Sections 4, 6 |
| Network Use Provision | Modified code must be available to users interacting over a network | Section 13 |
| Source Code Provision | Source code must be made available when distributing the program | Sections 5, 6 |
| Same License | Derivative works must be distributed under the same license | Section 5(c) |

Sources: [LICENSE:60-619]()

## License Implications

The AGPL-3.0 license has different implications depending on how you interact with the daily.dev project:

```mermaid
flowchart TD
    Interact["How do you interact\nwith daily.dev?"]
    
    Interact --> User["User: Just using\nthe extension/webapp"]
    Interact --> Contributor["Contributor: Making\nchanges to the code"]
    Interact --> Incorporator["Incorporator: Using code\nin another project"]
    
    User --> UserObligations["No special obligations\nunder AGPL-3.0"]
    
    Contributor --> ContributorObligations["Must:\n- Keep license notices\n- Provide source code\n- Document changes"]
    
    Incorporator --> IncorporatorObligations["Must:\n- License entire project under AGPL-3.0\n- Provide complete source code\n- Include original copyright notices\n- Disclose modifications"]
```

Sources: [LICENSE:142-231](), [LICENSE:395-421]()

### For Users

If you are simply using daily.dev as an end user (through browser extensions or the web application), the AGPL-3.0 license does not impose any special obligations on you. You are free to use the software as intended.

### For Contributors

If you modify daily.dev code and distribute those modifications (including by making a pull request):

- You must keep all copyright notices and license texts intact
- You must clearly mark what you changed and when
- Your modifications must also be licensed under AGPL-3.0
- You must make the complete source code available

### For Developers Incorporating Code

If you want to incorporate parts of daily.dev code into your own project:

- Your entire project must be released under AGPL-3.0 or a compatible license
- You must disclose the source code of your entire application when you distribute it
- If your application is accessed over a network (like a web application), users must be able to download its source code

This last point is particularly important: if you run a modified version of daily.dev code on a server and users interact with it through a network, you must provide those users with a way to download the source code of your modified version.

Sources: [LICENSE:540-559]()

## License Compliance

Ensuring compliance with the AGPL-3.0 license involves several key responsibilities:

1. **Attribution**: Always retain copyright notices, license texts, and disclaimers in all copies of the code.

2. **Disclosure**: Clearly indicate which parts of the code have been modified, when, and by whom.

3. **Source Code Availability**: Make the complete source code available when distributing the software or when users interact with it over a network.

4. **License Consistency**: Ensure that the entire work, including any modifications, is licensed under AGPL-3.0.

### Practical Steps for Compliance

| Action | Requirement |
|--------|-------------|
| Forking or cloning the repository | No special requirements |
| Making private modifications | No special requirements as long as you don't distribute or allow network access |
| Contributing to daily.dev | Code must be AGPL-3.0 compatible |
| Distributing modified code | Must make complete source code available under AGPL-3.0 |
| Running modified code on a server | Must offer users a way to download the complete modified source code |

Sources: [LICENSE:184-231](), [LICENSE:540-559]()

## Legal Files in the Repository

The main legal documentation in the repository consists of:

- **LICENSE file**: The complete text of the GNU Affero General Public License version 3.0.
- **README.md**: Contains a brief mention of the license in the footer section.

```mermaid
classDiagram
    class "Repository Structure" {
        +README.md
        +LICENSE
    }
    
    class "README.md" {
        +Project description
        +Installation instructions
        +License declaration
    }
    
    class "LICENSE" {
        +Full AGPL-3.0 text
        +Terms and conditions
        +Permissions
        +Limitations
    }
    
    "Repository Structure" --> "README.md"
    "Repository Structure" --> "LICENSE"
```

Sources: [README.md:143-143](), [LICENSE:1-662]()

## Additional Legal Considerations

### Contributions

By contributing to the daily.dev project, you agree that your contributions will be licensed under the same AGPL-3.0 license. This ensures that all parts of the codebase maintain a consistent licensing approach.

### Trademark and Branding

While the code is open source under AGPL-3.0, the daily.dev name, logo, and brand assets may be subject to separate trademark protections. The license does not automatically grant rights to use these assets in ways that might cause confusion about the origin of the software.

For information about visual assets and branding guidelines, see the Visual Assets & Branding page [Visual Assets & Branding](#5).

Sources: [README.md:15-15]()

## Summary

The AGPL-3.0 license ensures that daily.dev remains open source and that all modifications and derivatives also remain open source. This approach aligns with daily.dev's mission to create a platform that benefits the developer community as a whole. When using, modifying, or distributing the daily.dev codebase, always be mindful of the license requirements to ensure legal compliance.

Sources: [README.md:143-143](), [LICENSE:1-662]()
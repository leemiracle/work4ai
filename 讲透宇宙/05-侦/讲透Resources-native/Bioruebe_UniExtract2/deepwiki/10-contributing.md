<!-- source: DeepWiki mcp.deepwiki.com · repo Bioruebe/UniExtract2 · page 10 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [todo.txt](todo.txt)

</details>



This page provides comprehensive guidance for individuals interested in contributing to Universal Extractor 2 (UniExtract2). Universal Extractor 2 is an open-source project that welcomes contributions from the community in various forms, including code, translations, bug reports, and feature suggestions.

For specific information about creating translations, see [Translation Contribution](#10.1). For details on developing plugins, see [Plugin Development](#10.2).

## Ways to Contribute

There are several ways you can contribute to Universal Extractor 2:

```mermaid
graph TD
    A["Contribution Types"] --> B["Code Contributions"]
    A --> C["Translations"]
    A --> D["Bug Reports"]
    A --> E["Feature Suggestions"]
    A --> F["Documentation"]
    
    B --> G["Pull Requests on GitHub"]
    C --> H["Language Files in /lang/*.ini"]
    D --> I["GitHub Issues"]
    D --> J["In-app Feedback"]
    E --> K["GitHub Issues"]
    F --> L["Wiki Improvements"]
```

| Contribution Type | Description | How to Contribute |
|-------------------|-------------|-------------------|
| Code Contributions | Enhancing functionality, fixing bugs, or improving performance | Fork repository, make changes, submit pull request |
| Translations | Help translate the application to different languages | Update language files in `/lang` directory |
| Bug Reports | Identify and report issues | Submit GitHub issue or use in-app feedback |
| Feature Suggestions | Propose new features or improvements | Create GitHub issue with detailed description |
| Documentation | Improve or expand documentation | Submit pull request with documentation changes |

Sources: README.md:117-121, README.md:96-102

## Building from Source

Before contributing code to Universal Extractor 2, you'll need to set up a development environment and build the project from source.

```mermaid
flowchart TD
    A["Install AutoIt"] --> B["Clone Repository"]
    B --> C["Open UniExtract.au3 in SciTE"]
    C --> D["Run Program F5"]
    D --> E["Download Program Files"]
    E --> F["Install Beta Updates"]
    F --> G["Rebuild if Necessary"]
```

### Prerequisites

- [AutoIt](https://www.autoitscript.com/site/autoit/downloads/) - Required to compile and run the source code
- [SciTE](https://www.autoitscript.com/site/autoit-script-editor/downloads/) - Optional but recommended for debugging

### Build Steps

1. Clone the repository or download a snapshot
2. Open `UniExtract.au3` in SciTE
   - Press F5 to run in debug mode (with real-time logging in the console)
   - Press F7 to build an executable file
   - Alternatively, run UniExtract.au3 through Aut2Exe
3. Download the necessary program files:
   - Run the program
   - When prompted that program files are incomplete, select "No"
   - Go to Edit/Preferences and check "Install beta updates"
   - When the update notification appears (or manually check via Help/Check for Updates), select "Yes"
4. If the main executable gets overwritten during the update, rebuild it

Sources: README.md:103-114

## Project Architecture

Understanding the code architecture will help you contribute more effectively to the project.

```mermaid
graph TD
    A["UniExtract.au3\n(Core System)"] --> B["File Detection System"]
    A --> C["Extraction Engine"]
    A --> D["GUI System"]
    A --> E["Localization System\n(/lang/*.ini)"]
    A --> F["Update System"]
    
    B --> I["TrID Detection"]
    B --> J["Exeinfo PE Analysis"]
    B --> K["PEiD Signatures"]
    
    C --> G["Helper Binaries\n(/bin/* executables)"]
    C --> H["Plugin System\n(/def/*.ini)"]
    
    E --> L["Localization Files\n(/lang/*.ini)"]
    
    F --> M["UniExtractUpdater"]
    F --> N["Helper Binary Updates"]
    
    D --> O["GUI Scaling Functions"]
    D --> P["Context Menu Integration"]
```

The diagram above shows the main components of Universal Extractor 2. The core system controls several subsystems that handle file detection, extraction, user interface, localization, and updates.

Sources: High-level architecture overview from provided system diagrams

## Reporting Bugs

Effective bug reporting helps improve Universal Extractor 2. There are three main ways to report issues:

```mermaid
flowchart TD
    A["Bug Discovered"] --> B{"Type of Issue?"}
    B -->|"Feature Request/\nGeneral Problem"| C["GitHub Issue"]
    B -->|"Failed Extraction"| D["In-app Feedback"]
    B -->|"No GitHub Account"| E["Email Contact"]
    C --> F["Issue Tracked\nand Resolved"]
    D --> F
    E --> F
```

1. **GitHub Issues**: Preferred for feature requests, suggestions, and general technical problems
2. **In-app Feedback**: Select "Give feedback" from the "Help" menu. This is best for reporting failed extractions as it automatically includes debug information
3. **Direct Email**: For users without a GitHub account

When reporting bugs, include:
- Universal Extractor version
- Operating system
- Steps to reproduce
- Error messages
- File type (for extraction problems)

Sources: README.md:96-102

## Contributing Translations

Translations are a valuable contribution to Universal Extractor 2. The application supports multiple languages through files in the `/lang` directory.

```mermaid
flowchart TD
    A["Choose Language"] --> B{"Language File\nExists?"}
    B -->|"Yes"| C["Open Existing File\n(/lang/YourLanguage.ini)"]
    B -->|"No"| D["Copy /lang/English.ini\nto /lang/NewLanguage.ini"]
    C --> E["Find Empty Strings\nin INI File"]
    D --> F["Translate All Strings"]
    E --> G["Translate Missing Strings"]
    F --> H["Submit Translation"]
    G --> H
    H --> I["Pull Request on GitHub"]
    H --> J["Email Translation File"]
```

### Translation Process

1. Check if a translation file already exists in the `/lang` directory for your language
2. If yes, open the file and look for empty strings that need translation
3. If no, create a new file by copying English.ini and renaming it to your language
4. Use English.ini or German.ini as reference (they are always up-to-date)
5. Submit your translation either via GitHub pull request or email

For more detailed information about contributing translations, see the [Translation Contribution](#10.1) page.

Sources: README.md:117-118

## Contributing Code

Code contributions to Universal Extractor 2 are made through pull requests on GitHub.

### Development Workflow

1. Fork the repository
2. Create a branch for your feature or bug fix
3. Make your changes
4. Test thoroughly
5. Submit a pull request with a clear description

### Common Development Tasks

The `todo.txt` file contains a list of pending improvements and known issues that need attention. These are categorized into:

- Unpacker changes
- New unpackers to add
- Extraction logic updates
- Usability improvements
- Bug fixes
- Long-term features

If you're looking for a place to start contributing, fixing one of the known bugs in the `todo.txt` file is a good option.

Sources: todo.txt:1-67

## Plugin Development

Universal Extractor 2 uses a plugin system to support various file formats. Plugins are defined in `.ini` files in the `def` directory.

For detailed information about developing plugins, see the [Plugin Development](#10.2) page.

Sources: High-level architecture overview from provided system diagrams

## License Information

```mermaid
flowchart TD
    A["Universal Extractor 2\nLicense Structure"] --> B["Main Program (GPLv2)"]
    A --> C["Original Code\n(BSD 3-clause option)"]
    A --> D["Third-party Components\n(Various Licenses)"]
    D --> E["Some Extractors\n(No Commercial Use)"]
    D --> F["Open Source\nComponents"]
```

Universal Extractor 2 is licensed under the GNU General Public License version 2 (GPLv2). Before contributing, ensure you understand:

- Your contributions will also be under the GPLv2 license
- Code written from scratch (not under copyleft) can also be used under the terms of a BSD 3-clause license
- The project includes third-party software with different licenses; some extractors do not allow commercial use

The full license text can be found in the LICENSE file in the repository.

Sources: README.md:122-130, LICENSE

## Best Practices for Contributors

To ensure your contributions are accepted and integrated smoothly:

1. **Follow existing code style**: Maintain consistency with the existing codebase
2. **Document your changes**: Add comments to explain complex logic
3. **Test thoroughly**: Ensure your changes work correctly across different scenarios
4. **Keep changes focused**: Each pull request should address a single issue or feature
5. **Communicate**: Discuss significant changes before implementing them

By following these guidelines, you'll help maintain the quality and reliability of Universal Extractor 2.

Sources: README.md:117-121

---


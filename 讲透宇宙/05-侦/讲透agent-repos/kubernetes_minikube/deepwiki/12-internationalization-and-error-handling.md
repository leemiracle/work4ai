<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes/minikube · page 12 Internationalization and Error Handling · fetched 2026-11-19 -->

# Internationalization and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/content/en/docs/contrib/tests.en.md](site/content/en/docs/contrib/tests.en.md)
- [translations/de.json](translations/de.json)
- [translations/el.json](translations/el.json)
- [translations/es.json](translations/es.json)
- [translations/fr.json](translations/fr.json)
- [translations/id.json](translations/id.json)
- [translations/ja.json](translations/ja.json)
- [translations/ko.json](translations/ko.json)
- [translations/pl.json](translations/pl.json)
- [translations/ru.json](translations/ru.json)
- [translations/strings.txt](translations/strings.txt)
- [translations/zh-CN.json](translations/zh-CN.json)

</details>



This document describes the internationalization (i18n) system and structured error handling in minikube. The i18n system allows users worldwide to interact with minikube in their preferred language, while the error handling system provides consistent, helpful error messages with actionable troubleshooting information. Both systems work together to deliver translated error messages with context-specific guidance.

## Translation System Overview

Minikube implements internationalization through a JSON-based translation system managed in the `translations/` directory. English is the source language, and translations for multiple languages are stored in separate JSON files with mappings from original English strings to their translated equivalents.

### Translation Lookup Flow

Title: Message Translation and Rendering Pipeline

```mermaid
flowchart TD
    A["User Input"] --> B["Command Processing"]
    B --> C["Message Generation"]
    C --> D{"Detect User Locale\nLANG env var"}
    D -- "Locale Found" --> E["Load Translation File\ntranslations/XX.json"]
    D -- "No Locale / en" --> H["Use English String"]
    E --> F{"Translation Exists\nin JSON?"}
    F -- "Yes" --> G["Apply Template Variables\nReplace {{.var}}"]
    F -- "No / Empty" --> H
    G --> I["Display Translated Message"]
    H --> J["User Output"]
    I --> J
```

The translation system reads the user's locale from environment variables (typically `LANG` or `LC_MESSAGES`) and loads the corresponding translation file from `translations/`. If no translation exists for a string, the original English text is displayed.

Sources: [translations/zh-CN.json:1-100](), [translations/fr.json:1-50]()

## Translation Files Structure

Translations are stored in JSON files in the `translations` directory. Each language has its own file with a language code as the filename (e.g., `zh-CN.json` for Chinese, `fr.json` for French).

```mermaid
graph TD
    A["translations/\nDirectory"] --> B["zh-CN.json\n(Chinese)"]
    A --> C["fr.json\n(French)"]
    A --> D["ja.json\n(Japanese)"]
    A --> E["de.json\n(German)"]
    A --> F["ko.json\n(Korean)"]
    A --> G["es.json\n(Spanish)"]
    A --> H["pl.json\n(Polish)"]
    A --> I["ru.json\n(Russian)"]
    
    subgraph "JSON Structure"
    J["English String → Translated String"]
    K["Template Variables Preserved"]
    end
```

Sources: [translations/zh-CN.json:1-10](), [translations/fr.json:1-10](), [translations/ja.json:1-10](), [translations/de.json:1-10](), [translations/ko.json:1-10](), [translations/es.json:1-10](), [translations/pl.json:1-10](), [translations/ru.json:1-10]()

## Translation Format

Each language file contains key-value pairs where:
- The key is the original English string
- The value is the translated string in the target language

### Template Variables

The translation system supports template variables using Go's text templating syntax with `{{.variable_name}}` format. These variables are preserved in translations to ensure proper substitution of dynamic content.

```json
"Creating {{.driver_name}} VM (CPUs={{.number_of_cpus}}, Memory={{.memory_size}}MB, Disk={{.disk_size}}MB) ..."
```

Becomes in Chinese:
```json
"正在创建 {{.driver_name}} 虚拟机（CPUs={{.number_of_cpus}}，Memory={{.memory_size}}MB, Disk={{.disk_size}}MB）..."
```

Sources: [translations/zh-CN.json:170-172](), [translations/fr.json:147-149]()

## Supported Languages

Minikube currently supports the following languages:

| Language | File |
|----------|------|
| Chinese (Simplified) | zh-CN.json |
| French | fr.json |
| Japanese | ja.json |
| German | de.json |
| Korean | ko.json |
| Spanish | es.json |
| Polish | pl.json |
| Russian | ru.json |

Sources: [translations/zh-CN.json:1-2](), [translations/fr.json:1-2](), [translations/ja.json:1-2](), [translations/de.json:1-2](), [translations/ko.json:1-2](), [translations/es.json:1-2](), [translations/pl.json:1-2](), [translations/ru.json:1-2]()

## Translation Coverage by Language

The translation coverage varies by language. Below is a table showing approximate translation completion percentages based on the number of translated strings:

| Language | Approximate Coverage |
|----------|---------------------|
| Chinese (Simplified) | High |
| French | High |
| Japanese | Medium-High |
| German | Medium |
| Korean | Medium |
| Spanish | Medium-Low |
| Polish | Medium-Low |
| Russian | Low |

Sources: [translations/zh-CN.json:1-300](), [translations/fr.json:1-154](), [translations/ja.json:1-141](), [translations/de.json:1-90](), [translations/ko.json:1-100](), [translations/es.json:1-75](), [translations/pl.json:1-80](), [translations/ru.json:1-40]()

## Structured Error Handling System

Minikube implements a structured error handling system that provides users with actionable error messages, troubleshooting advice, and relevant documentation links. This system integrates with the internationalization layer to deliver localized error messages.

### Error Message Structure

Error messages in minikube follow a consistent structure with multiple components:

Title: Error Message Components and Flow

```mermaid
flowchart LR
    A["Error Occurrence"] --> B["Error Context\nDriver, Operation, etc"]
    B --> C["Error Message Key\nEnglish string"]
    C --> D["Translation Lookup\ntranslations/*.json"]
    D --> E["Template Variable\nSubstitution"]
    E --> F["Advice/Steps\nTroubleshooting info"]
    F --> G["Documentation URL\nminikube.sigs.k8s.io"]
    G --> H["Formatted Error\nOutput to User"]
```

Each error typically includes:
1. **Error Description**: What went wrong
2. **Context Variables**: Dynamic information like driver names, file paths, resource values
3. **Troubleshooting Steps**: Specific actions to resolve the issue
4. **Documentation Links**: URLs for further reading

Sources: [translations/zh-CN.json:40-50](), [translations/fr.json:40-50]()

### Error Categories

Minikube errors are categorized by their context and severity. Common error categories include:

| Category | Examples | Translation Keys |
|----------|----------|------------------|
| **Driver Issues** | VPN/firewall interference, driver conflicts, driver not found | `"A VPN or firewall is interfering..."`, `"Another hypervisor...is conflicting with KVM"` |
| **Resource Constraints** | Insufficient CPU/memory, disk space issues | `"Docker Desktop has less than 2 CPUs configured"`, `"Docker Desktop only has {{.size}}MiB available"` |
| **Network Issues** | Image repository access, proxy configuration | `"A firewall is blocking Docker..."`, `"A firewall is likely blocking minikube from reaching the internet"` |
| **Configuration Errors** | Invalid flags, incompatible settings | `"--network flag is only valid with..."`, `"Cannot use both --output and --format options"` |
| **State Issues** | Cluster doesn't exist, profile not found | `"\"{{.name}}\" profile does not exist"`, `"\"{{.machineName}}\" does not exist"` |

Sources: [translations/zh-CN.json:47-52](), [translations/zh-CN.json:214-220](), [translations/zh-CN.json:91-95]()

### Multi-Step Error Messages

Many errors include detailed, step-by-step instructions for resolution. These instructions are fully translated and maintain formatting across languages:

Title: Multi-Step Error Resolution Flow

```mermaid
sequenceDiagram
    participant User
    participant minikube as "minikube CLI"
    participant ErrorSystem as "Error Handler"
    participant TranslationFiles as "translations/*.json"
    
    User->>minikube: Execute command
    minikube->>minikube: Operation fails
    minikube->>ErrorSystem: Generate error with steps
    ErrorSystem->>TranslationFiles: Lookup error message key
    TranslationFiles-->>ErrorSystem: Return translated template
    ErrorSystem->>ErrorSystem: Insert context variables
    ErrorSystem-->>minikube: Formatted error with steps
    minikube-->>User: Display numbered steps
    Note over User: Step 1: Action<br/>Step 2: Action<br/>Step 3: Action
```

Example error with steps (Docker resource configuration):

```
1. Click on "Docker for Desktop" menu icon
2. Click "Preferences"
3. Click "Resources"
4. Increase "CPUs" slider bar to 2 or higher
5. Click "Apply & Restart"
```

This exact structure is maintained in all translations, preserving numbered lists and formatting.

Sources: [translations/zh-CN.json:41-44](), [translations/fr.json:37-40](), [translations/ja.json:35-38]()

## Types of Translated Content

The minikube internationalization system handles various types of user-facing content:

1. **Command Help Text**: Descriptions and explanations for minikube commands
   ```
   "Access the Kubernetes dashboard running within the minikube cluster"
   ```

2. **Error Messages**: Descriptive errors to help troubleshoot issues
   ```
   "A firewall is blocking Docker the minikube VM from reaching the image repository."
   ```

3. **Status Messages**: Information about ongoing operations
   ```
   "Creating {{.driver_name}} VM (CPUs={{.number_of_cpus}}, Memory={{.memory_size}}MB, Disk={{.disk_size}}MB) ..."
   ```

4. **User Instructions**: Step-by-step guidance for users
   ```
   "1. Click on \"Docker for Desktop\" menu icon\n\t\t\t2. Click \"Preferences\"\n\t\t\t3. Click \"Resources\"..."
   ```

5. **Progress Indicators**: Real-time status updates
   ```
   "Booting up control plane ..."
   "Configuring RBAC rules ..."
   ```

6. **Validation Messages**: Success confirmations and warnings
   ```
   "Done! kubectl is now configured to use \"{{.name}}\""
   "'{{.minikube_addon}}' was successfully disabled"
   ```

Sources: [translations/zh-CN.json:42-48](), [translations/fr.json:42-48](), [translations/zh-CN.json:175-177](), [translations/zh-CN.json:41-44](), [translations/zh-CN.json:108-150](), [translations/zh-CN.json:223-227]()

## Error Message Internationalization

### Template Variables in Error Messages

Error messages use Go template syntax to include dynamic information. These template variables are preserved across all translations to ensure proper substitution:

| Variable Pattern | Purpose | Example |
|-----------------|---------|---------|
| `{{.driver_name}}` | Driver being used | `"Ensure your {{.driver_name}} daemon has access..."` |
| `{{.name}}`, `{{.profile}}` | Cluster/profile name | `"\"{{.name}}\" profile does not exist"` |
| `{{.old}}`, `{{.new}}` | Version numbers | `"Kubernetes {{.old}}...upgrade to {{.new}}"` |
| `{{.size}}`, `{{.recommend}}` | Resource amounts | `"Docker Desktop only has {{.size}}MiB available"` |
| `{{.error}}` | Nested error details | `"'{{.driver}}' driver reported an issue: {{.error}}"` |

All translations must preserve these exact variable names and syntax.

Sources: [translations/zh-CN.json:27-28](), [translations/zh-CN.json:10-11](), [translations/zh-CN.json:39-40](), [translations/zh-CN.json:216-217]()

### Error Context Integration

Title: Error Context and Translation Integration

```mermaid
flowchart TD
    A["Error Event\ne.g., driver failure"] --> B["Collect Context\ndriver_name, error details"]
    B --> C["Select Error Template\nEnglish key string"]
    C --> D["Load Translation\nfrom translations/XX.json"]
    D --> E{"Translation\nExists?"}
    E -- "Yes" --> F["Get Translated Template"]
    E -- "No" --> G["Use English Template"]
    F --> H["Substitute Variables\nReplace {{.var}} with values"]
    G --> H
    H --> I["Append Advice\nTroubleshooting steps"]
    I --> J["Add Documentation URL\nif available"]
    J --> K["Format Output\nwith newlines, tabs"]
    K --> L["Display to User"]
```

The error handling system collects contextual information (driver name, resource values, file paths) and passes them as template variables to the translation system. This ensures that error messages are both localized and specific to the user's situation.

Sources: [translations/zh-CN.json:20-28](), [translations/fr.json:17-23]()

## Error Message Best Practices

Minikube error messages follow specific design principles:

1. **Actionable**: Always include specific steps to resolve the issue
2. **Contextual**: Include relevant information (driver, resources, versions)
3. **Progressive**: Start with the most likely solution
4. **Link to Documentation**: Provide URLs for complex issues
5. **Multi-Language Support**: Ensure all error text is translatable

### Common Error Patterns

Title: Error Message Pattern Hierarchy

```mermaid
flowchart TD
    A["Error Detection"] --> B{"Error Type"}
    B -- "Resource Issue" --> C["Check Resources\nCPU, Memory, Disk"]
    B -- "Network Issue" --> D["Check Connectivity\nFirewall, Proxy, VPN"]
    B -- "Driver Issue" --> E["Check Driver\nVersion, Conflicts"]
    B -- "Config Issue" --> F["Check Configuration\nFlags, Settings"]
    
    C --> G["Provide Specific Limits\n'Need X MB, have Y MB'"]
    D --> H["Suggest Network Fixes\n'Try proxy', 'Check firewall'"]
    E --> I["Suggest Driver Actions\n'Install', 'Update', 'Switch'"]
    F --> J["Show Valid Options\n'Use --flag=value'"]
    
    G --> K["Add Detailed Steps"]
    H --> K
    I --> K
    J --> K
    K --> L["Translate Full Message"]
    L --> M["Display with Formatting"]
```

Sources: [translations/zh-CN.json:20-28](), [translations/zh-CN.json:47-52]()

## Translation Challenges and Limitations

1. **Technical Terms**: Some technical terms remain untranslated for clarity (e.g., "Docker", "Kubernetes", "VM")
2. **Command Names**: Command names and flags typically remain in English (e.g., `minikube start`, `--driver`)
3. **Variable Coverage**: Translation coverage varies by language (see table in Supported Languages section)
4. **Template Variables**: All template variables (`{{.variable_name}}`) must be preserved exactly in translations
5. **Special Characters**: Special characters and formatting (newlines `\n`, tabs `\t`) must be handled correctly
6. **Formatting Consistency**: Multi-line instructions must maintain consistent indentation across languages
7. **URL Preservation**: Documentation URLs remain in English: `https://minikube.sigs.k8s.io/docs/...`

Sources: [translations/zh-CN.json:1-50](), [translations/fr.json:1-50](), [translations/ja.json:1-50]()

## Contributing to Translations

To improve existing translations or add new ones:

1. **Locate the Language File**: Find the appropriate language file in the `translations/` directory (e.g., `zh-CN.json` for Chinese)
2. **Preserve JSON Structure**: Add or update translations while maintaining valid JSON format with proper escaping
3. **Maintain Template Variables**: Ensure all template variables (`{{.variable_name}}`) are preserved exactly as in English
4. **Preserve Formatting**: Keep newlines (`\n`), tabs (`\t`), and indentation consistent with the English version
5. **Test Translation**: Set your locale (`export LANG=zh_CN.UTF-8`) and verify messages display correctly
6. **Verify Special Cases**: Check error messages with multi-step instructions maintain proper formatting
7. **Submit Pull Request**: Submit your changes with a description of what was translated or improved

### Translation File Maintenance

The `translations/strings.txt` file serves as a template containing all translatable strings in English. Translators can use this as a reference for which strings need translation.

Sources: [translations/zh-CN.json:1-10](), [translations/fr.json:1-10](), [translations/strings.txt:1-50]()

## Integration Testing

Minikube includes integration tests that verify error handling and messaging work correctly across different scenarios. These tests ensure that:

1. Error messages are properly formatted and displayed
2. Multi-step instructions maintain correct formatting
3. Template variable substitution works correctly
4. Error context is properly captured and reported

The test suite validates error scenarios across different drivers, configurations, and failure modes to ensure users receive helpful, actionable error messages.

Sources: [site/content/en/docs/contrib/tests.en.md:111-113]()

## Example Translation Comparisons

Below are example messages in English and their translated versions in different languages:

| English | Chinese (zh-CN) | French (fr) | Japanese (ja) |
|---------|----------------|-------------|---------------|
| "Access the Kubernetes dashboard running within the minikube cluster" | "访问在 minikube 集群中运行的 kubernetes dashboard" | "Accéder au tableau de bord Kubernetes exécuté dans le cluster de minikube" | "minikube クラスター内で動いている Kubernetes のダッシュボードにアクセスします" |
| "Automatically selected the {{.driver}} driver" | "自动选择 {{.driver}} 驱动" | "Choix automatique du pilote {{.driver}}" | "{{.driver}} ドライバーが自動的に選択されました" |

Sources: [translations/zh-CN.json:47-47](), [translations/fr.json:47-47](), [translations/ja.json:47-47](), [translations/zh-CN.json:84-84](), [translations/fr.json:84-84](), [translations/ja.json:84-84]()
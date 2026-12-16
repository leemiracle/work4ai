<!-- source: DeepWiki mcp.deepwiki.com · repo RunaCapital/awesome-oss-alternatives · page 4 Contributing to the List · fetched 2026-11-17 -->

# Contributing to the List

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [README.md](README.md)
- [submissions/CASE.yaml](submissions/CASE.yaml)
- [submissions/Decap_CMS.yaml](submissions/Decap_CMS.yaml)
- [submissions/Deepfence_ThreatMapper.yaml](submissions/Deepfence_ThreatMapper.yaml)
- [submissions/DocuSeal.yaml](submissions/DocuSeal.yaml)
- [submissions/Dub.yaml](submissions/Dub.yaml)
- [submissions/Faraday.yaml](submissions/Faraday.yaml)
- [submissions/Formbricks.yaml](submissions/Formbricks.yaml)
- [submissions/Formio.yaml](submissions/Formio.yaml)
- [submissions/Postiz.yaml](submissions/Postiz.yaml)

</details>



This document provides a comprehensive guide for contributing new open-source SaaS alternatives to the repository. It covers the submission requirements, available contribution methods, and the automated processes that maintain data consistency after your contribution is merged.

For detailed information on specific topics:
- Inclusion requirements and eligibility criteria: see [Inclusion Criteria](#4.1)
- Step-by-step YAML file submission: see [YAML Submission Method](#4.2)
- Direct README.md editing via GitHub: see [Direct README Edit Method](#4.3)
- Command-line submission helper: see [Using add_company.py CLI](#4.4)

For information about the automated synchronization that occurs after merge: see [Automation & Synchronization System](#3)

---

## Contribution Workflow Overview

The repository accepts contributions through three distinct entry points, all of which ultimately update both the `README.md` file and the corresponding YAML files in the `submissions/` directory through automated workflows.

```mermaid
stateDiagram-v2
    [*] --> GatherInfo: Contributor starts
    
    GatherInfo --> ChooseMethod: Has required data
    
    note right of GatherInfo
        Required fields:
        - company_name
        - description
        - category
        - link
        - gh_link
        - alts_names
        - alts_links
    end note
    
    ChooseMethod --> YAML_Method: Create .yaml file
    ChooseMethod --> README_Method: Edit README.md
    ChooseMethod --> CLI_Method: Use add_company.py
    
    YAML_Method --> CreateFile["submissions/{company}.yaml"]
    README_Method --> EditTable["README.md table"]
    CLI_Method --> RunScript["python3 add_company.py"]
    
    CreateFile --> SubmitPR
    EditTable --> SubmitPR
    RunScript --> CommitChanges
    CommitChanges --> SubmitPR
    
    SubmitPR --> MaintainerReview
    
    MaintainerReview --> CheckCriteria{Meets criteria?}
    
    CheckCriteria --> RequestChanges: No
    CheckCriteria --> ApprovePR: Yes
    
    note left of CheckCriteria
        Validation:
        - 100+ GitHub stars
        - Founded <10 years
        - Private for-profit
        - Has SaaS competitor
    end note
    
    RequestChanges --> ChooseMethod: Revise
    
    ApprovePR --> MergePR
    
    MergePR --> YAMLChanged{YAML modified?}
    MergePR --> READMEChanged{README modified?}
    
    YAMLChanged --> TriggerYAMLWorkflow["push_to_yaml.yaml or merge_created_new_yaml.yaml"]
    READMEChanged --> TriggerREADMEWorkflow["push_to_readme.yaml or direct_merge_to_readme.yaml"]
    
    TriggerYAMLWorkflow --> RunBuildReadme["build_readme.py"]
    TriggerREADMEWorkflow --> RunSortCreate["sort.py + create_yamls.py"]
    
    RunBuildReadme --> Synchronized
    RunSortCreate --> Synchronized
    
    Synchronized --> DeployWebsite["deploy.yml"]
    DeployWebsite --> [*]: Live
```

**Contribution State Flow**

The diagram above illustrates the complete contribution lifecycle from data gathering through publication. Contributors select one of three methods, all converging on a pull request review stage where maintainers validate against the inclusion criteria defined in [README.md:8-13](). After merge, GitHub Actions workflows automatically synchronize the dual data formats and trigger website deployment.

Sources: [.github/CONTRIBUTING.md:1-45](), [README.md:8-13]()

---

## Three Contribution Methods

The repository provides three contribution methods to accommodate different workflows and skill levels. Each method produces the same result after automated processing.

### Method Comparison

| Method | Entry Point | File Modified | Requires Git | Requires Python | Auto-formatting |
|--------|-------------|---------------|--------------|-----------------|-----------------|
| **YAML Submission** | Create file in `submissions/` | New `.yaml` file | Yes | No | Via `build_readme.py` |
| **Direct README Edit** | Edit via GitHub UI | `README.md` | No (web-based) | No | Via `create_yamls.py` |
| **CLI Script** | Run `add_company.py` | `README.md` | Yes | Yes (3.x) | Via script logic |

```mermaid
graph TD
    Contributor["Contributor"]
    
    subgraph "Method 1: YAML Submission"
        YAMLCreate["Create submissions/{CompanyName}.yaml"]
        YAMLFields["Fields:\n- alts_links\n- alts_names\n- category\n- company_name\n- description\n- gh_link\n- link"]
        YAMLCommit["git add/commit/push"]
    end
    
    subgraph "Method 2: Direct README Edit"
        READMEEdit["Edit README.md via GitHub UI"]
        READMETable["Insert row in table at line ~30+"]
        READMEFormat["Format: Category | [Name](url) | Description | Stars | Alternatives"]
        READMESave["Propose changes"]
    end
    
    subgraph "Method 3: CLI Script"
        CLIRun["python3 add_company.py"]
        CLIPrompt["Interactive prompts for each field"]
        CLIInsert["Script inserts into README.md alphabetically"]
        CLICommit["git add/commit/push"]
    end
    
    Contributor --> YAMLCreate
    Contributor --> READMEEdit
    Contributor --> CLIRun
    
    YAMLCreate --> YAMLFields
    YAMLFields --> YAMLCommit
    
    READMEEdit --> READMETable
    READMETable --> READMEFormat
    READMEFormat --> READMESave
    
    CLIRun --> CLIPrompt
    CLIPrompt --> CLIInsert
    CLIInsert --> CLICommit
    
    YAMLCommit --> PR["Pull Request"]
    READMESave --> PR
    CLICommit --> PR
    
    PR --> Review["Maintainer Review"]
```

**Contribution Method Decision Tree**

Sources: [.github/CONTRIBUTING.md:15-44]()

---

## Required Data Fields

Every submission must provide seven mandatory fields, regardless of contribution method. These fields populate both the `README.md` table and the YAML schema.

### Field Specifications

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `company_name` | String | Official product/company name | `"DocuSeal"` |
| `description` | String | Brief product description | `"Digital Signing Infrastructure"` |
| `category` | String | Product category (must exist in list) | `"Digital Signature"` |
| `link` | URL | Official website | `https://docuseal.co` |
| `gh_link` | URL | Primary GitHub repository | `https://github.com/docusealco/docuseal` |
| `alts_names` | List[String] | Competitor product names | `["DocuSign"]` |
| `alts_links` | List[URL] | Competitor website URLs | `["https://www.docusign.com/"]` |

### YAML File Structure

Example from [submissions/DocuSeal.yaml:1-10]():

```yaml
alts_links:
- https://www.docusign.com/
alts_names:
- DocuSign
category: Digital Signature
company_name: DocuSeal
description: Digital Signing Infrastructure
gh_link: https://github.com/docusealco/docuseal
link: https://docuseal.co
```

### README.md Table Format

The same data appears in the table at [README.md:30-31]() with this structure:

```
|Category|Company|Description|GitHub Stars|Alternative to|
|Digital Signature|[DocuSeal](https://docuseal.co)|Digital Signing Infrastructure|<a href=https://github.com/docusealco/docuseal><img src="https://img.shields.io/github/stars/docusealco/docuseal?style=social" width=150/></a>|[DocuSign](https://www.docusign.com/)|
```

### Multiple Alternatives Example

When listing multiple competitors, both lists must have matching lengths. Example from [submissions/Formbricks.yaml:1-14]():

```yaml
alts_links:
- https://www.typeform.com/
- https://forms.google.com
- https://react-hook-form.com/
alts_names:
- Typeform
- Google Forms
- React Hook Form
```

Sources: [submissions/DocuSeal.yaml:1-10](), [submissions/Formbricks.yaml:1-14](), [submissions/CASE.yaml:1-10](), [.github/CONTRIBUTING.md:6-13]()

---

## File Naming Conventions

### YAML File Naming

Files in the `submissions/` directory follow a specific naming pattern:

- **Pattern**: `{CompanyName}.yaml`
- **Rules**: 
  - Use underscores `_` for spaces in company names
  - Match capitalization to official branding
  - Extension must be `.yaml` (not `.yml`)

**Examples**:
- Single word: `DocuSeal.yaml`
- Multiple words: `Decap_CMS.yaml` [submissions/Decap_CMS.yaml:1]()
- Acronyms: `CASE.yaml` [submissions/CASE.yaml:1]()
- Special characters: `Deepfence_ThreatMapper.yaml` [submissions/Deepfence_ThreatMapper.yaml:1]()

```mermaid
graph LR
    CompanyName["company_name field value"]
    
    ReplaceSpaces["Replace spaces with underscores"]
    AddExtension["Add .yaml extension"]
    FileName["Final filename"]
    
    CompanyName -->|"'Decap CMS'"| ReplaceSpaces
    ReplaceSpaces -->|"'Decap_CMS'"| AddExtension
    AddExtension -->|"'Decap_CMS.yaml'"| FileName
    
    Examples["Examples:\n• 'DocuSeal' → DocuSeal.yaml\n• 'Decap CMS' → Decap_CMS.yaml\n• 'CASE' → CASE.yaml"]
```

**YAML Filename Generation Logic**

Sources: [submissions/DocuSeal.yaml:1](), [submissions/Decap_CMS.yaml:1](), [submissions/CASE.yaml:1](), [submissions/Deepfence_ThreatMapper.yaml:1]()

---

## Alphabetical Sorting Rules

Both the `README.md` table and YAML files are organized alphabetically, first by category, then by company name within each category.

### Sorting Algorithm

1. **Primary sort**: Category name (case-insensitive alphabetical)
2. **Secondary sort**: Company name (case-insensitive alphabetical)
3. **Special characters**: Sorted before letters
4. **Numbers**: Sorted before letters

### Category Grouping Example

From [README.md:32-48](), Auth & SSO category entries are sorted:

```
Auth & SSO|[BoxyHQ](...)
Auth & SSO|[Cerbos](...)
Auth & SSO|[FusionAuth](...)
Auth & SSO|[Hanko](...)
Auth & SSO|[Keycloak](...)
Auth & SSO|[OPAL (Permit.io)](...)
Auth & SSO|[Ory](...)
Auth & SSO|[Oso](...)
Auth & SSO|[Supertokens](...)
Auth & SSO|[Warrant](...)
Auth & SSO|[Zitadel](...)
```

### Insertion Point Determination

When submitting via README edit, contributors must find the correct insertion point manually. The `add_company.py` script automates this by:

1. Reading all existing entries
2. Sorting by category
3. Within category, sorting by company name
4. Inserting at the calculated position

The automated workflows `build_readme.py` and `sort.py` enforce this ordering after merge.

Sources: [README.md:32-48](), [.github/CONTRIBUTING.md:33]()

---

## Pull Request Guidelines

### One Startup Per PR

As stated in [.github/CONTRIBUTING.md:42]():

> **Important**: Please add one startup per pull-request.

**Rationale**: 
- Simplifies review process
- Allows independent discussion of each submission
- Prevents partial rejections
- Easier to track in git history

### Pre-Submission Checklist

Before creating a pull request:

- [ ] Verify company meets all criteria in [README.md:8-13]()
  - [ ] 100+ GitHub stars
  - [ ] Founded in last 10 years  
  - [ ] Private for-profit company
  - [ ] Open-source based product
  - [ ] Has well-known SaaS competitor
- [ ] Correct category assignment
- [ ] Alphabetical placement (if editing README)
- [ ] All seven required fields provided
- [ ] URLs are valid and accessible
- [ ] Competitor alternatives are accurate

### Using GitHub's Web Interface

For direct README edits without local git setup, GitHub provides built-in editing tools. As referenced in [.github/CONTRIBUTING.md:40]():

> See [Editing files in another user's repository](https://help.github.com/articles/editing-files-in-another-user-s-repository/), [Creating Pull Requests](https://help.github.com/articles/creating-a-pull-request/), [Using Pull Requests](https://help.github.com/articles/using-pull-requests/) for help on sending your patch.

The workflow:
1. Navigate to `README.md` on GitHub
2. Click "Edit this file" (pencil icon)
3. Make changes in browser editor
4. Scroll to "Propose changes" at bottom
5. Enter commit message describing addition
6. Click "Propose changes"
7. Review diff on next page
8. Click "Create pull request"

Sources: [.github/CONTRIBUTING.md:30-45]()

---

## Post-Merge Automation

After a pull request is merged, automated workflows ensure data consistency between `README.md` and the `submissions/*.yaml` files.

```mermaid
graph TD
    MergeEvent["PR Merged to main branch"]
    
    DetectChange{What changed?}
    
    MergeEvent --> DetectChange
    
    DetectChange -->|"submissions/*.yaml modified"| YAMLPath
    DetectChange -->|"README.md modified"| READMEPath
    
    subgraph "YAML-to-README Pipeline"
        YAMLPath["Trigger: merge_created_new_yaml.yaml or push_to_yaml.yaml"]
        YAMLRun["Run: build_readme.py"]
        YAMLRead["Read all YAML files from submissions/"]
        YAMLSort["Sort by category, then company_name"]
        YAMLGenerate["Generate markdown table"]
        YAMLWrite["Write to README.md"]
        YAMLCommit["Commit changes"]
        
        YAMLPath --> YAMLRun
        YAMLRun --> YAMLRead
        YAMLRead --> YAMLSort
        YAMLSort --> YAMLGenerate
        YAMLGenerate --> YAMLWrite
        YAMLWrite --> YAMLCommit
    end
    
    subgraph "README-to-YAML Pipeline"
        READMEPath["Trigger: direct_merge_to_readme.yaml or push_to_readme.yaml"]
        READMERun["Run: sort.py then create_yamls.py"]
        READMEParse["Parse README.md table"]
        READMEExtract["Extract entries"]
        READMECreate["Generate YAML files"]
        READMEWriteFiles["Write to submissions/"]
        READMECommit["Commit changes"]
        
        READMEPath --> READMERun
        READMERun --> READMEParse
        READMEParse --> READMEExtract
        READMEExtract --> READMECreate
        READMECreate --> READMEWriteFiles
        READMEWriteFiles --> READMECommit
    end
    
    YAMLCommit --> TriggerDeploy
    READMECommit --> TriggerDeploy
    
    TriggerDeploy["Trigger: deploy.yml"]
    BuildSite["Build Docusaurus site"]
    PublishPages["Publish to GitHub Pages"]
    
    TriggerDeploy --> BuildSite
    BuildSite --> PublishPages
```

**Post-Merge Synchronization and Deployment Flow**

This automation ensures:
- **Consistency**: Both data formats always contain identical information
- **Correctness**: Sorting rules are enforced programmatically
- **Timeliness**: Website updates within minutes of merge

See [Automation & Synchronization System](#3) for detailed workflow specifications.

Sources: [README.md:8-27](), [.github/CONTRIBUTING.md:1-45]()

---

## Common Contribution Scenarios

### Scenario 1: New Company in Existing Category

**Example**: Adding a new Digital Signature product

1. Verify category exists in [README.md:30-31]() table
2. Choose contribution method (YAML recommended)
3. Create `submissions/NewCompany.yaml` with all fields
4. Ensure `category: Digital Signature` matches existing category exactly
5. Submit PR
6. After merge: `build_readme.py` inserts into correct table position

### Scenario 2: New Company in New Category

**Example**: Adding the first "Marketing SaaS" entry

1. Create YAML file with `category: Marketing SaaS`
2. Submit PR with justification for new category
3. Maintainer reviews category appropriateness
4. After merge: New category section appears in README
5. Future submissions to this category follow standard process

Example from [submissions/Dub.yaml:1-10]():

```yaml
category: Marketing SaaS
company_name: Dub
description: Open-source Bitly Alternative with built-in analytics
```

### Scenario 3: Updating Existing Entry

**Not supported through standard contribution flow**. Entries should be accurate at submission. For corrections:

1. Open an issue describing the needed change
2. Maintainers will update the YAML file
3. Automated sync propagates to README

Sources: [submissions/Dub.yaml:1-10](), [submissions/DocuSeal.yaml:1-10]()

---

## Validation and Quality Control

### Automated Validation

GitHub Actions workflows enforce structural correctness:

- YAML syntax validation (implicit in Python `yaml.safe_load()`)
- File naming conventions checked by workflow triggers
- Alphabetical sorting enforced by `build_readme.py` and `sort.py`

### Manual Review Points

Maintainers verify during PR review:

1. **GitHub Stars Check**: Repository has 100+ stars ([README.md:13]())
2. **Company Age**: Founded within last 10 years ([README.md:12]())
3. **Business Model**: Private for-profit company ([README.md:12]())
4. **Open Source Basis**: Product built on open-source repository ([README.md:10]())
5. **Competition**: Has well-known closed-source competitor ([README.md:11]())
6. **Accuracy**: Description accurately represents product
7. **Links**: All URLs are valid and point to correct resources

See [Inclusion Criteria](#4.1) for detailed requirement specifications.

Sources: [README.md:8-13](), [.github/CONTRIBUTING.md:42]()

---

## Troubleshooting Common Issues

### Issue: PR Fails After Merge

**Symptom**: Automated commit shows formatting changes

**Cause**: Manual submission didn't follow exact format or sorting

**Resolution**: Automation corrects it automatically. No action needed.

### Issue: YAML File Not Recognized

**Symptom**: README doesn't update after YAML submission

**Causes**:
- Incorrect file extension (`.yml` instead of `.yaml`)
- File not in `submissions/` directory
- YAML syntax errors

**Resolution**: Check workflow run logs in Actions tab

### Issue: Category Not Appearing

**Symptom**: Entry shows but category heading missing

**Cause**: New categories require exact string matching

**Resolution**: Ensure `category` field exactly matches existing categories (case-sensitive)

### Issue: Duplicate Detection

**Symptom**: Entry rejected as duplicate

**Cause**: Company already exists in list

**Resolution**: Search [README.md:30+]() before submitting. Check company names and GitHub URLs.

Sources: [.github/CONTRIBUTING.md:1-45]()

---

## Getting Help

For questions about the contribution process:

1. **Open an issue**: [GitHub Issues](https://github.com/RunaCapital/awesome-oss-alternatives/issues) as mentioned in [.github/CONTRIBUTING.md:3]()
2. **DM maintainer**: Twitter [@garrrikkotua](https://twitter.com/garrrikkotua) from [README.md:19]()
3. **Review examples**: Study existing YAML files in `submissions/` directory
4. **Check documentation**: Read [CONTRIBUTING.md](.github/CONTRIBUTING.md:1-45)()

Sources: [.github/CONTRIBUTING.md:3](), [README.md:19]()

---


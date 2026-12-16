# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



## Purpose and Scope

The Awesome CS Courses repository serves as a curated collection of high-quality computer science course materials from universities worldwide. The system aggregates courses that make their materials (assignments, lectures, notes, readings, and examinations) freely available online, with a focus on discovering lesser-known "hidden treasures" rather than popular MOOCs.

This document provides a technical overview of the repository's architecture, content organization, and operational processes. For detailed information about content structure, see [Content Organization](#2). For contribution workflows, see [Contributing to the Repository](#4).

## System Architecture

The repository operates as a static, markdown-based information system with three core components:

```mermaid
graph TB
    subgraph "Core System Files"
        README["README.md<br/>Main Course Catalog"]
        CONTRIB["CONTRIBUTING.md<br/>Contribution Guidelines"]
        GITIGNORE[".gitignore<br/>Version Control Config"]
    end
    
    subgraph "Content Structure"
        TOC["Table of Contents<br/>11 Categories"]
        LEGEND["Legend System<br/>4 Material Types"]
        COURSES["Course Entries<br/>Structured Listings"]
    end
    
    subgraph "External Integration"
        GITHUB["GitHub Platform<br/>Repository Hosting"]
        MARKDOWN["Markdown Rendering<br/>Content Display"]
        UNIVERSITIES["University Websites<br/>Source Materials"]
    end
    
    README --> TOC
    README --> LEGEND
    README --> COURSES
    CONTRIB --> README
    GITHUB --> MARKDOWN
    COURSES --> UNIVERSITIES
    
    README --> GITHUB
    CONTRIB --> GITHUB
```

**Repository Architecture Overview**

The system centers on `README.md` as the primary data store, containing all course information in a structured markdown format. The `CONTRIBUTING.md` file defines quality standards and submission processes.

Sources: [README.md:1-450](), [CONTRIBUTING.md:1-8]()

## Content Organization Structure

The repository organizes courses using a hierarchical categorization system implemented directly in the markdown structure:

```mermaid
graph TD
    subgraph "README.md Structure"
        TITLE["Title: 'Awesome CS Courses'<br/>Line 1"]
        INTRO["Introduction Section<br/>Lines 4-7"]
        TOC_SECTION["Table of Contents<br/>Lines 9-22"]
        LEGEND_SECTION["Legend Section<br/>Lines 24-29"]
        COURSES_SECTION["Courses Section<br/>Lines 32-end"]
    end
    
    subgraph "Course Categories"
        SYSTEMS["### Systems<br/>Line 35"]
        PROGRAMMING["### Programming Languages<br/>Line 202"]
        ALGORITHMS["### Algorithms<br/>Line 326"]
        THEORY["### CS Theory<br/>Line 426"]
        AI["### Artificial Intelligence"]
        GRAPHICS["### Computer Graphics"]
        INTRO_CS["### Introduction to CS"]
        ML["### Machine Learning"]
        MISC["### Misc"]
        SECURITY["### Security"]
        STATISTICS["### Statistics"]
    end
    
    TOC_SECTION --> SYSTEMS
    TOC_SECTION --> PROGRAMMING
    TOC_SECTION --> ALGORITHMS
    TOC_SECTION --> THEORY
    COURSES_SECTION --> SYSTEMS
    COURSES_SECTION --> PROGRAMMING
    COURSES_SECTION --> ALGORITHMS
```

**Content Hierarchy in README.md**

Each category contains course entries following a standardized format with material type indicators and resource links.

Sources: [README.md:9-22](), [README.md:32-450]()

## Legend and Material Type System

The repository implements a visual legend system to indicate available course materials:

```mermaid
graph LR
    subgraph "Legend System Implementation"
        LEGEND_HEADER["### Legend<br/>Line 24"]
        VIDEO_ICON["📹 Lecture Videos<br/>Line 26"]
        NOTES_ICON["📝 Lecture Notes<br/>Line 27"] 
        ASSIGNMENTS_ICON["💻 Assignments/Labs<br/>Line 28"]
        READINGS_ICON["📚 Readings<br/>Line 29"]
    end
    
    subgraph "Course Entry Application"
        COURSE_EXAMPLE["CS 61C Course Entry<br/>Line 37"]
        APPLIED_ICONS["All 4 Icon Types<br/>Applied to Course"]
    end
    
    LEGEND_HEADER --> VIDEO_ICON
    LEGEND_HEADER --> NOTES_ICON
    LEGEND_HEADER --> ASSIGNMENTS_ICON
    LEGEND_HEADER --> READINGS_ICON
    
    VIDEO_ICON --> APPLIED_ICONS
    NOTES_ICON --> APPLIED_ICONS
    ASSIGNMENTS_ICON --> APPLIED_ICONS
    READINGS_ICON --> APPLIED_ICONS
    
    COURSE_EXAMPLE --> APPLIED_ICONS
```

**Material Type Legend System**

The legend uses GitHub emoji URLs with specific dimensions (20x20 pixels) and provides tooltips for accessibility. Each course entry displays applicable icons inline with the course title.

Sources: [README.md:24-29](), [README.md:37-38]()

## Course Entry Data Structure

Individual course entries follow a standardized format that includes institutional information, material indicators, and resource links:

| Component | Implementation | Location |
|-----------|----------------|----------|
| Course ID | `CS 61C`, `CS 107` | Beginning of entry |
| Course Title | **Bold markdown** | After course ID |
| Institution | *Italicized* | After course title |
| Material Icons | `<img>` tags with GitHub emoji URLs | After institution |
| Description | Indented bullet point | Following line |
| Resource Links | Indented bullet points | Subsequent lines |

**Course Entry Format Example:**
```
- [CS 61C](url) **Great Ideas in Computer Architecture** *UC Berkeley* 📹 📝 💻 📚
    - Description of course content and objectives
    - [Lecture Videos](url)
    - [Lecture Notes](url)
    - [Resources](url)
```

Sources: [README.md:37-42](), [README.md:43-46]()

## Quality Control and Contribution Process

The repository maintains quality through defined contribution guidelines and review processes:

```mermaid
flowchart TD
    CONTRIBUTOR["Contributor"] --> GUIDELINES["Read CONTRIBUTING.md<br/>Lines 1-8"]
    GUIDELINES --> REQUIREMENTS["Check Requirements:<br/>- Alphabetization<br/>- Icon Standards<br/>- No Popular MOOCs"]
    REQUIREMENTS --> SUBMISSION["Submit Pull Request"]
    SUBMISSION --> REVIEW["Maintainer Review"]
    REVIEW --> APPROVED{Approved?}
    APPROVED -->|Yes| MERGE["Merge to README.md"]
    APPROVED -->|No| FEEDBACK["Request Changes"]
    FEEDBACK --> SUBMISSION
    MERGE --> UPDATED["Updated Course List"]
```

**Contribution Workflow Process**

The system enforces alphabetical ordering within categories and restricts submissions to lesser-known courses with freely available materials.

Sources: [CONTRIBUTING.md:1-8]()

## System Usage Patterns

The repository supports multiple user interaction patterns through its static structure:

```mermaid
graph TB
    subgraph "User Access Patterns"
        BROWSE["Browse by Category<br/>Table of Contents"]
        SEARCH["Search Course Titles<br/>Browser Find Function"]
        FILTER["Filter by Materials<br/>Legend Icons"]
    end
    
    subgraph "Content Discovery"
        CATEGORIES["11 Subject Categories<br/>Lines 12-22"]
        COURSE_LIST["Individual Course Entries<br/>Lines 35+"]
        EXTERNAL_LINKS["University Resources<br/>External URLs"]
    end
    
    BROWSE --> CATEGORIES
    SEARCH --> COURSE_LIST
    FILTER --> COURSE_LIST
    CATEGORIES --> COURSE_LIST
    COURSE_LIST --> EXTERNAL_LINKS
```

**User Navigation and Discovery Patterns**

Users navigate through the hierarchical structure using the table of contents, then access external university resources through the provided links.

Sources: [README.md:9-22](), [README.md:35-450]()

The repository operates as a gateway system, connecting users to distributed course materials while maintaining a centralized, curated index of high-quality computer science educational resources.

---

# Page: Content Organization

# Content Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document explains how courses are structured and organized within the Awesome CS Courses repository, including the overall data architecture, categorization system, and formatting standards used to maintain consistency across all course listings.

For information about contributing new courses, see [Contributing to the Repository](#4). For details on navigating and using the repository, see [Navigation and Usage](#3).

## Repository Data Architecture

The Awesome CS Courses repository follows a static, markdown-based architecture where all course information is centralized in a single structured document. The content organization relies on a hierarchical system that enables both systematic browsing and efficient maintenance.

```mermaid
graph TB
    subgraph "README.md Structure"
        INTRO["Introduction Section"]
        TOC["Table of Contents"]
        LEGEND["Legend System"]
        COURSES["Course Sections"]
    end
    
    subgraph "Content Categories"
        ALG["Algorithms"]
        AI["Artificial Intelligence"] 
        GFX["Computer Graphics"]
        THEORY["CS Theory"]
        INTRO_CS["Introduction to CS"]
        ML["Machine Learning"]
        MISC["Miscellaneous"]
        PL["Programming Languages"]
        SEC["Security"]
        SYS["Systems"]
        STATS["Statistics"]
    end
    
    subgraph "Course Entry Components"
        CODE["Course Code & Link"]
        TITLE["Course Title"]
        UNI["University"]
        ICONS["Material Icons"]
        DESC["Description"]
        RESOURCES["Resource Links"]
    end
    
    INTRO --> TOC
    TOC --> LEGEND
    LEGEND --> COURSES
    
    COURSES --> ALG
    COURSES --> AI
    COURSES --> SYS
    COURSES --> PL
    
    ALG --> CODE
    SYS --> CODE
    CODE --> TITLE
    TITLE --> UNI
    UNI --> ICONS
    ICONS --> DESC
    DESC --> RESOURCES
```

Sources: [README.md:1-450]()

The repository's content organization centers around three key structural elements: a navigational table of contents, a visual legend system for material types, and consistently formatted course entries grouped by academic discipline.

```mermaid
graph LR
    subgraph "Data Flow Architecture"
        EDIT["Content Updates"]
        VALIDATE["Format Validation"]
        ALPHA["Alphabetization Check"]
        MERGE["Repository Merge"]
    end
    
    subgraph "Access Patterns"
        BROWSE["Category Browsing"]
        SEARCH["Topic Search"]
        FILTER["Material Type Filter"]
    end
    
    subgraph "Storage Format"
        MD["Markdown Format"]
        LINKS["External Links"]
        META["Metadata Icons"]
    end
    
    EDIT --> VALIDATE
    VALIDATE --> ALPHA
    ALPHA --> MERGE
    
    BROWSE --> MD
    SEARCH --> MD
    FILTER --> META
    
    MD --> LINKS
    META --> LINKS
```

Sources: [README.md:9-22](), [CONTRIBUTING.md:7-8]()

## Course Categories and Organization

The repository organizes courses into eleven distinct academic categories, each represented as a markdown section header within the main document. This categorization system provides a disciplinary framework that reflects standard computer science curriculum organization.

| Category | Section Header | Typical Course Count | Focus Area |
|----------|----------------|---------------------|------------|
| Algorithms | `### Algorithms` | 15+ courses | Algorithm design and analysis |
| Artificial Intelligence | `### Artificial Intelligence` | 10+ courses | AI techniques and applications |
| Computer Graphics | `### Computer Graphics` | 5+ courses | Rendering and visual computing |
| CS Theory | `### CS Theory` | 12+ courses | Theoretical foundations |
| Introduction to CS | `### Introduction to CS` | 8+ courses | Foundational programming |
| Machine Learning | `### Machine Learning` | 10+ courses | ML algorithms and techniques |
| Miscellaneous | `### Misc` | 6+ courses | Interdisciplinary topics |
| Programming Languages | `### Programming Languages / Compilers` | 20+ courses | Language design and implementation |
| Security | `### Security` | 8+ courses | Cybersecurity and cryptography |
| Systems | `### Systems` | 25+ courses | Operating systems and architecture |
| Statistics | `### Statistics / Regression` | 5+ courses | Statistical computing |

Sources: [README.md:12-22](), [README.md:35-199]()

Within each category, courses maintain strict alphabetical ordering to facilitate navigation. The alphabetization follows course codes rather than course titles, with numeric sorting applied appropriately (e.g., CS 61B precedes CS 162).

## Course Entry Structure

Each course entry follows a standardized format that ensures consistency and provides comprehensive information about available materials. The structure combines metadata, descriptive content, and direct links to educational resources.

```mermaid
graph TD
    subgraph "Course Entry Format"
        HEADER["Course Header Line"]
        DESC_BLOCK["Description Block"]
        RESOURCE_BLOCK["Resource Links Block"]
    end
    
    subgraph "Header Components"
        LINK["[Course Code](URL)"]
        TITLE_BOLD["**Course Title**"]
        UNI_ITALIC["*University Name*"]
        ICON_SET["Material Type Icons"]
    end
    
    subgraph "Resource Links"
        LECTURES["Lecture Links"]
        ASSIGNMENTS["Assignment Links"]
        NOTES["Notes Links"]
        READINGS["Reading Links"]
    end
    
    HEADER --> DESC_BLOCK
    DESC_BLOCK --> RESOURCE_BLOCK
    
    HEADER --> LINK
    HEADER --> TITLE_BOLD
    HEADER --> UNI_ITALIC
    HEADER --> ICON_SET
    
    RESOURCE_BLOCK --> LECTURES
    RESOURCE_BLOCK --> ASSIGNMENTS
    RESOURCE_BLOCK --> NOTES
    RESOURCE_BLOCK --> READINGS
```

Sources: [README.md:37-43](), [README.md:56-61]()

The standardized entry format follows this pattern:
- **Course identifier and link**: `[CS 61C](http://www-inst.eecs.berkeley.edu/~cs61c/sp15/)`
- **Course title**: `**Great Ideas in Computer Architecture (Machine Structures)**`
- **Institution**: `*UC Berkeley*`
- **Material icons**: Four standardized emoji indicators
- **Description paragraph**: Indented content describing course objectives
- **Resource links**: Bulleted list of specific material links

## Material Types and Legend System

The repository employs a visual icon system to indicate the types of educational materials available for each course. This legend system enables quick assessment of course resources without requiring detailed examination of individual entries.

```mermaid
graph LR
    subgraph "Legend System"
        VIDEO_ICON["🎹 Lecture Videos"]
        NOTES_ICON["📝 Lecture Notes"]
        ASSIGN_ICON["💻 Assignments/Labs"]
        READING_ICON["📚 Readings"]
    end
    
    subgraph "Implementation"
        IMG_TAG["<img> HTML Tags"]
        EMOJI_ALT["Alt Text Descriptions"]
        TOOLTIP["Title Attribute Tooltips"]
    end
    
    subgraph "Usage Context"
        COURSE_HEADERS["Course Header Lines"]
        QUICK_SCAN["Visual Course Scanning"]
        FILTER_AID["Material Type Filtering"]
    end
    
    VIDEO_ICON --> IMG_TAG
    NOTES_ICON --> IMG_TAG
    ASSIGN_ICON --> IMG_TAG
    READING_ICON --> IMG_TAG
    
    IMG_TAG --> EMOJI_ALT
    IMG_TAG --> TOOLTIP
    
    COURSE_HEADERS --> QUICK_SCAN
    COURSE_HEADERS --> FILTER_AID
```

Sources: [README.md:24-29](), [README.md:37]()

The icon system uses standardized HTML image tags with emoji Unicode references:

- **Lecture Videos** (`1f4f9.png`): Indicates availability of recorded lectures or video content
- **Lecture Notes** (`1f4dd.png`): Signifies downloadable lecture notes or slides
- **Assignments/Labs** (`1f4bb.png`): Marks courses with available programming assignments or laboratory exercises
- **Readings** (`1f4da.png`): Shows courses providing supplementary reading materials or textbooks

Each icon implementation includes alt text and title attributes for accessibility and tooltip functionality, following the pattern:
`<img src="..." width="20" height="20" alt="Lecture Videos" title="Lecture Videos" />`

Sources: [README.md:26-29](), [CONTRIBUTING.md:8]()

The legend system serves multiple organizational functions: enabling rapid visual scanning of available materials, supporting content filtering by material type, and maintaining consistency across the entire repository. The standardized approach also facilitates automated processing and validation of course entries during the contribution review process.

---

# Page: Course Categories

# Course Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document explains the 11 subject area categories used to organize computer science courses within the Awesome CS Courses repository. These categories serve as the primary navigation structure and taxonomic organization system for the curated course collection.

For information about the standardized format of individual course entries within each category, see [Course Entry Structure](#2.2). For details about the material type indicators used across categories, see [Material Types and Legend System](#2.3).

## Category System Overview

The course collection is organized into 11 distinct subject area categories that cover the major domains of computer science education. Each category functions as both a navigation anchor and a content grouping mechanism within the repository's structure.

```mermaid
graph TD
    TOC["Table of Contents"] --> ALG["Algorithms"]
    TOC --> AI["Artificial Intelligence"]
    TOC --> GFX["Computer Graphics"]
    TOC --> THEORY["CS Theory"]
    TOC --> INTRO["Introduction to CS"]
    TOC --> ML["Machine Learning"]
    TOC --> MISC["Misc"]
    TOC --> PL["Programming Languages / Compilers"]
    TOC --> SEC["Security"]
    TOC --> SYS["Systems"]
    TOC --> STATS["Statistics / Regression"]
    
    ALG --> ALG_COURSES["Course Entries"]
    SYS --> SYS_COURSES["Course Entries"]
    PL --> PL_COURSES["Course Entries"]
    THEORY --> THEORY_COURSES["Course Entries"]
```

**Sources:** [README.md:9-22]()

## Complete Category List

The repository maintains exactly 11 categories, each targeting a specific domain of computer science study:

| Category | Markdown Anchor | Primary Focus |
|----------|----------------|---------------|
| Algorithms | `#algorithms` | Algorithm design, analysis, and data structures |
| Artificial Intelligence | `#artificial-intelligence` | AI fundamentals, machine reasoning, expert systems |
| Computer Graphics | `#computer-graphics` | Graphics programming, rendering, visualization |
| CS Theory | `#cs-theory` | Theoretical computer science, formal methods, complexity |
| Introduction to CS | `#introduction-to-cs` | Foundational programming and CS concepts |
| Machine Learning | `#machine-learning` | ML algorithms, statistical learning, neural networks |
| Misc | `#misc` | Specialized topics not fitting other categories |
| Programming Languages / Compilers | `#programming-languages--compilers` | Language design, compiler construction, PLT |
| Security | `#security` | Cybersecurity, cryptography, system security |
| Systems | `#systems` | Operating systems, distributed systems, computer architecture |
| Statistics / Regression | `#statistics` | Statistical methods, regression analysis, data analysis |

**Sources:** [README.md:12-22]()

## Category Implementation Structure

Each category is implemented as a level-3 Markdown header (`###`) within the main document, followed by an unordered list of course entries. The categories appear in a fixed alphabetical order within the document content.

```mermaid
graph LR
    HEADER["### Category Name"] --> ENTRY1["- Course Entry 1"]
    HEADER --> ENTRY2["- Course Entry 2"] 
    HEADER --> ENTRY3["- Course Entry N"]
    
    ENTRY1 --> LINK["Course Link"]
    ENTRY1 --> TITLE["Course Title"]
    ENTRY1 --> ICONS["Material Icons"]
    ENTRY1 --> DESC["Description"]
```

**Sources:** [README.md:35](), [README.md:202](), [README.md:326](), [README.md:426]()

## Navigation Linkage System

The Table of Contents provides direct navigation to each category through Markdown anchor links. The anchor text corresponds to lowercase, hyphenated versions of category names.

```mermaid
graph TB
    subgraph "Table of Contents Section"
        TOC_ALG["- [Algorithms](#algorithms)"]
        TOC_SYS["- [Systems](#systems)"]
        TOC_PL["- [Programming Languages / Compilers](#programming-languages--compilers)"]
    end
    
    subgraph "Course Content Section"
        SECTION_ALG["### Algorithms"]
        SECTION_SYS["### Systems"]
        SECTION_PL["### Programming Languages / Compilers"]
    end
    
    TOC_ALG --> SECTION_ALG
    TOC_SYS --> SECTION_SYS
    TOC_PL --> SECTION_PL
```

**Sources:** [README.md:12](), [README.md:21](), [README.md:19](), [README.md:35](), [README.md:202](), [README.md:326]()

## Category Content Distribution

Different categories contain varying numbers of courses, with some domains like Systems and Algorithms having extensive collections while others maintain more focused selections.

| Category | Approximate Course Count | Representative Institutions |
|----------|-------------------------|----------------------------|
| Systems | 25+ | MIT, UC Berkeley, Stanford, CMU |
| Algorithms | 15+ | MIT, Harvard, Stanford, Cornell |
| Programming Languages / Compilers | 20+ | Brown, Stanford, Cornell |
| CS Theory | 10+ | UC Berkeley, Cornell, Penn |

**Sources:** [README.md:35-200](), [README.md:326-423](), [README.md:202-323](), [README.md:426-500]()

## Category Ordering and Alphabetization

Categories maintain strict alphabetical ordering both in the Table of Contents navigation and within individual category sections. The CONTRIBUTING.md file explicitly mandates this alphabetization requirement for maintainability.

```mermaid
flowchart TD
    CONTRIB_RULE["Alphabetization Rule"] --> TOC_ORDER["Table of Contents Order"]
    CONTRIB_RULE --> COURSE_ORDER["Course Entry Order"]
    
    TOC_ORDER --> A["Algorithms"]
    TOC_ORDER --> AI["Artificial Intelligence"]
    TOC_ORDER --> C["Computer Graphics"]
    
    COURSE_ORDER --> ALPHA["CS 61B before CS 97SI"]
    COURSE_ORDER --> NUMER["CS 224 before CS 261"]
```

**Sources:** [CONTRIBUTING.md:7](), [README.md:12-22]()

## Category-Specific Patterns

Each category follows consistent structural patterns while accommodating domain-specific course naming conventions:

- **Systems courses** often include architecture descriptors (`Computer Architecture`, `Operating Systems`)
- **Algorithms courses** frequently specify algorithmic focus (`Advanced Algorithms`, `Design and Analysis`)  
- **Programming Languages courses** commonly indicate language paradigms (`Functional Programming`, `Compiler Construction`)
- **Theory courses** typically reference mathematical foundations (`Mathematical Foundations`, `Complexity Theory`)

**Sources:** [README.md:35-200](), [README.md:326-420](), [README.md:202-323](), [README.md:426-500]()

---

# Page: Course Entry Structure

# Course Entry Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document defines the standardized format used for individual course listings within the Awesome CS Courses repository. Each course entry follows a consistent structure to ensure uniform presentation and enable readers to quickly identify available materials.

For information about how courses are organized into categories, see [Course Categories](#2.1). For details about the icon-based material identification system, see [Material Types and Legend System](#2.3).

## Entry Format Overview

Every course entry in the repository follows a standardized markdown format consisting of a header line followed by optional description and resource links. The format ensures consistent presentation across all course categories and enables automated processing.

### Course Entry Anatomy

```mermaid
graph TD
    Entry["Course Entry"] --> Header["Header Line"]
    Entry --> Description["Course Description"]
    Entry --> Resources["Resource Links"]
    
    Header --> CourseID["Course ID/Number"]
    Header --> CourseTitle["Course Title"]
    Header --> University["University Name"]
    Header --> Icons["Material Icons"]
    
    CourseID --> Link["External Course Link"]
    CourseTitle --> Bold["**Bold Formatting**"]
    University --> Italic["*Italic Formatting*"]
    Icons --> VideoIcon["📹 Video Icon"]
    Icons --> NotesIcon["📝 Notes Icon"]
    Icons --> AssignIcon["💻 Assignment Icon"]
    Icons --> ReadIcon["📚 Reading Icon"]
    
    Description --> Bullet["- Course description"]
    Resources --> VideoBullet["- [Lecture Videos](URL)"]
    Resources --> NotesBullet["- [Lecture Notes](URL)"]
    Resources --> AssignBullet["- [Assignments](URL)"]
```

Sources: [README.md:37-42](), [README.md:24-29]()

### Header Line Structure

The header line contains all essential course information and follows this precise format:

```
- [COURSE_ID](COURSE_URL) **Course Title** *University Name* ICON1 ICON2 ICON3 ICON4
```

```mermaid
graph LR
    HeaderLine["Header Line"] --> ListItem["- "]
    HeaderLine --> CourseLink["[CS 61C](URL)"]
    HeaderLine --> Title["**Great Ideas in Computer Architecture**"]
    HeaderLine --> Uni["*UC Berkeley*"]
    HeaderLine --> Icon1["📹"]
    HeaderLine --> Icon2["📝"]
    HeaderLine --> Icon3["💻"]
    HeaderLine --> Icon4["📚"]
    
    CourseLink --> CourseNumber["Course Number"]
    CourseLink --> ExternalURL["External Course URL"]
    Title --> BoldFormat["Bold Markdown"]
    Uni --> ItalicFormat["Italic Markdown"]
```

Sources: [README.md:37](), [CONTRIBUTING.md:7-8]()

## Required Fields

### Course Identifier and Link

The course identifier appears as the first element in square brackets, creating a clickable link to the course's official website or main resource page.

**Format**: `[COURSE_ID](COURSE_URL)`

**Examples**:
- `[CS 61C](http://www-inst.eecs.berkeley.edu/~cs61c/sp15/)`
- `[6.004](https://6004.mit.edu/)`
- `[CS 2043](http://www.cs.cornell.edu/courses/CS2043/2014sp/)`

The course identifier typically follows the institution's naming convention and may include department prefixes, numbers, and letters.

Sources: [README.md:37](), [README.md:43](), [README.md:88]()

### Course Title

The course title appears immediately after the course link in double asterisks for bold formatting.

**Format**: `**Course Title**`

**Examples**:
- `**Great Ideas in Computer Architecture (Machine Structures)**`
- `**Operating Systems**`
- `**Unix Tools & Scripting**`

Sources: [README.md:37](), [README.md:47](), [README.md:88]()

### University Name

The university name follows the course title in single asterisks for italic formatting.

**Format**: `*University Name*`

**Examples**:
- `*UC Berkeley*`
- `*Stanford University*`
- `*Cornell University*`

Sources: [README.md:37](), [README.md:43](), [README.md:88]()

## Material Type Icons

Each course entry includes icons indicating the types of materials available. These icons provide immediate visual feedback about course resources.

### Icon Implementation

```mermaid
graph TD
    IconSystem["Material Icon System"] --> VideoIcon["Video Icon"]
    IconSystem --> NotesIcon["Notes Icon"]
    IconSystem --> AssignIcon["Assignment Icon"]
    IconSystem --> ReadIcon["Reading Icon"]
    
    VideoIcon --> VideoHTML["<img src='emoji/1f4f9.png' alt='Lecture Videos' title='Lecture Videos' />"]
    NotesIcon --> NotesHTML["<img src='emoji/1f4dd.png' alt='Lecture Notes' title='Lecture Notes' />"]
    AssignIcon --> AssignHTML["<img src='emoji/1f4bb.png' alt='Assignments' title='Assignments' />"]
    ReadIcon --> ReadHTML["<img src='emoji/1f4da.png' alt='Readings' title='Readings' />"]
    
    VideoHTML --> VideoUnicode["1f4f9.png"]
    NotesHTML --> NotesUnicode["1f4dd.png"]
    AssignHTML --> AssignUnicode["1f4bb.png"]
    ReadHTML --> ReadUnicode["1f4da.png"]
```

Sources: [README.md:26-29](), [README.md:37]()

The complete HTML structure for each icon includes width, height, alt text, and title attributes:

```html
<img src="https://assets-cdn.github.com/images/icons/emoji/unicode/1f4f9.png" width="20" height="20" alt="Lecture Videos" title="Lecture Videos" />
```

Sources: [README.md:26]()

## Optional Fields

### Course Description

A course description appears as an indented bullet point below the header line, providing context about the course content and objectives.

**Format**: `\t- Course description text`

**Example**:
```
	- The subjects covered in this course include: C and assembly language programming, translation of high-level programs into machine language, computer organization, caches, performance measurement, parallelism, CPU design, warehouse-scale computing, and related topics.
```

Sources: [README.md:38]()

### Resource Links

Individual resource links appear as indented bullet points, each linking to specific course materials.

**Format**: `\t- [Resource Type](URL)`

**Examples**:
```
	- [Lecture Videos](https://archive.org/details/ucberkeley-webcast-PL-XXv-cvA_iCl2-D-FS5mk0jFF6cYSJs_?sort=titleSorter)
	- [Lecture Notes](http://www-inst.eecs.berkeley.edu/~cs61c/sp15/#Calendar)
	- [Assignments](http://web.stanford.edu/class/cs107/assignments.html)
```

Sources: [README.md:39-41](), [README.md:46]()

## Formatting Conventions

### Alphabetization Requirements

Course entries within each category must maintain alphabetical order based on the course identifier. This ordering considers both letters and numbers appropriately.

**Ordering Rules**:
- Numerical courses: CS 61C before CS 107
- Mixed identifiers: CSCE 48 after CS 240
- Department prefixes: CS before CSE before CSCI

```mermaid
graph TD
    AlphabetSort["Alphabetical Sorting"] --> NumericSort["Numeric Comparison"]
    AlphabetSort --> PrefixSort["Department Prefix"]
    AlphabetSort --> CourseSort["Course Number"]
    
    NumericSort --> Rule1["CS 61C < CS 107"]
    PrefixSort --> Rule2["CS < CSE < CSCI"]
    CourseSort --> Rule3["CSCE 48 > CS 240"]
    
    Rule1 --> Implementation["Maintained in README.md"]
    Rule2 --> Implementation
    Rule3 --> Implementation
```

Sources: [CONTRIBUTING.md:7]()

### Indentation Structure

The repository uses consistent tab-based indentation for course descriptions and resource links:

| Element | Indentation | Example |
|---------|-------------|---------|
| Header Line | None | `- [CS 61C](URL) **Title** *University* 📹` |
| Description | 1 tab | `	- Course description text` |
| Resource Links | 1 tab | `	- [Lecture Videos](URL)` |

Sources: [README.md:38-41]()

### Link Formatting

All external links use standard markdown link syntax with descriptive text that clearly indicates the resource type or destination.

**Internal Course Links**: Link to the main course website or primary resource
**Resource Links**: Use descriptive names like "Lecture Videos", "Assignments", "Old Exams"

Sources: [README.md:39-42](), [README.md:46]()

## Category Integration

Course entries exist within category sections that provide organizational structure to the repository. Each category contains an alphabetized list of course entries following the same format.

```mermaid
graph TD
    README["README.md"] --> Systems["### Systems"]
    README --> PL["### Programming Languages / Compilers"]
    README --> Algorithms["### Algorithms"]
    README --> Theory["### CS Theory"]
    
    Systems --> Course1["- [CS 61C](URL) **Architecture** *UC Berkeley* 📹📝💻📚"]
    Systems --> Course2["- [CS 107](URL) **Computer Organization** *Stanford* 📹💻"]
    Systems --> Course3["- [CS 140](URL) **Operating Systems** *Stanford* 💻📝"]
    
    Course1 --> Desc1["	- Course description"]
    Course1 --> Links1["	- [Lecture Videos](URL)"]
    
    Course2 --> Desc2["	- Course description"]
    Course2 --> Links2["	- [Assignments](URL)"]
```

Sources: [README.md:35-43](), [README.md:202-203](), [README.md:326-327]()

---

# Page: Material Types and Legend System

# Material Types and Legend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the icon-based legend system used throughout the Awesome CS Courses repository to indicate the types of educational materials available for each course. The legend provides a standardized visual method for users to quickly identify what resources they can expect to find when accessing a course's materials.

For information about the overall structure of course entries, see [Course Entry Structure](#2.2). For guidelines on properly using icons when contributing courses, see [Contribution Guidelines](#4.1).

## Material Type Categories

The repository uses a four-category classification system to represent the most common types of educational materials found in university courses. Each category has a dedicated icon that appears next to course titles in the listings.

### Core Material Types

| Material Type | Icon Code | Description |
|---------------|-----------|-------------|
| Lecture Videos | `1f4f9.png` | Recorded video lectures, typically from classroom sessions |
| Lecture Notes | `1f4dd.png` | Written course materials, slides, and supplementary notes |
| Assignments | `1f4bb.png` | Programming assignments, labs, projects, and homework |
| Readings | `1f4da.png` | Required textbooks, papers, and supplementary reading materials |

Sources: [README.md:26-29]()

## Icon Implementation

### HTML Structure

Each material type icon is implemented using standard HTML `<img>` tags with specific attributes for accessibility and consistent display:

```html
<img src="https://assets-cdn.github.com/images/icons/emoji/unicode/[UNICODE].png" 
     width="20" 
     height="20" 
     alt="[Material Type]" 
     title="[Material Type]" />
```

The icons use GitHub's emoji assets hosted at `assets-cdn.github.com` with Unicode identifiers corresponding to standard emoji characters.

Sources: [README.md:26-29]()

### Icon Specifications

```mermaid
graph TB
    subgraph "Icon System Architecture"
        A["GitHub Emoji CDN<br/>assets-cdn.github.com"] --> B["Unicode PNG Files"]
        B --> C["1f4f9.png<br/>(📹 Video Camera)"]
        B --> D["1f4dd.png<br/>(📝 Memo)"]
        B --> E["1f4bb.png<br/>(💻 Personal Computer)"]
        B --> F["1f4da.png<br/>(📚 Books)"]
        
        C --> G["Lecture Videos Icon"]
        D --> H["Lecture Notes Icon"]
        E --> I["Assignments Icon"]
        F --> J["Readings Icon"]
        
        G --> K["Course Entry Display"]
        H --> K
        I --> K
        J --> K
    end
```

Sources: [README.md:26-29]()

## Legend Display System

### Legend Section Structure

The legend appears in a dedicated section near the top of the README, immediately following the Table of Contents and before the course listings begin. This placement ensures users understand the icon system before browsing courses.

```mermaid
graph TD
    A["README.md Structure"] --> B["Introduction Section"]
    B --> C["Table of Contents"]
    C --> D["Legend Section<br/>(Lines 24-29)"]
    D --> E["Course Categories"]
    E --> F["Individual Course Entries<br/>with Icons"]
    
    D --> G["Legend Entry Format"]
    G --> H["Icon Image Tag"]
    G --> I["Descriptive Text"]
    
    style D fill:#f9f9f9
    style G fill:#f9f9f9
```

Sources: [README.md:24-29](), [README.md:10-22]()

## Course Entry Integration

### Icon Placement Pattern

Icons appear immediately after the university name in each course entry, following a consistent pattern:

```
[Course Code] **Course Title** *University Name* [ICONS] [DESCRIPTION]
```

### Multi-Icon Display

Courses often have multiple material types available, with icons displayed in sequence:

```mermaid
graph LR
    A["Course Header"] --> B["CS 61C **Great Ideas...**"]
    B --> C["*UC Berkeley*"]
    C --> D["📹 Video Icon"]
    D --> E["📝 Notes Icon"]
    E --> F["💻 Assignments Icon"]
    F --> G["📚 Readings Icon"]
    G --> H["Course Description"]
    
    style A fill:#e8f5e8
    style H fill:#e8f5e8
```

Sources: [README.md:37]()

## Implementation Details

### Accessibility Features

Each icon includes both `alt` and `title` attributes to support screen readers and provide tooltips:

- **alt attribute**: Provides text alternative for screen readers
- **title attribute**: Creates hover tooltips explaining the material type
- **Fixed dimensions**: 20x20 pixels for consistent visual alignment

Sources: [README.md:26-29]()

### Contribution Guidelines Integration

The contributing guidelines specifically address icon usage to maintain consistency across the repository:

```mermaid
graph TB
    subgraph "Contribution Workflow"
        A["New Course Submission"] --> B["Course Information"]
        B --> C["Available Materials Assessment"]
        C --> D["Icon Selection Process"]
        
        D --> E["📹 Has Video Lectures?"]
        D --> F["📝 Has Lecture Notes?"]
        D --> G["💻 Has Assignments?"]
        D --> H["📚 Has Readings?"]
        
        E --> I["Add Video Icon"]
        F --> J["Add Notes Icon"]
        G --> K["Add Assignments Icon"]
        H --> L["Add Readings Icon"]
        
        I --> M["Generate Course Entry"]
        J --> M
        K --> M
        L --> M
    end
```

Sources: [CONTRIBUTING.md:8-9]()

### Copy-Paste Workflow

Contributors can easily find and copy the icon HTML code directly from the README legend section or existing course entries, ensuring consistent implementation without requiring knowledge of the underlying HTML structure.

Sources: [CONTRIBUTING.md:8-9]()

## Visual Consistency Standards

The icon system maintains visual consistency through:

1. **Uniform sizing**: All icons use 20x20 pixel dimensions
2. **Standard spacing**: Icons are separated by single spaces
3. **Consistent ordering**: No enforced order, but similar material types often appear together
4. **Semantic meaning**: Each icon clearly represents its corresponding material type through familiar visual metaphors

Sources: [README.md:26-29](), [CONTRIBUTING.md:8-9]()

---

# Page: Navigation and Usage

# Navigation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document explains how to browse, search, and access course materials through the Awesome CS Courses repository interface and external links. It covers the navigation mechanisms built into the static markdown structure and how users can efficiently locate and access educational resources.

For information about how courses are organized and structured within the repository, see [Content Organization](#2). For details on contributing new courses, see [Contributing to the Repository](#4).

## Repository Navigation Structure

The Awesome CS Courses repository uses a hierarchical navigation system implemented through markdown anchors and internal linking within the `README.md` file.

```mermaid
graph TD
    TOC["Table of Contents"] --> ALGO["#algorithms"]
    TOC --> AI["#artificial-intelligence"] 
    TOC --> GRAPHICS["#computer-graphics"]
    TOC --> THEORY["#cs-theory"]
    TOC --> INTRO["#introduction-to-cs"]
    TOC --> ML["#machine-learning"]
    TOC --> MISC["#misc"]
    TOC --> PL["#programming-languages--compilers"]
    TOC --> SEC["#security"]
    TOC --> SYS["#systems"]
    TOC --> STATS["#statistics"]
    
    ALGO --> COURSE1["Individual Course Entries"]
    SYS --> COURSE2["Individual Course Entries"]
    AI --> COURSE3["Individual Course Entries"]
    
    COURSE1 --> EXT1["External University Resources"]
    COURSE2 --> EXT2["External University Resources"]
    COURSE3 --> EXT3["External University Resources"]
```

The navigation begins with the Table of Contents section [README.md:12-22](), which provides markdown anchor links to each of the 11 subject categories. Users click these links to jump directly to relevant course sections within the same document.

Sources: [README.md:12-22]()

## Legend and Material Type System

The repository uses a visual icon system to indicate what types of educational materials are available for each course. This legend system is defined at [README.md:24-29]().

| Icon | Meaning | HTML Code |
|------|---------|-----------|
| 📹 | Lecture Videos | `<img src="..." alt="Lecture Videos" title="Lecture Videos" />` |
| 📝 | Lecture Notes | `<img src="..." alt="Lecture Notes" title="Lecture Notes" />` |
| 💻 | Assignments/Labs | `<img src="..." alt="Assignments" title="Assignments" />` |
| 📚 | Readings | `<img src="..." alt="Readings" title="Readings" />` |

```mermaid
graph LR
    USER["User"] --> LEGEND["Legend Section"]
    LEGEND --> VIDEO["📹 Video Materials"]
    LEGEND --> NOTES["📝 Written Materials"]  
    LEGEND --> ASSIGN["💻 Interactive Work"]
    LEGEND --> READING["📚 Reference Materials"]
    
    VIDEO --> IDENTIFY["Identify Available Resources"]
    NOTES --> IDENTIFY
    ASSIGN --> IDENTIFY
    READING --> IDENTIFY
```

This system allows users to quickly scan course listings and identify which types of materials are available before clicking through to external resources.

Sources: [README.md:24-29]()

## Course Entry Navigation Pattern

Each course entry follows a standardized format that facilitates consistent navigation and resource access. The pattern includes course identifier, title, institution, material icons, description, and resource links.

### Course Entry Structure

```mermaid
graph TD
    ENTRY["Course Entry"] --> HEADER["Course ID + Title + Institution"]
    ENTRY --> ICONS["Material Type Icons"]
    ENTRY --> DESC["Course Description"]
    ENTRY --> LINKS["Resource Link List"]
    
    HEADER --> EXT_MAIN["Main Course Website"]
    ICONS --> FILTER["User Filtering Decision"]
    LINKS --> VIDEO_LINK["Lecture Videos"]
    LINKS --> NOTE_LINK["Lecture Notes"] 
    LINKS --> ASSIGN_LINK["Assignments"]
    LINKS --> EXAM_LINK["Old Exams"]
    
    FILTER --> ACCESS["Access Specific Materials"]
```

For example, the CS 61C entry [README.md:37-42]() demonstrates this pattern:
- **Header**: `CS 61C **Great Ideas in Computer Architecture** *UC Berkeley*`
- **Icons**: Four material type indicators
- **Description**: Multi-line course content summary
- **Links**: Bulleted list of specific resource URLs

Sources: [README.md:37-42]()

## Category-Based Browse Navigation

The repository organizes courses into 11 distinct categories, each accessible through the table of contents navigation system.

```mermaid
graph TB
    subgraph "Primary Categories"
        SYS_CAT["Systems Category"]
        ALGO_CAT["Algorithms Category"]
        AI_CAT["AI Category"]
        PL_CAT["Programming Languages Category"]
    end
    
    subgraph "Course Distribution"
        SYS_CAT --> SYS_COURSES["17+ Systems Courses"]
        ALGO_CAT --> ALGO_COURSES["12+ Algorithm Courses"]
        AI_CAT --> AI_COURSES["8+ AI Courses"]
        PL_CAT --> PL_COURSES["25+ PL Courses"]
    end
    
    subgraph "Access Pattern"
        SYS_COURSES --> BROWSE["Sequential Browse"]
        ALGO_COURSES --> SEARCH["Alphabetical Lookup"]
        AI_COURSES --> FILTER["Icon-Based Filtering"]
        PL_COURSES --> DIRECT["Direct Link Access"]
    end
```

The Systems category [README.md:35-200]() contains the largest collection, while specialized categories like Security and Statistics have more focused course selections.

Sources: [README.md:35-200](), [README.md:12-22]()

## External Resource Access Patterns

Course materials are hosted on external university websites, requiring navigation through institutional systems and platforms.

### University Platform Integration

```mermaid
graph TD
    REPO["Awesome CS Repository"] --> BERKELEY["UC Berkeley Courses"]
    REPO --> STANFORD["Stanford Courses"]
    REPO --> MIT["MIT Courses"]
    REPO --> CMU["Carnegie Mellon Courses"]
    
    BERKELEY --> INST_EECS["inst.eecs.berkeley.edu"]
    STANFORD --> WEB_STANFORD["web.stanford.edu"]
    MIT --> CSAIL["csail.mit.edu"]
    CMU --> CS_CMU["cs.cmu.edu"]
    
    INST_EECS --> ARCHIVE["archive.org video links"]
    WEB_STANFORD --> YOUTUBE["YouTube playlists"]
    CSAIL --> OCW["MIT OpenCourseWare"]
    CS_CMU --> PANOPTO["Panopto video system"]
```

Each institution uses different hosting platforms and URL structures, requiring users to navigate through:
- University course websites
- Video hosting platforms (YouTube, Archive.org, Panopto)
- Document repositories
- Assignment submission systems

Sources: [README.md:37-200]()

## Search and Discovery Mechanisms

The repository supports multiple discovery approaches for locating relevant courses and materials.

### Alphabetical Organization

Within each category, courses are maintained in alphabetical order by course identifier [CONTRIBUTING.md:7](). This enables systematic browsing and quick location of specific known courses.

### Icon-Based Filtering

Users can scan the material type icons to identify courses that provide specific resource types:
- Courses with 📹 icons for video-based learning
- Courses with 💻 icons for hands-on programming experience  
- Courses with 📚 icons for theoretical reading materials

### Institution-Based Grouping

Courses naturally cluster by institution, allowing users to explore multiple offerings from universities they recognize or prefer.

```mermaid
graph LR
    DISCOVERY["Course Discovery"] --> ALPHA["Alphabetical Browse"]
    DISCOVERY --> MATERIAL["Material Type Filter"]
    DISCOVERY --> INSTITUTION["Institution Preference"] 
    DISCOVERY --> TOPIC["Subject Category"]
    
    ALPHA --> SYSTEMATIC["Sequential Review"]
    MATERIAL --> TARGETED["Resource-Specific Access"]
    INSTITUTION --> TRUSTED["Known University Sources"]
    TOPIC --> FOCUSED["Domain Expertise"]
    
    SYSTEMATIC --> ACCESS["External Resource Access"]
    TARGETED --> ACCESS
    TRUSTED --> ACCESS  
    FOCUSED --> ACCESS
```

Sources: [CONTRIBUTING.md:7](), [README.md:24-29]()

## Link Reliability and Access Patterns

The repository contains direct links to university-hosted resources, which follow different persistence and access patterns depending on the hosting institution.

### Persistent Resource Types
- MIT OpenCourseWare links maintain long-term stability
- Archive.org video collections provide redundant access
- GitHub-hosted course materials offer version control

### Institution-Specific Patterns
- Berkeley uses `inst.eecs.berkeley.edu` for current course instances
- Stanford maintains `web.stanford.edu/class/` URL structure
- CMU courses often link to faculty personal pages

Users should expect occasional link changes as universities update their course management systems and hosting infrastructure.

Sources: [README.md:37-200]()

---

# Page: Contributing to the Repository

# Contributing to the Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document provides an overview of how community members can contribute new courses and improvements to the Awesome CS Courses repository through GitHub's pull request system. It covers the high-level contribution workflow, repository structure, and key components that contributors need to understand.

For detailed contribution rules and formatting standards, see [Contribution Guidelines](#4.1). For information about the review and approval process, see [Quality Control and Review Process](#4.2).

## Contribution Overview

The repository operates as a curated, community-driven collection where contributors submit new course entries via GitHub pull requests. The contribution system emphasizes quality over quantity, focusing on lesser-known university courses that provide free access to high-quality educational materials.

```mermaid
graph TB
    subgraph "Contributor Workflow"
        DISCOVER["Contributor Discovers Course"]
        FORK["Fork Repository"]
        EDIT["Edit README.md"]
        SUBMIT["Submit Pull Request"]
        REVIEW["Maintainer Review"]
        MERGE["Merge to Main Branch"]
    end
    
    subgraph "Repository Files"
        README["README.md<br/>Main Course Catalog"]
        CONTRIB["CONTRIBUTING.md<br/>Guidelines Document"]
    end
    
    subgraph "Quality Gates"
        ALPHA["Alphabetization Check"]
        ICONS["Icon Format Validation"]
        CONTENT["Content Quality Review"]
    end
    
    DISCOVER --> FORK
    FORK --> EDIT
    EDIT --> README
    README --> SUBMIT
    SUBMIT --> REVIEW
    REVIEW --> ALPHA
    REVIEW --> ICONS
    REVIEW --> CONTENT
    ALPHA --> MERGE
    ICONS --> MERGE
    CONTENT --> MERGE
    CONTRIB --> REVIEW
```

Sources: [CONTRIBUTING.md:1-8](), [README.md:1-450]()

## Repository Structure for Contributors

Contributors primarily interact with two files in the repository root. The main course catalog resides in `README.md`, while contribution guidelines are documented in `CONTRIBUTING.md`.

```mermaid
graph LR
    subgraph "Repository Root"
        README_FILE["README.md"]
        CONTRIB_FILE["CONTRIBUTING.md"]
    end
    
    subgraph "README.md Structure"
        TOC["Table of Contents<br/>Lines 9-22"]
        LEGEND["Legend System<br/>Lines 24-29"]
        SYSTEMS["Systems Category<br/>Lines 35-200"]
        PROGLANGS["Programming Languages<br/>Lines 202-323"]
        ALGORITHMS["Algorithms Category<br/>Lines 326-423"]
        OTHER_CATS["Other Categories<br/>Lines 424+"]
    end
    
    subgraph "Course Entry Format"
        COURSE_LINE["Course Title Line"]
        DESCRIPTION["Course Description"]
        LINKS["Resource Links"]
    end
    
    README_FILE --> TOC
    README_FILE --> LEGEND
    README_FILE --> SYSTEMS
    README_FILE --> PROGLANGS
    README_FILE --> ALGORITHMS
    README_FILE --> OTHER_CATS
    
    SYSTEMS --> COURSE_LINE
    PROGLANGS --> COURSE_LINE
    ALGORITHMS --> COURSE_LINE
    COURSE_LINE --> DESCRIPTION
    DESCRIPTION --> LINKS
```

Sources: [README.md:9-22](), [README.md:24-29](), [README.md:35-450](), [CONTRIBUTING.md:1-8]()

## Course Entry Components

Each course entry follows a standardized format within the category sections of `README.md`. The format includes course identifiers, institutional information, material type indicators, and resource links.

| Component | Purpose | Example |
|-----------|---------|---------|
| Course Code | Unique course identifier | `CS 61C`, `15-213` |
| Course Title | Descriptive course name | `**Great Ideas in Computer Architecture**` |
| Institution | University name | `*UC Berkeley*`, `*MIT*` |
| Material Icons | Available resource types | 📹 (videos), 📝 (notes), 💻 (assignments), 📚 (readings) |
| Description | Course content overview | Bullet point describing topics covered |
| Resource Links | Direct links to materials | Lecture videos, assignments, notes |

The icon system uses specific GitHub emoji URLs defined in the legend section:

```mermaid
graph TB
    subgraph "Legend System Implementation"
        LEGEND_SECTION["Legend Section<br/>README.md:24-29"]
        VIDEO_ICON["Video Icon<br/>unicode/1f4f9.png"]
        NOTES_ICON["Notes Icon<br/>unicode/1f4dd.png"] 
        ASSIGN_ICON["Assignments Icon<br/>unicode/1f4bb.png"]
        READ_ICON["Readings Icon<br/>unicode/1f4da.png"]
    end
    
    subgraph "Course Entry Usage"
        COURSE_ENTRY["Course Entry Line"]
        ICON_USAGE["Icon Implementation"]
    end
    
    LEGEND_SECTION --> VIDEO_ICON
    LEGEND_SECTION --> NOTES_ICON
    LEGEND_SECTION --> ASSIGN_ICON
    LEGEND_SECTION --> READ_ICON
    
    VIDEO_ICON --> ICON_USAGE
    NOTES_ICON --> ICON_USAGE
    ASSIGN_ICON --> ICON_USAGE
    READ_ICON --> ICON_USAGE
    
    ICON_USAGE --> COURSE_ENTRY
```

Sources: [README.md:24-29](), [README.md:37-42](), [CONTRIBUTING.md:7-8]()

## Quality Control Framework

The contribution system implements several quality control mechanisms to maintain repository standards. These controls are enforced during the pull request review process.

```mermaid
graph TD
    subgraph "Quality Control Gates"
        ALPHABETICAL["Alphabetization Requirement<br/>CONTRIBUTING.md:7"]
        ICON_FORMAT["Icon Format Consistency<br/>CONTRIBUTING.md:8"]
        CONTENT_FILTER["Content Filtering<br/>CONTRIBUTING.md:3"]
    end
    
    subgraph "Validation Checks"
        ALPHA_CHECK["Course Code Ordering<br/>CS 61C before CS 162"]
        ICON_CHECK["Proper Icon URLs<br/>GitHub emoji assets"]
        FILTER_CHECK["Non-MOOC Courses<br/>Unknown/lesser-known only"]
    end
    
    subgraph "Review Process"
        PR_SUBMIT["Pull Request Submission"]
        MAINTAINER_REVIEW["Maintainer Review"]
        APPROVAL["Approval/Rejection"]
    end
    
    ALPHABETICAL --> ALPHA_CHECK
    ICON_FORMAT --> ICON_CHECK
    CONTENT_FILTER --> FILTER_CHECK
    
    ALPHA_CHECK --> MAINTAINER_REVIEW
    ICON_CHECK --> MAINTAINER_REVIEW
    FILTER_CHECK --> MAINTAINER_REVIEW
    
    PR_SUBMIT --> MAINTAINER_REVIEW
    MAINTAINER_REVIEW --> APPROVAL
```

Sources: [CONTRIBUTING.md:3-8]()

## Contribution Workflow Integration

The contribution process integrates with GitHub's standard fork-and-pull-request workflow, with specific requirements for the Awesome CS Courses repository structure.

Contributors must:
1. Fork the repository to create a personal copy
2. Edit the appropriate category section in `README.md`
3. Maintain alphabetical ordering within categories
4. Include proper material type icons using the established format
5. Submit a pull request with the new course entry
6. Respond to maintainer feedback during review

The maintainer review process validates against the criteria defined in `CONTRIBUTING.md` and ensures consistency with the existing repository structure and formatting standards.

Sources: [CONTRIBUTING.md:1-8]()

## Next Steps

For detailed information about specific contribution requirements, formatting standards, and content guidelines, see [Contribution Guidelines](#4.1).

For information about the review process, approval criteria, and maintenance workflows, see [Quality Control and Review Process](#4.2).

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document provides detailed rules and standards for contributing new courses to the Awesome CS Courses repository. It covers content selection criteria, formatting requirements, and the submission workflow for maintaining the quality and consistency of the course catalog.

For information about navigating and using the repository, see [Navigation and Usage](#3). For details about the review and approval process, see [Quality Control and Review Process](#4.2).

## Content Selection Criteria

The repository focuses on curating high-quality computer science courses that meet specific criteria to distinguish them from popular, widely-known educational resources.

### Target Course Types

The contribution guidelines emphasize adding courses that are:
- **Relatively unknown** compared to popular MOOCs or widely-publicized courses
- **University-hosted** with comprehensive materials available online
- **Free to access** without registration requirements
- **Complete** with multiple resource types (lectures, assignments, exams, etc.)

### Excluded Content

Contributions should avoid:
- Popular MOOCs already well-covered by aggregation services like ClassCentral
- Courses without substantial freely available materials
- Incomplete or outdated course offerings
- Duplicate entries of existing courses

```mermaid
graph TB
    subgraph "Content Filtering Process"
        PROPOSAL["Course Proposal"]
        CHECK1{"Is course relatively<br/>unknown?"}
        CHECK2{"Materials freely<br/>available online?"}
        CHECK3{"Complete course<br/>offering?"}
        CHECK4{"Not already<br/>in repository?"}
        ACCEPT["Accept for<br/>README.md"]
        REJECT["Reject Proposal"]
    end
    
    PROPOSAL --> CHECK1
    CHECK1 -->|Yes| CHECK2
    CHECK1 -->|No| REJECT
    CHECK2 -->|Yes| CHECK3
    CHECK2 -->|No| REJECT
    CHECK3 -->|Yes| CHECK4
    CHECK3 -->|No| REJECT
    CHECK4 -->|Yes| ACCEPT
    CHECK4 -->|No| REJECT
```

*Sources: [CONTRIBUTING.md:3](), [README.md:7]()*

## Formatting Requirements

All course entries must follow the standardized format defined in the repository structure to maintain consistency and usability.

### Alphabetization Standards

Course entries within each category must be maintained in alphabetical order by course code. The sorting logic follows these rules:

- Course codes are sorted alphanumerically (e.g., "CS 61B" before "CS 162")
- Numeric portions are compared as integers (e.g., "CSCE 48" appears after "CS 240")
- Category sections in the table of contents maintain alphabetical order

### Material Type Icons

Each course entry must include appropriate icons indicating available material types:

| Icon Code | Material Type | HTML Reference |
|-----------|---------------|----------------|
| 📹 | Lecture Videos | `<img src="https://assets-cdn.github.com/images/icons/emoji/unicode/1f4f9.png" width="20" height="20" alt="Lecture Videos" title="Lecture Videos" />` |
| 📝 | Lecture Notes | `<img src="https://assets-cdn.github.com/images/icons/emoji/unicode/1f4dd.png" width="20" height="20" alt="Lecture Notes" title="Lecture Notes" />` |
| 💻 | Assignments/Labs | `<img src="https://assets-cdn.github.com/images/icons/emoji/unicode/1f4bb.png" width="20" height="20" alt="Assignments" title="Assignments" />` |
| 📚 | Readings | `<img src="https://assets-cdn.github.com/images/icons/emoji/unicode/1f4da.png" width="20" height="20" alt="Readings" title="Readings" />` |

```mermaid
graph LR
    subgraph "README.md Structure"
        TOC["Table of Contents<br/>(Lines 12-22)"]
        LEGEND["Legend Section<br/>(Lines 24-29)"]
        CATEGORIES["Course Categories<br/>(Lines 35+)"]
    end
    
    subgraph "Course Entry Format"
        COURSECODE["Course Code"]
        TITLE["Course Title"]
        UNIVERSITY["University Name"]
        ICONS["Material Icons"]
        DESCRIPTION["Course Description"]
        LINKS["Resource Links"]
    end
    
    subgraph "Validation Rules"
        ALPHA["Alphabetical Order<br/>within Category"]
        ICONREQ["Required Material<br/>Type Icons"]
        LINKFORMAT["Proper Link<br/>Formatting"]
    end
    
    CATEGORIES --> COURSECODE
    COURSECODE --> TITLE
    TITLE --> UNIVERSITY
    UNIVERSITY --> ICONS
    ICONS --> DESCRIPTION
    DESCRIPTION --> LINKS
    
    LEGEND --> ICONS
    ALPHA --> COURSECODE
    ICONREQ --> ICONS
    LINKFORMAT --> LINKS
```

*Sources: [README.md:24-29](), [README.md:35-200](), [CONTRIBUTING.md:7-8]()*

## Course Entry Structure

Each course entry follows a standardized template that ensures consistency across the repository.

### Standard Entry Format

```
- [COURSE_CODE](URL) **Course Title** *University Name* ICONS
    - Course description paragraph
    - [Resource Type](URL)
    - [Resource Type](URL)
    - Additional resource links as needed
```

### Category Organization

Courses are organized into the following categories as defined in the table of contents:

- Algorithms
- Artificial Intelligence  
- Computer Graphics
- CS Theory
- Introduction to CS
- Machine Learning
- Misc
- Programming Languages / Compilers
- Security
- Systems
- Statistics / Regression

*Sources: [README.md:12-22](), [README.md:35+]()*

## Submission Workflow

Contributors must follow the established GitHub workflow for submitting new courses and modifications.

### Pull Request Process

1. **Fork the repository** and create a feature branch
2. **Add course entries** to the appropriate category in `README.md`
3. **Verify alphabetical ordering** within the target category
4. **Include proper material icons** based on available resources
5. **Submit pull request** with descriptive commit message

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant GH as "GitHub Repository"
    participant CM as "CONTRIBUTING.md"
    participant RM as "README.md"
    participant R as "Reviewer"
    
    C->>CM: "Read contribution guidelines"
    CM->>C: "Guidelines and standards"
    
    C->>RM: "Identify target category"
    C->>RM: "Add course entry with icons"
    C->>RM: "Verify alphabetical order"
    
    C->>GH: "Submit pull request"
    GH->>R: "Trigger review process"
    
    R->>RM: "Validate formatting"
    R->>RM: "Check alphabetization"
    R->>RM: "Verify icon usage"
    
    alt "Approved"
        R->>GH: "Merge to main branch"
        GH->>RM: "Update course catalog"
    else "Changes needed"
        R->>C: "Request modifications"
        C->>GH: "Submit updated PR"
    end
```

*Sources: [CONTRIBUTING.md:3](), [CONTRIBUTING.md:5-8]()*

## Validation Requirements

All contributions must meet specific technical and content standards before acceptance.

### Technical Validation

- **File Integrity**: Changes must only modify `README.md` in appropriate sections
- **Markdown Syntax**: Proper markdown formatting for links, headers, and lists
- **Icon Implementation**: Correct HTML img tags for material type indicators
- **Link Functionality**: All provided URLs must be accessible and functional

### Content Validation  

- **Uniqueness**: Course not already present in any category
- **Completeness**: Sufficient description and resource links provided
- **Accuracy**: Course information matches actual offering
- **Quality**: Materials meet repository standards for educational value

```mermaid
graph TD
    subgraph "Validation Checklist"
        TECH["Technical Standards"]
        CONTENT["Content Standards"]
        FORMAT["Format Requirements"]
    end
    
    subgraph "Technical Checks"
        SYNTAX["Markdown Syntax"]
        ICONS["Icon HTML Tags"]
        LINKS["Link Functionality"]
        FILES["File Modifications"]
    end
    
    subgraph "Content Checks"
        UNIQUE["Course Uniqueness"]
        COMPLETE["Content Completeness"]
        ACCURATE["Information Accuracy"]
        QUALITY["Educational Quality"]
    end
    
    subgraph "Format Checks"
        ALPHA_CHECK["Alphabetical Order"]
        CATEGORY["Correct Category"]
        TEMPLATE["Entry Template"]
        ICONS_REQ["Required Icons"]
    end
    
    TECH --> SYNTAX
    TECH --> ICONS
    TECH --> LINKS
    TECH --> FILES
    
    CONTENT --> UNIQUE
    CONTENT --> COMPLETE
    CONTENT --> ACCURATE
    CONTENT --> QUALITY
    
    FORMAT --> ALPHA_CHECK
    FORMAT --> CATEGORY
    FORMAT --> TEMPLATE
    FORMAT --> ICONS_REQ
```

*Sources: [CONTRIBUTING.md:7-8](), [README.md:24-29]()*

---

# Page: Quality Control and Review Process

# Quality Control and Review Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document covers the systematic review workflow and validation procedures used to maintain the quality and consistency of course submissions to the Awesome CS Courses repository. This includes the pull request lifecycle, validation criteria, approval processes, and ongoing maintenance practices.

For information about the specific contribution rules and formatting standards, see [Contribution Guidelines](#4.1). For details about the overall repository structure and content organization, see [Content Organization](#2).

## Pull Request Workflow

The quality control process begins when contributors submit new courses or modifications through GitHub's pull request system. This workflow ensures that all changes undergo systematic review before being merged into the main catalog.

### Submission and Initial Review Flow

```mermaid
sequenceDiagram
  participant C as "Contributor"
  participant GH as "GitHub"
  participant M as "Maintainer"
  participant README as "README.md"
  participant CONTRIB as "CONTRIBUTING.md"
  
  Note over C,README: "Course Submission Process"
  
  C->>CONTRIB: "Read contribution guidelines"
  CONTRIB->>C: "Return filtering criteria and format rules"
  
  C->>GH: "Submit pull request with course additions"
  GH->>M: "Notify maintainer of new PR"
  
  M->>README: "Review proposed changes to course catalog"
  M->>M: "Execute validation workflow"
  
  alt "Changes approved"
    M->>README: "Merge changes to main catalog"
    M->>C: "Approve and merge PR"
  else "Changes require modifications"
    M->>C: "Request changes with specific feedback"
    C->>GH: "Submit updated PR"
  else "Changes rejected"
    M->>C: "Close PR with rejection rationale"
  end
  
  Note over README: "Updated course catalog available"
```

**Sources:** [CONTRIBUTING.md:1-8](), [README.md:1-31]()

## Content Validation Framework

The review process implements a multi-layered validation system to ensure submitted courses meet the repository's quality and relevance standards.

### Validation Criteria and Decision Matrix

| Validation Layer | Criteria | File Reference | Rejection Triggers |
|------------------|----------|----------------|-------------------|
| **Content Filtering** | Avoid popular MOOCs/OCW courses | [CONTRIBUTING.md:3]() | Course available on ClassCentral |
| **Uniqueness Check** | Focus on "relatively unknown" courses | [CONTRIBUTING.md:3]() | Widespread availability |
| **Material Availability** | Free online materials required | [CONTRIBUTING.md:3]() | Paywall or restricted access |
| **Resource Quality** | Must include assignments, lectures, exams | [README.md:7]() | Insufficient materials |
| **Institution Credibility** | University-level courses preferred | [README.md:37-422]() | Non-academic sources |

### Content Validation Process

```mermaid
flowchart TD
  PR["Pull Request Submitted"] --> Filter["Content Filtering Check"]
  
  Filter --> Popular{"Is course popular<br/>(MOOC/MIT OCW)?"}
  Popular -->|Yes| Reject1["Reject: Popular course"]
  Popular -->|No| Materials["Material Availability Check"]
  
  Materials --> Access{"Materials freely<br/>accessible online?"}
  Access -->|No| Reject2["Reject: No free materials"]
  Access -->|Yes| Quality["Quality Assessment"]
  
  Quality --> Complete{"Includes assignments,<br/>lectures, exams?"}
  Complete -->|No| Reject3["Reject: Incomplete materials"]
  Complete -->|Yes| Institution["Institution Check"]
  
  Institution --> Valid{"Credible academic<br/>institution?"}
  Valid -->|No| Reject4["Reject: Non-academic source"]
  Valid -->|Yes| Format["Format Validation"]
  
  Format --> Approve["Approve for Format Review"]
  
  Reject1 --> End["PR Closed"]
  Reject2 --> End
  Reject3 --> End  
  Reject4 --> End
```

**Sources:** [CONTRIBUTING.md:3](), [README.md:7]()

## Format and Structure Validation

Once content passes initial filtering, submissions undergo rigorous format validation to maintain consistency across the catalog.

### Alphabetization and Structure Validation

The validation process ensures proper placement within the category structure defined in [README.md:12-22]() and maintains alphabetical ordering as specified in [CONTRIBUTING.md:7]().

```mermaid
flowchart LR
  subgraph "Format Validation Pipeline"
    Entry["Course Entry Submitted"] --> Category["Category Placement Check"]
    
    Category --> Alpha["Alphabetization Validation"]
    Alpha --> Icons["Icon System Validation"]
    Icons --> Links["Link Verification"]
    Links --> Structure["Entry Structure Check"]
  end
  
  subgraph "README.md Structure"
    TOC["Table of Contents<br/>[README.md:12-22]()"]
    Legend["Legend System<br/>[README.md:24-29]()"]
    Categories["Course Categories<br/>[README.md:35-422]()"]
  end
  
  subgraph "Validation Rules"
    AlphaRule["Alphabetical Ordering<br/>[CONTRIBUTING.md:7]()"]
    IconRule["Icon Usage Standards<br/>[CONTRIBUTING.md:8]()"]
    FormatRule["Entry Format Standards"]
  end
  
  Category --> TOC
  Icons --> Legend
  Alpha --> AlphaRule
  Icons --> IconRule
```

### Icon System Validation

The repository uses a standardized icon system defined in [README.md:26-29]() to indicate available material types:

| Icon Type | Validation Check | Required Format |
|-----------|------------------|-----------------|
| 📹 Lecture Videos | Links to video content verified | `<img src="..." alt="Lecture Videos" title="Lecture Videos" />` |
| 📝 Lecture Notes | Notes or slides accessibility confirmed | `<img src="..." alt="Lecture Notes" title="Lecture Notes" />` |
| 💻 Assignments | Assignment materials available | `<img src="..." alt="Assignments" title="Assignments" />` |
| 📚 Readings | Reading materials accessible | `<img src="..." alt="Readings" title="Readings" />` |

**Sources:** [README.md:26-29](), [CONTRIBUTING.md:8]()

## Material Verification Process

Each submitted course undergoes verification to ensure that claimed materials are actually available and meet quality standards.

### Resource Accessibility Validation

```mermaid
graph TB
  Course["Course Submission"] --> Videos["Video Links Check"]
  Course --> Notes["Notes/Slides Check"]  
  Course --> Assignments["Assignment Check"]
  Course --> Readings["Reading Materials Check"]
  
  Videos --> VideoOK{"Links accessible<br/>and functional?"}
  Notes --> NotesOK{"Notes available<br/>without paywall?"}
  Assignments --> AssignOK{"Assignments downloadable<br/>or viewable?"}
  Readings --> ReadOK{"Reading list<br/>accessible?"}
  
  VideoOK -->|Yes| VideoPass["✓ Video validation passed"]
  VideoOK -->|No| VideoFail["✗ Remove video icon"]
  
  NotesOK -->|Yes| NotesPass["✓ Notes validation passed"] 
  NotesOK -->|No| NotesFail["✗ Remove notes icon"]
  
  AssignOK -->|Yes| AssignPass["✓ Assignment validation passed"]
  AssignOK -->|No| AssignFail["✗ Remove assignment icon"]
  
  ReadOK -->|Yes| ReadPass["✓ Reading validation passed"]
  ReadOK -->|No| ReadFail["✗ Remove reading icon"]
  
  VideoPass --> Final["Final Approval Check"]
  NotesPass --> Final
  AssignPass --> Final
  ReadPass --> Final
```

**Sources:** [README.md:26-29](), [README.md:37-422]()

## Approval Criteria and Decision Making

The final approval decision considers multiple factors beyond basic validation, ensuring that each addition enhances the overall value of the catalog.

### Decision Matrix for Course Approval

| Criteria Category | Weight | Evaluation Factors | Decision Impact |
|------------------|--------|-------------------|-----------------|
| **Content Quality** | High | Comprehensiveness of materials, academic rigor | Accept/Reject |
| **Uniqueness** | High | Unavailable elsewhere, specialized focus | Accept/Reject |
| **Format Compliance** | Medium | Proper icons, alphabetization, structure | Request Changes |
| **Link Quality** | Medium | All links functional, stable hosting | Request Changes |
| **Description Quality** | Low | Clear course description, proper formatting | Minor Revisions |

### Approval Workflow States

```mermaid
stateDiagram-v2
  [*] --> Submitted: "PR Created"
  
  Submitted --> UnderReview: "Maintainer begins review"
  
  UnderReview --> ContentValid: "Content validation passed"
  UnderReview --> ContentRejected: "Fails content criteria"
  
  ContentValid --> FormatValid: "Format validation passed"
  ContentValid --> FormatChanges: "Format issues found"
  
  FormatValid --> MaterialValid: "Material verification passed"
  FormatValid --> MaterialChanges: "Material issues found"
  
  MaterialValid --> Approved: "All validations passed"
  
  FormatChanges --> ChangesRequested: "Request contributor changes"
  MaterialChanges --> ChangesRequested
  
  ChangesRequested --> Updated: "Contributor submits updates"
  Updated --> UnderReview: "Re-enter review cycle"
  
  ContentRejected --> Rejected: "PR closed with explanation"
  Approved --> Merged: "Changes merged to README.md"
  
  Merged --> [*]: "Process complete"
  Rejected --> [*]: "Process complete"
```

**Sources:** [CONTRIBUTING.md:1-8]()

## Maintenance and Ongoing Quality Control

Beyond the initial review process, the repository requires ongoing maintenance to ensure link availability and content relevance.

### Periodic Validation Procedures

The maintenance process involves regular auditing of existing entries in [README.md]() to identify and resolve issues:

- **Link Rot Detection**: Periodic checking of course URLs for accessibility
- **Content Drift Monitoring**: Verification that courses maintain their free/open nature
- **Category Reorganization**: Occasional restructuring based on course additions
- **Icon System Updates**: Maintenance of the legend system in [README.md:26-29]()

### Maintenance Workflow Integration

```mermaid
graph LR
  subgraph "Ongoing Maintenance"
    Audit["Periodic Course Audit"] --> LinkCheck["Link Validation"]
    LinkCheck --> ContentCheck["Content Availability Check"]
    ContentCheck --> CategoryReview["Category Structure Review"]
  end
  
  subgraph "Repository Files"
    README_maintenance["README.md<br/>Course Catalog"]
    CONTRIB_maintenance["CONTRIBUTING.md<br/>Guidelines"]
  end
  
  subgraph "Actions Required"
    Remove["Remove Dead Courses"]
    Update["Update Course Information"]
    Reorganize["Reorganize Categories"]
    Guidelines["Update Guidelines"]
  end
  
  LinkCheck --> README_maintenance
  ContentCheck --> README_maintenance
  CategoryReview --> README_maintenance
  
  Audit --> Remove
  ContentCheck --> Update
  CategoryReview --> Reorganize
  Reorganize --> Guidelines
  Guidelines --> CONTRIB_maintenance
```

**Sources:** [README.md:1-422](), [CONTRIBUTING.md:1-8]()

This quality control framework ensures that the Awesome CS Courses repository maintains its high standards while scaling to accommodate new contributions from the community.

---

# Page: Technical Implementation

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document covers the technical architecture and implementation details of the Awesome CS Courses repository. The focus is on the static markdown-based system, file organization, version control configuration, and content management workflow that powers this curated course catalog.

For information about content organization and course entry formats, see [Content Organization](#2). For contribution guidelines and review processes, see [Contributing to the Repository](#4).

## System Architecture Overview

The Awesome CS Courses repository implements a static, markdown-based content management system with minimal technical complexity by design. The entire system operates as a single-file database with git-based version control and GitHub's native markdown rendering.

### Core Technical Components

```mermaid
graph TB
    subgraph "Static Repository Architecture"
        README["README.md<br/>Main Content Database"]
        CONTRIB["CONTRIBUTING.md<br/>Contribution Guidelines"]
        GITIGNORE[".gitignore<br/>Version Control Config"]
    end
    
    subgraph "GitHub Platform Integration"
        RENDER["GitHub Markdown Renderer"]
        HOSTING["GitHub Pages/Repository View"]
        PR_SYSTEM["Pull Request Workflow"]
    end
    
    subgraph "Content Management System"
        TOC["Table of Contents Navigation"]
        LEGEND["Icon-Based Metadata System"]
        CATEGORIES["11 Subject Categories"]
        ENTRIES["Individual Course Entries"]
    end
    
    README --> RENDER
    README --> TOC
    README --> LEGEND
    README --> CATEGORIES
    CATEGORIES --> ENTRIES
    CONTRIB --> PR_SYSTEM
    GITIGNORE --> PR_SYSTEM
    RENDER --> HOSTING
    
    style README fill:#e3f2fd
    style CONTRIB fill:#f3e5f5
    style GITIGNORE fill:#e8f5e8
```

**Sources**: README.md:1-200, CONTRIBUTING.md:1-8, .gitignore:1-2

## File System Structure

The repository maintains an extremely minimal file structure, with all core functionality contained within three primary files:

| File | Purpose | Role in System |
|------|---------|----------------|
| `README.md` | Main content database | Contains entire course catalog, navigation, and metadata |
| `CONTRIBUTING.md` | Contribution guidelines | Defines submission rules and quality standards |
| `.gitignore` | Version control config | Excludes macOS system files from repository |

### Primary Content Database Architecture

```mermaid
graph TD
    subgraph "README.md Structure"
        HEADER["Header & Badge<br/>Lines 1-3"]
        INTRO["Introduction Section<br/>Lines 4-8"]
        TOC_SECTION["Table of Contents<br/>Lines 9-22"]
        LEGEND_SECTION["Legend System<br/>Lines 24-29"]
        COURSES_SECTION["Course Database<br/>Lines 32-end"]
    end
    
    subgraph "Course Database Organization"
        SYSTEMS["Systems Category<br/>Line 35"]
        PL_COMPILERS["Programming Languages<br/>Line 202"]
        OTHER_CATS["9 Other Categories"]
    end
    
    subgraph "Individual Course Entry Structure"
        COURSE_HEADER["Course Code & Title<br/>University Name"]
        ICONS["Material Type Icons"]
        DESCRIPTION["Course Description"]
        RESOURCE_LINKS["Resource Links"]
    end
    
    HEADER --> INTRO
    INTRO --> TOC_SECTION
    TOC_SECTION --> LEGEND_SECTION
    LEGEND_SECTION --> COURSES_SECTION
    COURSES_SECTION --> SYSTEMS
    COURSES_SECTION --> PL_COMPILERS
    COURSES_SECTION --> OTHER_CATS
    SYSTEMS --> COURSE_HEADER
    COURSE_HEADER --> ICONS
    ICONS --> DESCRIPTION
    DESCRIPTION --> RESOURCE_LINKS
    
    style COURSES_SECTION fill:#e1f5fe
    style COURSE_HEADER fill:#f1f8e9
```

**Sources**: README.md:1-29, README.md:32-200

## Content Management System Implementation

### Markdown-Based Database Structure

The repository implements a flat-file database using markdown formatting within `README.md`. Each course entry follows a standardized template:

```
- [COURSE_CODE](URL) **Course Title** *University Name* ICONS
    - Course description paragraph
    - [Resource Type](URL)
    - [Additional Resources](URL)
```

### Icon-Based Metadata System

The legend system uses GitHub's emoji rendering to provide visual metadata indicators:

```mermaid
graph LR
    subgraph "Legend Implementation"
        VIDEO_ICON["1f4f9.png<br/>Lecture Videos"]
        NOTES_ICON["1f4dd.png<br/>Lecture Notes"] 
        ASSIGN_ICON["1f4bb.png<br/>Assignments"]
        READ_ICON["1f4da.png<br/>Readings"]
    end
    
    subgraph "Icon Integration"
        HTML_IMG["HTML img tags<br/>with GitHub CDN URLs"]
        COURSE_ENTRIES["Course Entry Icons"]
        TOOLTIP_SYSTEM["Title/Alt Text Tooltips"]
    end
    
    VIDEO_ICON --> HTML_IMG
    NOTES_ICON --> HTML_IMG
    ASSIGN_ICON --> HTML_IMG
    READ_ICON --> HTML_IMG
    HTML_IMG --> COURSE_ENTRIES
    HTML_IMG --> TOOLTIP_SYSTEM
    
    style HTML_IMG fill:#fff3e0
    style COURSE_ENTRIES fill:#e8f5e8
```

**Sources**: README.md:24-29, README.md:37-199

### Category-Based Organization System

The content is organized into 11 subject categories with alphabetical ordering within each category:

```mermaid
graph TB
    subgraph "Category System Implementation"
        ALGORITHMS["### Algorithms"]
        AI["### Artificial Intelligence"]
        GRAPHICS["### Computer Graphics"]
        THEORY["### CS Theory"]
        INTRO["### Introduction to CS"]
        ML["### Machine Learning"]
        MISC["### Misc"]
        PL["### Programming Languages / Compilers"]
        SECURITY["### Security"]
        SYSTEMS["### Systems"]
        STATS["### Statistics / Regression"]
    end
    
    subgraph "Navigation Integration"
        TOC_LINKS["Table of Contents Links<br/>Lines 12-22"]
        ANCHOR_TAGS["Markdown Anchor Links"]
        CATEGORY_HEADERS["H3 Section Headers"]
    end
    
    TOC_LINKS --> ANCHOR_TAGS
    ANCHOR_TAGS --> CATEGORY_HEADERS
    CATEGORY_HEADERS --> SYSTEMS
    CATEGORY_HEADERS --> PL
    
    style TOC_LINKS fill:#e3f2fd
    style SYSTEMS fill:#f1f8e9
    style PL fill:#f1f8e9
```

**Sources**: README.md:12-22, README.md:35, README.md:202

## Version Control Configuration

### Git Configuration Implementation

The repository uses minimal git configuration with macOS-specific exclusions:

```mermaid
graph LR
    subgraph "Version Control Setup"
        GITIGNORE_FILE[".gitignore"]
        DS_STORE_RULE[".DS_Store exclusion<br/>Line 1"]
        EMPTY_LINE["Empty line<br/>Line 2"]
    end
    
    subgraph "File System Integration"
        MACOS_FILES["macOS System Files"]
        REPO_TRACKING["Git Repository Tracking"]
        CLEAN_COMMITS["Clean Commit History"]
    end
    
    GITIGNORE_FILE --> DS_STORE_RULE
    DS_STORE_RULE --> EMPTY_LINE
    DS_STORE_RULE --> MACOS_FILES
    MACOS_FILES --> REPO_TRACKING
    REPO_TRACKING --> CLEAN_COMMITS
    
    style GITIGNORE_FILE fill:#e8f5e8
    style DS_STORE_RULE fill:#fff3e0
```

**Sources**: .gitignore:1-2

## Content Rendering and Display System

### GitHub Markdown Rendering Integration

The system relies entirely on GitHub's native markdown rendering engine for content display:

```mermaid
sequenceDiagram
    participant USER as "User Browser"
    participant GITHUB as "GitHub Platform"
    participant MARKDOWN as "Markdown Renderer"
    participant README as "README.md"
    
    USER->>GITHUB: Request repository page
    GITHUB->>README: Load markdown content
    README->>MARKDOWN: Raw markdown text
    MARKDOWN->>MARKDOWN: Process markdown syntax
    MARKDOWN->>MARKDOWN: Render HTML img tags
    MARKDOWN->>MARKDOWN: Generate anchor links
    MARKDOWN->>GITHUB: Rendered HTML
    GITHUB->>USER: Display formatted page
    
    Note over MARKDOWN: Processes:<br/>- Headers to anchors<br/>- Image tags to icons<br/>- Links to clickable URLs
```

**Sources**: README.md:1-200

### Navigation System Implementation

The navigation system uses markdown's native anchor link generation:

```mermaid
graph TD
    subgraph "Navigation Implementation"
        TOC_MARKDOWN["Table of Contents Markdown<br/>Lines 12-22"]
        ANCHOR_GENERATION["GitHub Auto-Anchor Generation"]
        CATEGORY_HEADERS["H3 Category Headers"]
        LINK_TARGETS["Clickable Navigation Links"]
    end
    
    subgraph "User Navigation Flow"
        BROWSE_TOC["User clicks TOC link"]
        JUMP_SECTION["Jump to category section"]
        VIEW_COURSES["Browse course entries"]
    end
    
    TOC_MARKDOWN --> ANCHOR_GENERATION
    ANCHOR_GENERATION --> CATEGORY_HEADERS
    CATEGORY_HEADERS --> LINK_TARGETS
    LINK_TARGETS --> BROWSE_TOC
    BROWSE_TOC --> JUMP_SECTION
    JUMP_SECTION --> VIEW_COURSES
    
    style TOC_MARKDOWN fill:#e3f2fd
    style ANCHOR_GENERATION fill:#fff3e0
```

**Sources**: README.md:12-22, README.md:35, README.md:202

## Contribution Workflow System

### Pull Request-Based Content Management

The repository implements a manual curation system through GitHub's pull request workflow:

```mermaid
graph TB
    subgraph "Contribution Guidelines System"
        CONTRIB_MD["CONTRIBUTING.md"]
        ALPHA_RULE["Alphabetization Requirement<br/>Line 7"]
        ICON_GUIDE["Icon Usage Guidelines<br/>Line 8"]
        QUALITY_FILTER["Content Quality Filters<br/>Line 3"]
    end
    
    subgraph "Validation Requirements"
        ALPHA_CHECK["Alphabetical Ordering Check"]
        ICON_VALIDATION["Icon Metadata Validation"]
        CONTENT_REVIEW["Content Quality Review"]
        FORMAT_CHECK["Markdown Format Validation"]
    end
    
    subgraph "Integration Points"
        PR_SYSTEM["GitHub Pull Request System"]
        README_UPDATES["README.md Modifications"]
        MERGE_PROCESS["Manual Merge Process"]
    end
    
    CONTRIB_MD --> ALPHA_RULE
    CONTRIB_MD --> ICON_GUIDE
    CONTRIB_MD --> QUALITY_FILTER
    ALPHA_RULE --> ALPHA_CHECK
    ICON_GUIDE --> ICON_VALIDATION
    QUALITY_FILTER --> CONTENT_REVIEW
    
    ALPHA_CHECK --> PR_SYSTEM
    ICON_VALIDATION --> PR_SYSTEM
    CONTENT_REVIEW --> PR_SYSTEM
    PR_SYSTEM --> README_UPDATES
    README_UPDATES --> MERGE_PROCESS
    
    style CONTRIB_MD fill:#f3e5f5
    style PR_SYSTEM fill:#e1f5fe
```

**Sources**: CONTRIBUTING.md:1-8

### Quality Control Implementation

The system enforces quality standards through documented guidelines rather than automated validation:

| Requirement | Implementation | Enforcement |
|-------------|----------------|-------------|
| Alphabetization | Manual ordering within categories | Contributor responsibility + review |
| Icon metadata | Standardized HTML img tags | Copy-paste from existing examples |
| Content filtering | Exclusion of popular MOOCs | Reviewer discretion |
| Format consistency | Markdown template adherence | Manual validation |

**Sources**: CONTRIBUTING.md:3-8

## System Limitations and Design Decisions

### Deliberate Technical Simplicity

The repository intentionally maintains minimal technical complexity:

- **No database**: All content stored in flat markdown files
- **No automation**: Manual curation and validation processes
- **No dynamic features**: Static content with external linking
- **No search functionality**: Relies on browser find and table of contents navigation
- **No content management interface**: Direct markdown editing required

This design prioritizes content quality and maintainability over technical sophistication, making the system accessible to contributors while ensuring long-term sustainability.

**Sources**: README.md:1-200, CONTRIBUTING.md:1-8, .gitignore:1-2
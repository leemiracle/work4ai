<!-- source: DeepWiki mcp.deepwiki.com · repo sdiehl/write-you-a-haskell · page 8 Development and Maintenance · fetched 2026-11-17 -->

# Development and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [deploy.sh](deploy.sh)
- [run-tests.sh](run-tests.sh)

</details>



This document covers the development workflow, build systems, testing procedures, and deployment processes for the Write You a Haskell project. It provides essential information for contributors and maintainers who need to understand how the project is structured, built, tested, and deployed.

For detailed information about the documentation generation system, see [Documentation System](#8.1). For contribution guidelines and deployment procedures, see [Contributing and Deployment](#8.2).

## Development Workflow

The Write You a Haskell project follows a documentation-driven development approach where both tutorial content and code examples are maintained in parallel. The project serves dual purposes as an educational resource and a working compiler implementation.

### Project Structure and Maintenance

```mermaid
graph TB
    subgraph "Source_Control"
        A["GitHub Repository<br/>sdiehl/write-you-a-haskell"]
        B["Branch: master<br/>Main development branch"]
        C["Pull Requests<br/>Contribution mechanism"]
    end
    
    subgraph "Content_Types"
        D["Markdown Chapters<br/>000_introduction.md, 001_basics.md"]
        E["Code Examples<br/>chapter*/ directories"]
        F["Build Configuration<br/>Makefile, .travis.yml"]
        G["Assets<br/>img/, template files"]
    end
    
    subgraph "Quality_Assurance"
        H["Travis CI<br/>Automated testing"]
        I["run-tests.sh<br/>Test execution"]
        J["Manual Review<br/>Content validation"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    D --> H
    E --> H
    F --> H
    H --> I
    I --> J
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [.travis.yml:1-13](), [run-tests.sh:1-3]()

## Build and Test System

The project uses a multi-stage build system that handles both code compilation and documentation generation. The primary build orchestration is handled through Make, with additional automation provided by Travis CI.

### Build Pipeline

```mermaid
graph LR
    subgraph "Local_Development"
        A["make<br/>Primary build target"]
        B["Makefile<br/>Build orchestration"]
        C["run-tests.sh<br/>Test runner script"]
    end
    
    subgraph "CI_Environment"
        D["Travis CI<br/>Automated testing"]
        E["cabal install pandoc<br/>Documentation toolchain"]
        F["GHC 7.8<br/>Haskell compiler"]
    end
    
    subgraph "Output_Validation"
        G["Code Compilation<br/>Haskell examples"]
        H["Documentation Build<br/>HTML/PDF generation"]
        I["Test Results<br/>Build status"]
    end
    
    A --> B
    B --> C
    C --> G
    C --> H
    D --> E
    D --> F
    E --> H
    F --> G
    G --> I
    H --> I
    
    style D fill:#f9f9f9
    style A fill:#f9f9f9
```

Sources: [.travis.yml:1-13](), [run-tests.sh:1-3]()

### Testing Configuration

The testing system is configured through several key files:

| Component | File | Purpose |
|-----------|------|---------|
| CI Configuration | `.travis.yml` | Defines build environment and dependencies |
| Test Runner | `run-tests.sh` | Executes build and test commands |
| Build System | `Makefile` | Contains build targets and documentation generation |

The Travis CI configuration specifies:
- **Language**: Haskell
- **GHC Version**: 7.8 (with 7.10 commented out)
- **Dependencies**: Pandoc for documentation generation
- **Test Command**: Executes `run-tests.sh`

Sources: [.travis.yml:3-12]()

## Deployment Process

The deployment system uses a simple but effective approach for publishing the generated documentation to a web server. The deployment is handled through shell scripts that copy files to an EC2 instance.

### Deployment Pipeline

```mermaid
graph TD
    subgraph "Local_Build"
        A["tutorial.html<br/>Generated documentation"]
        B["WYAH.pdf<br/>PDF version"]
        C["deploy.sh<br/>Deployment script"]
    end
    
    subgraph "File_Preparation"
        D["cp tutorial.html index.html<br/>Create index file"]
        E["rsync -v *.html ec2:~<br/>Upload HTML files"]
        F["rsync -v WYAH.pdf ec2:~<br/>Upload PDF"]
    end
    
    subgraph "Server_Deployment"
        G["ssh ec2 'sudo mv *.html /srv/http/fun/'<br/>Move HTML to web directory"]
        H["ssh ec2 'sudo mv WYAH.pdf /srv/http/fun/'<br/>Move PDF to web directory"]
        I["rm -f index.html<br/>Cleanup local files"]
    end
    
    A --> D
    B --> F
    C --> D
    D --> E
    E --> G
    F --> H
    G --> I
    H --> I
    
    style C fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
```

Sources: [deploy.sh:1-7]()

### Deployment Steps

The deployment process follows these steps:

1. **File Preparation**: Copy `tutorial.html` to `index.html` for web server defaults
2. **Upload**: Use `rsync` to transfer HTML and PDF files to the EC2 server
3. **Server Placement**: SSH into the server and move files to `/srv/http/fun/`
4. **Cleanup**: Remove temporary local files

The deployment script assumes:
- SSH access to an EC2 instance configured with the alias `ec2`
- Web server document root at `/srv/http/fun/`
- Sudo privileges for moving files to the web directory

Sources: [deploy.sh:1-6]()

## Maintenance Procedures

### Regular Maintenance Tasks

| Task | Frequency | Description |
|------|-----------|-------------|
| Dependency Updates | Monthly | Update Haskell dependencies and documentation tools |
| Content Review | Per contribution | Validate tutorial accuracy and code examples |
| Link Checking | Quarterly | Verify external links and references |
| Server Monitoring | Ongoing | Monitor deployment server health |

### Development Environment Setup

Contributors need to set up several components:

1. **Haskell Environment**: GHC 7.8 or compatible version
2. **Documentation Tools**: Pandoc for document generation
3. **Build Tools**: Make for build orchestration
4. **Optional**: LaTeX for PDF generation (commented in Travis config)

### Troubleshooting Common Issues

- **Build Failures**: Check GHC version compatibility and dependency availability
- **Documentation Errors**: Verify Pandoc installation and template file accessibility
- **Deployment Issues**: Confirm SSH access and server permissions
- **Test Failures**: Review `run-tests.sh` output and Make targets

Sources: [.travis.yml:8-12](), [run-tests.sh:1-3]()

---


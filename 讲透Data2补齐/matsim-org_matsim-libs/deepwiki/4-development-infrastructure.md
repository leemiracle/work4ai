<!-- source: DeepWiki mcp.deepwiki.com · repo matsim-org/matsim-libs · page 4 Development Infrastructure · fetched 2026-11-24 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code-coverage.yaml](.github/workflows/code-coverage.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/deploy-dtds.yaml](.github/workflows/deploy-dtds.yaml)
- [.github/workflows/deploy-on-pr-merge.yaml](.github/workflows/deploy-on-pr-merge.yaml)
- [.github/workflows/deploy-on-release-created.yaml](.github/workflows/deploy-on-release-created.yaml)
- [.github/workflows/deploy-weekly.yaml](.github/workflows/deploy-weekly.yaml)
- [.github/workflows/full-integration.yaml](.github/workflows/full-integration.yaml)
- [.github/workflows/verify-push.yaml](.github/workflows/verify-push.yaml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [benchmark/pom.xml](benchmark/pom.xml)
- [codecov.yml](codecov.yml)
- [contribs/README.md](contribs/README.md)
- [contribs/accessibility/pom.xml](contribs/accessibility/pom.xml)
- [contribs/accidents/pom.xml](contribs/accidents/pom.xml)
- [contribs/analysis/pom.xml](contribs/analysis/pom.xml)
- [contribs/av/pom.xml](contribs/av/pom.xml)
- [contribs/av/src/main/java/org/matsim/contrib/av/flow/AvIncreasedCapacityModule.java](contribs/av/src/main/java/org/matsim/contrib/av/flow/AvIncreasedCapacityModule.java)
- [contribs/bicycle/pom.xml](contribs/bicycle/pom.xml)
- [contribs/cadytsIntegration/pom.xml](contribs/cadytsIntegration/pom.xml)
- [contribs/common/pom.xml](contribs/common/pom.xml)
- [contribs/drt/pom.xml](contribs/drt/pom.xml)
- [contribs/dvrp/pom.xml](contribs/dvrp/pom.xml)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/DvrpModeLimitedMaxSpeedTravelTimeModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/DvrpModeLimitedMaxSpeedTravelTimeModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/QSimFreeSpeedTravelTimeWithMaxSpeedLimit.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/QSimFreeSpeedTravelTimeWithMaxSpeedLimit.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/TravelTimeUtils.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/TravelTimeUtils.java)
- [contribs/emissions/pom.xml](contribs/emissions/pom.xml)
- [contribs/ev/pom.xml](contribs/ev/pom.xml)
- [contribs/freight/pom.xml](contribs/freight/pom.xml)
- [contribs/hybridsim/pom.xml](contribs/hybridsim/pom.xml)
- [contribs/integration/pom.xml](contribs/integration/pom.xml)
- [contribs/locationchoice/pom.xml](contribs/locationchoice/pom.xml)
- [contribs/minibus/pom.xml](contribs/minibus/pom.xml)
- [contribs/multimodal/pom.xml](contribs/multimodal/pom.xml)
- [contribs/noise/pom.xml](contribs/noise/pom.xml)
- [contribs/otfvis/pom.xml](contribs/otfvis/pom.xml)
- [contribs/parking/pom.xml](contribs/parking/pom.xml)
- [contribs/pom.xml](contribs/pom.xml)
- [contribs/protobuf/pom.xml](contribs/protobuf/pom.xml)
- [contribs/pseudosimulation/pom.xml](contribs/pseudosimulation/pom.xml)
- [contribs/roadpricing/pom.xml](contribs/roadpricing/pom.xml)
- [contribs/sbb-extensions/src/test/java/ch/sbb/matsim/mobsim/qsim/pt/TestQSimModule.java](contribs/sbb-extensions/src/test/java/ch/sbb/matsim/mobsim/qsim/pt/TestQSimModule.java)
- [contribs/signals/pom.xml](contribs/signals/pom.xml)
- [contribs/small-scale-traffic-generation/.gitignore](contribs/small-scale-traffic-generation/.gitignore)
- [contribs/small-scale-traffic-generation/README.md](contribs/small-scale-traffic-generation/README.md)
- [contribs/small-scale-traffic-generation/src/main/javadoc/overview.html](contribs/small-scale-traffic-generation/src/main/javadoc/overview.html)
- [contribs/sumo/README.md](contribs/sumo/README.md)
- [contribs/sumo/src/test/java/org/matsim/contrib/sumo/SumoNetworkHandlerTest.java](contribs/sumo/src/test/java/org/matsim/contrib/sumo/SumoNetworkHandlerTest.java)
- [contribs/sumo/src/test/resources/osm.net.xml](contribs/sumo/src/test/resources/osm.net.xml)
- [contribs/taxi/pom.xml](contribs/taxi/pom.xml)
- [contribs/vsp/pom.xml](contribs/vsp/pom.xml)
- [contribs/vsp/src/main/java/playground/vsp/flowEfficiency/LinkTurnDirectionAttributesFromGraphHopper.java](contribs/vsp/src/main/java/playground/vsp/flowEfficiency/LinkTurnDirectionAttributesFromGraphHopper.java)
- [contribs/vsp/src/main/java/playground/vsp/flowEfficiency/SituationalFlowEfficiencyImpact.java](contribs/vsp/src/main/java/playground/vsp/flowEfficiency/SituationalFlowEfficiencyImpact.java)
- [contribs/vsp/src/test/java/playground/vsp/flowEfficiency/HierarchicalFLowEfficiencyCalculatorTest.java](contribs/vsp/src/test/java/playground/vsp/flowEfficiency/HierarchicalFLowEfficiencyCalculatorTest.java)
- [examples/pom.xml](examples/pom.xml)
- [matsim/pom.xml](matsim/pom.xml)
- [pom.xml](pom.xml)

</details>



This page provides an overview of the infrastructure and tooling that powers MATSim's development ecosystem. It covers the build system, project structure, continuous integration, testing framework, and release management processes. For information about extending MATSim with custom modules, see [Custom Extensions](#5.1).

## Project Structure

MATSim is organized as a multi-module Maven project with a hierarchical structure. The codebase is divided into several main components:

```mermaid
graph TD
    subgraph "Main Components"
        root["matsim-all (Root Project)"] --> matsim["matsim (Core)"]
        root --> examples["matsim-examples"]
        root --> benchmark["matsim-benchmark"]
        root --> contribs["contribs (Extensions)"]
    end

    subgraph "Contrib Modules"
        contribs --> accessibility["accessibility"]
        contribs --> drt["drt (Demand Responsive Transport)"]
        contribs --> emissions["emissions"]
        contribs --> freight["freight"]
        contribs --> otfvis["otfvis (Visualization)"]
        contribs --> dots["...other contribs"]
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [pom.xml:9-14](). [contribs/pom.xml:58-103]()

### Core Module Structure

The core MATSim module (`matsim`) contains the fundamental simulation infrastructure and APIs. The contrib modules add specialized functionality on top of the core.

Each module has a standardized Maven structure:
- `src/main/java` - Source code
- `src/main/resources` - Configuration files, data
- `src/test/java` - Test code
- `src/test/resources` - Test data

Sources: [matsim/pom.xml:11-12](), [pom.xml:9-14]()

## Build System

MATSim uses Maven as its build system to manage dependencies, compile code, run tests, and create deployable artifacts.

### Maven Configuration

The root `pom.xml` defines project-wide settings, including:

1. **Java Version**: JDK 21 is used for development
2. **Dependency Management**: Centralized version management for all dependencies
3. **Plugin Configuration**: Build plugins with standardized settings
4. **Build Profiles**: Special configurations for scenarios like releases and code coverage analysis

```mermaid
flowchart TD
    subgraph "Maven Build Process"
        compile["Compile Code"] --> test["Run Tests"]
        test --> package["Package JARs"]
        package --> verify["Run Integration Tests"]
        verify --> install["Install Locally"]
        install --> deploy["Deploy to Repository"]
    end

    subgraph "Maven Profiles"
        release["release"]
        jacoco["jacoco"]
    end

    release -.-> package
    jacoco -.-> test
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Key Maven commands used in the project:
- `mvn package`: Builds JARs without running tests
- `mvn install`: Builds and installs JARs in local repository
- `mvn verify`: Runs integration tests
- `mvn deploy`: Publishes artifacts to remote repository

Sources: [pom.xml:388-496](), [pom.xml:498-549](), [README.md:30-41]()

### Dependencies

MATSim manages dependencies through the root `pom.xml` to ensure consistency across modules. Key dependencies include:

- Geographic tools: GeoTools, JTS
- Dependency injection: Google Guice
- Utility libraries: Apache Commons, Guava
- Testing: JUnit 5, Mockito, AssertJ
- Visualization libraries: JOGL, JFreeChart

The dependency versions are centralized in the properties section and dependency management section of the root POM.

Sources: [pom.xml:26-40](), [pom.xml:100-386]()

## Continuous Integration and Deployment

MATSim uses GitHub Actions for continuous integration and deployment. Several workflows automate testing, building, and releasing.

```mermaid
flowchart TD
    PR["Pull Request"] --> CI["CI Tests (verify-push)"]
    CI -- "Pass" --> Review["Code Review"]
    Review -- "Approved & Merged" --> Merge["PR Merged to main"]
    
    Merge --> PR_Deploy["PR-Based Release (deploy-on-pr-merge)"]
    PR_Deploy --> PR_Maven["PR Maven Artifacts"]
    
    Schedule["Weekly Schedule"] --> Weekly["Weekly Build (deploy-weekly)"]
    Weekly --> Weekly_Maven["Weekly Maven Artifacts"]
    
    Release["GitHub Release Created"] --> Release_Build["Release Build (deploy-on-release-created)"]
    Release_Build --> |"Release Profile"| Maven_Repo["Release to Maven Repository"]
    Release_Build --> GitHub_Assets["Upload Zipped Release to GitHub"]
    
    Periodic["Daily/Weekly Schedule"] --> Code_Coverage["Code Coverage Analysis"]
    Code_Coverage --> Codecov["Upload to Codecov"]
    
    Periodic --> Full_Integration["Full Integration Tests"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

### Key CI Workflows

1. **PR Verification (`verify-push.yaml`)**:
   - Triggered on pull requests and pushes to non-main branches
   - Builds and tests individual modules in parallel
   - Verifies code compatibility and correctness

2. **PR-based Deployment (`deploy-on-pr-merge.yaml`)**:
   - Triggered when PRs are merged to main
   - Creates a versioned artifact with PR number
   - Deploys to MATSim's Maven repository

3. **Weekly Deployment (`deploy-weekly.yaml`)**:
   - Runs every Monday
   - Creates a weekly release with year/week number
   - Deploys to MATSim's Maven repository

4. **Release Deployment (`deploy-on-release-created.yaml`)**:
   - Triggered when a release is created on GitHub
   - Builds with the release profile
   - Deploys to MATSim's Maven repository
   - Uploads the core module assembly to GitHub

5. **Code Coverage (`code-coverage.yaml`)**:
   - Generates code coverage reports
   - Uploads to Codecov

6. **Full Integration Testing (`full-integration.yaml`)**:
   - Runs complete integration tests
   - Tests on multiple operating systems

Sources: [.github/workflows/verify-push.yaml](), [.github/workflows/deploy-on-pr-merge.yaml](), [.github/workflows/deploy-weekly.yaml](), [.github/workflows/deploy-on-release-created.yaml](), [.github/workflows/code-coverage.yaml](), [.github/workflows/full-integration.yaml]()

## Repository Management

MATSim uses its own Maven repository for dependency management and artifact distribution.

### Repository Configuration

The MATSim repository is structured with separate sections for releases and snapshots:

- Releases: `https://repo.matsim.org/repository/matsim-releases/`
- Snapshots: `https://repo.matsim.org/repository/matsim-snapshots/`

External repositories are also referenced for specific dependencies:
- OSGeo repository for GeoTools dependencies
- JoGAMP repository for JOGL visualization dependencies

Sources: [pom.xml:49-72](), [pom.xml:74-85]()

## Testing Framework

MATSim has a comprehensive testing framework that includes:

1. **Unit Tests**: For testing individual components
2. **Integration Tests**: For testing component interactions
3. **Performance Tests**: In the benchmark module

The test configuration is managed through Maven plugins:

- `maven-surefire-plugin`: For unit tests
- `maven-failsafe-plugin`: For integration tests
- `jacoco-maven-plugin`: For code coverage analysis

Special configuration is used for memory requirements and parallel test execution.

Sources: [matsim/pom.xml:51-65](), [matsim/pom.xml:100-109](), [pom.xml:399-435](), [pom.xml:524-548]()

## Release Process

MATSim supports multiple release types, each with specific versioning:

1. **Regular Releases**: Versioned with year (e.g., `2025.0`)
2. **PR-based Releases**: Tagged with PR number (e.g., `2025.0PR123`)
3. **Weekly Releases**: Tagged with year and week (e.g., `2025.0w23`)

### Release Profile

The `release` Maven profile is activated for official releases and adds:
- Javadoc generation with proper grouping and styling
- Assembly creation for downloadable distribution
- Source attachment

```mermaid
flowchart TD
    Release["Create GitHub Release"] --> Action["GitHub Action Triggered"]
    Action --> Version["Set Version from Tag"]
    Version --> Build["Build with release profile"]
    Build --> Deploy["Deploy to Maven Repository"]
    Deploy --> Upload["Upload Assembly to GitHub"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [pom.xml:498-522](), [.github/workflows/deploy-on-release-created.yaml](), [matsim/pom.xml:318-396]()

## Key Development Tooling

In addition to the main infrastructure, MATSim uses several tools to support development:

1. **Code Quality**:
   - CodeQL analysis for security vulnerabilities
   - Codecov for test coverage tracking
   - Maven enforcer plugin for dependency checks

2. **Protocol Buffers**:
   - Used in specific modules (protobuf, hybridsim)
   - Custom Maven plugin configuration for generating Java code

3. **Documentation**:
   - Javadoc generation with custom configurations
   - Maven site for documentation generation

Sources: [contribs/protobuf/pom.xml:31-66](), [contribs/hybridsim/pom.xml:44-81](), [pom.xml:472-475](), [.github/workflows/codeql.yml]()

## Version Management

MATSim follows a year-based versioning scheme. The main versioning principles are:

1. **Snapshot Development**: Uses `YYYY.0-SNAPSHOT` format
2. **Releases**: Uses `YYYY.0` format for regular releases
3. **Special Releases**: Use suffixes for weekly builds and PR-based builds

The current development version is set in the root `pom.xml` (`<version>` tag).

Sources: [pom.xml:7](), [.github/workflows/deploy-on-pr-merge.yaml:33](), [.github/workflows/deploy-weekly.yaml:28](), [.github/workflows/deploy-on-release-created.yaml:27]()

---


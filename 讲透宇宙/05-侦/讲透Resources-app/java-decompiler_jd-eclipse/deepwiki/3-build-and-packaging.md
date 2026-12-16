<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-eclipse · page 3 Build and Packaging · fetched 2026-11-16 -->

# Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle](build.gradle)
- [settings.gradle](settings.gradle)

</details>



The purpose of this section is to provide a high-level overview of the Gradle-based build infrastructure used by JD-Eclipse. The build system coordinates multi-project compilation, resolves dependencies, and bundles the plug-in, feature, and update-site metadata into a single installable archive (`distZip`) suitable for deployment or local Eclipse installation.

```mermaid
graph TD
  RootBuild["Root Build Configuration"] --> RootBuildScript["build.gradle"]
  RootBuildScript --> DistPlugin["Distribution Plugin"]
  ProjectSettings["Multi-Project Setup"] --> SettingsFile["settings.gradle"]
  SettingsFile --> PluginSub["org.jd.ide.eclipse.plugin"]
  SettingsFile --> FeatureSub["org.jd.ide.eclipse.feature"]

  classDef default stroke:#333,fill:none;
```
Sources: `[build.gradle:1-38](), [settings.gradle:1]()`

---

## Gradle Build Scripts

The build orchestration relies on a root-level `[build.gradle:1-38]()` file that applies the distribution plugin, establishes subproject evaluation ordering, and defines the `distZip` archive structure. Subprojects such as `org.jd.ide.eclipse.plugin` and `org.jd.ide.eclipse.feature` are registered via `[settings.gradle:1]()`. 

For details on root distribution configuration, path flattening logic, task dependency ordering, and per-project properties, see [Gradle Build Scripts](#3.1).

```mermaid
graph TD
  DistTask["distZip Task"] --> JarDepends["subprojects.tasks['jar']"]
  JarDepends --> FeatureLibs["org.jd.ide.eclipse.feature/build/libs"]
  JarDepends --> PluginLibs["org.jd.ide.eclipse.plugin/build/libs"]
  FeatureLibs --> FeaturesDir["into('features')"]
  PluginLibs --> PluginsDir["into('plugins')"]
  Metadata["site.xml, LICENSE, NOTICE, README.md"] --> RootFiles["Distribution Root"]

  classDef default stroke:#333,fill:none;
```
Sources: `[build.gradle:12-37]()`

---

## Gradle Wrapper

To ensure consistent builds across different development environments without requiring a pre-installed Gradle runtime, the repository provides the standard Gradle Wrapper binaries and configuration files. 

For details on bootstrap scripts (`gradlew` and `gradlew.bat`), `gradle-wrapper.jar` execution via `GradleWrapperMain`, and distribution version resolution specified in `gradle-wrapper.properties` (targeting Gradle 5.2.1), see [Gradle Wrapper](#3.2).

Sources: `[build.gradle:1-38]()`

---

## Feature and Update Site

Eclipse plug-ins are packaged and distributed using Eclipse update-site conventions. The root distribution task bundles compiled component libraries into standardized `features/` and `plugins/` directories alongside the site descriptor `site.xml` and legal files (`LICENSE`, `NOTICE`, `README.md`) [[build.gradle:23-37]()].

For details on `org.jd.ide.eclipse.feature/feature.xml` definitions, `org.jd.ide.eclipse.site/site.xml` metadata structures, and directory assembly rules, see [Feature and Update Site](#3.3).

Sources: `[build.gradle:23-37]()`

---


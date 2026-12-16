<!-- source: DeepWiki mcp.deepwiki.com · repo sleuthkit/sleuthkit · page 6 Build and Configuration · fetched 2026-11-19 -->

# Build and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-unix.yml](.github/workflows/build-unix.yml)
- [.github/workflows/code-coverage.yml](.github/workflows/code-coverage.yml)
- [.github/workflows/compile-windows.yml](.github/workflows/compile-windows.yml)
- [Makefile.am](Makefile.am)
- [bindings/java/build-unix.xml](bindings/java/build-unix.xml)
- [bindings/java/build-windows.xml](bindings/java/build-windows.xml)
- [bindings/java/build.xml](bindings/java/build.xml)
- [bindings/java/doxygen/Doxyfile](bindings/java/doxygen/Doxyfile)
- [bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java](bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java](bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java](bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java)
- [case-uco/java/nbproject/project.properties](case-uco/java/nbproject/project.properties)
- [configure.ac](configure.ac)
- [debian/changelog](debian/changelog)
- [debian/sleuthkit-java.install](debian/sleuthkit-java.install)
- [packages/sleuthkit.spec](packages/sleuthkit.spec)
- [test/tsk/fs/test_fatfs.cpp](test/tsk/fs/test_fatfs.cpp)
- [test/tsk/fs/test_ntfs.cpp](test/tsk/fs/test_ntfs.cpp)
- [test/tsk/hashdb/test_idxonly.cpp](test/tsk/hashdb/test_idxonly.cpp)
- [test/tsk/hashdb/test_incase.cpp](test/tsk/hashdb/test_incase.cpp)
- [tsk/base/tsk_base.h](tsk/base/tsk_base.h)
- [tsk/docs/Doxyfile](tsk/docs/Doxyfile)
- [win32/libtsk/libtsk.vcxproj](win32/libtsk/libtsk.vcxproj)
- [win32/libtsk/libtsk.vcxproj.filters](win32/libtsk/libtsk.vcxproj.filters)

</details>



This page provides an overview of how The Sleuth Kit (TSK) is built, configured, and released across platforms. It serves as an index for more detailed documentation on the build system, CI/CD pipelines, release management, and testing infrastructure. For information about using the installed tools, see page [5]().

| Sub-page | Topic |
|----------|-------|
| [6.1]() | Build System — Autotools (`configure.ac`, `Makefile.am`), Ant (`build.xml`), Visual Studio project files, library versioning |
| [6.2]() | CI/CD Pipelines — GitHub Actions workflows for Linux, macOS, MinGW, and Windows; code coverage |
| [6.3]() | Release Management — version update scripts, Git tagging, tarball and ZIP packaging |
| [6.4]() | Testing Infrastructure — C/C++ Catch2 tests, Java JUnit suite, gold standard comparison |

## Overview of the Build System

The Sleuth Kit uses three separate build systems whose outputs combine to form the full distribution:

**Build system components and their artifacts**

```mermaid
graph TD
    subgraph "Autotools (Unix / MinGW)"
        configure_ac["configure.ac"]
        makefile_am["Makefile.am"]
        configure_script["./configure"]
        make_cmd["make"]
    end

    subgraph "Windows (MSBuild)"
        vcxproj["win32/libtsk/libtsk.vcxproj"]
        updateAndBuildAll["win32/updateAndBuildAll.py"]
        msbuild["MSBuild"]
    end

    subgraph "Java (Apache Ant)"
        build_xml["bindings/java/build.xml"]
        build_unix_xml["bindings/java/build-unix.xml"]
        build_windows_xml["bindings/java/build-windows.xml"]
        ant_dist["ant dist"]
    end

    subgraph "Artifacts"
        libtsk_la["tsk/libtsk.la"]
        libtsk_jni_la["bindings/java/jni/libtsk_jni.la"]
        cli_tools["CLI tools (fls, mmls, tsk_loaddb, ...)"]
        sleuthkit_jar["sleuthkit-VERSION.jar"]
        caseuco_jar["sleuthkit-caseuco-VERSION.jar"]
    end

    configure_ac --> configure_script
    makefile_am --> make_cmd
    configure_script --> make_cmd
    make_cmd --> libtsk_la
    make_cmd --> libtsk_jni_la
    make_cmd --> cli_tools

    vcxproj --> msbuild
    updateAndBuildAll --> msbuild
    msbuild --> libtsk_la

    libtsk_jni_la --> ant_dist
    build_xml --> ant_dist
    build_unix_xml --> ant_dist
    build_windows_xml --> ant_dist
    ant_dist --> sleuthkit_jar
    ant_dist --> caseuco_jar
```

Sources:
- [configure.ac]()
- [Makefile.am]()
- [win32/libtsk/libtsk.vcxproj]()
- [bindings/java/build.xml]()
- [bindings/java/build-unix.xml]()
- [bindings/java/build-windows.xml]()

## Dependencies

The Sleuth Kit relies on several libraries to support various disk image formats and features. Some are required, while others are optional.

### Required Dependencies

- C/C++ compiler with C++17 support
- libstdc++

### Optional Dependencies

| Dependency | Purpose | Configure Flag | Windows Support |
|------------|---------|----------------|-----------------|
| SQLite3 | Database support | (auto-detected) | Yes |
| libewf | Expert Witness Format support | --with-libewf | Yes |
| libafflib | Advanced Forensic Format support | --with-afflib | Yes |
| libaff4 | AFF4 format support | --with-libaff4 | No |
| libvmdk | VMware disk image support | --with-libvmdk | Yes |
| libvhdi | VHD image support | --with-libvhdi | Yes |
| libvslvm | LVM volume support | --with-libvslvm | No |
| libcrypto (OpenSSL) | Cryptographic functions | --with-libcrypto | Yes (mbedTLS) |
| zlib | Compression support | --with-zlib | Yes |
| Java JDK | Java bindings | --enable-java | Yes |

```mermaid
graph TD
    subgraph "Core Library"
        TSK["The Sleuth Kit<br>(libtsk)"]
    end
    
    subgraph "Image Format Support"
        RAW["Raw Images"]
        EWF["E01 Images<br>(libewf)"]
        AFF["AFF Images<br>(libafflib)"]
        AFF4["AFF4 Images<br>(libaff4)"]
        VMDK["VMDK Images<br>(libvmdk)"]
        VHD["VHD Images<br>(libvhdi)"]
        QCOW["QCOW Images<br>(libqcow)"]
    end
    
    subgraph "Advanced Features"
        CRYPTO["Encryption Support<br>(libcrypto/mbedTLS)"]
        COMPRESS["Compression<br>(zlib)"]
        SQL["Database<br>(SQLite)"]
        JAVA["Java API"]
        LVM["LVM Support<br>(libvslvm)"]
    end
    
    TSK --> RAW
    EWF --> TSK
    AFF --> TSK
    AFF4 --> TSK
    VMDK --> TSK
    VHD --> TSK
    QCOW --> TSK
    
    CRYPTO --> TSK
    COMPRESS --> TSK
    SQL --> TSK
    JAVA --> TSK
    LVM --> TSK
```

Sources:
- [configure.ac:137-177]()
- [win32/libtsk/libtsk.vcxproj:171-172]()
- [win32/libtsk/libtsk.vcxproj:304-305]()

## Building on Unix-like Systems (Linux and macOS)

The Sleuth Kit uses the GNU Autotools build system (autoconf, automake, libtool) on Unix-like systems.

### Prerequisites

Install the necessary build tools and dependencies. For example, on Ubuntu:

```bash
sudo apt update
sudo apt install -y ant autoconf automake g++ libssl-dev afflib-tools libewf-dev libqcow-dev libvhdi-dev libvmdk-dev libmagic-dev libtool make pkg-config zlib1g-dev
```

On macOS using Homebrew:

```bash
brew update
brew install libtool autoconf automake libtool libewf libmagic afflib
```

For Java support, you'll also need:
```bash
# Ubuntu
sudo apt install -y ant openjdk-17-jdk
# macOS
brew install openjdk@17 ant
```

### Building with Bootstrap and Configure

1. Generate the configure script:
   ```bash
   ./bootstrap
   ```

2. Configure the build:
   ```bash
   ./configure [options]
   ```
   
   Common configuration options:
   
   | Option | Description |
   |--------|-------------|
   | --prefix=/path/to/install | Set installation directory |
   | --enable-java | Build Java bindings |
   | --disable-multithreading | Build without multithreading support |
   | --with-libewf=/path/to/libewf | Use specific libewf installation |
   | --with-afflib=/path/to/afflib | Use specific AffLib installation |
   | --enable-address-sanitizer | Enable Address Sanitizer for debugging |
   | --disable-shared | Build static library instead of shared library |

3. Build the project:
   ```bash
   make
   ```

4. Run tests (optional but recommended):
   ```bash
   make check
   ```

5. Install:
   ```bash
   sudo make install
   ```

### Building the Java Bindings

If you've configured with `--enable-java`, the Java bindings are built as part of the main build process. The resulting JAR file will be in `bindings/java/dist/sleuthkit-VERSION.jar` and can be installed with:

```bash
sudo make install
```

This will install the JAR file to `/usr/share/java`.

Sources:
- [configure.ac:80-234]()
- [Makefile.am:802-851]()
- [bindings/java/build.xml:128-146]()
- [.github/workflows/build-unix.yml:164-169]()

## Building on Windows

The Sleuth Kit on Windows is built using Visual Studio.

### Prerequisites

- Visual Studio 2019 or newer
- Windows SDK
- Optional dependencies (via NuGet packages)

### Building with Visual Studio

1. Open `win32/tsk-win.sln` in Visual Studio.
2. Select the desired configuration:
   - **Debug/Release**: Debug contains symbols for debugging, Release is optimized
   - **Win32/x64**: Platform architecture
   - **NoLibs**: Builds without external dependencies

3. Build the solution (F7 or Build → Build Solution).

### Build Configurations

| Configuration | Description |
|---------------|-------------|
| Debug | Debug build with all dependencies |
| Release | Optimized build with all dependencies |
| Debug_NoLibs | Debug build without external dependencies |
| Release_NoLibs | Release build without external dependencies |
| Release_XPNoLibs | Release build for Windows XP without external dependencies |

### External Library Integration

Windows builds can use external libraries via preprocessor definitions:

```
HAVE_LIBEWF    - Expert Witness Format support
HAVE_LIBVMDK   - VMware disk image support
HAVE_LIBVHDI   - VHD image support
HAVE_LIBZ      - Compression support
HAVE_LIBMBEDTLS - Cryptographic functions
```

These are set in the Visual Studio project properties and determine which features are enabled.

### Building Java Bindings on Windows

1. Build the TSK library first as described above
2. Open a command prompt in the `bindings/java` directory
3. Run `ant dist`

The resulting JAR file will be in `bindings/java/dist/sleuthkit-VERSION.jar`.

Sources:
- [win32/libtsk/libtsk.vcxproj:166-392]()
- [bindings/java/build-windows.xml:45-76]()

## Cross-compiling for Windows on Linux (MinGW)

The Sleuth Kit can be cross-compiled for Windows using MinGW on Linux:

```bash
sudo apt install autoconf automake libtool make pkg-config mingw-w64 mingw-w64-tools libz-mingw-w64-dev wine32 wine64
sudo update-alternatives --set x86_64-w64-mingw32-g++ /usr/bin/x86_64-w64-mingw32-g++-posix

./configure --host=x86_64-w64-mingw32 --target=x86_64-w64-mingw32 --disable-java
make
```

For 32-bit Windows:

```bash
./configure --host=i686-w64-mingw32 --target=i686-w64-mingw32 --disable-java
make
```

Sources:
- [.github/workflows/build-unix.yml:69-121]()

## Testing

TSK includes a test suite covering C/C++ unit tests and shell-based integration tests. See page [6.4]() for full details.

`make check` runs all registered test targets defined in `Makefile.am`. The main test programs are:

| Test target | Type | Description |
|-------------|------|-------------|
| `test/catch_runner` | Catch2 C++ | Unit tests for img, fs, hashdb, util subsystems |
| `test/fiwalk/fiwalk_test` | Catch2 C++ | fiwalk integration tests |
| `test/tools/tsk_cli_runner` | Catch2 C++ | CLI tool output tests |
| `test/tools/fstools/test_fls.sh` | Shell | `fls` output comparison |
| `test/tools/vstools/test_mmls.sh` | Shell | `mmls` output comparison |
| `test/tools/autotools/test_loaddb.sh` | Shell | `tsk_loaddb` integration test |
| `test/img_dump/test_imgs.sh` | Shell | Image format read tests |

Tests that require disk images check the `SLEUTHKIT_TEST_DATA_DIR` environment variable. If unset, image-dependent tests are skipped with a warning.

Sources:
- [Makefile.am:705-736]()
- [Makefile.am:748-803]()

## Continuous Integration

The Sleuth Kit uses three GitHub Actions workflows for continuous integration. See page [6.2]() for full details.

**GitHub Actions workflow matrix**

```mermaid
graph TD
    subgraph "build-unix.yml"
        bu_linux_gcc["linux / x86_64 / shared / gcc (with Java, EWF, QCOW, VHD, VMDK)"]
        bu_linux_clang["linux / x86_64 / shared / clang (with Java)"]
        bu_linux_static["linux / x86_64 / static (no external libs)"]
        bu_macos["macos / arm64 / shared / gcc (with Java, EWF)"]
        bu_mingw64_shared["mingw / x86_64 / shared"]
        bu_mingw64_static["mingw / x86_64 / static"]
        bu_mingw32_shared["mingw / i686 / shared"]
        bu_mingw32_static["mingw / i686 / static"]
    end

    subgraph "code-coverage.yml"
        cc_linux["linux + MinGW coverage via lcov"]
        cc_codecov["Upload to Codecov"]
        cc_linux --> cc_codecov
    end

    subgraph "compile-windows.yml"
        cw_x86["Windows / x86 (MSBuild + ant dist)"]
        cw_x64["Windows / x64 (MSBuild + ant dist)"]
        cw_script["win32/updateAndBuildAll.py"]
        cw_script --> cw_x86
        cw_script --> cw_x64
    end
```

| Workflow file | Trigger | Purpose |
|---------------|---------|---------|
| `.github/workflows/build-unix.yml` | push/PR to `main`, `develop` | Multi-platform build and test matrix |
| `.github/workflows/code-coverage.yml` | push/PR to `main`, `develop` | lcov coverage upload to Codecov |
| `.github/workflows/compile-windows.yml` | push/PR to all branches | Native Windows MSBuild + Ant JAR build |

Sources:
- [.github/workflows/build-unix.yml:1-303]()
- [.github/workflows/code-coverage.yml:1-154]()
- [.github/workflows/compile-windows.yml:1-96]()

## Version Management

TSK version information is duplicated across multiple files and must be kept synchronized. The release scripts described in page [6.3]() automate this process.

**Version string locations**

| File | Symbol / Property | Current example |
|------|-------------------|-----------------|
| `configure.ac` | `AC_INIT([sleuthkit], ...)` | `4.15.0-develop` |
| `tsk/base/tsk_base.h` | `TSK_VERSION_NUM`, `TSK_VERSION_STR` | `0x041400ff` / `"4.15.0-develop"` |
| `bindings/java/build.xml` | `<property name="VERSION" ...>` | `4.14.0` |
| `packages/sleuthkit.spec` | `Version:` | `4.15.0-develop` |
| `tsk/docs/Doxyfile` | `PROJECT_NUMBER` | `4.15.0-develop` |
| `bindings/java/doxygen/Doxyfile` | `PROJECT_NUMBER` | `4.14.0` |
| `debian/changelog` | package version header | `4.14.0-1` |

Sources:
- [tsk/base/tsk_base.h:43-47]()
- [bindings/java/build.xml:14]()
- [configure.ac:6]()
- [packages/sleuthkit.spec:2]()
- [tsk/docs/Doxyfile:36]()
- [bindings/java/doxygen/Doxyfile:42]()
- [debian/changelog:1]()

## Common Issues and Troubleshooting

### Missing Dependencies

If a dependency is missing, the configure script will report an error. You can either install the missing dependency or disable the feature that requires it.

Example error:
```
checking for libewf_get_version in -lewf... no
configure: warning: libewf not found; E01 image support disabled
```

Solution: Install libewf or use `--without-libewf` to explicitly disable E01 support.

### Build Failures on Unix

1. **Compiler errors**: Make sure you have a compatible C++ compiler with C++17 support.
2. **Missing header files**: Ensure development packages are installed for all dependencies.
3. **Library path issues**: Use `--with-*=/path/to/lib` options to specify non-standard library locations.

### Java Binding Issues

1. **Missing JNI headers**: Make sure JAVA_HOME is set correctly and JDK is installed.
2. **Library loading failures**: JNI libraries must be in the Java library path or loaded explicitly.

Use the `LibraryUtils` class to resolve JNI loading issues:

```java
boolean loaded = LibraryUtils.loadSleuthkitJNI();
if (!loaded) {
    System.err.println("Failed to load the TSK JNI library");
}
```

### Windows-Specific Issues

1. **Missing DLLs**: Ensure all dependency DLLs are in the system path or application directory.
2. **Visual Studio version compatibility**: Use the Visual Studio version specified in the project files.
3. **NuGet package restoration**: Allow Visual Studio to restore NuGet packages when opening the solution.

Sources:
- [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java:75-84]()
- [win32/libtsk/libtsk.vcxproj:182-187]() and [win32/libtsk/libtsk.vcxproj:314-320]()

## Building Packages

### Debian/Ubuntu Packages

The TSK repository includes Debian packaging files that can be used to build `.deb` packages:

```bash
# Install build dependencies
sudo apt-get install debhelper devscripts build-essential

# Build the package
dpkg-buildpackage -b -us -uc
```

### RPM Packages

An RPM spec file is provided in [packages/sleuthkit.spec]():

```bash
# Build source tarball
make dist

# Copy to RPM build area
cp sleuthkit-VERSION.tar.gz ~/rpmbuild/SOURCES/

# Build RPM
rpmbuild -ba packages/sleuthkit.spec
```

Sources:
- [debian/sleuthkit-java.install]()
- [packages/sleuthkit.spec]()
- [docs/README_debian_package.md]()

## Summary

The Sleuth Kit can be built on multiple platforms using different build systems. The build can be customized to include or exclude features based on available dependencies. The Unix build system is based on GNU Autotools, while Windows builds use Visual Studio. Java bindings are built using Apache Ant.

Configuration options allow for extensive customization of the build, enabling or disabling specific features as needed for your environment. The test suite provides validation that the build is functioning correctly.

---


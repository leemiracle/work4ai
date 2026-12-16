<!-- source: DeepWiki mcp.deepwiki.com · repo fortra/impacket · page 7 Development and Contribution · fetched 2026-11-16 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [impacket/version.py](impacket/version.py)
- [setup.py](setup.py)
- [tests/SMB_RPC/test_smbserver.py](tests/SMB_RPC/test_smbserver.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/dot11/__init__.py](tests/dot11/__init__.py)
- [tests/misc/__init__.py](tests/misc/__init__.py)
- [tests/walkmodules.py](tests/walkmodules.py)
- [tox.ini](tox.ini)

</details>



This page provides guidance for developers who want to contribute to the Impacket project. It covers setting up the development environment, understanding the codebase structure, testing procedures, and contribution guidelines.

## Setting Up the Development Environment

For detailed instructions on installation, dependencies, and environment management, see [Setting Up the Repository](#7.1).

### Prerequisites

Before you start contributing to Impacket, ensure your system meets these requirements:

- Python 3.9 or newer (supported versions: 3.9, 3.10, 3.11, 3.12, 3.13) [setup.py:79-83]()
- Git

**Development Workflow**

The following diagram illustrates the standard process for setting up a development environment and submitting contributions.

```mermaid
flowchart TD
    A["git clone"] --> B["python -m pip install -r requirements.txt"]
    B --> C["python -m pip install -e ."]
    C --> D["tox -- -m 'not remote'"]
    D --> E["Edit Python Files"]
    E --> F["pytest tests/"]
    F --> G["git commit & push"]
    G --> H["Open Pull Request"]
```
Sources: [README.md:73-82](), [setup.py:1-86](), [.github/workflows/build_and_test.yml:69-76]()

### Installation and Dependencies

Impacket requires several cryptographic and protocol-specific libraries. The core dependencies defined in `setup.py` include `pycryptodomex` for cryptography, `pyasn1` for ASN.1 structures, and `ldap3` for directory services [setup.py:74-75](). Developers should install these via `requirements.txt`.

For development, it is recommended to install the package in "editable" mode:
```bash
python3 -m pip install -e .
```
This ensures that changes made to the source code in the `impacket/` directory are immediately available to the scripts in `examples/` without requiring a reinstall [README.md:82-84]().

## Repository Structure

The Impacket repository is organized to separate core library logic from example tools and testing infrastructure.

**Package Structure and Entity Mapping**

```mermaid
flowchart TD
    root["Root Directory"] --> setup["setup.py<br/>(Package Definition)"]
    root --> impacket["impacket/<br/>(Core Library)"]
    root --> examples["examples/*.py<br/>(Scripts)"]
    root --> tests["tests/<br/>(Test Suite)"]
    
    impacket --> dcerpc["dcerpc/v5/<br/>(RPC Interfaces)"]
    impacket --> krb5["krb5/<br/>(Kerberos)"]
    impacket --> ldap["ldap/<br/>(LDAP)"]
    impacket --> mssql["mssql/<br/>(TDS/MSSQL)"]
    impacket --> ntlmrelayx["examples/ntlmrelayx/<br/>(Relay Framework)"]
```
Sources: [setup.py:66-71](), [MANIFEST.in:11-12]()

| Directory | Purpose |
|-----------|---------|
| `impacket/` | Core library code (smb.py, ntlm.py, etc.) [setup.py:66]() |
| `impacket/dcerpc/v5/` | RPC service interfaces (SAMR, SCMR, LSAD, etc.) [setup.py:66]() |
| `impacket/krb5/` | Kerberos protocol implementation [setup.py:67]() |
| `impacket/examples/ntlmrelayx/` | NTLM relay framework (clients/, servers/, attacks/) [setup.py:68-70]() |
| `examples/` | Command-line tools (e.g., `secretsdump.py`, `psexec.py`) [setup.py:71]() |
| `tests/` | Test suite organized by protocol [MANIFEST.in:12]() |

## Testing Framework

For a deep dive into test organization, pytest markers, and integration testing, see [Test Infrastructure](#7.2).

Impacket uses `pytest` for test execution, `tox` for multi-version automation, and `coverage` for reporting [README.md:99-102]().

**Testing Stack Architecture**

```mermaid
flowchart TB
    tox["tox<br/>(tox.ini)"] --> pytest["pytest<br/>(Test Runner)"]
    tox --> coverage["coverage.py<br/>(Code Coverage)"]
    
    pytest --> local["@pytest.mark.local<br/>(Local Tests)"]
    pytest --> remote["@pytest.mark.remote<br/>(Remote Tests)"]
    
    local --> test_smb["tests/SMB_RPC/test_smbserver.py"]
    remote --> remote_cfg["tests/dcetests.cfg"]
    
    coverage --> report["coverage report<br/>htmlcov/"]
```
Sources: [tox.ini:2-19](), [tests/SMB_RPC/test_smbserver.py:117](), [tests/__init__.py:100-110]()

### Running Tests
Local unit tests (which do not require a live Windows target) are typically run via `tox` or `pytest`. To skip tests that require a remote environment, use the `remote` marker:
```bash
tox -- -m 'not remote'
```
Sources: [.github/workflows/build_and_test.yml:76](), [tox.ini:43-44]()

## CI/CD and Automation

Impacket utilizes GitHub Actions for continuous integration. The workflow `build_and_test.yml` performs linting via `flake8` and runs the test suite across a matrix of Python versions (3.9 through 3.12, with experimental 3.13 support) [.github/workflows/build_and_test.yml:12-58]().

The pipeline also validates the Docker build process using the project's `Dockerfile` [.github/workflows/build_and_test.yml:82-97]().

## Versioning and Release Process

Impacket uses a dynamic versioning scheme in `setup.py` that incorporates Git metadata for development builds [setup.py:24-42]().

**Version Construction**

```mermaid
flowchart LR
    base["VER_MAJOR.MINOR.MAINT<br/>(0.14.0)"] --> prerel["+ VER_PREREL<br/>('dev')"]
    prerel --> git["+ Git Metadata<br/>(commit date/hash)"]
    git --> final["impacket/version.py<br/>(BANNER)"]
```
Sources: [setup.py:24-42](), [impacket/version.py:12-22]()

The runtime version is retrieved via `importlib.metadata` in `impacket/version.py` [impacket/version.py:12-17](). If the package is not installed, it defaults to a "?" version and warns the user to run `setup.py egg_info` [impacket/version.py:18-21]().

## Security and Contributions

Contributors should adhere to the following:
- **Coding Standards**: Linting is enforced via `flake8` in CI [.github/workflows/build_and_test.yml:32-38]().
- **Licensing**: All contributions are under the modified Apache Software License [setup.py:9-10]().
- **Security**: Vulnerabilities should be reported according to the policy in `SECURITY.md` [SECURITY.md:1-8]().

Sources: [setup.py:1-10](), [SECURITY.md:1-8](), [README.md:139-140]()

---


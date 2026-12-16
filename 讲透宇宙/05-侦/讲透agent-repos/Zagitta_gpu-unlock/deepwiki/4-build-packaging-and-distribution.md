<!-- source: DeepWiki mcp.deepwiki.com · repo Zagitta/gpu-unlock · page 4 Build, Packaging and Distribution · fetched 2026-11-19 -->

# Build, Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [Makefile](Makefile)
- [packaging/snapshot.sh](packaging/snapshot.sh)

</details>



## Purpose and Scope
This page provides a high-level overview of the build orchestration, distribution packaging, and boot integration workflows for `gpu-unlock`. The build system is centered around a GNU `Makefile` [Makefile:1-152]() that manages artifact fetching, cryptographic firmware asset generation, out-of-tree DKMS module packaging, native distribution builds for Arch Linux, Debian-based distributions, RPM-based systems, and Unraid plugin packaging.

For deep technical details on specific build targets, native package specs, and boot/initramfs configuration, refer to the child pages:
- [Makefile Targets and Install Layout](#4.1)
- [Distribution Packages](#4.2)
- [Initramfs Integration](#4.3)
- [Unraid Plugin Packaging](#4.4)

---

## Build Orchestration and Makefile Targets

The root `Makefile` [Makefile:1-152]() coordinates the entire lifecycle from upstream asset acquisition to local installation and package distribution. It defines directories for caching NVIDIA proprietary module sources and utilities (`INPUTS`, `ASSETS`), as well as standard installation destinations (`DESTDIR`, `DKMSDIR`, `FWDIR`) [Makefile:5-13](). Snapshot creation relies on `packaging/snapshot.sh` to package working tree states cleanly via git archive [Makefile:40-43](), [packaging/snapshot.sh:1-26]().

```mermaid
graph TD
    TargetInputs["inputs target [Makefile:47-49]"] --> FetchScript["fetch_artifacts.py [Makefile:48]"]
    TargetFirmware["firmware target [Makefile:52-58]"] --> ExtractScript["extract_gsp.py / extract_boot_assets.py [Makefile:56-57]"]
    TargetDist["dist target [Makefile:39-44]"] --> SnapshotScript["snapshot.sh [Makefile:42]"]
    TargetDeb["deb target [Makefile:121-127]"] --> DpkgBuild["dpkg-buildpackage [Makefile:126]"]
    TargetRpm["rpm target [Makefile:133-138]"] --> RpmBuild["rpmbuild [Makefile:138]"]
```

Sources: [Makefile:1-152](), [packaging/snapshot.sh:1-26]()

---

## Sub-Topics and Child Pages

### Makefile Targets and Install Layout
The `Makefile` exposes targets for building release tarballs (`dist`), fetching artifacts (`inputs`), generating cryptographic firmware assets (`firmware` and `assets`), and installing components using standard variables (`DESTDIR`) [Makefile:31-91](). It defines explicit paths for DKMS source files (`install-dkms`), firmware blobs (`install-firmware`), and licenses (`install-licenses`) [Makefile:64-91](). It also includes automatic distro detection in the `install` target [Makefile:94-113]().

For details, see [Makefile Targets and Install Layout](#4.1).

Sources: [Makefile:31-91]()

### Distribution Packages
Native packaging rules integrate cleanly with the upstream build products. Arch Linux utilizes a split `PKGBUILD` (`gpu-unlock-dkms` / `gpu-unlock-firmware`) with `.install` hooks, Debian uses `debhelper` control rules and DKMS integration, and RPM-based distributions utilize a spec file (`packaging/rpm/gpu-unlock.spec`) alongside `rpmlintrc` [Makefile:115-145](). These packages automate the invocation of Makefile install targets and ensure proper dependency handling for DKMS and firmware.

For details, see [Distribution Packages](#4.2).

Sources: [Makefile:115-145]()

### Initramfs Integration
To ensure `gpu_unlock` executes and provisions hardware prior to the standard `nvidia` kernel driver binding, distribution packages provide targeted initramfs drop-ins [Makefile:77-88](). These drop-ins guarantee inclusion in `mkinitcpio` (Arch), `initramfs-tools` (Debian), and `dracut` (Fedora/RHEL) without relying on fragile module `softdep` declarations.

For details, see [Initramfs Integration](#4.3).

Sources: [Makefile:77-88]()

### Unraid Plugin Packaging
For Unraid environments, the packaging directory (`packaging/unraid`) provides build scripts (`build.sh`) that reconstruct an Unraid kernel tree and build a Slackware `.txz` package, release discovery (`discover.sh`), runtime firmware generators, the plugin manifest (`gpu-unlock.plg`), and the GitHub Actions release workflow (`unraid.yml`).

For details, see [Unraid Plugin Packaging](#4.4).

Sources: [Makefile:1-152]()

---

## Installation Layout & Boot Integration

```mermaid
graph TD
    InstallDkms["install-dkms [Makefile:64-68]"] --> DkmsDir["$(DESTDIR)$(DKMSDIR) [Makefile:10]"]
    InstallFirmware["install-firmware [Makefile:70-74]"] --> FwDir["$(DESTDIR)$(FWDIR) [Makefile:11]"]
    InstallMkinitcpio["install-mkinitcpio [Makefile:77-78]"] --> MkinitConfig["/etc/mkinitcpio.conf.d/zz-gpu-unlock.conf [Makefile:78]"]
    InstallInitramfsTools["install-initramfs-tools [Makefile:80-84]"] --> IftConfig["/usr/share/initramfs-tools/ [Makefile:81-84]"]
    InstallDracut["install-dracut [Makefile:86-88]"] --> DracutConfig["/usr/lib/dracut/dracut.conf.d/gpu-unlock.conf [Makefile:87]"]
```

Sources: [Makefile:64-88]()

---


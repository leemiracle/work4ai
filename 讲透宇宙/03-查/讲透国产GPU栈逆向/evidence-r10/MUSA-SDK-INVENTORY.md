> ⚠️ 主会话独立复核（2026-12-06 21:40–21:50）：本文件 §3关键库/可执行清单与 §4/§5 由子代理生成，其路径解析有 bug——所有 usr/local/musa/** 模式均误报无解出的常规文件；§1 dpkg 包清单与 §2 目录树有效。正确关键库表见 work/L2-l3/musa-sdk-libs.txt（解包完整：4 层 sha256 全通过，6469 文件/15.2GB）。

# INVENTORY — 摩尔线程 MUSA SDK 5.2.0-devel-ubuntu22.04-s5000（registry.mthreads.com/mcconline/musa_sdk）

- 盘点时间: 2026-12-06 21:32:03
- 解包根目录: `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000`
- 分析方式: 只读静态分析（file/nm/strings），未运行镜像内任何程序
- 镜像: `registry.mthreads.com/mcconline/musa_sdk:5.2.0-devel-ubuntu22.04-s5000` platform=None manifest=sha256:ffb9f46ba25a14d597
- 层数: 4，压缩合计 4.19 GiB，sha256 校验: 全部通过
- 解出: 6469 个条目 / 14.16 GiB（whiteout 处理 59 次，incomplete=False）

## 1. dpkg 包清单（var/lib/dpkg/status）

共 139 个包（按名排序）。

### 1.1 厂商相关包（名匹配 `musa|mcc|mublas|mudnn|mucc|mthreads|kgc|mtml|mccl|mcbl|mcvg|mudnn|mxmaca|maca`）— 18 个

| 包名 | 版本 |
|---|---|
| `libmthreads-mtml` | 2.4.2 |
| `libmthreads-mtml-dev` | 2.4.2 |
| `libmublas-5-2` | 1.13.0 |
| `libmublas-dev-5-2` | 1.13.0 |
| `libmublaslt-5-2` | 1.13.0 |
| `libmublaslt-dev-5-2` | 1.13.0 |
| `libmudnn3-dev-musa-5-2` | 3.4.0.0 |
| `libmudnn3-musa-5-2` | 3.4.0.0 |
| `mccl-s5000` | 2.4.0 |
| `mccl-s5000-dev` | 2.4.0 |
| `musa-mapping-5-2` | 5.2.0 |
| `musa-mupti-5-2` | 1.3.0 |
| `musa-mupti-dev-5-2` | 1.3.0 |
| `musa-musart-5-2` | 5.2.0 |
| `musa-musart-dev-5-2` | 5.2.0 |
| `musa-repo-jammy` | 1.0.0.11-1 |
| `musa-toolkit-5-2-config-common` | 5.2.0 |
| `musa-toolkit-cmake-5-2` | 5.2.0 |

### 1.2 全部包（name=version）

```
adduser=3.118ubuntu5
apt=2.4.14
base-files=12ubuntu4.7
base-passwd=3.5.52build1
bash=5.1-6ubuntu1.1
bsdutils=1:2.37.2-4ubuntu3.5
ca-certificates=20260601~22.04.1
coreutils=8.32-4.1ubuntu1.3
dash=0.5.11+git20210903+057cd650a4ed-3build1
debconf=1.5.79ubuntu1
debianutils=5.5-1ubuntu2
diffutils=1:3.8-0ubuntu2
dpkg=1.21.1ubuntu2.6
e2fsprogs=1.46.5-2ubuntu1.2
findutils=4.8.0-1ubuntu3
gcc-12-base=12.3.0-1ubuntu1~22.04.3
gpgv=2.2.27-3ubuntu2.5
grep=3.7-1build1
gzip=1.10-4ubuntu4.1
hostname=3.23ubuntu2
init-system-helpers=1.62
libacl1=2.3.1-1
libapt-pkg6.0=2.4.14
libattr1=1:2.5.1-1build1
libaudit-common=1:3.0.7-1build1
libaudit1=1:3.0.7-1build1
libblkid1=2.37.2-4ubuntu3.5
libbz2-1.0=1.0.8-5build1
libc-bin=2.35-0ubuntu3.13
libc6=2.35-0ubuntu3.13
libcap-ng0=0.7.9-2.2build3
libcap2=1:2.44-1ubuntu0.22.04.3
libcom-err2=1.46.5-2ubuntu1.2
libcrypt1=1:4.4.27-1
libdb5.3=5.3.28+dfsg1-0.8ubuntu3
libdebconfclient0=0.261ubuntu1
libext2fs2=1.46.5-2ubuntu1.2
libffi8=3.4.2-4
libgcc-s1=12.3.0-1ubuntu1~22.04.3
libgcrypt20=1.9.4-3ubuntu3.2
libgmp10=2:6.2.1+dfsg-3ubuntu1
libgnutls30=3.7.3-4ubuntu1.9
libgpg-error0=1.43-3
libgssapi-krb5-2=1.19.2-2ubuntu0.7
libhogweed6=3.7.3-1build2
libidn2-0=2.3.2-2build1
libk5crypto3=1.19.2-2ubuntu0.7
libkeyutils1=1.6.1-2ubuntu3
libkrb5-3=1.19.2-2ubuntu0.7
libkrb5support0=1.19.2-2ubuntu0.7
liblz4-1=1.9.3-2build2
liblzma5=5.2.5-2ubuntu1.1
libmount1=2.37.2-4ubuntu3.5
libmthreads-mtml=2.4.2
libmthreads-mtml-dev=2.4.2
libmtjpeg-5-2=1.0.5
libmtjpeg-dev-5-2=1.0.5
libmublas-5-2=1.13.0
libmublas-dev-5-2=1.13.0
libmublaslt-5-2=1.13.0
libmublaslt-dev-5-2=1.13.0
libmudnn3-dev-musa-5-2=3.4.0.0
libmudnn3-musa-5-2=3.4.0.0
libmufft-5-2=1.12.0
libmufft-dev-5-2=1.12.0
libmupp-5-2=1.13.0
libmupp-dev-5-2=1.13.0
libmurand-5-2=1.3.0
libmurand-dev-5-2=1.3.0
libmusolver-5-2=1.6.0
libmusolver-dev-5-2=1.6.0
libmusparse-5-2=1.7.0
libmusparse-dev-5-2=1.7.0
libncurses6=6.3-2ubuntu0.1
libncursesw6=6.3-2ubuntu0.1
libnettle8=3.7.3-1build2
libnsl2=1.3.0-2build2
libp11-kit0=0.24.0-6build1
libpam-modules=1.4.0-11ubuntu2.6
libpam-modules-bin=1.4.0-11ubuntu2.6
libpam-runtime=1.4.0-11ubuntu2.6
libpam0g=1.4.0-11ubuntu2.6
libpcre2-8-0=10.39-3ubuntu0.1
libpcre3=2:8.39-13ubuntu0.22.04.1
libprocps8=2:3.3.17-6ubuntu2.1
libpsl5=0.21.0-1.2build2
libseccomp2=2.5.3-2ubuntu3~22.04.1
libselinux1=3.3-1build2
libsemanage-common=3.3-1build2
libsemanage2=3.3-1build2
libsepol2=3.3-1build1
libsmartcols1=2.37.2-4ubuntu3.5
libss2=1.46.5-2ubuntu1.2
libssl3=3.0.2-0ubuntu1.25
libstdc++6=12.3.0-1ubuntu1~22.04.3
libsystemd0=249.11-0ubuntu3.21
libtasn1-6=4.18.0-4ubuntu0.2
libtinfo6=6.3-2ubuntu0.1
libtirpc-common=1.3.2-2ubuntu0.1
libtirpc3=1.3.2-2ubuntu0.1
libudev1=249.11-0ubuntu3.21
libunistring2=1.0-1
libuuid1=2.37.2-4ubuntu3.5
libxxhash0=0.8.1-1
libzstd1=1.4.8+dfsg-3build1
login=1:4.8.1-2ubuntu2.2
logsave=1.46.5-2ubuntu1.2
lsb-base=11.1.0ubuntu4
mawk=1.3.4.20200120-3
mccl-s5000=2.4.0
mccl-s5000-dev=2.4.0
moore-perf-compute=1.3.0
moore-perf-system=1.8.0
mount=2.37.2-4ubuntu3.5
mtcc-5-2=5.2.0
musa-mapping-5-2=5.2.0
musa-mupti-5-2=1.3.0
musa-mupti-dev-5-2=1.3.0
musa-musart-5-2=5.2.0
musa-musart-dev-5-2=5.2.0
musa-repo-jammy=1.0.0.11-1
musa-toolkit-5-2-config-common=5.2.0
musa-toolkit-cmake-5-2=5.2.0
musify-5-2=1.3.0
ncurses-base=6.3-2ubuntu0.1
ncurses-bin=6.3-2ubuntu0.1
openssl=3.0.2-0ubuntu1.25
passwd=1:4.8.1-2ubuntu2.2
perl-base=5.34.0-3ubuntu1.7
procps=2:3.3.17-6ubuntu2.1
sed=4.8-1ubuntu2.1
sensible-utils=0.0.17
sysvinit-utils=3.01-1ubuntu1
tar=1.34+dfsg-1ubuntu0.1.22.04.3
ubuntu-keyring=2021.03.26
usrmerge=25ubuntu2
util-linux=2.37.2-4ubuntu3.5
wget=1.21.2-2ubuntu1.1
zlib1g=1:1.2.11.dfsg-2ubuntu9.2
```

## 2. 目录树（一级/二级，含字节数）

### 一级

| 目录 | 字节 |
|---|---|
| `usr` | 13.88 GiB |
| `opt` | 283.81 MiB |
| `var` | 3.32 MiB |
| `(root)` | 1.44 MiB |

### 二级（前 80，按字节降序）

| 目录 | 字节 |
|---|---|
| `usr/local` | 13.86 GiB |
| `opt/moore-threads` | 283.81 MiB |
| `usr/bin` | 22.61 MiB |
| `var/lib` | 3.32 MiB |
| `(root)` | 1.44 MiB |

## 3. 关键库/可执行清单（file -b 架构 + nm -D --defined-only 的 T 导出数）

| 绝对路径 | 字节 | file -b | T 导出数 |
|---|---|---|---|
| （模式 `usr/local/musa/bin/mcc`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/bin/mcclras`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/bin/m*_version`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/bin/musaInfo`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/bin/musify-text`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/lib*/**/libmusart*.so*`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/lib*/**/libmublas*.so*`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/lib*/**/libmudnn*.so*`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/lib*/**/libmucc*.so*`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/lib*/**/libmccl*.so*`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/lib*/**/libmusa*.so*`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/lib*/**/libmufft*.so*`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/lib*/**/libmurand*.so*`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/lib*/**/libmusparse*.so*`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/lib*/**/libmusolver*.so*`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/lib*/**/libmtjpeg*.so*`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/**/libkgc*`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/**/kgc*`：无解出的常规文件） | | | |
| （模式 `usr/local/musa/**/mcc*`：无解出的常规文件） | | | |
| （模式 `usr/bin/*mthreads*`：无解出的常规文件） | | | |
| （模式 `usr/bin/*mtml*`：无解出的常规文件） | | | |
| （模式 `usr/bin/*musa*`：无解出的常规文件） | | | |
| （模式 `usr/local/bin/*`：无解出的常规文件） | | | |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/EULA.txt` | 16.6 KiB | HTML document, UTF-8 Unicode text | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/ThirdPartyDeclarations.txt` | 106.1 KiB | UTF-8 Unicode text, with very long lines | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/images/add_conn.png` | 80.3 KiB | PNG image data, 1920 x 1117, 8-bit/color RGBA, non-interlaced | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/images/config_activities.png` | 56.0 KiB | PNG image data, 1212 x 1070, 8-bit/color RGB, non-interlaced | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/images/green_ctx_attr.png` | 226.6 KiB | PNG image data, 2306 x 775, 8-bit/color RGB, non-interlaced | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/images/green_ctx_res.png` | 15.5 KiB | PNG image data, 940 x 142, 8-bit/color RGB, non-interlaced | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/images/main_menu.png` | 2.1 KiB | PNG image data, 264 x 33, 8-bit/color RGB, non-interlaced | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/images/page_details.png` | 125.6 KiB | PNG image data, 2070 x 1116, 8-bit/color RGB, non-interlaced | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/images/project_explorer.png` | 15.4 KiB | PNG image data, 481 x 236, 8-bit/color RGB, non-interlaced | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/images/report_header.png` | 13.9 KiB | PNG image data, 1217 x 64, 8-bit/color RGB, non-interlaced | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/images/roofline.png` | 119.3 KiB | PNG image data, 1995 x 1063, 8-bit/color RGB, non-interlaced | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/images/roofline_intro.png` | 130.5 KiB | PNG image data, 2282 x 930, 8-bit/color RGBA, non-interlaced | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/images/tool_bar.png` | 998 B | PNG image data, 137 x 34, 8-bit/color RGB, non-interlaced | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/images/welcome.png` | 25.2 KiB | PNG image data, 1241 x 729, 8-bit/color RGBA, non-interlaced | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/index-zh-CN.html` | 17.5 KiB | HTML document, UTF-8 Unicode text | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/documentation/style.css` | 22.9 KiB | ASCII text, with very long lines | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/fonts/NotoSansCJK-Regular-1.otf` | 15.79 MiB | OpenType font data | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6Concurrent.so.6` | 26.4 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=61b716b5e42ed0d59811 | 25 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6Core.so.6` | 6.26 MiB | ELF 64-bit LSB shared object, x86-64, version 1 (GNU/Linux), dynamically linked, BuildID[sha1]=caf5a8a77f41111 | 5275 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6DBus.so.6` | 848.1 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (GNU/Linux), dynamically linked, BuildID[sha1]=f800b0f6a037433 | 395 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6EglFSDeviceIntegration.so.6` | 357.1 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=ea3780eb931e3c434411 | 160 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6Gui.so.6` | 8.68 MiB | ELF 64-bit LSB shared object, x86-64, version 1 (GNU/Linux), dynamically linked, BuildID[sha1]=34c446092c0bfb7 | 7358 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6Network.so.6` | 1.73 MiB | ELF 64-bit LSB shared object, x86-64, version 1 (GNU/Linux), dynamically linked, BuildID[sha1]=17bb0a34f9eb316 | 1470 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6OpenGL.so.6` | 656.1 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=754dd82e02f87e33d56c | 949 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6OpenGLWidgets.so.6` | 46.5 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=bde03383b388114032c5 | 38 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6PrintSupport.so.6` | 437.6 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (GNU/Linux), dynamically linked, BuildID[sha1]=d518f78d3c20ce4 | 380 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6Svg.so.6` | 379.4 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=c8edba82bf23a7fda88c | 327 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6WaylandClient.so.6` | 864.3 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=16aa5370f62932830da7 | 2008 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6WaylandEglClientHwIntegration.so.6` | 54.4 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=75fbf4b3216e7c1428fd | 53 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6Widgets.so.6` | 7.36 MiB | ELF 64-bit LSB shared object, x86-64, version 1 (GNU/Linux), dynamically linked, BuildID[sha1]=55ed31c9cf7a8c0 | 7527 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6WlShellIntegration.so.6` | 139.1 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=9219ed80f6d3a264248f | 532 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libQt6XcbQpa.so.6` | 702.0 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (GNU/Linux), dynamically linked, BuildID[sha1]=ce87aaf0bd3fe2f | 369 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libicudata.so.76` | 30.38 MiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=27793204588d4cb1273e | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libicui18n.so.76` | 3.60 MiB | ELF 64-bit LSB shared object, x86-64, version 1 (GNU/Linux), dynamically linked, BuildID[sha1]=f91c836a4152fd8 | 7714 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libicuuc.so.76` | 2.09 MiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=c70bc7b2657758df0b13 | 3321 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libqtadvanceddocking-qt6.so.4.2.1` | 1.76 MiB | ELF 64-bit LSB shared object, x86-64, version 1 (GNU/Linux), dynamically linked, BuildID[sha1]=5f2c6fbeb136fb9 | 1485 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/libqwt.so.6.2.0` | 1.62 MiB | ELF 64-bit LSB shared object, x86-64, version 1 (GNU/Linux), dynamically linked, BuildID[sha1]=c1c1c2f8809b565 | 2443 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/mcu-ui` | 13.36 MiB | ELF 64-bit LSB shared object, x86-64, version 1 (GNU/Linux), dynamically linked, interpreter /lib64/ld-linux-x | 214 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/mcu-ui.png` | 28.3 KiB | PNG image data, 256 x 256, 8-bit/color RGBA, non-interlaced | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/mcu-ui.sh` | 1.7 KiB | POSIX shell script, ASCII text executable | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/mcu-ui_zh_CN.qm` | 36.7 KiB | Qt Translation file | 0 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/iconengines/libqsvgicon.so` | 58.4 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=4b57c7d92b533b6f3487 | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/imageformats/libqgif.so` | 38.5 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=604e99855571474656d5 | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/imageformats/libqicns.so` | 42.4 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=b3d02daa51901dd9af88 | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/imageformats/libqico.so` | 38.5 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=7ef719a43d08a13ba3b7 | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/imageformats/libqjpeg.so` | 426.5 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=12410e9f24b4f62714dd | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/imageformats/libqsvg.so` | 26.6 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=9078e1452d71a369c7b5 | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/imageformats/libqtga.so` | 26.4 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=7a7bdbd78e53e48d9d84 | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/imageformats/libqtiff.so` | 462.4 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=dbd4cd180aa0fc1690de | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/imageformats/libqwbmp.so` | 26.4 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=79f613664f3f339c9f63 | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/imageformats/libqwebp.so` | 470.6 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=69ac816fdf636228c736 | 130 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/platforminputcontexts/libcomposeplatforminputcontextplugin.so` | 26.6 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=483ab86f9dbf80b80436 | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/platforminputcontexts/libibusplatforminputcontextplugin.so` | 173.3 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=a076356cc6e213e176cf | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/platforms/libqeglfs.so` | 18.5 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=a692861585e300db0fdb | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/platforms/libqlinuxfb.so` | 397.1 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=b0b59ada1c1072b1721c | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/platforms/libqminimal.so` | 38.5 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=d42c254152cf6ab2561e | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/platforms/libqminimalegl.so` | 42.5 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=b524bf7bdd2ca15a1878 | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/platforms/libqoffscreen.so` | 94.6 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=9ce9999b69120d28a63f | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/platforms/libqvkkhrdisplay.so` | 284.9 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=1f46cd9b4129838cfebd | 2 |
| `/usr-data/data1/reverse/cuda-stack/samples/musa/musa_sdk-5.2.0-devel-s5000/opt/moore-threads/moore-perf-compute/1.3.0/host-linux-x86_64/plugins/platforms/libqvnc.so` | 131.8 KiB | ELF 64-bit LSB shared object, x86-64, version 1 (SYSV), dynamically linked, BuildID[sha1]=32968430e3d162d6a3aa | 2 |
| （opt/moore-threads/**/* 匹配 251 个，仅列前 60） | | | |

## 4. 版本证据

### `usr/local/musa/version.json` — 未找到

### `usr/local/musa/**/version.json` — 未找到

### `usr/local/musa/include/musa_runtime.h` — 未找到

### `usr/local/musa/include/musa_runtime_api.h` — 未找到

## 5. 关键字符串抽样（strings -a | grep -E）

### MUSA 编译器 clang version / 目标三元组

（无匹配文件：`usr/local/musa/bin/*cc*`）

### MUSA 编译器 arch 串（mcc/gen/mthreads）

（无匹配文件：`usr/local/musa/bin/*cc*`）

### libmusart 设备节点 /dev/

（无匹配文件：`usr/local/musa/**/libmusart*.so*`）

### libmusart 环境变量/宏

（无匹配文件：`usr/local/musa/**/libmusart*.so*`）

### mccl/通信库 NCCL 血统与 HCCL 类似前缀

（无匹配文件：`usr/local/musa/**/libmccl*.so*`）

### mthreads-gmi / mtml 管理库

（无匹配文件：`usr/**/*mtml*`）


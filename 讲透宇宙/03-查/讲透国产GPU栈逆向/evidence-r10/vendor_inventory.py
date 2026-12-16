#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
vendor_inventory.py — 对 oci_pull_extract.py 解包出的镜像目录做静态盘点，写 INVENTORY.md。

只读分析（file/nm/strings/readelf 均为静态工具，绝不运行镜像内程序）。

用法：
  python3 vendor_inventory.py --root <解包目录> --profile musa|ascend
"""

import argparse
import fnmatch
import glob
import json
import os
import re
import subprocess
import sys
import time

PROFILES = {
    "musa": {
        "title": "摩尔线程 MUSA SDK 5.2.0-devel-ubuntu22.04-s5000（registry.mthreads.com/mcconline/musa_sdk）",
        "dpkg_filter": r"musa|mcc|mublas|mudnn|mucc|mthreads|kgc|mtml|mccl|mcbl|mcvg|mudnn|mxmaca|maca",
        "key_patterns": [
            "usr/local/musa/bin/mcc",
            "usr/local/musa/bin/mcclras",
            "usr/local/musa/bin/m*_version",
            "usr/local/musa/bin/musaInfo",
            "usr/local/musa/bin/musify-text",
            "usr/local/musa/lib*/**/libmusart*.so*",
            "usr/local/musa/lib*/**/libmublas*.so*",
            "usr/local/musa/lib*/**/libmudnn*.so*",
            "usr/local/musa/lib*/**/libmucc*.so*",
            "usr/local/musa/lib*/**/libmccl*.so*",
            "usr/local/musa/lib*/**/libmusa*.so*",
            "usr/local/musa/lib*/**/libmufft*.so*",
            "usr/local/musa/lib*/**/libmurand*.so*",
            "usr/local/musa/lib*/**/libmusparse*.so*",
            "usr/local/musa/lib*/**/libmusolver*.so*",
            "usr/local/musa/lib*/**/libmtjpeg*.so*",
            "usr/local/musa/**/libkgc*",
            "usr/local/musa/**/kgc*",
            "usr/local/musa/**/mcc*",
            "usr/bin/*mthreads*",
            "usr/bin/*mtml*",
            "usr/bin/*musa*",
            "usr/local/bin/*",
            "opt/moore-threads/**/*",
        ],
        "cap": 60,
        "version_files": [
            ("usr/local/musa/version.json", "json"),
            ("usr/local/musa/**/version.json", "json"),
            ("usr/local/musa/include/musa_runtime.h", "grep:MUSA_VERSION"),
            ("usr/local/musa/include/musa_runtime_api.h", "grep:MUSA_VERSION"),
        ],
        "strings_targets": [
            ("MUSA 编译器 clang version / 目标三元组", "usr/local/musa/bin/*cc*", True,
             r"clang version [0-9][^\s]*|Original GNU readelf|Target: [A-Za-z0-9_-]+|musa[0-9a-zA-Z_+-]*|gen[45][0-9a-zA-Z_]*", 30),
            ("MUSA 编译器 arch 串（mcc/gen/mthreads）", "usr/local/musa/bin/*cc*", True,
             r"(?i)\b(mcc|gen[0-9]+|mthreads|musa)[0-9a-zA-Z_.-]*arch[0-9a-zA-Z_.-]*|__MUSA_ARCH__|MUSA_ARCH", 30),
            ("libmusart 设备节点 /dev/", "usr/local/musa/**/libmusart*.so*", True,
             r"/dev/[A-Za-z0-9_./*-]+", 40),
            ("libmusart 环境变量/宏", "usr/local/musa/**/libmusart*.so*", True,
             r"MUSA_[A-Z0-9_]+", 40),
            ("mccl/通信库 NCCL 血统与 HCCL 类似前缀", "usr/local/musa/**/libmccl*.so*", True,
             r"NCCL_[A-Z0-9_]+|MCCL_[A-Z0-9_]+|mccl[A-Za-z_]*", 30),
            ("mthreads-gmi / mtml 管理库", "usr/**/*mtml*", True,
             r"/dev/[A-Za-z0-9_./*-]+|mtml_[A-Za-z0-9_]+|MTH[A-Z_]+", 30),
        ],
    },
    "ascend": {
        "title": "昇腾 CANN 9.2.2-a3-ubuntu22.04-py3.10 amd64（swr.cn-south-1.myhuaweicloud.com/ascendhub/cann）",
        "dpkg_filter": r"ascend|atlas|hccl|nnrt|toolkit|acl|ge|opp|bisheng|cce|tik|driver|fw|proc|davinci|npu",
        "key_patterns": [
            "usr/local/Ascend/**/libascendcl.so",
            "usr/local/Ascend/**/libruntime.so",
            "usr/local/Ascend/**/libhccl.so",
            "usr/local/Ascend/**/libge_runner.so",
            "usr/local/Ascend/**/libgert.so",
            "usr/local/Ascend/**/libopapi.so",
            "usr/local/Ascend/**/libaclnn*.so",
            "usr/local/Ascend/**/libtiling.so",
            "usr/local/Ascend/**/libascendlog.so",
            "usr/local/Ascend/**/libacl_op_compiler.so",
            "usr/local/Ascend/**/atc",
            "usr/local/Ascend/**/bisheng*",
            "usr/local/Ascend/**/ccec",
            "usr/local/Ascend/**/cce-objdump",
            "usr/local/Ascend/**/msnpureport*",
            "usr/local/Ascend/**/msprof*",
            "usr/local/Ascend/**/npu-smi",
            "usr/local/sbin/*",
            "usr/bin/atc*",
        ],
        "cap": 40,
        "version_files": [
            ("usr/local/Ascend/ascend-toolkit/*/version.cfg", "raw"),
            ("usr/local/Ascend/**/version.info", "raw"),
            ("usr/local/Ascend/**/ascend_toolkit_install.info", "raw"),
            ("usr/local/Ascend/**/ascend_toolkit_install.info", "raw"),
            ("usr/local/Ascend/driver/version.info", "raw"),
        ],
        "strings_targets": [
            ("运行时 davinci 设备节点", "usr/local/Ascend/**/libruntime.so", True,
             r"/dev/[A-Za-z0-9_./*-]+", 40),
            ("libascendcl 设备节点/型号", "usr/local/Ascend/**/libascendcl.so", True,
             r"/dev/[A-Za-z0-9_./*-]+|Ascend[0-9]{3}[A-Za-z0-9]*|ascend[0-9]{3}[a-z0-9]*", 40),
            ("HCCL 环境变量", "usr/local/Ascend/**/libhccl.so", True,
             r"HCCL_[A-Z0-9_]+", 40),
            ("型号串 Ascend910/310/a3/950", "usr/local/Ascend/**/libruntime.so", True,
             r"Ascend[0-9]{3}[A-Za-z0-9]*|\ba3[0-9]*\b|Ascend950|ascend910[b]?|ascend310[b]?", 40),
            ("bisheng/ccec clang version", "usr/local/Ascend/**/bisheng*", True,
             r"clang version [0-9][^\s]*|Target: [A-Za-z0-9_-]+", 20),
            ("ccec -march 目标串", "usr/local/Ascend/**/ccec", True,
             r"(?i)davinci[0-9]+|ascend[0-9]{3}[a-z0-9]*|--?march[= ][A-Za-z0-9_.-]+|Ascend[0-9]{3}[A-Za-z0-9]*", 40),
        ],
    },
}


def sh(cmd, timeout=300):
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           timeout=timeout)
        return p.stdout.decode("utf-8", "replace")
    except Exception as e:
        return ""


def human(n):
    if n >= 2 ** 30:
        return "%.2f GiB" % (n / 2 ** 30)
    if n >= 2 ** 20:
        return "%.2f MiB" % (n / 2 ** 20)
    if n >= 2 ** 10:
        return "%.1f KiB" % (n / 2 ** 10)
    return "%d B" % n


def parse_dpkg_status(root):
    """支持 monolithic status 与 status.d/ 两代 dpkg 布局。"""
    texts = []
    st = os.path.join(root, "var/lib/dpkg/status")
    if os.path.isfile(st):
        with open(st, "r", errors="replace") as f:
            texts.append(f.read())
    sdd = os.path.join(root, "var/lib/dpkg/status.d")
    if os.path.isdir(sdd):
        for fn in sorted(os.listdir(sdd)):
            p = os.path.join(sdd, fn)
            if os.path.isfile(p):
                with open(p, "r", errors="replace") as f:
                    texts.append(f.read())
    pkgs = []
    for text in texts:
        for para in re.split(r"\n\s*\n", text):
            name = ver = None
            for line in para.splitlines():
                if line.startswith("Package: "):
                    name = line[9:].strip()
                elif line.startswith("Version: "):
                    ver = line[9:].strip()
                if name and ver:
                    break
            if name and ver:
                pkgs.append((name, ver))
    # 去重（同包多段取首见）
    seen = {}
    for n, v in pkgs:
        seen.setdefault(n, v)
    return sorted(seen.items())


def dir_tree(root):
    l1, l2 = {}, {}
    for dirpath, dirs, files in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        for f in files:
            p = os.path.join(dirpath, f)
            try:
                sz = os.lstat(p).st_size
            except OSError:
                continue
            parts = [] if rel == "." else rel.split(os.sep)
            k1 = parts[0] if parts else "(root)"
            k2 = "/".join(parts[:2]) if parts else "(root)"
            l1[k1] = l1.get(k1, 0) + sz
            l2[k2] = l2.get(k2, 0) + sz
    return l1, l2


def nm_T_count(path):
    out = sh(["nm", "-D", "--defined-only", "--", path], timeout=120)
    return sum(1 for ln in out.splitlines() if " T " in ln)


def file_desc(path):
    out = sh(["file", "-b", "--", path], timeout=60)
    return out.strip().replace("\n", " ")[:110]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--profile", required=True, choices=sorted(PROFILES))
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    prof = PROFILES[args.profile]
    out_lines = []

    def w(s=""):
        out_lines.append(s)

    man_path = os.path.join(root, "MANIFEST.json")
    man = {}
    if os.path.isfile(man_path):
        with open(man_path) as f:
            man = json.load(f)

    w("# INVENTORY — %s" % prof["title"])
    w("")
    w("- 盘点时间: %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
    w("- 解包根目录: `%s`" % root)
    w("- 分析方式: 只读静态分析（file/nm/strings），未运行镜像内任何程序")
    if man:
        w("- 镜像: `%s/%s:%s` platform=%s manifest=%s"
          % (man.get("registry"), man.get("repo"), man.get("tag"),
             man.get("platform"), man.get("manifest_digest", "")[:25]))
        layers = man.get("layers", [])
        shas = [l.get("sha256_ok") for l in layers]
        w("- 层数: %d，压缩合计 %s，sha256 校验: %s"
          % (len(layers), human(sum(l.get("size", 0) for l in layers)),
             "全部通过" if all(shas) else "存在失败 %r" % shas))
        w("- 解出: %s 个条目 / %s（whiteout 处理 %s 次，incomplete=%s）"
          % (man.get("extracted_files", "?"), human(man.get("extracted_bytes", 0)),
             man.get("whiteouts_applied", "?"), man.get("incomplete")))
    w("")

    # ---- 1. dpkg 包清单 ----
    w("## 1. dpkg 包清单（var/lib/dpkg/status）")
    w("")
    pkgs = parse_dpkg_status(root)
    w("共 %d 个包（按名排序）。" % len(pkgs))
    w("")
    flt = re.compile(prof["dpkg_filter"], re.I)
    vend = [(n, v) for (n, v) in pkgs if flt.search(n)]
    w("### 1.1 厂商相关包（名匹配 `%s`）— %d 个" % (prof["dpkg_filter"], len(vend)))
    w("")
    w("| 包名 | 版本 |")
    w("|---|---|")
    for n, v in vend:
        w("| `%s` | %s |" % (n, v.replace("|", "\\|")))
    w("")
    w("### 1.2 全部包（name=version）")
    w("")
    w("```")
    for n, v in pkgs:
        w("%s=%s" % (n, v))
    w("```")
    w("")

    # ---- 2. 目录树 ----
    w("## 2. 目录树（一级/二级，含字节数）")
    w("")
    l1, l2 = dir_tree(root)
    w("### 一级")
    w("")
    w("| 目录 | 字节 |")
    w("|---|---|")
    for k in sorted(l1, key=lambda k: -l1[k]):
        w("| `%s` | %s |" % (k, human(l1[k])))
    w("")
    w("### 二级（前 80，按字节降序）")
    w("")
    w("| 目录 | 字节 |")
    w("|---|---|")
    for k in sorted(l2, key=lambda k: -l2[k])[:80]:
        w("| `%s` | %s |" % (k, human(l2[k])))
    w("")

    # ---- 3. 关键库/可执行 ----
    w("## 3. 关键库/可执行清单（file -b 架构 + nm -D --defined-only 的 T 导出数）")
    w("")
    w("| 绝对路径 | 字节 | file -b | T 导出数 |")
    w("|---|---|---|---|")
    seen_paths = set()
    for pat in prof["key_patterns"]:
        matches = [p for p in sorted(glob.glob(os.path.join(root, pat), recursive=True))
                   if os.path.isfile(p) and not os.path.islink(p)]
        links = [p for p in sorted(glob.glob(os.path.join(root, pat), recursive=True))
                 if os.path.islink(p)]
        new = [p for p in matches if p not in seen_paths]
        for p in new[:prof["cap"]]:
            seen_paths.add(p)
            sz = os.path.getsize(p)
            w("| `%s` | %s | %s | %d |" % (p, human(sz), file_desc(p), nm_T_count(p)))
        if len(new) > prof["cap"]:
            w("| （%s 匹配 %d 个，仅列前 %d） | | | |" % (pat, len(new), prof["cap"]))
        if not new:
            w("| （模式 `%s`：无解出的常规文件%s） | | | |"
              % (pat, ("；另有符号链接 %d 个" % len(links)) if links else ""))
    w("")

    # ---- 4. 版本证据 ----
    w("## 4. 版本证据")
    w("")
    for pat, kind in prof["version_files"]:
        got = sorted(glob.glob(os.path.join(root, pat), recursive=True))
        got = [p for p in got if os.path.isfile(p)][:3]
        if not got:
            w("### `%s` — 未找到" % pat)
            w("")
            continue
        for p in got:
            w("### `%s`" % p)
            w("")
            try:
                text = open(p, errors="replace").read(4000)
            except OSError as e:
                w("读取失败: %s" % e)
                continue
            if kind == "json":
                w("```json")
                w(text.strip()[:2000])
                w("```")
            elif kind.startswith("grep:"):
                kw = kind.split(":", 1)[1]
                hits = [ln.strip() for ln in text.splitlines() if kw in ln][:40]
                w("```")
                for h in hits:
                    w(h)
                w("```")
            else:
                w("```")
                w(text.strip()[:800])
                w("```")
            w("")

    # ---- 5. 关键字符串抽样 ----
    w("## 5. 关键字符串抽样（strings -a | grep -E）")
    w("")
    for label, pat, _uniq, rx, lim in prof["strings_targets"]:
        got = [p for p in sorted(glob.glob(os.path.join(root, pat), recursive=True))
               if os.path.isfile(p) and not os.path.islink(p)]
        w("### %s" % label)
        w("")
        if not got:
            w("（无匹配文件：`%s`）" % pat)
            w("")
            continue
        shown = 0
        for p in got[:3]:
            txt = sh(["strings", "-a", "-n", "5", "--", p], timeout=600)
            hits = []
            seenm = set()
            for m in re.findall(rx, txt):
                m = m if isinstance(m, str) else m[0]
                if m and m not in seenm:
                    seenm.add(m)
                    hits.append(m)
            w("- 文件 `%s`：%d 个去重匹配" % (p, len(hits)))
            w("")
            w("  ```")
            for h in hits[:lim]:
                w("  %s" % h)
            w("  ```")
            w("")
            shown += 1
            if shown >= 2:
                break

    outp = os.path.join(root, "INVENTORY.md")
    with open(outp, "w") as f:
        f.write("\n".join(out_lines) + "\n")
    print("WROTE %s (%d lines)" % (outp, len(out_lines)))


if __name__ == "__main__":
    main()

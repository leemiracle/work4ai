#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
oci_pull_extract.py — 匿名 registry v2 API 拉取 OCI/Docker 镜像层并按前缀选择性解包。

用途：只读静态分析厂商公开镜像。绝不运行镜像内任何程序。

特性：
  * 不依赖 docker/skopeo；仅访问命令行指定的 registry 域名（token realm 若在异域则拒绝）。
  * 全程禁用 HTTP 代理（等价 curl --noproxy '*'，直连）。
  * 匿名 token 流程：GET /v2/ -> 401 WWW-Authenticate Bearer realm/service ->
    GET realm?service=&scope=repository:<repo>:pull -> Bearer token（401 自动刷新重试一次）。
  * 逐层 blob 下载到 --blobs/<digest>；sha256 校验；.part 断点续传（Range）；单层最多重试 3 次，
    失败则跳过并在 MANIFEST 标 incomplete，继续其余层。
  * 解包只保留 --prefix 前缀下的条目；正确处理 OverlayFS whiteout（.wh.<name> / .wh..wh..opq）；
    符号链接/硬链接保留为链接（不解引用，绝不穿透写出 out 目录）；
    常规文件一律去可执行位 chmod 0644，目录 0755。
  * --list-only：只下载并输出每层匹配前缀的成员路径统计（不落解包文件）；--dump-all 额外
    落盘全部成员路径清单供 grep 探路。
  * 磁盘硬上限：--blobs 与 --out 合计（默认 22GB，--disk-limit-gb 可收紧），超出即报错退出。

输出：
  <out>/MANIFEST.json  元数据（registry/repo/tag/platform/各层 digest+size+sha256/解包统计/耗时）
  <out>/_listing.txt   解出的全部文件 绝对路径 + 字节（正常模式）
  <out>/_listonly.txt  各层匹配前缀的成员（list-only 模式）
  <out>/_listonly_all.txt  全部成员路径（list-only --dump-all）
"""

import argparse
import hashlib
import json
import os
import posixpath
import re
import shutil
import sys
import tarfile
import time
import urllib.error
import urllib.parse
import urllib.request

VERSION = "1.0"
UA = "oci_pull_extract/" + VERSION
CHUNK = 1 << 20

MANIFEST_ACCEPT = ",".join([
    "application/vnd.oci.image.index.v1+json",
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.docker.distribution.manifest.list.v2+json",
    "application/vnd.docker.distribution.manifest.v2+json",
])
INDEX_TYPES = {
    "application/vnd.oci.image.index.v1+json",
    "application/vnd.docker.distribution.manifest.list.v2+json",
}


def log(msg):
    print("[%s] %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg), flush=True)


def norm(name):
    """规范化 tar 成员名：去 ./ 前缀、去首尾 /。"""
    n = name
    if n.startswith("./"):
        n = n[2:]
    n = n.lstrip("/")
    while n.endswith("/"):
        n = n[:-1]
    return n


class RegistryClient(object):
    def __init__(self, registry, repo):
        self.registry = registry
        self.repo = repo
        self.base = "https://" + registry
        # 显式空 ProxyHandler：完全无视环境代理（等价 --noproxy '*'）
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.token = None
        self.realm = None
        self.service = None

    # ---- 低层 HTTP ----
    def _open(self, url, headers=None):
        h = {"User-Agent": UA}
        if headers:
            h.update(headers)
        req = urllib.request.Request(url, headers=h, method="GET")
        return self.opener.open(req, timeout=180)

    # ---- auth ----
    def discover_auth(self):
        try:
            r = self._open(self.base + "/v2/")
            r.read()
            r.close()
            log("/v2/ -> %d（无需认证）" % r.status)
            return
        except urllib.error.HTTPError as e:
            if e.code != 401:
                raise RuntimeError("GET /v2/ 意外状态码 %s" % e.code)
            www = e.headers.get("Www-Authenticate", "") or ""
        if not www.lower().startswith("bearer"):
            log("WWW-Authenticate=%r，按匿名继续" % www)
            return
        m = re.search(r'realm="([^"]+)"', www)
        s = re.search(r'service="([^"]+)"', www)
        self.realm = m.group(1) if m else None
        self.service = s.group(1) if s else None
        if self.realm:
            host = urllib.parse.urlsplit(self.realm).netloc
            if host != self.registry:
                raise RuntimeError(
                    "token realm 在异域 %r（registry=%r）——按约束拒绝访问其他域名" % (host, self.registry))
        log("auth: realm=%s service=%s" % (self.realm, self.service))
        self.refresh_token()

    def refresh_token(self):
        if not self.realm:
            return
        q = {"scope": "repository:%s:pull" % self.repo}
        if self.service:
            q["service"] = self.service
        url = self.realm + "?" + urllib.parse.urlencode(q)
        last = None
        for attempt in range(1, 4):
            try:
                r = self._open(url)
                data = json.loads(r.read().decode("utf-8"))
                r.close()
                self.token = data.get("token") or data.get("access_token")
                if not self.token:
                    raise RuntimeError("token 响应无 token 字段: %r" % list(data))
                log("token 获取成功（%d 字符）" % len(self.token))
                return
            except Exception as e:
                last = e
                log("token 获取第 %d 次失败：%s" % (attempt, e))
                time.sleep(2 * attempt)
        raise RuntimeError("无法获取 token：%s" % last)

    # ---- 带认证 GET（401/403 时刷新 token 重试一次）----
    def authed_get(self, path, accept=None, extra=None):
        url = self.base + path
        err = None
        for rnd in range(2):
            headers = {}
            if self.token:
                headers["Authorization"] = "Bearer " + self.token
            if accept:
                headers["Accept"] = accept
            if extra:
                headers.update(extra)
            try:
                return self._open(url, headers)
            except urllib.error.HTTPError as e:
                err = e
                if e.code in (401, 403) and rnd == 0:
                    log("请求 %s 返回 %s，刷新 token 重试" % (path, e.code))
                    self.refresh_token()
                    continue
                raise
        raise err

    def get_manifest(self, ref):
        path = "/v2/%s/manifests/%s" % (
            urllib.parse.quote(self.repo, safe="/"), urllib.parse.quote(ref, safe=""))
        r = self.authed_get(path, accept=MANIFEST_ACCEPT)
        body = r.read()
        final_url = r.geturl()
        if final_url != self.base + path:
            log("manifest 最终 URL：%s" % final_url)
        digest = r.headers.get("Docker-Content-Digest") or (
            "sha256:" + hashlib.sha256(body).hexdigest())
        ctype = r.headers.get("Content-Type", "")
        r.close()
        return json.loads(body), digest, ctype

    def open_blob(self, digest, extra_headers=None):
        path = "/v2/%s/blobs/%s" % (
            urllib.parse.quote(self.repo, safe="/"), digest)
        return self.authed_get(path, extra=extra_headers)


# --------------------------------------------------------------------------
# 磁盘
# --------------------------------------------------------------------------

def du_bytes(path):
    total = 0
    for root, dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.lstat(os.path.join(root, f)).st_size
            except OSError:
                pass
    return total


def check_disk(blobs_dir, out_dir, limit_bytes, extra, why):
    used = du_bytes(blobs_dir) + du_bytes(out_dir)
    if used + extra > limit_bytes:
        raise SystemExit(
            "磁盘硬上限：blobs+out 已用 %.2f GiB + 尚需 %.2f GiB > 上限 %.2f GiB（%s）"
            % (used / 2 ** 30, extra / 2 ** 30, limit_bytes / 2 ** 30, why))


# --------------------------------------------------------------------------
# blob 下载（sha256 校验 + Range 断点续传 + 3 次重试）
# --------------------------------------------------------------------------

def download_blob(client, digest, size, blobs_dir):
    final = os.path.join(blobs_dir, digest)  # 文件名即 digest（sha256:<hex>，Linux 合法）
    part = final + ".part"
    want = digest.split(":", 1)[1]
    if os.path.exists(final):
        if sha256_file(final) == want:
            log("blob 已缓存且校验通过：%s" % digest[:19])
            return final, "cached", True
        log("缓存 blob sha256 不符，删除重下：%s" % digest[:19])
        os.remove(final)
    for attempt in range(1, 4):
        try:
            h = hashlib.sha256()
            start = 0
            mode = "wb"
            if os.path.exists(part) and os.path.getsize(part) > 0:
                start = os.path.getsize(part)
                with open(part, "rb") as f:
                    while True:
                        b = f.read(CHUNK)
                        if not b:
                            break
                        h.update(b)
                log("续传 .part：从 %d 字节起（%.2f GiB / %.2f GiB）"
                    % (start, start / 2 ** 30, size / 2 ** 30))
            headers = {}
            if start:
                headers["Range"] = "bytes=%d-" % start
            r = client.open_blob(digest, headers)
            if r.status == 206 and start:
                mode = "ab"
            elif r.status == 200 and start:
                # 服务器忽略 Range：从头下
                log("服务器忽略 Range，重新下载")
                h = hashlib.sha256()
                start = 0
                mode = "wb"
            total_now = start
            next_mark = 512 * 1024 * 1024
            with open(part, mode) as f:
                while True:
                    b = r.read(CHUNK)
                    if not b:
                        break
                    f.write(b)
                    h.update(b)
                    total_now += len(b)
                    if total_now >= next_mark:
                        log("  下载中 %.2f / %.2f GiB" % (total_now / 2 ** 30, size / 2 ** 30))
                        next_mark += 512 * 1024 * 1024
            r.close()
            ok = (h.hexdigest() == want)
            if not ok:
                raise RuntimeError("sha256 校验失败（%s）" % digest[:19])
            os.rename(part, final)
            return final, "downloaded", True
        except Exception as e:
            log("blob 下载第 %d 次失败（%s）：%s" % (attempt, digest[:19], e))
            time.sleep(5 * attempt)
    return None, "failed", False


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(CHUNK)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


# --------------------------------------------------------------------------
# 解包（OverlayFS whiteout + 前缀过滤 + 链接保留 + 权限降级）
# --------------------------------------------------------------------------

def match_prefix(n, prefixes):
    for p in prefixes:
        if n == p or n.startswith(p + "/"):
            return True
    return False


def dest_for(out_root, n):
    return os.path.join(out_root, *n.split("/"))


def ensure_parents(out_root, n, replaced_links):
    """创建父目录（0755）。父路径上任何符号链接组件一律替换为真实目录，杜绝穿透写出 out。"""
    parts = n.split("/")
    cur = out_root
    for i in range(len(parts) - 1):
        cur = os.path.join(cur, parts[i])
        if os.path.islink(cur):
            log("父组件是符号链接，替换为目录以防穿透：%s" % cur)
            os.remove(cur)
            replaced_links.append(cur)
        if not os.path.isdir(cur):
            os.makedirs(cur, exist_ok=True)
        else:
            try:
                os.chmod(cur, 0o755)
            except OSError:
                pass


def safe_remove(out_root, n):
    """删除 out 内条目 n（文件或目录树）；祖先含符号链接则放弃（防穿透）。"""
    cur = out_root
    for part in n.split("/")[:-1]:
        cur = os.path.join(cur, part)
        if os.path.islink(cur):
            return
    target = os.path.join(cur, n.split("/")[-1]) if n else out_root
    if not n:
        return
    if os.path.isdir(target) and not os.path.islink(target):
        shutil.rmtree(target, ignore_errors=True)
    elif os.path.lexists(target):
        try:
            os.remove(target)
        except OSError:
            pass


class ExtractState(object):
    def __init__(self):
        self.files = {}       # tar 归一名 -> 磁盘绝对路径（常规文件）
        self.dirs = set()     # tar 归一名（已建目录）
        self.sizes = {}       # tar 归一名 -> 字节
        self.replaced_links = []
        self.whiteouts = 0
        self.skipped_special = 0


def apply_opq(out_root, d, state, cur_layer):
    """.wh..wh..opq：清空下层在该目录留下的所有内容（本层已解出的保留）。"""
    pref = (d + "/") if d else ""
    for key in list(state.files):
        if key.startswith(pref) and key not in cur_layer:
            p = state.files.pop(key)
            state.sizes.pop(key, None)
            try:
                os.remove(p)
            except OSError:
                pass
    for key in sorted(state.dirs, reverse=True):
        if key.startswith(pref) and key not in cur_layer:
            state.dirs.discard(key)
            try:
                os.rmdir(dest_for(out_root, key))
            except OSError:
                pass


def extract_layer(blob_path, out_root, prefixes, state):
    """单层解包。返回 (files, bytes)。硬链接目标不在已解出集合时先挂起，层末做第二遍流式补齐。"""
    cur_layer = set()
    pending_hardlinks = []  # (归一名, linkname)
    n_files = 0
    n_bytes = 0
    with tarfile.open(blob_path, "r:*") as tf:
        for m in tf:
            n = norm(m.name)
            if not n:
                continue
            base = posixpath.basename(n)
            if base == ".wh..wh..opq":
                state.whiteouts += 1
                apply_opq(out_root, posixpath.dirname(n), state, cur_layer)
                continue
            if base.startswith(".wh."):
                state.whiteouts += 1
                target = posixpath.join(posixpath.dirname(n), base[4:])
                safe_remove(out_root, target)
                state.files.pop(target, None)
                state.sizes.pop(target, None)
                for k in [k for k in state.files if k.startswith(target + "/")]:
                    state.files.pop(k, None)
                    state.sizes.pop(k, None)
                continue
            if not match_prefix(n, prefixes):
                continue
            ensure_parents(out_root, n, state.replaced_links)
            dest = dest_for(out_root, n)
            if m.isdir():
                if os.path.islink(dest):
                    os.remove(dest)
                os.makedirs(dest, exist_ok=True)
                os.chmod(dest, 0o755)
                state.dirs.add(n)
                cur_layer.add(n)
                state.sizes[n] = 0
            elif m.isreg():
                if os.path.lexists(dest):
                    safe_remove(out_root, n)
                fsrc = tf.extractfile(m)
                if fsrc is None:
                    state.skipped_special += 1
                    continue
                with open(dest, "wb") as fo:
                    shutil.copyfileobj(fsrc, fo, CHUNK)
                os.chmod(dest, 0o644)
                state.files[n] = dest
                state.sizes[n] = m.size
                cur_layer.add(n)
                n_files += 1
                n_bytes += m.size
            elif m.issym():
                if os.path.lexists(dest):
                    safe_remove(out_root, n)
                os.symlink(m.linkname, dest)
                state.files[n] = dest
                state.sizes[n] = len(m.linkname)
                cur_layer.add(n)
            elif m.islnk():
                tgt = norm(m.linkname)
                dp = state.files.get(tgt)
                if dp and os.path.isfile(dp):
                    if os.path.lexists(dest):
                        safe_remove(out_root, n)
                    os.link(dp, dest)
                    state.files[n] = dest
                    state.sizes[n] = os.path.getsize(dest)
                    cur_layer.add(n)
                else:
                    pending_hardlinks.append((n, tgt))
            else:
                state.skipped_special += 1

        # 第二遍：仅当有挂起的硬链接（流式扫一遍找目标成员，避免 gzip 反向 seek 全层重解压）
        if pending_hardlinks:
            log("  %d 个硬链接目标不在已解出集，二次流式扫描补齐" % len(pending_hardlinks))
            wanted = {tgt: None for (_n, tgt) in pending_hardlinks}
            with tarfile.open(blob_path, "r:*") as tf2:
                for m in tf2:
                    n = norm(m.name)
                    if n in wanted and m.isreg():
                        wanted[n] = m
            for (linkname, tgt) in pending_hardlinks:
                m = wanted.get(tgt)
                if m is None:
                    state.skipped_special += 1
                    continue
                if not match_prefix(linkname, prefixes):
                    continue
                ensure_parents(out_root, linkname, state.replaced_links)
                dest = dest_for(out_root, linkname)
                if os.path.lexists(dest):
                    safe_remove(out_root, linkname)
                fsrc = tf2.extractfile(m)
                if fsrc is None:
                    state.skipped_special += 1
                    continue
                with open(dest, "wb") as fo:
                    shutil.copyfileobj(fsrc, fo, CHUNK)
                os.chmod(dest, 0o644)
                state.files[linkname] = dest
                state.sizes[linkname] = m.size
                cur_layer.add(linkname)
                n_files += 1
                n_bytes += m.size
    return n_files, n_bytes


def list_layer(blob_path, prefixes, out_root, layer_idx, dump_all):
    """list-only：返回 (matched_count, matched_bytes, 直方图 dict)；可选落盘全部成员路径。"""
    counts = 0
    nbytes = 0
    hist = {}
    matched_lines = []
    all_fh = open(os.path.join(out_root, "_listonly_all.txt"), "a") if dump_all else None
    try:
        with tarfile.open(blob_path, "r:*") as tf:
            for m in tf:
                n = norm(m.name)
                if not n:
                    continue
                if all_fh:
                    kind = ("D" if m.isdir() else "F" if m.isreg() else
                            "L" if m.issym() else "H" if m.islnk() else "W" if
                            posixpath.basename(n).startswith(".wh.") else "?")
                    all_fh.write("L%d\t%s\t%d\t%s\n" % (layer_idx, kind, m.size, n))
                if not match_prefix(n, prefixes):
                    continue
                counts += 1
                nbytes += m.size
                key = "/".join(n.split("/")[:2])
                c, b = hist.get(key, (0, 0))
                hist[key] = (c + 1, b + m.size)
                matched_lines.append("L%d\t%d\t%s" % (layer_idx, m.size, n))
    finally:
        if all_fh:
            all_fh.close()
    with open(os.path.join(out_root, "_listonly.txt"), "a") as f:
        for ln in matched_lines:
            f.write(ln + "\n")
    return counts, nbytes, hist


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description="匿名 registry v2 pull + 前缀选择性解包（只读分析）")
    ap.add_argument("registry")
    ap.add_argument("repo")
    ap.add_argument("tag")
    ap.add_argument("--platform", default=None, help="如 linux/amd64（index manifest 必填）")
    ap.add_argument("--prefix", action="append", default=[], help="可多次；匹配该前缀下的成员")
    ap.add_argument("--out", help="解包输出目录（绝对路径；--manifest-only 时可省）")
    ap.add_argument("--blobs", help="blob 缓存目录（绝对路径；--manifest-only 时可省）")
    ap.add_argument("--list-only", action="store_true", help="只下载并输出匹配路径统计")
    ap.add_argument("--dump-all", action="store_true", help="list-only 时额外落盘全部成员路径")
    ap.add_argument("--manifest-only", action="store_true", help="只取 manifest 打印各层 digest/size")
    ap.add_argument("--disk-limit-gb", type=float, default=22.0)
    args = ap.parse_args()

    out_root = os.path.abspath(args.out) if args.out else None
    blobs_dir = os.path.abspath(args.blobs) if args.blobs else None
    limit_bytes = int(args.disk_limit_gb * 2 ** 30)
    prefixes = sorted({norm(p) for p in args.prefix})
    if out_root:
        os.makedirs(out_root, exist_ok=True)
    if blobs_dir:
        os.makedirs(blobs_dir, exist_ok=True)

    t0 = time.time()
    client = RegistryClient(args.registry, args.repo)
    client.discover_auth()
    man, digest, ctype = client.get_manifest(args.tag)
    media = man.get("mediaType") or ctype or ""
    if media in INDEX_TYPES or "manifests" in man:
        if not args.platform:
            avail = ["%s/%s" % ((m.get("platform") or {}).get("os", "?"),
                                (m.get("platform") or {}).get("architecture", "?"))
                     for m in man.get("manifests", [])]
            raise SystemExit("manifest 是 index/list，需要 --platform；可用：%s" % avail)
        want_os, want_arch = args.platform.split("/", 1)
        sub = None
        for m in man.get("manifests", []):
            p = m.get("platform") or {}
            if p.get("os") == want_os and p.get("architecture") == want_arch:
                sub = m
                break
        if sub is None:
            avail = ["%s/%s" % ((m.get("platform") or {}).get("os", "?"),
                                (m.get("platform") or {}).get("architecture", "?"))
                     for m in man.get("manifests", [])]
            raise SystemExit("index 中无 %s；可用：%s" % (args.platform, avail))
        log("index 选中 %s -> %s（platform %s）" % (sub["digest"][:19], args.platform, sub.get("platform")))
        man, digest, ctype = client.get_manifest(sub["digest"])
        media = man.get("mediaType") or ctype or ""

    layers = man.get("layers", [])
    log("manifest digest=%s mediaType=%s" % (digest, media))
    log("config digest=%s size=%s" % (man.get("config", {}).get("digest"),
                                      man.get("config", {}).get("size")))
    total_comp = sum(l.get("size", 0) for l in layers)
    for i, l in enumerate(layers):
        log("  层 %d/%d  %s  size=%d (%.2f GiB)  %s"
            % (i + 1, len(layers), l["digest"], l.get("size", 0),
               l.get("size", 0) / 2 ** 30, l.get("mediaType", "")))
    log("共 %d 层，压缩合计 %.2f GiB" % (len(layers), total_comp / 2 ** 30))

    if args.manifest_only:
        return

    if not args.out or not args.blobs:
        raise SystemExit("非 manifest-only 模式必须提供 --out 与 --blobs")

    if not prefixes:
        raise SystemExit("正常/list-only 模式至少给一个 --prefix")

    result = {
        "tool": "oci_pull_extract.py",
        "tool_version": VERSION,
        "mode": "list-only" if args.list_only else "extract",
        "registry": args.registry,
        "repo": args.repo,
        "tag": args.tag,
        "platform": args.platform,
        "manifest_digest": digest,
        "manifest_media_type": media,
        "config": man.get("config", {}).get("digest"),
        "prefixes": prefixes,
        "out": out_root,
        "blobs_dir": blobs_dir,
        "disk_limit_bytes": limit_bytes,
        "argv": sys.argv[1:],
        "layers": [],
        "incomplete": False,
        "error": None,
        "ok": False,
    }

    state = ExtractState()
    ok_all = True
    try:
        for i, l in enumerate(layers):
            ldig, lsize = l["digest"], l.get("size", 0)
            entry = {"index": i + 1, "digest": ldig, "size": lsize,
                     "media_type": l.get("mediaType", "")}
            result["layers"].append(entry)
            tl = time.time()
            check_disk(blobs_dir, out_root, limit_bytes, lsize,
                       "层 %d/%d %s" % (i + 1, len(layers), ldig[:19]))
            blob_path, status, sha_ok = download_blob(client, ldig, lsize, blobs_dir)
            entry["blob_status"] = status
            entry["sha256_ok"] = sha_ok
            if blob_path is None:
                entry["note"] = "下载连续 3 次失败，跳过该层（继续其余层）"
                result["incomplete"] = True
                ok_all = False
                log("层 %d 下载失败，标记 incomplete 并继续" % (i + 1))
                continue
            if args.list_only:
                c, b, hist = list_layer(blob_path, prefixes, out_root, i + 1, args.dump_all)
                entry["matched_entries"] = c
                entry["matched_bytes"] = b
                log("层 %d list-only：匹配 %d 条 / %.2f GiB" % (i + 1, c, b / 2 ** 30))
                for k in sorted(hist, key=lambda k: -hist[k][1])[:25]:
                    log("    %10d B %6d 个  %s" % (hist[k][1], hist[k][0], k))
            else:
                nf, nb = extract_layer(blob_path, out_root, prefixes, state)
                entry["extracted_files"] = nf
                entry["extracted_bytes"] = nb
                check_disk(blobs_dir, out_root, limit_bytes, 0, "解包后复查")
                log("层 %d 解包：新增 %d 文件 / %.2f GiB" % (i + 1, nf, nb / 2 ** 30))
            entry["duration_sec"] = round(time.time() - tl, 1)

        if not args.list_only:
            with open(os.path.join(out_root, "_listing.txt"), "w") as f:
                for k in sorted(state.sizes):
                    f.write("%d\t%s\n" % (state.sizes[k], os.path.join(out_root, k)))
            result["extracted_files"] = len(state.sizes)
            result["extracted_bytes"] = sum(state.sizes.values())
            result["whiteouts_applied"] = state.whiteouts
            result["skipped_special"] = state.skipped_special
            if state.replaced_links:
                result["symlink_parents_replaced_with_dirs"] = state.replaced_links
        result["ok"] = ok_all
        result["duration_sec"] = round(time.time() - t0, 1)
        result["disk_used_bytes"] = du_bytes(blobs_dir) + du_bytes(out_root)
    except BaseException as e:
        result["error"] = "%s: %s" % (type(e).__name__, e)
        result["incomplete"] = True
        result["duration_sec"] = round(time.time() - t0, 1)
        write_manifest(out_root, result)
        raise
    write_manifest(out_root, result)
    log("完成：ok=%s 用时 %.1fs" % (result["ok"], result["duration_sec"]))


def write_manifest(out_root, result):
    p = os.path.join(out_root, "MANIFEST.json")
    with open(p, "w") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, sort_keys=True)
    log("MANIFEST 写入 %s" % p)


if __name__ == "__main__":
    main()

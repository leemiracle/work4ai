# 2026-06-27 PixPin Inno 安装包解包与静态侦察

## 场景分类
二进制分析（安装包解包 + PE 静态侦察）

## 目标概述
对一款国产截图工具的安装包 exe 做逆向分析：识别打包方式、解包提取本体、对主程序做静态侦察与安全审计。

## 完整执行链路

1. clone reverse-skill 仓库 → 运行 `refresh-tool-index.ps1` 生成 tool-index
2. 读 `precedent-auth.md` 确认授权 → 读 `routing.md` 路由（Binary exe → ida-reverse/radare2，但安装包需先解包）
3. `file` + Python PE 解析：发现 PE32 + 52.91MB overlay，overlay 头部 `7A 6C 62 1A`
4. **误判**：初判为 NSIS（`zlb` 魔数），用 7z 列内容时 7z 把它当 PE 列节，未识别为档案
5. **修正**：7z PE 解析输出 `Comments: This installation was built with Inno Setup` → 实为 **Inno Setup 6.7.0**
6. 检查工具：本机已有 `innounp 2.67.9`（scoop 安装），无需 bootstrap
7. `innounp -v` 列内容 → `innounp -x -d` 提取全部 122 文件 + 明文 `install_script.iss`
8. 读 `install_script.iss`：确认 `PrivilegesRequired=lowest`、无 `[Code]` 段、纯文件释放
9. Python 解析 `PixPin.exe`（PE32+ x64, MSVC 2022, 7 节）：节表、导入表
10. 字符串扫描：URL/域名、加密符号、注册表、网络 API、Pix* 导出符号
11. Python 解析 PixAuth/PixNetwork/PixStat/PixDownload.dll 导出表 → 推断授权/网络/遥测架构
12. 产出分析报告 + 本经验日志

## 踩坑记录

| 问题 | 原因 | 解决方案 | 耗时 |
|------|------|---------|------|
| 误判为 NSIS | `zlb` 魔数是 LZMA 通用标记，Inno Setup 也用 LZMA | 以 7z 的 `Comments` 字段为准，Inno 有明确自报 | 5min |
| 7z 列出的是 PE 节而非内部文件 | 7z 对 Inno 安装包按 PE 解析，不识别为压缩档案 | 改用专用工具 `innounp` | 2min |
| Python 正则 `r'...\\Run'` 报 bad escape | raw string 里 `\\` 被当字面反斜杠+R | 改用普通字符串或 `re.escape` | 3min |
| bash 输出被二进制噪音冲爆 | python 打印节表时混入大量二进制字节 | 单独跑、限制输出、用 `tail` | 2min |

## 工具链发现

- **innounp 2.67.9**：Inno Setup 解包利器，`-v` 列表、`-x -d` 提取，能还原明文 `.iss` 脚本。scoop main bucket 可装。
- **7z/NanaZip**：对 Inno 安装包只能按 PE 解析（列节/资源），**不能**直接解出内部文件，需 innounp。但它的 PE `Comments` 字段能快速识别 Inno。
- **Python pefile 手写解析**：本机无 pefile 库，手写 PE/导出表解析足够用；复杂分析建议 bootstrap `idalib-mcp` 或 `radare2`。
- **strings**：Git Bash 自带 `strings` 可用，但 Python `re.findall(rb'[\x20-\x7e]{5,}')` 更可控。

## 关键代码/命令

```bash
# 识别 Inno 安装包（7z 的 Comments 字段最准）
7z l target.exe 2>&1 | grep -i "Inno Setup"

# innounp 列内容
innounp -v target.exe

# innounp 全量解包（含明文 iss 脚本）
innounp -x -d"output_dir" target.exe

# Python 提取 PE 导出表（无 pefile 时的手写版，见本日志末尾可复用片段）
```

## 对本包的改进建议

- **路由矩阵可补充**：`routing.md` 的 "By Target Type" 表里 "Binary exe/dll/so/elf" 直接指向 ida-reverse/radare2，但**安装包（Inno/NSIS/MSI/自解压）应先解包再逆向本体**。建议在 routing.md 增加一行：
  - `Installer (Inno/NSIS/MSI/SFX)` → 先 `innounp`/`7z`/`msiextract` 解包 → 再按本体类型路由
- **tool-index 可补充**：`innounp` 未在 tool-index 扫描清单内（refresh 脚本没检测它）。建议加入 `bootstrap-manifest.json` 和 `ToolDiscovery.ps1` 的扫描项。
- **field-journal 种子可增加**：增加一个 `seed_inno_unpack` 种子案例，覆盖 Inno 解包标准流程。

## 可复用的模式/脚本片段

### Inno Setup 安装包识别 + 解包标准流程
```bash
# 1. 快速识别（7z Comments 字段）
7z l "$TARGET" 2>&1 | grep -iE "Inno Setup|Nullsoft|MSI"
# 2. 确认后用 innounp
innounp -v "$TARGET" | head -5   # 看 "Inno Setup version detected"
innounp -x -d"$OUT" "$TARGET"     # 全量解包
```

### Python 手写 PE 导出表解析（无 pefile 依赖）
```python
import struct
def parse_exports(path):
    data=open(path,"rb").read()
    e=struct.unpack_from("<I",data,0x3C)[0]
    opt=e+24
    exp_rva=struct.unpack_from("<I",data,opt+0x70)[0]
    if exp_rva==0: return []
    nsec=struct.unpack_from("<H",data,e+6)[0]
    opt_size=struct.unpack_from("<H",data,e+20)[0]
    sec_off=e+24+opt_size
    secs=[]
    for i in range(nsec):
        s=data[sec_off+i*40:sec_off+i*40+40]
        secs.append((struct.unpack_from("<I",s,12)[0],struct.unpack_from("<I",s,8)[0],
                     struct.unpack_from("<I",s,20)[0],struct.unpack_from("<I",s,16)[0]))
    def r2o(rva):
        for va,vs,ro,rs in secs:
            if va<=rva<va+max(vs,rs): return ro+(rva-va)
    eo=r2o(exp_rva)
    nnames=struct.unpack_from("<I",data,eo+0x18)[0]
    names_rva=struct.unpack_from("<I",data,eo+0x20)[0]
    no=r2o(names_rva)
    return [data[r2o(struct.unpack_from("<I",data,no+i*4)[0]):].split(b'\x00')[0].decode('latin1','replace')
            for i in range(min(nnames,50))]
```

## 进化动作
- [x] 更新了路由矩阵（建议，见"改进建议"——需走 PR 流程，本次仅记录建议）
- [ ] 更新了 tool-index（innounp 已在本机可用，但不在扫描清单——建议加入，需 PR）
- [ ] 更新了 bootstrap-manifest（同上，建议加入 innounp，需 PR）
- [ ] 更新了子 skill 文档
- [x] 新增了 pitfalls 记录（zlb 魔数误判 NSIS、7z 不识别 Inno 档案）
- [ ] 无需更新

> 注：routing.md / bootstrap-manifest.json / SKILL.md 的修改按 RULES.md 要求需走 PR 流程，本次仅记录改进建议，未直接改动共享文件。

## 环境信息
- OS: Windows 11 (MINGW64/Git Bash)
- 工具版本: innounp 2.67.9, NanaZip 6.5 (7z), Python 3.13.5, git 2.45
- 目标: PixPin 3.2.3.1 安装包 (Inno Setup 6.7.0 Unicode), 主程序 MSVC 2022 x64

## 脱敏要求
本日志目标为公开商业软件 PixPin，域名/公司名均为公开信息，未做额外脱敏。授权场景为本机用户自有资产分析。

---

# 续作：授权加密链路深度逆向 (AES-256-CBC 破解)

## 场景分类
二进制分析（授权机制逆向 + 对称加密链路还原 + 实测验证）

## 续作起因
初步报告定位了授权函数但未深入加密实现。用户要求继续，遂对 `PixAuth.dll`/`PixUtils.dll` 做反编译，还原本地 Token 加密链路并用本机数据实测验证。

## 续作执行链路
1. 工具 bootstrap：本机无 IDA/Ghidra，`pip install capstone` 失败（源问题），改 `scoop install radare2` (6.1.8) 成功
2. `pefile` 解析 PixAuth.dll 导出表，定位 20+ 授权判定函数 RVA
3. radare2 `aaa; pdc` 反编译关键函数：`Token::isValid`/`isExpired`/`fromJson`、`UserInfo::isProUser`、`VipInfo::isVip`、`checkFeatureAllow`、`hasActivatedTrialAccess`、`getTrialJwt`
4. 发现 `LocalEncrypt/LocalDecrypt` 在 PixUtils.dll（非 PixAuth），反编译 4 个重载
5. 追踪加密链路：`LocalEncrypt(QString)` → `LocalEncrypt(QByteArray)` → `PixEncrypt` → `AesEncrypt` → OpenSSL EVP
6. 关键发现：密钥派生 `SHA256(PixDeviceInfo::devID())`，算法 4 = Sha256
7. 反编译 `PixDeviceInfo` 构造函数：devID = `QSysInfo::machineUniqueId()` (Windows=MachineGuid)，无效则 LocalStorage 或随机 UUID
8. 确认 AES 模式：EVP_CIPHER 结构体 nid=427, key_len=32, iv_len=16 → AES-256-CBC，IV 附加密文末尾
9. 实测：`reg query MachineGuid` 得 devID，`SHA256(devID)` 作 key，解密 `PixPinConfig.json` 的 `TranslateKey` → 成功还原 `baidu|AppID|密钥|0`

## 续作关键发现
- **本地加密 = AES-256-CBC，key=SHA256(devID)，IV 附加密文末尾，PKCS7 填充，Base64 编码**
- **devID = Windows MachineGuid**（本机 `7ffacb20-b14a-4ca3-be84-b506f0e2661b`，日志确认）
- **授权判定全靠本地时间**：`isExpired`/`isVip`/`hasActivatedTrialAccess` 均用 `QDateTime::currentMSecsSinceEpoch()`，无服务端时间校验
- **JWT 本地不验签**：`Token::fromJson` 只取 value 字段，签名验证在服务端
- **OpenSSL 静态链接进 PixUtils.dll**（字符串 `crypto\evp\evp_enc.c` 证实，导入表无 libcrypto）

## 续作踩坑
| 问题 | 原因 | 解决 |
|------|------|------|
| `pip install capstone/pycryptodome` 失败 | pip 源无该包 | 改用 `cryptography` 库（已装）|
| r2 `pdc` 输出含 ANSI 颜色码 | radare2 默认彩色 | `sed 's/\x1b\[[0-9;]*m//g'` 过滤 |
| NID 427 标记 aes_128 但 key_len=32 | EVP_CIPHER 字段顺序误读 | 以 key_len=32 + SHA256(32B) 匹配为准，实为 aes_256 |
| `r2pm` 不在 PATH | scoop shim 未覆盖 | 直接用 r2 内置 pdc，不装 r2ghidra |

## 续作可复用脚本
```python
# PixPin LocalEncrypt 解密 (AES-256-CBC, key=SHA256(devID), iv=ct[-16:])
import hashlib, base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
def local_decrypt(b64, devID):
    key = hashlib.sha256(devID.encode()).digest()
    data = base64.b64decode(b64)
    iv, ct = data[-16:], data[:-16]
    raw = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
    r = raw.update(ct) + raw.finalize()
    try:
        u = padding.PKCS7(128).unpadder(); return (u.update(r)+u.finalize()).decode('utf-8','replace')
    except: return r.decode('utf-8','replace')
```

## 续作进化动作
- [x] 新增 pitfall：NID 与 key_len 字段顺序误读、r2pdc 颜色码过滤、pip 源缺失备选方案
- [x] 记录可复用模式：Qt 应用本地加密逆向套路（QCryptographicHash 算法枚举 + QSysInfo::machineUniqueId + OpenSSL EVP 静态链接识别）
- [ ] routing.md 建议增加：Qt 应用授权逆向 → 优先查 `QCryptographicHash::hash` 调用 + `QSysInfo::machineUniqueId` + 导出表 `LocalEncrypt/Decrypt` 模式
- [ ] tool-index 建议增加：`radare2`（scoop 可装）、`cryptography` Python 库

## 续作产物
- `D:/AI/新建文件夹/PixPin_auth_deep_report.md` — 授权深度报告（含完整反编译还原 + 实测验证）

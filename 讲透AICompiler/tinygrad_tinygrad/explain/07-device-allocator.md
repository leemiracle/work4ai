# 07 · Device/Allocator：设备对象模型与 ops_disk 磁盘趣例

> 锚点基于 commit `8e4d972b` 逐行核实；路径省略 `tinygrad/` 前缀。06 篇看过 Compiled 插件总线，本篇下潜 `device.py` 本体——设备如何打开、内存如何分配——及这条链上最奇特的成员：把磁盘当设备、还反向给 GPU 注入命令编码规则的 `ops_disk.py`。

## 一、角色定位

`device.py`（496 行）是运行时的**对象模型层**，三个正交抽象：**`_Device`（:24）**注册表与工厂——`Device["GPU"]` 的魔法在 :26 列表推导：扫描 `runtime/ops_*.py` 文件名即得设备清单；**`Buffer`（:103）+ `Allocator`（:241）**内存契约——Buffer 三态（未分配/视图/实体），Allocator 六个模板方法（:284-290）；**`Compiled`（:334）**组装点（06 篇已述），本篇补它的生命周期设施。

`ops_disk.py`（170 行）扮演两个反差极大的角色：对上是 Compiled 家族最偷懒的成员——`synchronize` 一句 `pass`（:14）、runtime 传 `None`（:20）；对下握有全仓最激进的 io_uring 异步预取子系统（:84-170），且是 pm_encode 注入总线的使用方：**磁盘读被重写成"CPU 提交 io_uring + GPU 消费 slot"流水线**——"设备=协议参与者而非硬件代理"哲学的极端展示。

## 二、内部结构

### _Device：注册表三步曲

打开设备三步（:30-44）：`__getitem__` 规范化 → `get_class`（:35，cache）用 `importlib.import_module(f'...ops_{x}')` 打开模块再 `inspect.getmembers` 找类名小写等于 `x+"device"` 的类（:38）——**类名就是约定接口** → `__get_canonicalized_item`（:40）实例化并记入 `_opened_devices`；atexit 逐个 finalize（:64）。`DEFAULT` 是 property（:51），setter 直接 `raise AttributeError`（:53）——已迁移 ContextVar，旧式 `METAL=1` 同被拦截（:55-57）。

### Buffer：三态与视图

Buffer 生来 `_storage=None`；`allocate()`（:157）三路分叉（:163-175）：有 `base` 是**视图**——不分配，`_offset` 切窗口（:165）；有 `opaque` 是**外来内存**——numpy/memoryview 包成 `BufferStorage(addr, mv, MMIOInterface(...))`（:170-172）；否则走 `allocator.alloc`（:174）。`view()`（:234）建视图、断言 base 无 base（:121）——视图链限两层。护栏：`MAX_BUFFER_SIZE` 只对非 NULL 且非 external_ptr 生效（:161）；`__reduce_ex__`（:195）让 Buffer 可 pickle（NPY 用 out-of-band buffer 保住存储 :199-202）。最反直觉的一行在 `copy_from`（:225-232）：不做 memcpy，而是**延迟 import `run_linear`，把两端包成 UOp 走一次 LINEAR 调度**（:228-231）——Buffer 级拷贝复用整条调度引擎，磁盘→GPU 异步流水线正搭在这上面被重写出来。

### Allocator：LRU 与失败自救

协议七钩子 `_alloc/_free/_copyin/_copyout/_map/_unmap/_offset`（:284-290），`_free/_unmap` 给默认空实现（:285/:289——"opaque 是 Python 对象时无需 free"）。公共层 `alloc`（:248）两件聪明事：**LRU 复用**——同尺寸 freed buffer 查 cache，判据是所有相关设备 `timeline` 已越过 free 时刻（:252，GPU 还在读的内存绝不复用）；**失败自救**——第一次 `_alloc` 失败就 `free_cache()` 再试（:257-260），仍败才抛带 per-device 用量的 MemoryError。`free`（:262）默认收进 cache，`nolru`/`external_ptr`/`LRU=0` 直通（:264）。`HostAllocator`（:292）：匿名 mmap（:296）或远程 `remote.alloc_sysmem`（:295）；copyin/copyout 前 `synchronize`（:308/:311）；`_map` 校验宿主内存与设备同节点（:314）。

### Compiled 的生命周期设施

06 篇讲过四件套构造器与 HCQ 挂点（:346-349），这里补三个运行期设施：`timeline`（:374-376）每设备 16 字节 host Buffer；`error_state`（:378）挂 `self.host` 设备；`_wait_signal`（:381-388）自旋等待——超时抛 hang（:386）、`sleep_timeout_ms` 触发 on_sleep（:387）、错误状态非零抛设备错误（:388）。profile 校准讲究：`_at_profile_finalize`（:442-454）跑 **5 轮微型 kernel 取 GPU 时间戳与 CPU 时钟差的中位数**，再把校准轮事件从列表裁掉（:453）——时间戳换算是被测量过的。

### ops_disk：极简后端 + 激进预取

`DiskDevice(Compiled)`（:13）：`_might_open`（:21）惰性打开——`disk:shm:xxx` 走 posix 共享内存（:29-30），普通文件 O_DIRECT 打开、EROFS/EACCES 降级只读 ACCESS_COPY（:33-36），块设备不 truncate（:35），`[fd, mmap 地址]` 打包进 16 字节 info Buffer 供 IR 读取（:37），madvise HUGEPAGE（:39-40）；`DiskAllocator.lru = False`（:61）；refcount 归零才真关（:42-49）。

下半场 io_uring 预取（:84-170，`CHUNK_SZ=64MB/SLOTS=2` :84）。`disk_read`（:87-111）是 `@uopfunc`——**在 UOp 图里直接写 io_uring 提交队列项**：sqe 按 8 字手工位拼（:103），`libc.syscall(NR_io_uring_enter)` 经 ccall 进图（:109）。`disk_copy_rewriter`（:121-149）把 DISK→GPU 的 CALL 重写成两半：CPU 半用 disk_read 铺 2 个 64MB slot 的环形流水（:96-97 的 backedge 是"GPU 腾出 slot 才读下一 chunk"），GPU 半插 `ins("wait")→ins("copy")→ins("store")` 三连（:148）。生效方式 `Compiled.pm_encode = PatternMatcher([...]) + Compiled.pm_encode`（:150-151）；`link_bufs |= {...}` 挂四回调（:169-170）。`uring()`（:159-164）带 cache，Linux 且非 Android 才启用（:161），失败返 None 静默退化 mmap 拷贝；判据 `is_disk_read`（:116-119）排除 shm:/无 copy queue/NULL/USB。

## 三、外部连接

- **向下**：helpers 供 `HCQ_RUNTIME_DEV/is_disk_device` 等（device.py:9）；`support/memory.py` 的 MMIOInterface 是 host 视图统一货币（:11）。
- **向上**：`Buffer` 被 `uop/ops.py` 的 from_buffer/store_call 消费（copy_from :230）；`MultiBuffer`（:90-98）是分布式线原语。
- **横向**：hcq2 挂空 PatternMatcher（06 篇），ops_disk import 时向同一张表追加磁盘规则——**pm_encode 总线的第三类用户**（基座空表→hcq2 挂点→nv/amd/disk 各自注入）。
- `Compiled.ifaces`（:335）与 `_select_iface`（:424-432）连接裸金属线：MOCK 实现永不回退（:430），实测见 09 篇。

## 四、数据流

`Device["DISK:foo"]` 的生命周期：首次引用触发 get_class import ops_disk——**import 副作用**挂上 pm_encode 磁盘规则与 link_bufs 四件 → 用户 Tensor 落 DISK → `Buffer.allocate` → `DiskAllocator._alloc`（:62）→ `_might_open` 打开文件 mmap 写 info（:37）→ 磁盘→GPU 的 copy_from 走 LINEAR，pm_encode 命中 `is_disk_read` → 重写为 io_uring 流水线：GPU stage buffer 计数（`_stage` :167）、CPU 侧交错提交、GPU 侧 wait/copy/store 消费 → `__del__` → deallocate（:184）→ refcount 归零才 close/unmap（:42-49）→ 进程退出 atexit（:64）→ finalize（:410），若 PROFILE 开着，finalize_profile（:456-467）pickle 全部事件并 `launch_viz`（12 篇）。

## 五、设计决策
- **磁盘设备"降级实现+升级注入"**：Compiled 能空的方法全空着，却在 import 期反向给计算设备注入规则。设备抽象的强弱不看实现多少方法，看参与协议的深度。
- **io_uring 写在 IR 里**：提交队列项是 UOp 表达式（:103），随图 JIT、随图校验——"single dialect"（tinyspec 口号）把 Linux 内核异步 IO 也收编进方言。

## 六、新人提示

1. `python -m tinygrad.device`（:495-496）一键探测全部设备的 iface/renderer 可用性（:469）——它真的会跑一个 `[1,2,3]*2` 验证（:485）。
2. 调内存开 `DEBUG=7`：每次 alloc/dealloc 打印尺寸与设备（:159/:186）。
3. 磁盘张量三形态：`DISK:shm:name`（共享内存，跳过 io_uring）、`DISK:path`（文件，异步预取）、`NPY`（pickle 友好）。只读文件系统会静默降级 ACCESS_COPY——写回不生效先想到 :34。
4. 以为 ops_disk 只是 mmap 薄壳就亏了：:84-170 是"IR 里写系统调用"的唯一范本。注意 `uring()` 在非 Linux/Android 直接 None（:161），macOS 上这些代码全不跑。

---
*understand 流水线 explain 工人 · 外围与工具链组 1/6 · 2026-11-18*

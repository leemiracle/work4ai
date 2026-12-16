<!-- source: DeepWiki mcp.deepwiki.com · repo espressif/qemu · page 13 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [accel/tcg/atomic_common.c.inc](accel/tcg/atomic_common.c.inc)
- [accel/tcg/atomic_template.h](accel/tcg/atomic_template.h)
- [accel/tcg/cpu-exec-common.c](accel/tcg/cpu-exec-common.c)
- [accel/tcg/cpu-exec.c](accel/tcg/cpu-exec.c)
- [accel/tcg/cputlb.c](accel/tcg/cputlb.c)
- [accel/tcg/internal-common.h](accel/tcg/internal-common.h)
- [accel/tcg/internal-target.h](accel/tcg/internal-target.h)
- [accel/tcg/ldst_common.c.inc](accel/tcg/ldst_common.c.inc)
- [accel/tcg/meson.build](accel/tcg/meson.build)
- [accel/tcg/monitor.c](accel/tcg/monitor.c)
- [accel/tcg/tb-maint.c](accel/tcg/tb-maint.c)
- [accel/tcg/tcg-all.c](accel/tcg/tcg-all.c)
- [accel/tcg/tcg-runtime.c](accel/tcg/tcg-runtime.c)
- [accel/tcg/translate-all.c](accel/tcg/translate-all.c)
- [accel/tcg/translator.c](accel/tcg/translator.c)
- [accel/tcg/user-exec.c](accel/tcg/user-exec.c)
- [block.c](block.c)
- [block/backup.c](block/backup.c)
- [block/block-backend.c](block/block-backend.c)
- [block/commit.c](block/commit.c)
- [block/coroutines.h](block/coroutines.h)
- [block/file-posix.c](block/file-posix.c)
- [block/file-win32.c](block/file-win32.c)
- [block/io.c](block/io.c)
- [block/meson.build](block/meson.build)
- [block/mirror.c](block/mirror.c)
- [block/qapi.c](block/qapi.c)
- [block/raw-format.c](block/raw-format.c)
- [block/stream.c](block/stream.c)
- [block/vvfat.c](block/vvfat.c)
- [blockdev.c](blockdev.c)
- [blockjob.c](blockjob.c)
- [bsd-user/bsd-file.h](bsd-user/bsd-file.h)
- [bsd-user/bsd-mem.h](bsd-user/bsd-mem.h)
- [bsd-user/bsdload.c](bsd-user/bsdload.c)
- [bsd-user/elfload.c](bsd-user/elfload.c)
- [bsd-user/freebsd/os-misc.h](bsd-user/freebsd/os-misc.h)
- [bsd-user/freebsd/os-proc.c](bsd-user/freebsd/os-proc.c)
- [bsd-user/freebsd/os-proc.h](bsd-user/freebsd/os-proc.h)
- [bsd-user/freebsd/os-stat.h](bsd-user/freebsd/os-stat.h)
- [bsd-user/freebsd/os-syscall.c](bsd-user/freebsd/os-syscall.c)
- [bsd-user/main.c](bsd-user/main.c)
- [bsd-user/mmap.c](bsd-user/mmap.c)
- [bsd-user/qemu.h](bsd-user/qemu.h)
- [bsd-user/signal-common.h](bsd-user/signal-common.h)
- [bsd-user/signal.c](bsd-user/signal.c)
- [bsd-user/syscall_defs.h](bsd-user/syscall_defs.h)
- [bsd-user/uaccess.c](bsd-user/uaccess.c)
- [configs/meson/windows.txt](configs/meson/windows.txt)
- [configure](configure)
- [docs/about/deprecated.rst](docs/about/deprecated.rst)
- [docs/about/removed-features.rst](docs/about/removed-features.rst)
- [docs/conf.py](docs/conf.py)
- [docs/devel/qapi-code-gen.rst](docs/devel/qapi-code-gen.rst)
- [docs/meson.build](docs/meson.build)
- [docs/sphinx/depfile.py](docs/sphinx/depfile.py)
- [docs/system/arm/emulation.rst](docs/system/arm/emulation.rst)
- [hmp-commands.hx](hmp-commands.hx)
- [hw/arm/armv7m.c](hw/arm/armv7m.c)
- [hw/block/dataplane/meson.build](hw/block/dataplane/meson.build)
- [hw/block/virtio-blk.c](hw/block/virtio-blk.c)
- [hw/char/spapr_vty.c](hw/char/spapr_vty.c)
- [hw/char/virtio-console.c](hw/char/virtio-console.c)
- [hw/char/virtio-serial-bus.c](hw/char/virtio-serial-bus.c)
- [hw/intc/armv7m_nvic.c](hw/intc/armv7m_nvic.c)
- [hw/misc/armv7m_ras.c](hw/misc/armv7m_ras.c)
- [hw/net/spapr_llan.c](hw/net/spapr_llan.c)
- [hw/net/virtio-net.c](hw/net/virtio-net.c)
- [hw/nvram/spapr_nvram.c](hw/nvram/spapr_nvram.c)
- [hw/ppc/prep_systemio.c](hw/ppc/prep_systemio.c)
- [hw/ppc/spapr.c](hw/ppc/spapr.c)
- [hw/ppc/spapr_caps.c](hw/ppc/spapr_caps.c)
- [hw/ppc/spapr_cpu_core.c](hw/ppc/spapr_cpu_core.c)
- [hw/ppc/spapr_drc.c](hw/ppc/spapr_drc.c)
- [hw/ppc/spapr_events.c](hw/ppc/spapr_events.c)
- [hw/ppc/spapr_hcall.c](hw/ppc/spapr_hcall.c)
- [hw/ppc/spapr_iommu.c](hw/ppc/spapr_iommu.c)
- [hw/ppc/spapr_numa.c](hw/ppc/spapr_numa.c)
- [hw/ppc/spapr_nvdimm.c](hw/ppc/spapr_nvdimm.c)
- [hw/ppc/spapr_ovec.c](hw/ppc/spapr_ovec.c)
- [hw/ppc/spapr_pci.c](hw/ppc/spapr_pci.c)
- [hw/ppc/spapr_pci_vfio.c](hw/ppc/spapr_pci_vfio.c)
- [hw/ppc/spapr_rtas.c](hw/ppc/spapr_rtas.c)
- [hw/ppc/spapr_vio.c](hw/ppc/spapr_vio.c)
- [hw/ppc/trace-events](hw/ppc/trace-events)
- [hw/remote/iommu.c](hw/remote/iommu.c)
- [hw/s390x/s390-stattrib.c](hw/s390x/s390-stattrib.c)
- [hw/scsi/meson.build](hw/scsi/meson.build)
- [hw/scsi/virtio-scsi-dataplane.c](hw/scsi/virtio-scsi-dataplane.c)
- [hw/scsi/virtio-scsi.c](hw/scsi/virtio-scsi.c)
- [hw/virtio/virtio-balloon.c](hw/virtio/virtio-balloon.c)
- [hw/virtio/virtio-blk-pci.c](hw/virtio/virtio-blk-pci.c)
- [hw/virtio/virtio-bus.c](hw/virtio/virtio-bus.c)
- [hw/virtio/virtio-mmio.c](hw/virtio/virtio-mmio.c)
- [hw/virtio/virtio.c](hw/virtio/virtio.c)
- [include/block/block-global-state.h](include/block/block-global-state.h)
- [include/block/block-io.h](include/block/block-io.h)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int-common.h](include/block/block_int-common.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
- [include/block/qapi.h](include/block/qapi.h)
- [include/exec/breakpoint.h](include/exec/breakpoint.h)
- [include/exec/cpu-all.h](include/exec/cpu-all.h)
- [include/exec/cpu-common.h](include/exec/cpu-common.h)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cpu_ldst.h](include/exec/cpu_ldst.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/exec-all.h](include/exec/exec-all.h)
- [include/exec/memory-internal.h](include/exec/memory-internal.h)
- [include/exec/memory.h](include/exec/memory.h)
- [include/exec/ram_addr.h](include/exec/ram_addr.h)
- [include/exec/translate-all.h](include/exec/translate-all.h)
- [include/exec/translator.h](include/exec/translator.h)
- [include/hw/arm/armv7m.h](include/hw/arm/armv7m.h)
- [include/hw/core/tcg-cpu-ops.h](include/hw/core/tcg-cpu-ops.h)
- [include/hw/intc/armv7m_nvic.h](include/hw/intc/armv7m_nvic.h)
- [include/hw/misc/armv7m_ras.h](include/hw/misc/armv7m_ras.h)
- [include/hw/pci-host/spapr.h](include/hw/pci-host/spapr.h)
- [include/hw/ppc/spapr.h](include/hw/ppc/spapr.h)
- [include/hw/ppc/spapr_cpu_core.h](include/hw/ppc/spapr_cpu_core.h)
- [include/hw/ppc/spapr_drc.h](include/hw/ppc/spapr_drc.h)
- [include/hw/ppc/spapr_numa.h](include/hw/ppc/spapr_numa.h)
- [include/hw/ppc/spapr_nvdimm.h](include/hw/ppc/spapr_nvdimm.h)
- [include/hw/ppc/spapr_ovec.h](include/hw/ppc/spapr_ovec.h)
- [include/hw/ppc/spapr_vio.h](include/hw/ppc/spapr_vio.h)
- [include/hw/remote/iommu.h](include/hw/remote/iommu.h)
- [include/hw/virtio/virtio-balloon.h](include/hw/virtio/virtio-balloon.h)
- [include/hw/virtio/virtio-blk.h](include/hw/virtio/virtio-blk.h)
- [include/hw/virtio/virtio-bus.h](include/hw/virtio/virtio-bus.h)
- [include/hw/virtio/virtio-mmio.h](include/hw/virtio/virtio-mmio.h)
- [include/hw/virtio/virtio-net.h](include/hw/virtio/virtio-net.h)
- [include/hw/virtio/virtio-scsi.h](include/hw/virtio/virtio-scsi.h)
- [include/hw/virtio/virtio-serial.h](include/hw/virtio/virtio-serial.h)
- [include/hw/virtio/virtio.h](include/hw/virtio/virtio.h)
- [include/migration/client-options.h](include/migration/client-options.h)
- [include/migration/misc.h](include/migration/misc.h)
- [include/migration/qemu-file-types.h](include/migration/qemu-file-types.h)
- [include/migration/register.h](include/migration/register.h)
- [include/migration/vmstate.h](include/migration/vmstate.h)
- [include/qemu/help-texts.h](include/qemu/help-texts.h)
- [include/qemu/job.h](include/qemu/job.h)
- [include/qemu/log.h](include/qemu/log.h)
- [include/qemu/mprotect.h](include/qemu/mprotect.h)
- [include/sysemu/block-backend-io.h](include/sysemu/block-backend-io.h)
- [include/sysemu/block-backend.h](include/sysemu/block-backend.h)
- [include/sysemu/dirtylimit.h](include/sysemu/dirtylimit.h)
- [include/sysemu/dma.h](include/sysemu/dma.h)
- [include/sysemu/sysemu.h](include/sysemu/sysemu.h)
- [include/tcg/tcg-ldst.h](include/tcg/tcg-ldst.h)
- [include/tcg/tcg-op-common.h](include/tcg/tcg-op-common.h)
- [include/tcg/tcg-op.h](include/tcg/tcg-op.h)
- [include/tcg/tcg-opc.h](include/tcg/tcg-opc.h)
- [include/tcg/tcg-temp-internal.h](include/tcg/tcg-temp-internal.h)
- [include/tcg/tcg.h](include/tcg/tcg.h)
- [include/user/abitypes.h](include/user/abitypes.h)
- [include/user/thunk.h](include/user/thunk.h)
- [job.c](job.c)
- [linux-user/elfload.c](linux-user/elfload.c)
- [linux-user/ioctls.h](linux-user/ioctls.h)
- [linux-user/linux_loop.h](linux-user/linux_loop.h)
- [linux-user/main.c](linux-user/main.c)
- [linux-user/mmap.c](linux-user/mmap.c)
- [linux-user/qemu.h](linux-user/qemu.h)
- [linux-user/signal-common.h](linux-user/signal-common.h)
- [linux-user/signal.c](linux-user/signal.c)
- [linux-user/strace.c](linux-user/strace.c)
- [linux-user/strace.list](linux-user/strace.list)
- [linux-user/syscall.c](linux-user/syscall.c)
- [linux-user/syscall_defs.h](linux-user/syscall_defs.h)
- [linux-user/syscall_types.h](linux-user/syscall_types.h)
- [linux-user/thunk.c](linux-user/thunk.c)
- [linux-user/trace-events](linux-user/trace-events)
- [linux-user/uaccess.c](linux-user/uaccess.c)
- [linux-user/user-mmap.h](linux-user/user-mmap.h)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [migration/block-dirty-bitmap.c](migration/block-dirty-bitmap.c)
- [migration/migration-hmp-cmds.c](migration/migration-hmp-cmds.c)
- [migration/migration-stats.c](migration/migration-stats.c)
- [migration/migration-stats.h](migration/migration-stats.h)
- [migration/migration.c](migration/migration.c)
- [migration/migration.h](migration/migration.h)
- [migration/options.c](migration/options.c)
- [migration/options.h](migration/options.h)
- [migration/postcopy-ram.c](migration/postcopy-ram.c)
- [migration/postcopy-ram.h](migration/postcopy-ram.h)
- [migration/qemu-file.c](migration/qemu-file.c)
- [migration/qemu-file.h](migration/qemu-file.h)
- [migration/ram.c](migration/ram.c)
- [migration/ram.h](migration/ram.h)
- [migration/rdma.c](migration/rdma.c)
- [migration/rdma.h](migration/rdma.h)
- [migration/savevm.c](migration/savevm.c)
- [migration/savevm.h](migration/savevm.h)
- [migration/trace-events](migration/trace-events)
- [migration/vmstate.c](migration/vmstate.c)
- [migration/yank_functions.c](migration/yank_functions.c)
- [migration/yank_functions.h](migration/yank_functions.h)
- [net/clients.h](net/clients.h)
- [net/meson.build](net/meson.build)
- [qapi/block-core.json](qapi/block-core.json)
- [qapi/introspect.json](qapi/introspect.json)
- [qapi/migration.json](qapi/migration.json)
- [qapi/rocker.json](qapi/rocker.json)
- [qapi/trace.json](qapi/trace.json)
- [qemu-options.hx](qemu-options.hx)
- [qom/qom-qobject.c](qom/qom-qobject.c)
- [replay/replay-input.c](replay/replay-input.c)
- [scripts/meson-buildoptions.py](scripts/meson-buildoptions.py)
- [scripts/meson-buildoptions.sh](scripts/meson-buildoptions.sh)
- [scripts/modinfo-collect.py](scripts/modinfo-collect.py)
- [scripts/modinfo-generate.py](scripts/modinfo-generate.py)
- [scripts/probe-gdb-support.py](scripts/probe-gdb-support.py)
- [scripts/qapi/commands.py](scripts/qapi/commands.py)
- [scripts/qapi/common.py](scripts/qapi/common.py)
- [scripts/qapi/events.py](scripts/qapi/events.py)
- [scripts/qapi/expr.py](scripts/qapi/expr.py)
- [scripts/qapi/gen.py](scripts/qapi/gen.py)
- [scripts/qapi/introspect.py](scripts/qapi/introspect.py)
- [scripts/qapi/parser.py](scripts/qapi/parser.py)
- [scripts/qapi/pylintrc](scripts/qapi/pylintrc)
- [scripts/qapi/schema.py](scripts/qapi/schema.py)
- [scripts/qapi/source.py](scripts/qapi/source.py)
- [scripts/qapi/types.py](scripts/qapi/types.py)
- [scripts/qapi/visit.py](scripts/qapi/visit.py)
- [system/dirtylimit.c](system/dirtylimit.c)
- [system/globals.c](system/globals.c)
- [system/vl.c](system/vl.c)
- [target/arm/cpregs.h](target/arm/cpregs.h)
- [target/arm/cpu-features.h](target/arm/cpu-features.h)
- [target/arm/cpu-param.h](target/arm/cpu-param.h)
- [target/arm/cpu.c](target/arm/cpu.c)
- [target/arm/cpu.h](target/arm/cpu.h)
- [target/arm/cpu64.c](target/arm/cpu64.c)
- [target/arm/debug_helper.c](target/arm/debug_helper.c)
- [target/arm/helper.c](target/arm/helper.c)
- [target/arm/helper.h](target/arm/helper.h)
- [target/arm/internals.h](target/arm/internals.h)
- [target/arm/kvm-consts.h](target/arm/kvm-consts.h)
- [target/arm/kvm.c](target/arm/kvm.c)
- [target/arm/kvm_arm.h](target/arm/kvm_arm.h)
- [target/arm/machine.c](target/arm/machine.c)
- [target/arm/meson.build](target/arm/meson.build)
- [target/arm/ptw.c](target/arm/ptw.c)
- [target/arm/syndrome.h](target/arm/syndrome.h)
- [target/arm/tcg/cpu-v7m.c](target/arm/tcg/cpu-v7m.c)
- [target/arm/tcg/cpu32.c](target/arm/tcg/cpu32.c)
- [target/arm/tcg/cpu64.c](target/arm/tcg/cpu64.c)
- [target/arm/tcg/meson.build](target/arm/tcg/meson.build)
- [target/arm/tcg/pauth_helper.c](target/arm/tcg/pauth_helper.c)
- [target/arm/trace-events](target/arm/trace-events)
- [target/arm/vfp_helper.c](target/arm/vfp_helper.c)
- [target/mips/tcg/fpu_helper.c](target/mips/tcg/fpu_helper.c)
- [target/mips/tcg/sysemu/lcsr_helper.c](target/mips/tcg/sysemu/lcsr_helper.c)
- [target/ppc/kvm.c](target/ppc/kvm.c)
- [target/ppc/kvm_ppc.h](target/ppc/kvm_ppc.h)
- [target/riscv/bitmanip_helper.c](target/riscv/bitmanip_helper.c)
- [target/riscv/cpu-qom.h](target/riscv/cpu-qom.h)
- [target/riscv/cpu.c](target/riscv/cpu.c)
- [target/riscv/cpu.h](target/riscv/cpu.h)
- [target/riscv/cpu_bits.h](target/riscv/cpu_bits.h)
- [target/riscv/cpu_cfg.h](target/riscv/cpu_cfg.h)
- [target/riscv/cpu_helper.c](target/riscv/cpu_helper.c)
- [target/riscv/cpu_vendorid.h](target/riscv/cpu_vendorid.h)
- [target/riscv/csr.c](target/riscv/csr.c)
- [target/riscv/debug.c](target/riscv/debug.c)
- [target/riscv/debug.h](target/riscv/debug.h)
- [target/riscv/fpu_helper.c](target/riscv/fpu_helper.c)
- [target/riscv/gdbstub.c](target/riscv/gdbstub.c)
- [target/riscv/helper.h](target/riscv/helper.h)
- [target/riscv/insn32.decode](target/riscv/insn32.decode)
- [target/riscv/insn_trans/trans_privileged.c.inc](target/riscv/insn_trans/trans_privileged.c.inc)
- [target/riscv/insn_trans/trans_rva.c.inc](target/riscv/insn_trans/trans_rva.c.inc)
- [target/riscv/insn_trans/trans_rvb.c.inc](target/riscv/insn_trans/trans_rvb.c.inc)
- [target/riscv/insn_trans/trans_rvbf16.c.inc](target/riscv/insn_trans/trans_rvbf16.c.inc)
- [target/riscv/insn_trans/trans_rvd.c.inc](target/riscv/insn_trans/trans_rvd.c.inc)
- [target/riscv/insn_trans/trans_rvf.c.inc](target/riscv/insn_trans/trans_rvf.c.inc)
- [target/riscv/insn_trans/trans_rvh.c.inc](target/riscv/insn_trans/trans_rvh.c.inc)
- [target/riscv/insn_trans/trans_rvi.c.inc](target/riscv/insn_trans/trans_rvi.c.inc)
- [target/riscv/insn_trans/trans_rvm.c.inc](target/riscv/insn_trans/trans_rvm.c.inc)
- [target/riscv/insn_trans/trans_rvv.c.inc](target/riscv/insn_trans/trans_rvv.c.inc)
- [target/riscv/insn_trans/trans_rvvk.c.inc](target/riscv/insn_trans/trans_rvvk.c.inc)
- [target/riscv/insn_trans/trans_rvzacas.c.inc](target/riscv/insn_trans/trans_rvzacas.c.inc)
- [target/riscv/insn_trans/trans_rvzfh.c.inc](target/riscv/insn_trans/trans_rvzfh.c.inc)
- [target/riscv/insn_trans/trans_svinval.c.inc](target/riscv/insn_trans/trans_svinval.c.inc)
- [target/riscv/insn_trans/trans_xthead.c.inc](target/riscv/insn_trans/trans_xthead.c.inc)
- [target/riscv/internals.h](target/riscv/internals.h)
- [target/riscv/kvm/kvm-cpu.c](target/riscv/kvm/kvm-cpu.c)
- [target/riscv/kvm/kvm_riscv.h](target/riscv/kvm/kvm_riscv.h)
- [target/riscv/kvm/meson.build](target/riscv/kvm/meson.build)
- [target/riscv/machine.c](target/riscv/machine.c)
- [target/riscv/op_helper.c](target/riscv/op_helper.c)
- [target/riscv/pmp.c](target/riscv/pmp.c)
- [target/riscv/pmp.h](target/riscv/pmp.h)
- [target/riscv/pmu.c](target/riscv/pmu.c)
- [target/riscv/pmu.h](target/riscv/pmu.h)
- [target/riscv/tcg/tcg-cpu.c](target/riscv/tcg/tcg-cpu.c)
- [target/riscv/tcg/tcg-cpu.h](target/riscv/tcg/tcg-cpu.h)
- [target/riscv/trace-events](target/riscv/trace-events)
- [target/riscv/translate.c](target/riscv/translate.c)
- [target/riscv/vcrypto_helper.c](target/riscv/vcrypto_helper.c)
- [target/riscv/vector_helper.c](target/riscv/vector_helper.c)
- [target/riscv/vector_internals.c](target/riscv/vector_internals.c)
- [target/riscv/vector_internals.h](target/riscv/vector_internals.h)
- [target/riscv/xthead.decode](target/riscv/xthead.decode)
- [tcg/optimize.c](tcg/optimize.c)
- [tcg/region.c](tcg/region.c)
- [tcg/tcg-internal.h](tcg/tcg-internal.h)
- [tcg/tcg-op-ldst.c](tcg/tcg-op-ldst.c)
- [tcg/tcg-op.c](tcg/tcg-op.c)
- [tcg/tcg.c](tcg/tcg.c)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/include/meson.build](tests/include/meson.build)
- [tests/meson.build](tests/meson.build)
- [tests/qapi-schema/doc-good.json](tests/qapi-schema/doc-good.json)
- [tests/qapi-schema/doc-good.out](tests/qapi-schema/doc-good.out)
- [tests/qapi-schema/doc-good.txt](tests/qapi-schema/doc-good.txt)
- [tests/qapi-schema/qapi-schema-test.json](tests/qapi-schema/qapi-schema-test.json)
- [tests/qapi-schema/qapi-schema-test.out](tests/qapi-schema/qapi-schema-test.out)
- [tests/qapi-schema/test-qapi.py](tests/qapi-schema/test-qapi.py)
- [tests/qtest/qmp-cmd-test.c](tests/qtest/qmp-cmd-test.c)
- [tests/unit/test-bdrv-drain.c](tests/unit/test-bdrv-drain.c)
- [tests/unit/test-bdrv-graph-mod.c](tests/unit/test-bdrv-graph-mod.c)
- [tests/unit/test-block-iothread.c](tests/unit/test-block-iothread.c)
- [tests/unit/test-logging.c](tests/unit/test-logging.c)
- [trace-events](trace-events)
- [ui/meson.build](ui/meson.build)
- [util/log.c](util/log.c)

</details>



This page provides a technical glossary of terms, abbreviations, and domain-specific concepts used within the QEMU and Espressif-QEMU codebase. It serves as a bridge between high-level architectural descriptions and the concrete implementation details found in the source files.

## Core QEMU Infrastructure

### QOM (QEMU Object Model)
The framework for managing devices and objects. It provides features like single inheritance, interfaces, and dynamic typing.
*   **`TypeInfo`**: The static description of a class, including its name, parent, and instance/class size. Defined in [include/qom/object.h]().
*   **`ObjectClass`**: The runtime class structure.
*   **`Object`**: The base instance structure for all QOM objects.
*   **`DeviceState`**: The base class for all "qdev" hardware devices. Defined in [include/hw/qdev-core.h]().

### TCG (Tiny Code Generator)
QEMU's Just-In-Time (JIT) compiler that translates guest instructions into host-native code.
*   **`TranslationBlock` (TB)**: A unit of translated code, typically ending at a branch. Defined in [include/exec/translation-block.h]().
*   **`translator_loop`**: The main loop that drives the translation of guest code into `TCGOp` IR. Located in [accel/tcg/translator.c]().
*   **`TCGOp`**: The intermediate representation (IR) used by TCG.

### SoftMMU
The software implementation of a Memory Management Unit.
*   **`CPUTLB`**: The software TLB used for fast-path address translation. Defined in [include/hw/core/cpu.h]().
*   **`MemoryRegion`**: Defines a range of guest memory (RAM, ROM, or MMIO). Defined in [include/exec/memory.h]().
*   **`AddressSpace`**: A collection of `MemoryRegion`s forming a coherent view of memory for a CPU or DMA-capable device.

## Espressif-Specific Terms

### Xtensa LX6/LX7
The CPU architectures used in ESP32 and ESP32-S3 SoCs.
*   **`CPUXtensaState`**: The structure holding the architectural state of an Xtensa CPU. Defined in [target/xtensa/cpu.h]().
*   **TIE (Tensilica Instruction Extension)**: Custom instructions defined by Espressif. Implemented for S3 in [target/xtensa/translate_tie_esp32s3.c]().

### EspRISCV
The customized RISC-V implementation used in ESP32-C3.
*   **`EspRISCVCPU`**: A specialized CPU type that extends the standard RISC-V model with Espressif-specific interrupt and cycle counting behavior. Defined in [target/riscv/esp_cpu.c]().

### Interrupt Matrix
A hardware block in ESP SoCs that allows routing any peripheral interrupt source to any CPU interrupt line.
*   **`esp32c3_intmatrix`**: Implementation for C3 in [hw/intc/esp32c3_intmatrix.c]().

## Block and Storage Layer

### BDS (BlockDriverState)
The core structure representing a node in the block graph. It handles a single layer of a disk image (e.g., a qcow2 file or a raw protocol).
*   **Source**: [include/block/block_int.h]().

### BlockBackend (BB)
The interface between a device emulation (like `virtio-blk`) and the block layer graph.
*   **Source**: [block/block-backend.c]().

### Coroutines
Cooperatively scheduled threads used extensively in the block layer to handle asynchronous I/O without blocking the main loop.
*   **`qemu_coroutine_create`**: Creates a new coroutine. Defined in [util/qemu-coroutine.c]().

## Migration and VM State

### VMState
A declarative framework for describing a device's state for serialization during migration or snapshots.
*   **`VMStateDescription`**: The metadata structure defining fields to be saved. Defined in [include/migration/vmstate.h]().

### Multifd
A feature that allows using multiple TCP channels in parallel to increase migration throughput.
*   **Implementation**: [migration/multifd.c]().

## System Mapping: Natural Language to Code Entities

The following diagrams map conceptual domains to the specific C structures and functions that implement them.

### Memory Access Path
This diagram illustrates the flow from a Guest instruction to the physical memory backing in the host.

```mermaid
graph TD
    subgraph "Guest Space"
        G_INSTR["Guest Instruction (e.g., L32I)"]
    end

    subgraph "TCG Engine"
        G_INSTR --> T_LOOP["translator_loop()"]
        T_LOOP --> TCG_OP["TCGOp IR"]
        TCG_OP --> TCG_HELPER["helper_le_ldl_mmu()"]
    end

    subgraph "SoftMMU Logic"
        TCG_HELPER --> TLB_LOOKUP["CPUTLB lookup"]
        TLB_LOOKUP -- "Cache Miss" --> T_WALK["mmu_translate()"]
        TLB_LOOKUP -- "Cache Hit" --> PHYS_ADDR["MemoryRegion access"]
    end

    subgraph "Memory Model"
        PHYS_ADDR --> MR["MemoryRegion (TYPE_MEMORY_REGION)"]
        MR --> AS["AddressSpace (AddressSpaceDispatch)"]
        AS --> FLAT["FlatView"]
    end
```
**Sources:** [accel/tcg/translator.c:75-150](), [accel/tcg/cputlb.c:1200-1350](), [include/exec/memory.h:200-400]().

### Block I/O Pipeline
This diagram maps the high-level "Disk Write" concept to the internal QEMU block graph entities.

```mermaid
graph LR
    subgraph "Device Emulation"
        DEV["virtio-blk / esp32_spi_flash"]
    end

    subgraph "Interface Layer"
        DEV --> BB["BlockBackend (blk_aio_pwritev)"]
    end

    subgraph "Block Graph"
        BB --> BDS_FORMAT["BDS Format Node (qcow2_co_pwritev)"]
        BDS_FORMAT --> BDS_PROTO["BDS Protocol Node (raw_co_pwritev)"]
    end

    subgraph "Host OS"
        BDS_PROTO --> OS_WRITE["pwritev() / libaio"]
    end
```
**Sources:** [block/block-backend.c:1100-1250](), [block.c:72-100](), [block/file-posix.c:2000-2100]().

## Common Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **BQL** | Big QEMU Lock | The global mutex protecting the internal state of the emulator. | [system/cpus.c]() |
| **HMP** | Human Monitor Protocol | The text-based command line interface for controlling QEMU. | [monitor/hmp.c]() |
| **QMP** | QEMU Machine Protocol | The JSON-based RPC interface for controlling QEMU. | [monitor/qmp.c]() |
| **FDT** | Flattened Device Tree | A data structure describing hardware passed to the guest kernel. | [hw/core/loader.c]() |
| **PMP** | Physical Memory Protection | RISC-V hardware feature for memory isolation (used in C3). | [target/riscv/pmp.c]() |
| **CSR** | Control and Status Register | Architecture-specific registers in RISC-V and Xtensa. | [target/riscv/csr.c]() |
| **TIE** | Tensilica Instruction Extension | Custom Xtensa instructions. | [target/xtensa/translate.c]() |

**Sources:** [monitor/qmp.c:1-50](), [target/riscv/pmp.c:1-40](), [target/xtensa/translate.c:1-100]().
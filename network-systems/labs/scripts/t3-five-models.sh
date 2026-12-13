#!/usr/bin/env bash
# E3.1 脚本化：五种 I/O 模型最小程序对照（阻塞/非阻塞/poll/信号驱动/POSIX aio）。
# 用法：bash t3-five-models.sh [模型号1..5]；不带参数则顺序运行全部。
set -euo pipefail
BIN=/tmp/t3-five-models
SRC=/tmp/t3-five-models.c

cat > "$SRC" <<'EOF'
/* 同一任务（读 32 字节）的五种写法：等待点各不相同。1=阻塞 2=非阻塞 3=poll 4=SIGIO 5=aio */
#include <aio.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static volatile sig_atomic_t got_sigio = 0;
static void on_sigio(int s) { (void)s; got_sigio = 1; }  /* 处理器只置 flag（异步信号安全纪律）*/

static void report(const char *model, const char *waitpt, char *buf, ssize_t n) {
    printf("[model %s] waiting in %-18s ... got %zd bytes\n", model, waitpt, n);
}

int main(int argc, char **argv) {
    int m = (argc > 1) ? atoi(argv[1]) : 1;
    int p[2]; pipe(p);
    pid_t pid = fork();
    if (pid == 0) {                       /* 子进程：0.3s 后写 32 字节，制造"未就绪窗口" */
        close(p[0]); usleep(300000);
        write(p[1], "0123456789abcdef0123456789abcdef", 32); close(p[1]); _exit(0);
    }
    close(p[1]);
    char buf[64]; ssize_t n = 0;

    if (m == 1) {                                      /* 1 阻塞：两阶段都在 read 里 */
        n = read(p[0], buf, sizeof buf);
        report("1 blocking ", "read()", buf, n);
    } else if (m == 2) {                               /* 2 非阻塞：阶段①轮询 EAGAIN */
        int fl = fcntl(p[0], F_GETFL); fcntl(p[0], F_SETFL, fl | O_NONBLOCK);
        int spins = 0;
        for (;;) {
            n = read(p[0], buf, sizeof buf);
            if (n >= 0) break;
            if (errno == EAGAIN) { spins++; usleep(20000); continue; }
            perror("read"); break;
        }
        printf("[model 2 nonblock ] polling EAGAIN x%-10d ... got %zd bytes\n", spins, n);
    } else if (m == 3) {                               /* 3 复用：等待点转移到 poll */
        struct pollfd pf = { .fd = p[0], .events = POLLIN };
        poll(&pf, 1, -1);
        n = read(p[0], buf, sizeof buf);
        report("3 poll     ", "poll()", buf, n);
    } else if (m == 4) {                               /* 4 信号驱动：SIGIO 通知就绪 */
        signal(SIGIO, on_sigio);
        fcntl(p[0], F_SETOWN, getpid());
        int fl = fcntl(p[0], F_GETFL); fcntl(p[0], F_SETFL, fl | O_ASYNC);
        while (!got_sigio) pause();                    /* 等信号；就绪≠已拷贝 */
        n = read(p[0], buf, sizeof buf);
        report("4 sigio    ", "pause()", buf, n);
    } else {                                            /* 5 异步 aio：完成=含内核→用户拷贝 */
        struct aiocb cb; memset(&cb, 0, sizeof cb);
        cb.aio_fildes = p[0]; cb.aio_buf = buf; cb.aio_nbytes = sizeof buf;
        if (aio_read(&cb) == -1) { perror("aio_read"); return 1; }
        const struct aiocb *list = &cb;
        aio_suspend(&list, 1, NULL);                   /* 等的是"完成"而非"就绪" */
        n = aio_return(&cb);
        report("5 aio      ", "aio_suspend()", buf, n);
    }
    close(p[0]); wait(NULL);
    return 0;
}
EOF

gcc -O2 -o "$BIN" "$SRC" -lrt
echo "compiled: $BIN"
if [ $# -eq 0 ]; then set -- 1 2 3 4 5; fi   # 无参→顺序运行全部（"${@:-1 2 3 4 5}" 会把整串当单个参数，atoi 取 1 只跑阻塞模型）
for i in "$@"; do "$BIN" "$i"; done
echo "=== strace 变体：strace -e trace=read,poll,pause,aio_suspend,sigaction $BIN 4 ==="
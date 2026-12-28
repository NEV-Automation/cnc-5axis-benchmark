// SPDX-License-Identifier: GPL-2.0-or-later
/* benchlog: two functions for the servo thread of a simulated LinuxCNC.
 *
 * benchlog.gate, first in the thread: under the virtual clock (fast=1) the thread does not sleep, so it must not
 *   outrun the program reader. While the motion queue is shorter than `fill` the cycle waits until the reader has
 *   handed over its next command. A reader that has nothing to say for `quiet_ms` of real time (end of the program,
 *   a line that waits for the machine to stop) is not waited for until it speaks again.
 * benchlog.record, last in the thread: writes the commanded joints, the running line and the queue length of every
 *   cycle.
 *
 * The planner, the interpreter and the rest of LinuxCNC run unchanged. */

#include "rtapi.h"
#include "rtapi_app.h"
#include "rtapi_string.h"
#include "hal.h"
#include "motion.h"
#include "motion_struct.h"

#include <fcntl.h>
#include <sched.h>
#include <time.h>
#include <unistd.h>

MODULE_LICENSE("GPL");

static char *file = "";
RTAPI_MP_STRING(file, "file for the cycles");
static int fast = 1;
RTAPI_MP_INT(fast, "1: virtual clock, 0: real time");
static int fill = 1200;
RTAPI_MP_INT(fill, "queue length the reader has to keep ahead");
static int quiet_ms = 1500;
RTAPI_MP_INT(quiet_ms, "real time after which a silent reader is not waited for");

static int from_depth = 0;
RTAPI_MP_INT(from_depth, "1: the planner keeps a queue of its own and reports its length in depth every cycle (scurvemod)");

#define JOINTS 5
#define COLUMNS (JOINTS + 2) /* joints, line, queue length */
#define ROWS 4096

static int comp_id, shmem_id, fd = -1;
static emcmot_struct_t *mot;
static double rows[ROWS][COLUMNS];
static int filled, started, silent;
static struct timespec spoke;

static double ms_since(const struct timespec *t)
{
    struct timespec now;
    clock_gettime(CLOCK_MONOTONIC, &now);
    return (now.tv_sec - t->tv_sec) * 1e3 + (now.tv_nsec - t->tv_nsec) * 1e-6;
}

/* status.depth is refreshed only when a move is added, so the live length is read from the planner's own queue */
static int queue_length(void) { return from_depth ? mot->internal.coord_tp.depth : mot->internal.coord_tp.queue._len; }

/* handed over and not taken yet */
static int command_waiting(void)
{
    return __atomic_load_n(&mot->command.commandNum, __ATOMIC_ACQUIRE) != mot->status.commandNumEcho;
}

static void gate(void *arg, long period)
{
    int spins = 0;
    (void)arg; (void)period;
    if (!fast) return;
    if (command_waiting()) {
        clock_gettime(CLOCK_MONOTONIC, &spoke);
        silent = 0;
        return;
    }
    if (queue_length() == 0) {
        /* nothing runs: no need to burn a processor */
        const struct timespec t = {0, 20000};
        nanosleep(&t, 0);
        return;
    }
    if (silent || mot->status.motion_state != EMCMOT_MOTION_COORD || queue_length() >= fill) return;
    while (!command_waiting()) {
        if (++spins > 200) sched_yield();
        if (ms_since(&spoke) > quiet_ms) { silent = 1; return; }
    }
    clock_gettime(CLOCK_MONOTONIC, &spoke);
}

static void flush_rows(void)
{
    const char *p = (const char *)rows;
    size_t left = (size_t)filled * sizeof(rows[0]);
    while (fd >= 0 && left > 0) {
        const ssize_t n = write(fd, p, left);
        if (n <= 0) { rtapi_print_msg(RTAPI_MSG_ERR, "benchlog: the trace cannot be written\n"); close(fd); fd = -1; break; }
        p += n;
        left -= (size_t)n;
    }
    filled = 0;
}

static void record(void *arg, long period)
{
    static int still;
    double *r;
    int k;
    (void)arg; (void)period;
    if (fd < 0) return;
    if (!started) {
        if (mot->status.motion_state != EMCMOT_MOTION_COORD || queue_length() == 0) return;
        started = 1;
    }
    /* standing with an empty queue: the end of the program, or not begun yet; kept out of the file after 50 cycles */
    still = queue_length() == 0 ? still + 1 : 0;
    if (still > 50) { if (still == 51) flush_rows(); return; }
    r = rows[filled];
    for (k = 0; k < JOINTS; k++) r[k] = mot->status.joint_status[k].pos_cmd;
    r[JOINTS] = mot->status.id;
    r[JOINTS + 1] = queue_length();
    if (++filled == ROWS) flush_rows();
}

int rtapi_app_main(void)
{
    int key = DEFAULT_SHMEM_KEY;
    comp_id = hal_init("benchlog");
    if (comp_id < 0) return comp_id;
    shmem_id = rtapi_shmem_new(key, comp_id, sizeof(emcmot_struct_t));
    if (shmem_id < 0 || rtapi_shmem_getptr(shmem_id, (void **)&mot) != 0 || !mot) {
        rtapi_print_msg(RTAPI_MSG_ERR, "benchlog: the motion memory is not there, load motmod first\n");
        hal_exit(comp_id);
        return -1;
    }
    clock_gettime(CLOCK_MONOTONIC, &spoke);
    fd = open(file, O_CREAT | O_TRUNC | O_WRONLY, 0644);
    if (fd < 0) {
        rtapi_print_msg(RTAPI_MSG_ERR, "benchlog: cannot open %s\n", file);
        hal_exit(comp_id);
        return -1;
    }
    if (hal_export_funct("benchlog.gate", gate, 0, 0, comp_id) || hal_export_funct("benchlog.record", record, 0, 0, comp_id)) {
        hal_exit(comp_id);
        return -1;
    }
    hal_ready(comp_id);
    return 0;
}

void rtapi_app_exit(void)
{
    flush_rows();
    if (fd >= 0) close(fd);
    rtapi_shmem_delete(shmem_id, comp_id);
    hal_exit(comp_id);
}

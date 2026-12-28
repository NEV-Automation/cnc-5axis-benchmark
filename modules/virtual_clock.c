// SPDX-License-Identifier: GPL-2.0-or-later
/* virtual_clock: preloaded into LinuxCNC. The servo thread sleeps until its next period with an absolute
 * clock_nanosleep; here that sleep returns at once, and time is what the cycles count. Only rtapi_app is touched. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <string.h>
#include <time.h>

int clock_nanosleep(clockid_t clock, int flags, const struct timespec *t, struct timespec *left)
{
    static int (*real)(clockid_t, int, const struct timespec *, struct timespec *);
    static int servo = -1;
    if (servo < 0) servo = strcmp(program_invocation_short_name, "rtapi_app") == 0;
    if (servo && (flags & TIMER_ABSTIME)) return 0;
    if (!real) real = (int (*)(clockid_t, int, const struct timespec *, struct timespec *))dlsym(RTLD_NEXT, "clock_nanosleep");
    return real(clock, flags, t, left);
}

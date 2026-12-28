// SPDX-License-Identifier: GPL-2.0-or-later
/* follow: compares a trace with the programmed path, for measure.py. */
#include <math.h>

#define DEG (3.14159265358979323846 / 180.0)

static double to_chord(const double *p, const double *a, const double *b, double *t)
{
    double d[3], w[3], dd = 0.0, dw = 0.0, r = 0.0;
    int k;
    for (k = 0; k < 3; k++) { d[k] = b[k] - a[k]; w[k] = p[k] - a[k]; dd += d[k] * d[k]; dw += d[k] * w[k]; }
    *t = dd > 0.0 ? fmin(1.0, fmax(0.0, dw / dd)) : 0.0;
    for (k = 0; k < 3; k++) { const double e = w[k] - *t * d[k]; r += e * e; }
    return sqrt(r);
}

/* For every sample the point of the path it stands for, within [s - back, s + ahead] of the last one, and how far off it is.
 * Nearness alone does not tell a pass from its return a few microns beside it, so a chord run against the direction of
 * travel costs AGAINST mm and one ahead of or behind the distance covered SKIP mm per mm.
 * chord: m rows of start xyz, end xyz; s0: arc length at the start of each chord, m + 1 values. */
#define AGAINST 0.2
#define SKIP 0.02
#define BESIDE 0.5
void follow(long n, const double *tip, long m, const double *chord, const double *s0, double s_start, double back,
            double ahead, double *dist, double *s, long *which)
{
    double now = s_start, u[3] = {0.0, 0.0, 0.0}, step = 0.0;
    long lo = 0, i, j;
    int k;
    for (i = 0; i < n; i++) {
        const double *p = tip + 3 * i;
        double best = 1e300, best_d = 1e300, best_s = now;
        long best_j = lo;
        if (i > 0) {
            double w[3], l = 0.0;
            for (k = 0; k < 3; k++) { w[k] = p[k] - p[k - 3]; l += w[k] * w[k]; }
            step = sqrt(l);
            for (k = 0; k < 3; k++) u[k] = step > 1e-6 ? w[k] / step : 0.0;
        }
        while (lo < m - 1 && s0[lo + 1] < now - back) lo++;
        for (j = lo; j < m && s0[j] <= now + ahead; j++) {
            const double *a = chord + 6 * j, len = s0[j + 1] - s0[j];
            double t, along = 0.0;
            const double d = to_chord(p, a, a + 3, &t);
            const double at = s0[j] + t * len;
            double cost = d + SKIP * fabs(at - now - step);
            for (k = 0; k < 3; k++) along += u[k] * (a[3 + k] - a[k]);
            if (len > 0.0 && step > 1e-6) cost += AGAINST * 0.5 * (1.0 - along / len);
            if (cost < best - 1e-12) { best = cost; best_s = at; best_j = j; }
        }
        now = best_s;
        for (j = best_j; j > lo && s0[j] > now - BESIDE; j--) ;
        for (; j < m && s0[j] <= now + BESIDE; j++) {
            double t;
            best_d = fmin(best_d, to_chord(p, chord + 6 * j, chord + 6 * j + 3, &t));
        }
        dist[i] = best_d; s[i] = now; which[i] = best_j;
    }
}

/* For every programmed point its distance to the trace, searched among the samples whose s lies within reach. */
void points(long k, const double *point, const double *point_s, long n, const double *tip, const double *s, double reach,
            double *dist)
{
    long lo = 0, q, i;
    for (q = 0; q < k; q++) {
        double best = 1e300;
        while (lo < n - 2 && s[lo + 1] < point_s[q] - reach) lo++;
        while (lo > 0 && s[lo] > point_s[q] - reach) lo--;
        for (i = lo; i < n - 1 && s[i] <= point_s[q] + reach; i++) {
            double t;
            best = fmin(best, to_chord(point + 3 * q, tip + 3 * i, tip + 3 * i + 3, &t));
        }
        dist[q] = best;
    }
}

static double apart2(const double *axis, const double *bc, double t)
{
    const double b = (bc[0] + t * (bc[2] - bc[0])) * DEG, c = (bc[1] + t * (bc[3] - bc[1])) * DEG;
    const double sb = sin(b), cb = cos(b), sc = sin(c), cc = cos(c);
    const double vx = sqrt(0.5) * sb, vy = -0.5 * (1.0 - cb);
    const double p[3] = {cc * vx + sc * vy, -sc * vx + cc * vy, 0.5 * (1.0 + cb)};
    double r = 0.0;
    int i;
    for (i = 0; i < 3; i++) r += (axis[i] - p[i]) * (axis[i] - p[i]);
    return r;
}

static double degrees(double chord2) { return 2.0 * asin(fmin(1.0, 0.5 * sqrt(chord2))) / DEG; }

/* Tool direction of every sample against the programmed one, B and C linear in each chord: `at` at the nearest point
 * of the path, `near` the smallest within `reach` mm along the path (a shift along the path is not a tilt).
 * Chords that only turn the tool have no length and are searched whole. Both in degrees. */
void direction(long n, const double *axis, const double *s, const long *which, const double *bc, const double *s0, long m,
               double reach, double *at, double *near)
{
    long i, j;
    for (i = 0; i < n; i++) {
        const double *k = axis + 3 * i;
        const long w = which[i];
        const double len = s0[w + 1] - s0[w];
        double best = apart2(k, bc + 4 * w, len > 0.0 ? (s[i] - s0[w]) / len : 0.0);
        long lo = w, hi = w;
        at[i] = degrees(best);
        while (lo > 0 && s0[lo] >= s[i] - reach) lo--;
        while (hi < m - 1 && s0[hi + 1] <= s[i] + reach) hi++;
        for (j = lo; j <= hi; j++) {
            const double l = s0[j + 1] - s0[j];
            double a = l > 0.0 ? fmax(0.0, (s[i] - reach - s0[j]) / l) : 0.0;
            double b = l > 0.0 ? fmin(1.0, (s[i] + reach - s0[j]) / l) : 1.0;
            int it;
            /* one smooth minimum per chord: ternary search */
            for (it = 0; it < 18; it++) {
                const double u = a + (b - a) / 3.0, v = b - (b - a) / 3.0;
                if (apart2(k, bc + 4 * j, u) < apart2(k, bc + 4 * j, v)) b = v; else a = u;
            }
            best = fmin(best, apart2(k, bc + 4 * j, 0.5 * (a + b)));
        }
        near[i] = degrees(best);
    }
}

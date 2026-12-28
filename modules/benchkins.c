// SPDX-License-Identifier: GPL-2.0-or-later
/* benchkins: the kinematics of the benchmark machine for LinuxCNC.
 *
 * Joints X Y Z B C. The spindle never turns; both rotaries carry the work: B turns about (0, -sin 45, cos 45)
 * and C sits on it. With R = Rz(-C) * Rw(-B) and the tool length L:
 *     tool axis in the work = R * z
 *     tip in the work       = R * (X, Y, Z) - L * tool axis
 *     (X, Y, Z)             = transpose(R) * tip + (0, 0, L)
 * World pose: tip X Y Z in the work, B and C in degrees, always with tool center point control. */

#include "rtapi.h"
#include "rtapi_app.h"
#include "rtapi_math.h"
#include "rtapi_string.h"
#include "hal.h"
#include <kins_module.h>
#include <kins_rt.h>

#define DEG (3.14159265358979323846 / 180.0)
#define TILT 45.0
#define TOOL_LENGTH 100.0

/* r = Rz(-c) * Rw(-b) and its derivatives per degree of b and of c */
static void table(double b_deg, double c_deg, double r[3][3], double rb[3][3], double rc[3][3])
{
    const double wy = -sin(TILT * DEG), wz = cos(TILT * DEG);
    const double b = -b_deg * DEG, sb = sin(b), cb = cos(b), vb = 1.0 - cb;
    const double sc = sin(c_deg * DEG), cc = cos(c_deg * DEG);
    /* Rodrigues for w = (0, wy, wz) */
    const double t[3][3] = {{cb, -wz * sb, wy * sb},
                            {wz * sb, cb + wy * wy * vb, wy * wz * vb},
                            {-wy * sb, wy * wz * vb, cb + wz * wz * vb}};
    const double d[3][3] = {{-sb, -wz * cb, wy * cb},
                            {wz * cb, -sb + wy * wy * sb, wy * wz * sb},
                            {-wy * cb, wy * wz * sb, -sb + wz * wz * sb}};
    const double z[3][3] = {{cc, sc, 0.0}, {-sc, cc, 0.0}, {0.0, 0.0, 1.0}};
    const double e[3][3] = {{-sc, cc, 0.0}, {-cc, -sc, 0.0}, {0.0, 0.0, 0.0}};
    int i, j, k;
    for (i = 0; i < 3; i++)
        for (j = 0; j < 3; j++) {
            double s = 0.0, s_b = 0.0, s_c = 0.0;
            for (k = 0; k < 3; k++) {
                s += z[i][k] * t[k][j];
                s_b += z[i][k] * d[k][j];
                s_c += e[i][k] * t[k][j];
            }
            r[i][j] = s;
            if (rb) rb[i][j] = -s_b * DEG;
            if (rc) rc[i][j] = s_c * DEG;
        }
}

static const kins_param_desc params[] = {{"tool-length", KINS_PARAM_REAL, KINS_IN, 0, {.r = TOOL_LENGTH}}};

static int forward(const kins_params *p, kins_scratch *s, const double *j, EmcPose *pos,
                   const KINEMATICS_FORWARD_FLAGS *ff, KINEMATICS_INVERSE_FLAGS *iff)
{
    const double z = j[2] - (p->geometry[0] + p->tool.tran.z);
    double r[3][3];
    (void)s; (void)ff; (void)iff;
    table(j[3], j[4], r, 0, 0);
    pos->tran.x = r[0][0] * j[0] + r[0][1] * j[1] + r[0][2] * z;
    pos->tran.y = r[1][0] * j[0] + r[1][1] * j[1] + r[1][2] * z;
    pos->tran.z = r[2][0] * j[0] + r[2][1] * j[1] + r[2][2] * z + p->tool.tran.z;
    pos->a = 0.0; pos->b = j[3]; pos->c = j[4];
    pos->u = pos->v = pos->w = 0.0;
    return 0;
}

static int inverse(const kins_params *p, kins_scratch *s, const EmcPose *pos, double *j,
                   const KINEMATICS_INVERSE_FLAGS *iff, KINEMATICS_FORWARD_FLAGS *ff)
{
    const double l = p->geometry[0] + p->tool.tran.z;
    const double x = pos->tran.x, y = pos->tran.y, z = pos->tran.z - p->tool.tran.z;
    double r[3][3];
    (void)s; (void)ff; (void)iff;
    table(pos->b, pos->c, r, 0, 0);
    j[0] = r[0][0] * x + r[1][0] * y + r[2][0] * z;
    j[1] = r[0][1] * x + r[1][1] * y + r[2][1] * z;
    j[2] = r[0][2] * x + r[1][2] * y + r[2][2] * z + l;
    j[3] = pos->b;
    j[4] = pos->c;
    return 0;
}

static int jacobian(const kins_params *p, const double *j, const EmcPose *pos,
                    double jac[EMCMOT_MAX_JOINTS][EMCMOT_MAX_AXIS], const KINEMATICS_INVERSE_FLAGS *iff)
{
    const double t[3] = {pos->tran.x, pos->tran.y, pos->tran.z - p->tool.tran.z};
    double r[3][3], rb[3][3], rc[3][3];
    int i, k;
    (void)j; (void)iff;
    table(pos->b, pos->c, r, rb, rc);
    for (i = 0; i < EMCMOT_MAX_JOINTS; i++)
        for (k = 0; k < EMCMOT_MAX_AXIS; k++) jac[i][k] = 0.0;
    for (i = 0; i < 3; i++)
        for (k = 0; k < 3; k++) {
            jac[i][k] = r[k][i];
            jac[i][4] += rb[k][i] * t[k];
            jac[i][5] += rc[k][i] * t[k];
        }
    jac[3][4] = 1.0;
    jac[4][5] = 1.0;
    return 0;
}

static int work_frame(const kins_params *p, const double *j, PmRotationMatrix *m, const KINEMATICS_FORWARD_FLAGS *ff)
{
    double r[3][3];
    (void)p; (void)ff;
    table(j[3], j[4], r, 0, 0);
    m->x.x = r[0][0]; m->x.y = r[0][1]; m->x.z = r[0][2];
    m->y.x = r[1][0]; m->y.y = r[1][1]; m->y.z = r[1][2];
    m->z.x = r[2][0]; m->z.y = r[2][1]; m->z.z = r[2][2];
    return 0;
}

static int tool_frame(const kins_params *p, const double *j, PmRotationMatrix *m, const KINEMATICS_FORWARD_FLAGS *ff)
{
    (void)p; (void)j; (void)ff;
    m->x.x = 1; m->x.y = 0; m->x.z = 0;
    m->y.x = 0; m->y.y = 1; m->y.z = 0;
    m->z.x = 0; m->z.y = 0; m->z.z = 1;
    return 0;
}

static const kins_ops ops = {
    .forward = forward, .inverse = inverse, .work = work_frame, .tool = tool_frame, .jacobian = jacobian,
};

const kins_module_info kins_module = {
    .name = "benchkins", .halprefix = "benchkins",
    .params = params, .nparams = sizeof(params) / sizeof(params[0]),
    .required_coordinates = "XYZBC", .max_joints = 5, .allow_duplicates = 0,
    .ntypes = 1, .ops = {&ops},
};

int kinsDescribe(const char *coordinates, const char *sparm, kins_module_info *info)
{
    (void)coordinates; (void)sparm;
    return kinsSingleDescribe(&kins_module, info);
}
EXPORT_SYMBOL(kinsDescribe);

MODULE_LICENSE("GPL");
static int comp_id;
int rtapi_app_main(void)
{
    comp_id = hal_init("benchkins");
    if (comp_id < 0) return comp_id;
    if (kinsSingleInit(comp_id, &kins_module, "XYZBC", KINEMATICS_BOTH)) {
        hal_exit(comp_id);
        return -1;
    }
    hal_ready(comp_id);
    return 0;
}
void rtapi_app_exit(void) { hal_exit(comp_id); }

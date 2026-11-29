/* Host regression: cc -std=c11 test_action_braking.c -lm -o /tmp/test_action_braking */
#include <assert.h>
#include "../../components/chassis_control/action_braking.h"

static void check_parked_arrival(void)
{
    /* Encoder command and world-frame remaining XY at stationary samples in
     * actions 24, 30, 40 and 45 of the 2026-11-29 14:03 hardware run. */
    const float samples[][3] = {
        {-1.263189f, -0.005651f, -0.002347f},
        { 0.570444f,  0.006427f, -0.004136f},
        { 0.701530f, -0.010510f,  0.002113f},
        { 0.547954f,  0.012766f, -0.001375f}
    };
    for (unsigned i = 0; i < sizeof(samples)/sizeof(samples[0]); ++i) {
        int64_t since_us = 0;
        const float radius = action_parked_radius(samples[i][0], 0.0f, 0.0f);
        const float remaining = hypotf(samples[i][1], samples[i][2]);
        assert(!action_hold_position(false, remaining));
        for (int t_us = 1000000; t_us <= 1200000; t_us += 5000) {
            assert(action_parked_at_goal(remaining, radius, true, true, t_us, &since_us)
                   == (t_us == 1200000));
        }
    }
    assert(action_parked_radius(0.0f, -0.0385f, 0.0f) == 0.0f);
    assert(action_parked_radius(0.017f, 0.0f, 0.0f) == 0.0f);
    assert(action_parked_radius(0.0f, 0.0f, 1.0f) == 0.0f);
    assert(action_parked_radius(0.0f, 0.45f, -3.13f) == 0.0f);
    assert(action_parked_radius(0.0f, 0.0f, 0.0f) == 0.0f);
    assert(fabsf(action_parked_radius(0.0f, 0.045f, 0.0f) - 0.01125f) < 1e-6f);
    int64_t since_us = 0;
    assert(!action_parked_at_goal(0.013f, 0.014f, true, true, 5000, &since_us));
    assert(!action_parked_at_goal(0.015f, 0.014f, true, true, 200000, &since_us));
    assert(since_us == 0);
    assert(!action_parked_at_goal(0.013f, 0.014f, true, true, 205000, &since_us));
    assert(!action_parked_at_goal(0.013f, 0.014f, false, true, 400000, &since_us));
    assert(since_us == 0);
    assert(!action_parked_at_goal(0.013f, 0.014f, true, true, 405000, &since_us));
    assert(!action_parked_at_goal(0.013f, 0.014f, true, false, 805000, &since_us));
    assert(since_us == 805000);
    assert(!action_parked_at_goal(0.0f, 0.0f, true, true, 1010000, &since_us));
}

static void check_approach(float x_goal, float y_goal, float yaw_goal)
{
    const float dt = 0.005f, acceleration = 0.35f, speed = 0.28f;
    float x = 0.0f, y = 0.0f, yaw = 0.0f;
    float vx = 0.0f, vy = 0.0f, command_x = 0.0f, command_y = 0.0f;
    bool holding = action_hold_position(true, hypotf(x_goal, y_goal));
    int stopped_cycles = 0;
    float timeout = 8.0f + fmaxf(hypotf(x_goal, y_goal)/speed, fabsf(yaw_goal)/0.96f);
    for (int i = 0; i*dt < timeout; ++i) {
        const float co = cosf(yaw), si = sinf(yaw);
        const float dx = x_goal-x, dy = y_goal-y;
        const float brake = hypotf(vx, vy) / (2.0f * acceleration);
        float rx = action_approach_speed(dx*co + dy*si, vx, brake, 1.8f);
        float ry = action_approach_speed(-dx*si + dy*co, vy, brake, 1.8f);
        const float speed_scale = fmaxf(1.0f, hypotf(rx, ry)/speed);
        rx /= speed_scale;
        ry /= speed_scale;
        holding = action_hold_position(holding, hypotf(dx, dy));
        if (holding)
            rx = ry = 0.0f;
        const float ax = rx-command_x, ay = ry-command_y;
        const float slew_scale = fmaxf(1.0f, hypotf(ax, ay)/(acceleration*dt));
        command_x += ax / slew_scale;
        command_y += ay / slew_scale;
        /* Axes have different response times, as on a loaded mecanum chassis. */
        vx += (command_x-vx)*dt/0.25f;
        vy += (command_y-vy)*dt/0.40f;
        x += (vx*co - vy*si)*dt;
        y += (vx*si + vy*co)*dt;
        yaw += copysignf(fminf(dt*0.96f, fabsf(yaw_goal-yaw)), yaw_goal-yaw);
        if (holding && hypotf(vx, vy) <= 0.012f && fabsf(yaw_goal-yaw) < 1e-5f)
            ++stopped_cycles;
        else
            stopped_cycles = 0;
        if (stopped_cycles == 12) {
            assert(hypotf(x_goal-x, y_goal-y) <= 0.008f);
            return;
        }
    }
    assert(0 && "unsettled relative move");
}

int main(void)
{
    check_parked_arrival();
    /* Request 8 straddled the old 8 mm drive cutoff on successive samples.
     * Continue approaching until the inner circle is reached. */
    bool held = action_hold_position(true, 0.0385f);
    assert(!held);
    const float strafe8[][2] = {{-.00246f, -.00767f}, {-.00221f, -.00743f},
                                {-.00250f, -.00770f}, {-.00230f, -.00750f}};
    for (unsigned i = 0; i < sizeof(strafe8)/sizeof(strafe8[0]); ++i) {
        held = action_hold_position(held, hypotf(strafe8[i][0], strafe8[i][1]));
        assert(!held);
    }
    held = action_hold_position(held, 0.0059f);
    assert(held);
    assert(action_hold_position(held, 0.0079f));
    assert(!action_hold_position(held, 0.0081f));
    assert(!action_hold_position(held, 0.025f));
    assert(action_hold_position(true, 0.007f)); /* Small new goal already in tolerance. */
    assert(action_hold_position(true, 0.0f));   /* Rotation in place. */
    /* Measured near the end of A (request 16) and C (46), 2026-11-29.
     * X was moving fast enough to consume its remaining distance while Y
     * still needed 11–16 cm. The former position-only loop drove both axes. */
    const float a_brake = hypotf(0.290f, -0.039f) / 0.70f;
    assert(action_approach_speed(0.119f, 0.290f, a_brake, 1.8f) < 0.005f);
    assert(action_approach_speed(-0.110f, -0.039f, a_brake, 1.8f) < -0.15f);
    const float c_brake = hypotf(0.314f, 0.029f) / 0.70f;
    assert(action_approach_speed(0.140f, 0.314f, c_brake, 1.8f) < 0.005f);
    assert(action_approach_speed(0.156f, 0.029f, c_brake, 1.8f) > 0.20f);
    assert(fabsf(action_approach_speed(-0.119f, -0.290f, a_brake, 1.8f)) < 0.005f);
    assert(action_approach_speed(-0.020f, 0.15f, a_brake, 1.8f) < 0.0f);
    assert(action_feedforward(0.60f, 0.10f, 0.00f) == 0.60f);
    assert(fabsf(action_feedforward(0.60f, 0.04f, 0.12f)-0.20f) < 1e-5f);
    check_approach(0.0f, -0.0385f, 0.0f);      /* Camera offset after centering. */
    check_approach(0.0f, 0.045f, 0.0f);       /* Previous left alignment step. */
    check_approach(0.735f, 0.0f, 0.0f);        /* B into slot */
    check_approach(-1.20f, 0.0f, 0.0f);        /* empty long reverse */
    check_approach(0.845f, -0.165f, 0.0f);     /* A */
    check_approach(0.763f, 0.199f, 0.0f);      /* C */
    check_approach(0.0f, 0.433f, 3.14159f);    /* D moving turn */
    check_approach(-0.009f, 0.433f, -3.128f);  /* observed D turn direction */
    return 0;
}

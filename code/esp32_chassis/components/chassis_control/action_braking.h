#pragma once

#include <math.h>
#include <stdbool.h>
#include <stdint.h>

/* Aim inside the 8 mm acceptance circle before cutting linear drive. Once
 * coasting, keep it off through small encoder fluctuations inside the circle. */
static inline bool action_hold_position(bool holding, float remaining_m)
{
    return remaining_m <= (holding ? 0.008f : 0.006f);
}

/* Long translations can come to rest just outside the normal drive cutoff.
 * Keep the original response for camera/fork alignment jogs and all turns. */
static inline float action_parked_radius(float dx_m, float dy_m, float dyaw_rad)
{
    const float travel_m = hypotf(dx_m, dy_m);
    if (dyaw_rad != 0.0f || travel_m <= 0.040f) return 0.0f;
    return fminf(0.014f, travel_m * 0.25f);
}

/* Count consecutive quiet control time separately from the normal 60 ms
 * arrival. A moving wheel, stale heading or missed control interval restarts
 * the clock even if the chassis is still inside the distance allowance. */
static inline bool action_parked_at_goal(float remaining_m, float radius_m, bool stopped,
                                         bool timely_sample, int64_t now_us, int64_t *since_us)
{
    if (!(radius_m > 0.0f && remaining_m <= radius_m && stopped)) {
        *since_us = 0;
        return false;
    }
    if (*since_us == 0 || !timely_sample) *since_us = now_us;
    return now_us - *since_us >= 200000;
}

/* The encoder velocity projects the braking displacement onto each body axis.
 * A leading axis can coast while the lagging axis continues towards the goal.
 * Anticipating a crossing must never command a reversal before it occurs. */
static inline float action_approach_speed(float error_m, float velocity_mps,
                                         float braking_time_factor, float gain)
{
    const float closing_mps = error_m >= 0.0f ? velocity_mps : -velocity_mps;
    const float brake_m = fmaxf(0.0f, closing_mps) * braking_time_factor;
    return copysignf(gain * fmaxf(0.0f, fabsf(error_m) - brake_m), error_m);
}

/* A wheel already faster than its relative-move demand needs less drive than
 * a stationary wheel overcoming static friction. Duty stays in the requested
 * direction; the normal velocity PID still closes the loop. */
static inline float action_feedforward(float breakaway, float target_speed,
                                      float measured_along_target)
{
    return measured_along_target > target_speed
               ? breakaway * target_speed / measured_along_target : breakaway;
}

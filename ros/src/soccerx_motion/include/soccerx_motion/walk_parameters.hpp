#pragma once
#include <string>
namespace bitbots_quintic_walk {
struct bitbots_quintic_walk_engine_paramsConfig {
  double double_support_ratio = 0.11;
  double first_step_swing_factor = 1.0;
  double first_step_trunk_phase = 0.0;
  double foot_apex_phase = 0.5;
  double foot_distance = 0.18;
  double foot_overshoot_phase = 0.85;
  double foot_overshoot_ratio = 0.1;
  double foot_put_down_phase = 1.0;
  double foot_put_down_roll_offset = 0.0;
  double foot_put_down_z_offset = 0.0;
  double foot_rise = 0.08;
  double foot_z_pause = 0.0;
  double freq = 1.2;
  double kick_length = 0.09;
  double kick_phase = 0.75;
  double kick_vel = 0.2;
  double trunk_height = 0.35;
  double trunk_pause = 0.0;
  double trunk_phase = -0.08;
  double trunk_pitch = 0.04;
  double trunk_pitch_p_coef_forward = 0.0;
  double trunk_pitch_p_coef_turn = 0.0;
  double trunk_swing = 0.52;
  double trunk_x_offset = 0.0;
  double trunk_x_offset_p_coef_forward = 0.0;
  double trunk_x_offset_p_coef_turn = 0.0;
  double trunk_y_offset = 0.0;
  double trunk_z_movement = 0.0;
};
}

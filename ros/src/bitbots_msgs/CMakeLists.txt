cmake_minimum_required(VERSION 3.16)
project(bitbots_msgs)
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(trajectory_msgs REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(builtin_interfaces REQUIRED)
find_package(humanoid_league_msgs REQUIRED)
rosidl_generate_interfaces(${PROJECT_NAME}
  "srv/SetEntityPose.srv"
  "msg/ColorLookupTable.msg"
  "msg/Config.msg"
  "msg/Cpu.msg"
  "msg/FootPressure.msg"
  "msg/JointCommand.msg"
  "msg/JointTorque.msg"
  "msg/SupportState.msg"
  "srv/AccelerometerCalibration.srv"
  "srv/ComplementaryFilterParams.srv"
  "srv/FootScale.srv"
  "srv/IMURanges.srv"
  "srv/Leds.srv"
  "srv/ManualPenalize.srv"
  "srv/SetAccelerometerCalibrationThreshold.srv"
  "srv/SetRobotPose.srv"
  "action/DynUp.action"
  "action/Kick.action"
  DEPENDENCIES trajectory_msgs std_msgs geometry_msgs sensor_msgs builtin_interfaces humanoid_league_msgs)
ament_export_dependencies(rosidl_default_runtime)
ament_package()

cmake_minimum_required(VERSION 3.16)
project(humanoid_league_msgs)
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(trajectory_msgs REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(builtin_interfaces REQUIRED)
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/Animation.msg"
  "msg/Audio.msg"
  "msg/BallInImage.msg"
  "msg/BallInImageArray.msg"
  "msg/GameState.msg"
  "msg/GoalPostInImage.msg"
  "msg/GoalPostInImageArray.msg"
  "msg/HeadMode.msg"
  "msg/LineInformationInImage.msg"
  "msg/LineInformationRelative.msg"
  "msg/LineIntersectionInImage.msg"
  "msg/LineIntersectionRelative.msg"
  "msg/LineSegmentInImage.msg"
  "msg/LineSegmentRelative.msg"
  "msg/ObstacleInImage.msg"
  "msg/ObstacleInImageArray.msg"
  "msg/ObstacleRelative.msg"
  "msg/ObstacleRelativeArray.msg"
  "msg/PoseWithCertainty.msg"
  "msg/PoseWithCertaintyArray.msg"
  "msg/PoseWithCertaintyStamped.msg"
  "msg/RegionOfInterestWithImage.msg"
  "msg/RobotControlState.msg"
  "msg/Strategy.msg"
  "msg/TeamData.msg"
  "action/Kick.action"
  "action/PlayAnimation.action"
  DEPENDENCIES trajectory_msgs std_msgs geometry_msgs sensor_msgs builtin_interfaces)
ament_export_dependencies(rosidl_default_runtime)
ament_package()

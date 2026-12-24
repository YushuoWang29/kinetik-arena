#pragma once
#include <rclcpp/rclcpp.hpp>
#include <sstream>
#define ROS_ERROR(...) RCLCPP_ERROR(rclcpp::get_logger("soccerx_engine"), __VA_ARGS__)
#define ROS_WARN(...) RCLCPP_WARN(rclcpp::get_logger("soccerx_engine"), __VA_ARGS__)
#define ROS_INFO(...) RCLCPP_INFO(rclcpp::get_logger("soccerx_engine"), __VA_ARGS__)
#define ROS_ERROR_THROTTLE(period, ...) ROS_ERROR(__VA_ARGS__)
#define ROS_WARN_THROTTLE(period, ...) ROS_WARN(__VA_ARGS__)
#define ROS_INFO_STREAM(expr) do {std::ostringstream s;s << expr;ROS_INFO("%s",s.str().c_str());} while(0)
#define ROS_ERROR_STREAM(expr) do {std::ostringstream s;s << expr;ROS_ERROR("%s",s.str().c_str());} while(0)
#define ROS_WARN_STREAM(expr) do {std::ostringstream s;s << expr;ROS_WARN("%s",s.str().c_str());} while(0)

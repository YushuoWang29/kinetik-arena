#include <rclcpp/rclcpp.hpp>
#include <rclcpp_action/rclcpp_action.hpp>
#include <ament_index_cpp/get_package_share_directory.hpp>
#include <moveit/robot_model_loader/robot_model_loader.h>
#include <sensor_msgs/msg/joint_state.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include <bitbots_msgs/msg/joint_command.hpp>
#include <bitbots_msgs/action/kick.hpp>
#include <bitbots_msgs/action/dyn_up.hpp>
#include <std_msgs/msg/string.hpp>
#include <std_srvs/srv/trigger.hpp>
#include <rosgraph_msgs/msg/clock.hpp>
#include "bitbots_quintic_walk/walk_engine.h"
#include "bitbots_quintic_walk/walk_ik.h"
#include "bitbots_dynamic_kick/kick_engine.h"
#include "bitbots_dynamic_kick/kick_ik.h"
#include <fstream>
#include <algorithm>

using Kick = bitbots_msgs::action::Kick;
using DynUp = bitbots_msgs::action::DynUp;
using KickHandle = rclcpp_action::ServerGoalHandle<Kick>;
using DynHandle = rclcpp_action::ServerGoalHandle<DynUp>;

class MotionNode : public rclcpp::Node {
 public:
  MotionNode() : Node("motion", rclcpp::NodeOptions().automatically_declare_parameters_from_overrides(false)), walk_(""), last_(0,0,RCL_ROS_TIME) {
    bitbots_quintic_walk::bitbots_quintic_walk_engine_paramsConfig p;
#include "soccerx_motion/load_walk_parameters.inc"
    if(p.freq <= 0 || p.trunk_height <= 0 || p.foot_apex_phase <= 0 || p.foot_apex_phase >= 1)
      throw std::runtime_error("Invalid walking parameters");
    walk_.reconfCallback(p,0); walk_.reset();
    walk_params_=p;
    optimization_lockstep_=declare_parameter("optimization_lockstep",false);
    parameter_callback_=add_on_set_parameters_callback([this](const std::vector<rclcpp::Parameter>& values){
      rcl_interfaces::msg::SetParametersResult result; result.successful=false;
      auto next=walk_params_; bool changed=false;
      try {
        for(const auto& v:values) {
          if(v.get_name().rfind("walking.",0)!=0)continue;
          if(!optimization_lockstep_){result.reason="Walking updates require optimization_lockstep";return result;}
          if(busy()||walk_.getState()!=bitbots_quintic_walk::WalkState::IDLE){result.reason="Reset motion before applying walking parameters";return result;}
          const double x=v.as_double(); if(!std::isfinite(x)){result.reason="Non-finite walking parameter";return result;}
#include "soccerx_motion/update_walk_parameters.inc"
          changed=true;
        }
        if(changed){
          if(next.freq<0.5||next.freq>5.0||next.trunk_height<0.2||next.trunk_height>0.45||
             next.double_support_ratio<0.01||next.double_support_ratio>0.6||next.foot_distance<0.08||next.foot_distance>0.25||
             next.foot_rise<0.01||next.foot_rise>0.12||next.foot_apex_phase<=0||next.foot_apex_phase>=1){
            result.reason="Walking parameter outside evaluation bounds";return result;
          }
          walk_params_=next;walk_.reconfCallback(walk_params_,0);walk_.reset();
        }
        result.successful=true;
      } catch(const std::exception&e){result.reason=e.what();}
      return result;
    });
    bitbots_dynamic_kick::KickParams k;
    k.foot_rise=declare_parameter("kick.foot_rise",0.08);
    k.foot_distance=declare_parameter("kick.foot_distance",0.14);
    k.kick_windup_distance=declare_parameter("kick.kick_windup_distance",0.2);
    k.trunk_height=declare_parameter("kick.trunk_height",0.3);
    k.trunk_roll=declare_parameter("kick.trunk_roll",0.237);
    k.trunk_pitch=declare_parameter("kick.trunk_pitch",0.44);
    k.trunk_yaw=declare_parameter("kick.trunk_yaw",0.1);
    k.move_trunk_time=declare_parameter("kick.move_trunk_time",0.29);
    k.raise_foot_time=declare_parameter("kick.raise_foot_time",0.11);
    k.move_to_ball_time=declare_parameter("kick.move_to_ball_time",0.10);
    k.kick_time=declare_parameter("kick.kick_time",0.14);
    k.move_back_time=declare_parameter("kick.move_back_time",0.10);
    k.lower_foot_time=declare_parameter("kick.lower_foot_time",0.06);
    k.move_trunk_back_time=declare_parameter("kick.move_trunk_back_time",0.08);
    k.stabilizing_point_x=declare_parameter("kick.stabilizing_point_x",-0.02);
    k.stabilizing_point_y=declare_parameter("kick.stabilizing_point_y",-0.02);
    k.choose_foot_corridor_width=declare_parameter("kick.choose_foot_corridor_width",0.4);
    kick_.setParams(k);
    declare_parameter("robot_description",std::string(""));
    declare_parameter("robot_description_semantic",std::string(""));
    for(auto group:{"LeftLeg","RightLeg"}) {
      declare_parameter(std::string("robot_description_kinematics.")+group+".kinematics_solver",std::string("kdl_kinematics_plugin/KDLKinematicsPlugin"));
      declare_parameter(std::string("robot_description_kinematics.")+group+".kinematics_solver_timeout",0.02);
      declare_parameter(std::string("robot_description_kinematics.")+group+".kinematics_solver_search_resolution",0.005);
    }
    timeout_=declare_parameter("command_timeout",0.6);
    startup_hold_=declare_parameter("startup_hold",2.0);
    dynup_prepare_=declare_parameter("dynup.prepare_time",0.8);
    dynup_settle_=declare_parameter("dynup.settle_time",0.5);
    if(timeout_<=0)throw std::runtime_error("command_timeout must be positive");
    std::string dyn_path=ament_index_cpp::get_package_share_directory("soccerx_motion")+"/config/dynup/";
    readAnimation(dyn_path+"dynup_front.txt",front_,front_rate_);
    readAnimation(dyn_path+"dynup_back.txt",back_,back_rate_);
    names_={"neck","head","L_arm_1","L_arm_2","L_arm_3","R_arm_1","R_arm_2","R_arm_3"};
    for(auto side:{"L","R"})for(int i=1;i<=6;i++)names_.push_back(std::string(side)+"_leg_"+std::to_string(i));
    pub_=create_publisher<bitbots_msgs::msg::JointCommand>("motor_goals",10);
    status_=create_publisher<std_msgs::msg::String>("motion_state",10);
    cmd_sub_=create_subscription<geometry_msgs::msg::Twist>("cmd_vel",10,[this](geometry_msgs::msg::Twist::SharedPtr m){
      if(!finite(*m))return;
      command_=*m;received_cmd_=now();
    });
    joints_=create_subscription<sensor_msgs::msg::JointState>("joint_states",rclcpp::SensorDataQoS(),[this](sensor_msgs::msg::JointState::SharedPtr m){
      if(!state_ || m->name.size()!=m->position.size())return;
      const auto& variables=model_->getVariableNames();
      for(size_t i=0;i<m->name.size();++i)if(std::find(variables.begin(),variables.end(),m->name[i])!=variables.end()&&std::isfinite(m->position[i]))state_->setVariablePosition(m->name[i],m->position[i]);
      state_->update(); have_joints_=true;
    });
    pose_sub_=create_subscription<geometry_msgs::msg::Pose>("robot_pose",10,[this](geometry_msgs::msg::Pose::SharedPtr m){
      const auto&q=m->orientation;
      if(!std::isfinite(m->position.z)||!std::isfinite(q.x)||!std::isfinite(q.y))return;
      body_height_=m->position.z;body_up_z_=1-2*(q.x*q.x+q.y*q.y);pose_time_=now();
    });
  }
  void init() {
    loader_=std::make_shared<robot_model_loader::RobotModelLoader>(shared_from_this(),"robot_description",true);
    model_=loader_->getModel();
    if(!model_)throw std::runtime_error("Could not load Kinetik model");
    for(auto name:{"LeftLeg","RightLeg","Legs"})if(!model_->getJointModelGroup(name))throw std::runtime_error(std::string("Missing SRDF group ")+name);
    for(auto name:{"LeftLeg","RightLeg"})if(!model_->getJointModelGroup(name)->getSolverInstance())throw std::runtime_error(std::string("Missing IK plugin for ")+name);
    state_=std::make_shared<moveit::core::RobotState>(model_);state_->setToDefaultValues();
    walk_ik_.init(model_);walk_ik_.setIKTimeout(0.02);kick_ik_.init(model_);kick_.setRobotState(state_);
    kick_server_=rclcpp_action::create_server<Kick>(shared_from_this(),"kick",
      [this](const rclcpp_action::GoalUUID&,std::shared_ptr<const Kick::Goal> g){
        double qn=std::hypot(std::hypot(g->kick_direction.x,g->kick_direction.y),std::hypot(g->kick_direction.z,g->kick_direction.w));
        return (!busy() && motion_ready_ && have_joints_ && g->header.frame_id=="base_footprint" && std::isfinite(g->ball_position.x)&&std::isfinite(g->ball_position.y)&&std::isfinite(g->ball_position.z)&&g->kick_speed>0&&g->kick_speed<=5&&std::isfinite(qn)&&qn>0.9&&qn<1.1&&std::hypot(g->ball_position.x,g->ball_position.y)<0.5)
          ?rclcpp_action::GoalResponse::ACCEPT_AND_EXECUTE:rclcpp_action::GoalResponse::REJECT;
      },[](auto){return rclcpp_action::CancelResponse::ACCEPT;},[this](std::shared_ptr<KickHandle> h){kick_handle_=h;kick_started_=false;command_=geometry_msgs::msg::Twist();});
    dyn_server_=rclcpp_action::create_server<DynUp>(shared_from_this(),"dynup",
      [this](const rclcpp_action::GoalUUID&,std::shared_ptr<const DynUp::Goal> g){return (!busy()&&motion_ready_&&have_joints_&&(g->direction=="front"||g->direction=="back"))?rclcpp_action::GoalResponse::ACCEPT_AND_EXECUTE:rclcpp_action::GoalResponse::REJECT;},
      [](auto){return rclcpp_action::CancelResponse::ACCEPT;},[this](std::shared_ptr<DynHandle> h){dyn_handle_=h;dyn_start_=now();command_=geometry_msgs::msg::Twist();});
    reset_service_=create_service<std_srvs::srv::Trigger>("reset_motion",[this](
        const std::shared_ptr<std_srvs::srv::Trigger::Request>,std::shared_ptr<std_srvs::srv::Trigger::Response> response){
      if(busy()){response->success=false;response->message="An action is active";return;}
      command_=geometry_msgs::msg::Twist();received_cmd_=rclcpp::Time(0,0,RCL_ROS_TIME);
      walk_.reset();walk_ik_.reset();kick_.reset();last_=now();first_time_=now();motion_ready_=false;last_state_.clear();
      response->success=true;response->message="Motion phase, command and startup hold reset";
    });
    if(optimization_lockstep_){
      clock_sub_=create_subscription<rosgraph_msgs::msg::Clock>("/clock",rclcpp::QoS(10),[this](rosgraph_msgs::msg::Clock::SharedPtr clock){
        // A reliable, per-step clock drives the optimizer; no wall timer or skipped physics steps.
        tick_at(rclcpp::Time(clock->clock,RCL_ROS_TIME));
      });
    }else timer_=create_wall_timer(std::chrono::milliseconds(2),std::bind(&MotionNode::tick,this));
    RCLCPP_INFO(get_logger(),"Kinetik ROS2 motion ready: walking, kick, dynup; KDL IK loaded");
  }
 private:
  bool busy()const{return bool(kick_handle_)||bool(dyn_handle_);}
  static bool finite(const geometry_msgs::msg::Twist&m){return std::isfinite(m.linear.x)&&std::isfinite(m.linear.y)&&std::isfinite(m.angular.z);}
  static void readAnimation(const std::string& path,std::vector<std::vector<double>>&frames,double&rate){
    std::ifstream f(path);int count;f>>count>>rate;
    if(!f||count<=0||rate<=0)throw std::runtime_error("Invalid animation: "+path);
    frames.resize(count,std::vector<double>(20));
    for(auto&frame:frames)for(auto&x:frame)if(!(f>>x)||!std::isfinite(x))throw std::runtime_error("Truncated animation: "+path);
  }
  void publish(const bitbots_splines::JointGoals& goals,double velocity=-1.0){
    if(goals.first.size()!=goals.second.size())throw std::runtime_error("Malformed IK output");
    for(double x:goals.second)if(!std::isfinite(x))throw std::runtime_error("Non-finite IK output");
    bitbots_msgs::msg::JointCommand m;m.header.stamp=optimization_lockstep_?control_stamp_:now();m.joint_names=goals.first;m.positions=goals.second;m.velocities.assign(m.positions.size(),velocity);pub_->publish(m);
  }
  void stateMessage(const std::string&s){if(s==last_state_)return;std_msgs::msg::String m;m.data=s;status_->publish(m);last_state_=s;}
  void tick(){tick_at(now());}
  void tick_at(const rclcpp::Time& time){
    control_stamp_=time;
    double dt=(time-last_).seconds();
    if(time.nanoseconds()==0)return;
    if(first_time_.nanoseconds()==0||dt<0){first_time_=time;motion_ready_=false;}
    if(last_.nanoseconds()==0||dt<0||dt>0.2){last_=time;walk_.reset();return;}
    if(dt<0.0039)return;
    last_=time;if(!have_joints_)return;
    try {
      motion_ready_=(time-first_time_).seconds()>=startup_hold_;
      if(!motion_ready_){
        walk_.setGoals(bitbots_quintic_walk::WalkRequest());
        walk_ik_.get_goal_state()->setVariablePositions(state_->getVariablePositions());
        publish(walk_ik_.calculate(walk_.update(dt)));
        stateMessage("initializing");return;
      }
      if(dyn_handle_){
        stateMessage("dynup");auto h=dyn_handle_;auto &frames=h->get_goal()->direction=="front"?front_:back_;double rate=h->get_goal()->direction=="front"?front_rate_:back_rate_;
        auto result=std::make_shared<DynUp::Result>();
        if(h->is_canceling()){result->successful=false;h->canceled(result);dyn_handle_.reset();walk_.reset();return;}
        double elapsed=std::max(0.0,(time-dyn_start_).seconds()-dynup_prepare_);
        size_t index=size_t(elapsed*rate);
        if(index>=frames.size() && elapsed>=double(frames.size())/rate+dynup_settle_){
          result->successful=(time-pose_time_).seconds()<0.3 && body_height_>0.25 && body_up_z_>0.65;
          if(result->successful)h->succeed(result);else h->abort(result);
          dyn_handle_.reset();walk_.reset();return;
        }
        index=std::min(index,frames.size()-1);
        auto angles=frames[index];angles[4]=-angles[4];angles[7]=-angles[7];angles[3]=-angles[3]+0.4*M_PI;angles[6]=-angles[6]-0.4*M_PI;
        publish({names_,angles},5.5);auto fb=std::make_shared<DynUp::Feedback>();fb->percent_done=uint8_t(index*100/frames.size());h->publish_feedback(fb);return;
      }
      bitbots_quintic_walk::WalkRequest req;
      bool fresh=(time-received_cmd_).seconds()<timeout_ && received_cmd_.nanoseconds()>0;
      auto cmd=(!busy()&&fresh)?command_:geometry_msgs::msg::Twist();double factor=1.0/(2*walk_.getFreq());
      // Increase cadence and stride only on predominantly lateral moves.
      constexpr double hz = 4.2, width = 0.085;
      const double lateral = std::clamp((std::abs(cmd.linear.y)-0.095)/0.135,0.,1.)
                           * std::clamp((0.29-std::abs(cmd.linear.x))/0.22,0.,1.)
                           * std::clamp((1.05-std::abs(cmd.angular.z))/0.80,0.,1.);
      const double scale = 1. + lateral * (width/0.085-1.);
      
      const double sprint = std::clamp((cmd.linear.x-.31)/.18,0.,1.)
                          * std::clamp((.11-std::abs(cmd.linear.y))/.07,0.,1.)
                          * std::clamp((.95-std::abs(cmd.angular.z))/.65,0.,1.);
      
      // The first double step and any large tilt use the unextended 95 mm stance.
      if (walk_.getState()!=bitbots_quintic_walk::WalkState::WALKING ||
          sprint<=0. || (time-pose_time_).seconds()>.15) {
        extra_stride_ = 0.;
      } else {
        const double upright = std::clamp((body_up_z_-.988)/.009,0.,1.);
        extra_stride_ = std::min(upright, extra_stride_+dt/.46);
      }
      const double cadence = 1. + sprint * std::clamp((3.45+.15*extra_stride_)/walk_.getFreq()-1.,0.,.35) + lateral * std::clamp(hz/walk_.getFreq() - 1., 0., 0.8);
      req.linear_orders={std::clamp(cmd.linear.x*factor,-0.095,0.095)*(1.+sprint*extra_stride_*(.100/.095-1.)),std::clamp(cmd.linear.y*factor*2,-0.085,0.085)*scale,0};
      double xy=std::hypot(req.linear_orders.x(),req.linear_orders.y());if(xy>0.105)req.linear_orders*=0.105/xy;
      req.angular_z=std::clamp(cmd.angular.z*factor,-0.57,0.57);req.walkable_state=true;
      walk_.setGoals(req);
      if(kick_handle_){
        auto h=kick_handle_;auto result=std::make_shared<Kick::Result>();
        if(h->is_canceling()){result->result=Kick::Result::ABORTED;h->canceled(result);kick_handle_.reset();kick_.reset();walk_.reset();return;}
        if(!kick_started_&&walk_.getState()==bitbots_quintic_walk::WalkState::IDLE){
          kick_started_=true;auto g=h->get_goal();bitbots_dynamic_kick::KickGoals goals;
          goals.ball_position={g->ball_position.x,g->ball_position.y,g->ball_position.z};goals.kick_direction=Eigen::Quaterniond(g->kick_direction.w,g->kick_direction.x,g->kick_direction.y,g->kick_direction.z);
          goals.kick_speed=g->kick_speed;goals.trunk_to_base_footprint=state_->getGlobalLinkTransform("l_sole");
          goals.trunk_to_base_footprint.translation().y()=(state_->getGlobalLinkTransform("l_sole").translation().y()+state_->getGlobalLinkTransform("r_sole").translation().y())/2;
          kick_ik_.get_goal_state()->setVariablePositions(state_->getVariablePositions());kick_ik_.get_goal_state()->update();kick_.setGoals(goals);
        }
        if(kick_started_){stateMessage("kick");auto pos=kick_.update(dt);publish(kick_ik_.calculate(pos));
          auto fb=std::make_shared<Kick::Feedback>();fb->chosen_foot=kick_.isLeftKick()?Kick::Feedback::FOOT_LEFT:Kick::Feedback::FOOT_RIGHT;fb->percent_done=uint8_t(std::clamp(kick_.getPercentDone(),0,100));h->publish_feedback(fb);
          if(kick_.getPercentDone()>=100){result->result=Kick::Result::SUCCESS;h->succeed(result);kick_handle_.reset();walk_.reset();}return;
        }
      }
      if(walk_.getState()==bitbots_quintic_walk::WalkState::IDLE)walk_ik_.get_goal_state()->setVariablePositions(state_->getVariablePositions());
      auto response=walk_.update(dt*cadence);publish(walk_ik_.calculate(response));
    stateMessage(walk_.getState()==bitbots_quintic_walk::WalkState::IDLE?"idle":"walking");
    } catch(const std::exception&e){
      RCLCPP_ERROR_THROTTLE(get_logger(),*get_clock(),2000,"Motion stopped: %s",e.what());command_=geometry_msgs::msg::Twist();stateMessage("ik_error");
      if(kick_handle_){auto r=std::make_shared<Kick::Result>();r->result=Kick::Result::UNREACHABLE;kick_handle_->abort(r);kick_handle_.reset();}
      walk_.reset();
      if(optimization_lockstep_){
        // A failed IK step must still acknowledge the clock so the evaluator can record it.
        std::vector<double> measured;for(const auto& name:names_)measured.push_back(state_->getVariablePosition(name));
        publish({names_,measured});
      }
    }
  }
  bitbots_quintic_walk::WalkEngine walk_;bitbots_quintic_walk::WalkIK walk_ik_;
  bitbots_quintic_walk::bitbots_quintic_walk_engine_paramsConfig walk_params_;
  bool optimization_lockstep_=false;
  rclcpp::node_interfaces::OnSetParametersCallbackHandle::SharedPtr parameter_callback_;
  rclcpp::Subscription<rosgraph_msgs::msg::Clock>::SharedPtr clock_sub_;
  rclcpp::Service<std_srvs::srv::Trigger>::SharedPtr reset_service_;
  rclcpp::Time control_stamp_{0,0,RCL_ROS_TIME};
  bitbots_dynamic_kick::KickEngine kick_;bitbots_dynamic_kick::KickIK kick_ik_;
  std::shared_ptr<robot_model_loader::RobotModelLoader>loader_;moveit::core::RobotModelPtr model_;moveit::core::RobotStatePtr state_;
  rclcpp::Publisher<bitbots_msgs::msg::JointCommand>::SharedPtr pub_;rclcpp::Publisher<std_msgs::msg::String>::SharedPtr status_;
  rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr cmd_sub_;rclcpp::Subscription<sensor_msgs::msg::JointState>::SharedPtr joints_;
  rclcpp::Subscription<geometry_msgs::msg::Pose>::SharedPtr pose_sub_;
  rclcpp_action::Server<Kick>::SharedPtr kick_server_;rclcpp_action::Server<DynUp>::SharedPtr dyn_server_;
  std::shared_ptr<KickHandle>kick_handle_;std::shared_ptr<DynHandle>dyn_handle_;rclcpp::TimerBase::SharedPtr timer_;
  rclcpp::Time last_,received_cmd_{0,0,RCL_ROS_TIME},dyn_start_{0,0,RCL_ROS_TIME};geometry_msgs::msg::Twist command_;double timeout_;
  bool have_joints_=false,kick_started_=false,motion_ready_=false;std::string last_state_;std::vector<std::string>names_;
  double extra_stride_=0.; double startup_hold_;rclcpp::Time first_time_{0,0,RCL_ROS_TIME};
  double dynup_prepare_,dynup_settle_,body_height_=0,body_up_z_=0;rclcpp::Time pose_time_{0,0,RCL_ROS_TIME};
  std::vector<std::vector<double>>front_,back_;double front_rate_,back_rate_;
};
int main(int argc,char**argv){rclcpp::init(argc,argv);try{auto node=std::make_shared<MotionNode>();node->init();rclcpp::spin(node);}catch(const std::exception&e){RCLCPP_FATAL(rclcpp::get_logger("soccerx_motion"),"%s",e.what());rclcpp::shutdown();return 1;}rclcpp::shutdown();return 0;}

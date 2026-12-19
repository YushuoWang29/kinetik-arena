#include "vision.hpp"

Command decide(const Frame& f){
    static Baseline state;
    if(auto recovery=state.recovery(f)) return *recovery;
    Command action;
    auto ball=state.track(f,detect(f));
    double py=f.me[1],yaw=f.me[2];
    double target=ball?py+std::sin(yaw)*(*ball)[0]+std::cos(yaw)*(*ball)[1]:f.opponent[1];
    double error=std::clamp(target,-.75,.75)-py;
    double vy=std::abs(error)>.08?std::clamp(.15*error*std::cos(yaw),-.025,.025):0.;
    action.walk=V3{0,vy,0};
    action.head=V2{0,-.5};
    return action;
}

int main(){return run(decide);}

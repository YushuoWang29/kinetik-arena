#include "vision.hpp"

// Dribble toward the open side. Only shoot after a fresh sighting at rest.
struct Striker: Baseline {
    std::optional<double> brake;
    double next_shot=0.,search=1.,by=0.,lane=0.;
};

Command decide(const Frame& f){
    static Striker state;
    // Reset the striker's extra fields as well as the base tracking state.
    if(state.epoch!=f.epoch) state=Striker{};
    if(auto recovery=state.recovery(f)){
        state.brake.reset();
        return *recovery;
    }
    Command action;
    auto stop=[&](double pitch){
        action.walk=V3{0,0,0};
        action.head=V2{0,pitch};
        return action;
    };
    if(f.elapsed<state.cooldown) return stop(-1.12);
    auto [px,py,yaw]=f.me;
    auto [gx,gy]=f.goal;
    double c=std::cos(yaw),s=std::sin(yaw);
    auto observed=detect(f);
    if(observed){
        auto [x,y]=*observed;
        state.search=std::copysign(1.,y);
        double by=py+s*x+c*y;
        if(f.elapsed-state.last_seen>.65 || state.last_seen<0){
            state.by=by;
            state.lane=std::copysign(.65,by-gy);
        }
        state.by+=.22*(by-state.by);
    }
    auto ball=state.track(f,observed);
    // Let the last step finish and remeasure. Never kick from the tracked estimate.
    double line=std::abs(c)>.75?(gx-px)/c:-1.;
    bool facing=line>0 && line<.63 && std::abs(py+s*line-gy)<1.06;
    if(state.brake){
        if(f.elapsed<*state.brake) return stop(-1.28);
        state.brake.reset();
        state.next_shot=f.elapsed+2.8;
        if(observed && facing){
            auto [x,y]=*observed;
            if(x>.16 && x<.25 && std::abs(y)>.023 && std::abs(y)<.125){
                state.cooldown=f.elapsed+1.85;
                action.kick=V3{.15,std::copysign(.08,y),0.};
                action.head=V2{0,-1.28};
                return action;
            }
        }
    }
    if(observed && facing && f.elapsed>=state.next_shot){
        auto [x,y]=*observed;
        if(x>.19 && x<.295 && std::abs(y)>.035 && std::abs(y)<.115){
            state.brake=f.elapsed+1.2;
            return stop(-1.28);
        }
    }
    if(!ball){
        if(state.last_seen>=0){
            double age=f.elapsed-state.last_seen;
            if(age<.70){
                action.walk=V3{.14,0.,0.};
                action.head=V2{0,-1.12};
            }else{
                action.walk=V3{0,0,.22*state.search};
                action.head=V2{.45*state.search,age<3.?-1.18:-.65};
            }
        }else{
            action.walk=V3{0,0,.16};
            action.head=V2{0,-.65};
        }
        return action;
    }
    auto [x,y]=*ball;
    action.head=V2{0,std::clamp(-std::atan2(.46,std::max(.05,x-.10)),-1.3,-.28)};
    double target=std::atan2(gy+state.lane-py,gx-px)-yaw;
    double aim=std::atan2(std::sin(target),std::cos(target));
    double offset=y+c*(state.by-state.estimate[1]);
    double bearing=std::atan2(offset,std::max(.32,x));
    double weight=x<.68?std::clamp((.68-x)/.48,-.82,.82):0.;
    double turn=std::clamp(.48*((1-weight)*bearing+weight*aim),-.18,.18);
    double lateral=std::clamp(.12*offset,-.021,.021);
    double speed=std::abs(bearing)<.42?.15:(std::abs(bearing)<.75?.07:0.);
    action.walk=V3{speed,lateral,turn};
    return action;
}

int main(){return run(decide);}

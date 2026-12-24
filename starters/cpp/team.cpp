// Edit decide(). Positions are in metres, our goal is always on the left.
#include "sdk.hpp"
using namespace kinetik;

Commands decide(const Frame &s) {
    // Choose the nearest upright forward.
    auto distance = [&](int i) {
        auto p=s.us[i];
        return std::hypot(s.bx-p.x,s.by-p.y) + (p.up ? 0 : 10);
    };
    const int striker = distance(0)<=distance(1) ? 0 : 1;
    Commands out{};
    for (int i=0; i<3; ++i) {
        auto p=s.us[i];
        if (!p.up) continue;  // automatic get-up
        if (i==2 && s.bx > -1.96) {
            double target=std::clamp(s.by*.62,-.60,.60);
            out[i]=walk(std::clamp(-2.42-p.x,-.12,.12),
                        std::clamp((target-p.y)*2,-.20,.20),
                        std::clamp(-2*p.yaw,-1.4,1.4));
        } else if (i!=2 && i!=striker) {
            // Experiment with an overlapping run by changing this target.
            out[i]=go(p,std::clamp(s.bx-.36,-1.6,1.9),s.by>0 ? -.68 : .68);
        } else {
            auto [f,l]=local(p,s.bx,s.by);
            if (.09<f && f<.24 && std::abs(l)<.14 && std::abs(p.yaw)<.52)
                out[i]=kick(l>=0);
            else if (p.x>s.bx-.04 && std::abs(s.by-p.y)<.42 && s.bx>-2.20)
                out[i]=go(p,s.bx-.34,s.by+(s.by>0 ? -.32 : .32));
            else out[i]=go(p,s.bx,s.by);
        }
    }
    return out;
}
int main() { return run(decide); }

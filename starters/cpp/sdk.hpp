#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <utility>

namespace kinetik {
struct Pose { double x, y, yaw; bool up; };
struct Frame {
    int ms, epoch, goals, against;
    double bx, by, height;
    std::array<Pose,3> us, them;
};
using Action = std::array<double,5>;
using Commands = std::array<Action,3>;

inline Action walk(double forward=0, double left=0, double turn=0) {
    return {0, forward, left, turn, 0};
}
inline Action kick(bool left=true, double speed=1.25) {
    return {1, .13, left ? .08 : -.08, 0, speed};
}
inline std::pair<double,double> local(Pose p, double x, double y) {
    double dx=x-p.x, dy=y-p.y, c=std::cos(p.yaw), s=std::sin(p.yaw);
    return {dx*c+dy*s, dy*c-dx*s};
}
inline Action go(Pose p, double x, double y) {
    auto [f,l] = local(p,x,y);
    double a=std::atan2(l,f);
    if (!p.up || std::hypot(f,l)<.035) return walk();
    return walk(std::abs(a)>.72 ? 0 : std::clamp(f*1.6,0.,.39),
                std::abs(a)>.72 ? 0 : std::clamp(l,-.09,.09),
                std::clamp(a*2.7,-2.6,2.6));
}
inline int run(Commands (*decide)(const Frame&)) {
    Frame s{};
    std::cout.precision(15);
    while(std::cin >> s.ms >> s.epoch >> s.goals >> s.against >> s.bx >> s.by >> s.height) {
        for(auto *team : {&s.us,&s.them})
            for(auto &p : *team)
                if(!(std::cin >> p.x >> p.y >> p.yaw >> p.up)) return 2;
        for(auto action : decide(s))
            for(double value : action) std::cout << value << ' ';
        std::cout << std::endl;
    }
    return std::cin.eof() ? 0 : 2;
}
}

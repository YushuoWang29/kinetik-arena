#pragma once
// KINETIK Arena player API v1.
#include <array>
#include <iostream>
#include <limits>
#include <optional>
#include <string>
#include <vector>
#include <cmath>
#include <algorithm>
#include <stdexcept>

using V2=std::array<double,2>;
using V3=std::array<double,3>;
using Joints=std::array<double,20>;

struct Frame {
    unsigned long long seq=0,epoch=0;
    double elapsed=0;
    V3 me{},opponent{};
    V2 goal{};
    V3 imu{};
    Joints joints{};
    int width=0,height=0;
    double focal=0;
    std::vector<unsigned char> image;
};

struct Command {
    std::optional<V3> walk, kick;
    std::optional<V2> head;
    std::optional<Joints> joints;
    std::string stand;
};

// Optional visual memory and recovery policy, local to one robot.
struct Baseline {
    unsigned long long epoch=0;
    double cooldown=0,last_seen=-1,fallen_at=-1,rising_until=0;
    V2 estimate{};

    std::optional<Command> recovery(const Frame& f){
        if(epoch!=f.epoch){*this=Baseline{};epoch=f.epoch;}
        Command action;
        action.walk=V3{0,0,0};
        // An upright trunk alone does not imply that DynUp is finished.
        if(f.elapsed<rising_until) return action;
        double roll=f.imu[0],pitch=f.imu[1];
        if(std::cos(roll)*std::cos(pitch)>=.5){
            fallen_at=-1;
            return {};
        }
        last_seen=-1;
        if(fallen_at<0) fallen_at=f.elapsed;
        if(f.elapsed-fallen_at<.20 || f.elapsed<cooldown) return action;
        // Prefer supine recovery for a side fall. Include 0.22 s after DynUp.
        bool front=pitch>.60;
        rising_until=f.elapsed+(front?4.85:4.52);
        action.walk.reset();
        action.stand=front?"front":"back";
        return action;
    }

    std::optional<V2> track(const Frame& f,const std::optional<V2>& observed){
        auto [x,y,yaw]=f.me;
        double c=std::cos(yaw),s=std::sin(yaw);
        if(observed){
            auto [dx,dy]=*observed;
            estimate={x+c*dx-s*dy,y+s*dx+c*dy};
            last_seen=f.elapsed;
            return observed;
        }
        if(f.elapsed<last_seen || f.elapsed-last_seen>.160000001) return {};
        double dx=estimate[0]-x,dy=estimate[1]-y;
        return V2{c*dx+s*dy,c*dy-s*dx};
    }
};

template<typename T>
inline void field(const char* name, const std::optional<T>& value){
    if(!value) return;
    std::cout<<",\""<<name<<"\":[";
    for(size_t i=0;i<value->size();++i) std::cout<<(i?",":"")<<(*value)[i];
    std::cout<<"]";
}

inline int run(Command (*decide)(const Frame&)){
    std::ios_base::sync_with_stdio(false);
    // Preserve the same double values on the wire as the Python template.
    std::cout.precision(std::numeric_limits<double>::max_digits10);
    Frame f;
    // Fixed six-byte marker for protocol v1.
    const std::string protocol_v1{0x54,0x48,0x4d,0x4f,0x53,0x31};
    std::string marker;
    while(std::cin>>marker){
        if(marker!=protocol_v1) throw std::runtime_error("Expected a protocol v1 observation");
        std::cin>>f.seq>>f.epoch>>f.elapsed;
        for(auto& x:f.me) std::cin>>x;
        for(auto& x:f.opponent) std::cin>>x;
        for(auto& x:f.goal) std::cin>>x;
        for(auto& x:f.imu) std::cin>>x;
        for(auto& x:f.joints) std::cin>>x;
        std::cin>>f.width>>f.height>>f.focal;
        if(!std::cin || std::cin.get()!='\n' || f.width<=0 || f.height<=0 ||
           f.width>1920 || f.height>1080) throw std::runtime_error("Invalid dimensions");
        f.image.resize(f.width*f.height*4);
        std::cin.read(reinterpret_cast<char*>(f.image.data()),f.image.size());
        if(!std::cin) throw std::runtime_error("Truncated BGRA image");
        auto action=decide(f);
        std::cout<<"{\"seq\":"<<f.seq;
        field("walk",action.walk); field("head",action.head);
        field("kick",action.kick); field("joints",action.joints);
        if(!action.stand.empty()) std::cout<<",\"stand\":\""<<action.stand<<"\"";
        std::cout<<"}"<<std::endl;
    }
    return 0;
}

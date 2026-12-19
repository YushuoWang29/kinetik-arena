#pragma once
#include "sdk.hpp"
#include <functional>

// Raw BGRA + IMU + neck joints only, no field pose inputs.
namespace kinetik_vision {
inline double median(std::vector<double> values) {
    std::sort(values.begin(),values.end());
    size_t n=values.size();
    return .5*(values[(n-1)/2]+values[n/2]);
}

// Refine the silhouette against green turf. The median rejects a field
// marking crossing part of the ball. Use angular radius to recover depth.
inline std::optional<V3> circle(const Frame& f,double u,double v,double radius) {
    const auto& b=f.image;
    const int w=f.width,h=f.height;
    std::vector<V3> valid;
    for(double step:{1.,.6}) {
        std::vector<V3> samples;
        std::vector<double> distances;
        for(int i=0;i<40;++i) {
            double angle=i*std::acos(-1.)/20;
            double dx=std::cos(angle),dy=std::sin(angle);
            for(double r=.45*radius;r<2.85*radius;r+=step) {
                int x=int(std::nearbyint(u+r*dx)),y=int(std::nearbyint(v+r*dy));
                if(x<0 || x>=w || y<0 || y>=h) break;
                int k=4*(x+w*y);
                if(b[k+1]>std::max(b[k],b[k+2])*1.2) {
                    samples.push_back({dx,dy,r-step/2});
                    distances.push_back(r-step/2);
                    break;
                }
            }
        }
        if(samples.size()<19) return {};
        radius=median(distances);
        valid.clear();
        double sx=0.,sy=0.;
        for(auto [dx,dy,r]:samples) {
            if(std::abs(r-radius)>.3*radius) continue;
            sx+=dx*(r-radius);
            sy+=dy*(r-radius);
            valid.push_back({dx,dy,r});
        }
        if(valid.size()<18) return {};
        u+=2*sx/valid.size();
        v+=2*sy/valid.size();
    }
    double x=u-w/2.,y=v-h/2.,z=f.focal;
    std::vector<double> angular;
    for(auto [dx,dy,r]:valid) {
        const double px=x+r*dx,py=y+r*dy,cross=dx*y-dy*x;
        angular.push_back(r*std::sqrt(z*z+cross*cross)/std::sqrt(px*px+py*py+z*z));
    }
    return V3{u,v,.07*z/median(angular)};
}
}

inline std::optional<V2> ball_candidate(const Frame& f,int offset) {
    int w=f.width,h=f.height,stride=4*w;
    const auto& b=f.image;
    const double cr=std::cos(f.imu[0]),sr=std::sin(f.imu[0]);
    const double cp=std::cos(f.imu[1]),sp=std::sin(f.imu[1]);
    const double cy=std::cos(f.joints[0]),sy=std::sin(f.joints[0]);
    const double ch=std::cos(f.joints[1]),sh=std::sin(f.joints[1]);
    auto level=[&](V3 v) {
        auto [x,y,z]=v;
        double rotated=sr*y+cr*z;
        return V3{cp*x+sp*rotated,cr*y-sr*z,cp*rotated-sp*x};
    };
    auto neck=[&](double x,double y,double z) {
        return V3{cy*x-sy*y,cy*y+sy*x,z};
    };
    auto [nx,ny,nz]=neck(.003+.02*ch-.03984*sh,-.0015,.0172+.02*sh+.03984*ch);
    auto origin=level({nx+.0878,ny-.0012,nz+.085854});
    double height=.413+origin[2]-.080;
    auto calc=[&](double u,double v,double depth=0.) {
        double up=(h/2.-v)/f.focal,left=(w/2.-u)/f.focal;
        auto [dx,dy,dz]=level(neck(ch-up*sh,left,sh+up*ch));
        if(dz>-.055 || height<.25) return V3{};
        double d=depth>0?depth:-height/dz;
        return V3{origin[0]+d*dx,origin[1]+d*dy,.07*f.focal/d};
    };
    std::vector<V3> spots;
    for(int y=6+offset;y<h-6;y+=3) for(int x=6+offset;x<w-6;x+=3) {
        int k=4*(x+y*w),g=b[k+1];
        if(g<23 || g>55 || b[k]-g<0 || b[k]-g>12 || g-b[k+2]<0 || g-b[k+2]>15) continue;
        int adjacent=0;
        for(int q:{k-4,k+4,k-stride,k+stride}) {
            int dark=b[q+1];
            adjacent+=dark>=22 && dark<=65 && b[q]-dark>=0 && b[q]-dark<=15 &&
                      dark-b[q+2]>=0 && dark-b[q+2]<=19;
        }
        if(adjacent<3) continue;
        for(int j:{k+20,k-20,k+5*stride,k-5*stride}) {
            int m=b[j+1];
            if(m<110 || m>193 || b[j]-m<5 || b[j]-m>22 || m-b[j+2]<6 || m-b[j+2]>26) continue;
            double radius=calc(x,y)[2];
            if(radius>4 && radius<65) spots.push_back({double(x),double(y),radius});
            break;
        }
    }
    std::vector<std::array<double,4>> scores;
    while(!spots.empty()) {
        auto [x,y,radius]=spots.back();
        spots.pop_back();
        double l=x,r=x,t=y,d=y,span=2.2*radius;
        int count=1;
        std::vector<V3> remain;
        for(auto point:spots) {
            double i=point[0],j=point[1];
            if((i-x)*(i-x)+(j-y)*(j-y)<span*span) {
                ++count;
                l=std::min(l,i);r=std::max(r,i);t=std::min(t,j);d=std::max(d,j);
            } else remain.push_back(point);
        }
        spots.swap(remain);
        if(count<4) continue;
        double u=(l+r)/2,v=(t+d)/2,rad=calc(u,v)[2];
        if(rad<4 || rad>65 || std::min(r-l,d-t)<.45*rad) continue;
        int green=0,gray=0,dark=0;
        for(int i=0;i<32;++i) {
            double angle=i*std::acos(-1.)/16;
            double dx=std::cos(angle)*rad,dy=std::sin(angle)*rad;
            for(double k:{.42,.76,1.43}) {
                int a=int(std::nearbyint(u+dx*k)),c=int(std::nearbyint(v+dy*k));
                if(a<0 || a>=w || c<0 || c>=h) continue;
                int j=4*(a+c*w),bb=b[j],g=b[j+1],rr=b[j+2];
                if(k>1) green+=g>std::max(bb,rr)*1.2;
                else {
                    dark+=g>=20 && g<=83 && bb-g>=0 && bb-g<=17 && g-rr>=0 && g-rr<=19;
                    gray+=g>=107 && g<=203 && bb-g>=3 && bb-g<=25 && g-rr>=4 && g-rr<=30;
                }
            }
        }
        if(green>=12 && gray>=19 && dark>=4) scores.push_back({double(green+gray+dark),u,v,rad});
    }
    std::sort(scores.begin(),scores.end(),std::greater<>());
    for(const auto& s:scores) {
        auto match=kinetik_vision::circle(f,s[1],s[2],s[3]);
        if(match && (*match)[2]*s[3]/(.07*f.focal)>.63 && (*match)[2]*s[3]/(.07*f.focal)<1.55) {
            auto p=calc((*match)[0],(*match)[1],(*match)[2]);
            return V2{p[0],p[1]};
        }
    }
    return {};
}


inline std::optional<V2> detect(const Frame& f) {
    auto first=ball_candidate(f,0);
    return first?first:ball_candidate(f,1);
}

#pragma once
#include "coop/net/protocol.h"
#include "ue_wrap/core/cached_obj_ref.h"
#include "ue_wrap/core/types.h"
#include <chrono>
#include <cmath>

namespace coop::vrhands {
using Palm = coop::net::VrPalm;
inline bool Valid(const Palm& p) {
    if (p.tracked != 1 || p.buttons > 3) return false;
    float n=0, len=0;
    for(auto v:p.q)n+=(v/32767.f)*(v/32767.f);
    for(auto v:p.p)len+=float(v)*float(v);
    return n>.96f && n<1.04f && len>900 && len<2260000;
}
struct Hand {
    ue_wrap::CachedObjRef mesh;
    Palm goal{};
    float x=0,y=0,z=0,q[4]{};
    int shape=-1;
    bool visible=false;
    uint64_t retry=0;
};
struct Rig {
    ue_wrap::CachedObjRef owner;
    Hand hands[2];
    uint64_t last=0,frame=0;
    void Receive(const Palm* p,uint64_t now){
        for(int i=0;i<2;++i)hands[i].goal=Valid(p[i])?p[i]:Palm{};
        last=now;
    }
    bool Active() const {
        return hands[0].visible||hands[1].visible||hands[0].goal.tracked||hands[1].goal.tracked;
    }
    void Hide();
    void Draw(void* actor,ue_wrap::FVector head,float yaw,uint64_t now,bool local);
};
}

#include <cstring>
#include <cstdint>
#include <cmath>
#include <algorithm>
#include <cstddef>
#include "API.h"

static const UEVR_PluginInitializeParam* api;
extern "C" __declspec(dllexport) void uevr_plugin_required_version(UEVR_PluginVersion* v) {
    *v = {UEVR_PLUGIN_VERSION_MAJOR,UEVR_PLUGIN_VERSION_MINOR,UEVR_PLUGIN_VERSION_PATCH};
}
extern "C" __declspec(dllexport) bool uevr_plugin_initialize(const UEVR_PluginInitializeParam* p) {
    api = p;
    return api && api->vr;
}
struct Palm { int16_t p[3], q[4]; uint8_t buttons, tracked; };
static_assert(sizeof(Palm)==16);
using Q=UEVR_Quaternionf;
using V=UEVR_Vector3f;
bool valid(Q q) {
    float n=q.x*q.x+q.y*q.y+q.z*q.z+q.w*q.w;
    return n>.97f && n<1.03f;
}
// Coordinates use headset-relative positions and yaw, independent of room origin.
bool pack(Palm& dst, V h, Q head, V p, Q q) {
    if (!valid(q)||!valid(head)) return false;
    float dx=p.x-h.x,dy=p.y-h.y,dz=p.z-h.z;
    float d=dx*dx+dy*dy+dz*dz;
    if (!(d>.001f && d<2.25f)) return false;
    float yaw=std::atan2(2*(head.w*head.y+head.x*head.z),1-2*(head.y*head.y+head.x*head.x));
    float c=std::cos(yaw),s=std::sin(yaw);
    dst.p[0]=int16_t(std::lround((-s*dx-c*dz)*1000));
    dst.p[1]=int16_t(std::lround((c*dx-s*dz)*1000));
    dst.p[2]=int16_t(std::lround(dy*1000));
    float a=std::cos(yaw*.5f),b=-std::sin(yaw*.5f);
    // Inverse HMD yaw, then change handedness from OpenXR to Unreal.
    float rot[4]={a*q.z-b*q.x,-a*q.x-b*q.z,-a*q.y-b*q.w,a*q.w-b*q.y};
    for(int i=0;i<4;i++)dst.q[i]=int16_t(std::lround(std::clamp(rot[i],-1.f,1.f)*32767));
    dst.tracked=1;
    return true;
}
extern "C" __declspec(dllexport) bool OnyxSample1(void* out,int size){
    if (!api||!api->vr||size!=32||!out) return false;
    auto v=api->vr;
    if(!v->is_hmd_active()||!v->is_using_controllers())return false;
    V h{};Q head{};
    v->get_pose(v->get_hmd_index(),&h,&head);
    Palm pair[2]{};
    auto grip=v->get_action_handle("/actions/default/in/Grip");
    auto trigger=v->get_action_handle("/actions/default/in/Trigger");
    for(int i=0;i<2;i++){
        auto idx=i?v->get_right_controller_index():v->get_left_controller_index();
        if(idx<0||idx==v->get_hmd_index())continue;
        V p{};Q q{};
        v->get_grip_pose(idx,&p,&q);
        if(!pack(pair[i],h,head,p,q))continue;
        auto src=i?v->get_right_joystick_source():v->get_left_joystick_source();
        if(grip && v->is_action_active(grip,src))pair[i].buttons|=1;
        if(trigger && v->is_action_active(trigger,src))pair[i].buttons|=2;
    }
    std::memcpy(out,pair,sizeof(pair));return pair[0].tracked||pair[1].tracked;
}

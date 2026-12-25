#include "OnyxHands.cpp"
#include <cassert>
#include <cstring>

int main(){
    UEVR_PluginInitializeParam plugin{};
    UEVR_VRData vr{};
    plugin.vr=&vr;
    vr.is_hmd_active=[](){return true;};
    vr.is_using_controllers=[](){return true;};
    vr.get_hmd_index=[](){return 0;};
    vr.get_left_controller_index=[](){return 1;};
    vr.get_right_controller_index=[](){return 2;};
    vr.get_pose=[](int i,V* p,Q* q){assert(i==0);*p={0,1.7f,0};*q={1,0,0,0};};
    vr.get_grip_pose=[](int i,V* p,Q* q){*p={i==1?-.3f:.3f,1.4f,-.5f};*q={1,0,0,0};};
    vr.get_left_joystick_source=[](){return reinterpret_cast<UEVR_InputSourceHandle>(1);};
    vr.get_right_joystick_source=[](){return reinterpret_cast<UEVR_InputSourceHandle>(2);};
    vr.get_action_handle=[](const char* path){
        if(!std::strcmp(path,"/actions/default/in/Grip"))return reinterpret_cast<UEVR_ActionHandle>(1);
        assert(!std::strcmp(path,"/actions/default/in/Trigger"));
        return reinterpret_cast<UEVR_ActionHandle>(2);
    };
    vr.is_action_active=[](UEVR_ActionHandle a,UEVR_InputSourceHandle b){return uintptr_t(a)==uintptr_t(b);};
    assert(uevr_plugin_initialize(&plugin));
    Palm pair[2]{};
    assert(!OnyxSample1(pair,31));
    assert(OnyxSample1(pair,32));
    assert(pair[0].buttons==1 && pair[1].buttons==2);
    assert(pair[0].p[1]==-300 && pair[1].p[1]==300);
    vr.get_left_controller_index=[](){return -1;};
    assert(OnyxSample1(pair,32)&&!pair[0].tracked&&pair[1].tracked);
    vr.is_hmd_active=[](){return false;};
    assert(!OnyxSample1(pair,32));
}

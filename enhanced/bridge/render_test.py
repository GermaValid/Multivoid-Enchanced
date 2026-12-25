"""Portable integration test for the production renderer using a recording UE facade."""
import tempfile, subprocess
from pathlib import Path
src=Path('src/votv-coop/include')
hands=src/'coop/player'
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    for h in ('core/call','core/cached_obj_ref','core/types','core/reflection','core/log','engine/engine','engine/engine_component'):
        file=root/('ue_wrap/'+h+'.h')
        file.parent.mkdir(parents=True,exist_ok=True)
        file.touch()
    code=r'''
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cwchar>
#include <vector>
#define UE_LOGW(...)
namespace ue_wrap {
struct FVector { float X=0,Y=0,Z=0; };
struct FRotator {float Pitch,Yaw,Roll;};
struct FTransform {};
struct CachedObjRef {
 void* v=nullptr;
 bool Is(void* p){return p==v;}
 void* Get(){return v;}
 void Set(void* p){v=p;}
 void Reset(){v=nullptr;}
};
int made=0,hidden=0,shown=0,sections=0;
FVector at{};
static int object[8];
namespace reflection {
 void* FindClass(const wchar_t*){return object;}
 void* ClassOf(void* p){return p;}
 void* FindDispatchFunctionCached(void* p,const wchar_t*){return p;}
}
struct ParamFrame {
 ParamFrame(void*){}
 bool valid(){return true;}
 template<class T>bool Set(const wchar_t* name,T value){
    if constexpr(requires{value.count;}){
       if(!wcscmp(name,L"Vertices")){assert(value.count==456);sections++;}
       if(!wcscmp(name,L"Triangles")){
         assert(value.count==2508);
         for(int i=0;i<value.count;i++){auto k=((int*)value.ptr)[i];assert(k>=0&&k<456);}
       }
    }
    return true;
 }
 template<class T>T Get(const wchar_t*){return &object[++made];}
};
bool Call(void*,ParamFrame&){return true;}
namespace engine {
 bool SetComponentCastShadow(void*,bool){return true;}
 bool SetComponentVisible(void*,bool on,bool){if(on)++shown;else ++hidden;return true;}
 bool SetComponentWorldLocationAndRotation(void*,FVector p,FRotator q){
  at=p;assert(std::isfinite(q.Yaw)&&std::isfinite(q.Pitch)&&std::isfinite(q.Roll));return true;
 }
}
}
#include "coop/player/vr_draw.inl"
#include "OnyxHands.cpp"
int main(){
 using namespace ue_wrap;
 coop::vrhands::Rig r;
 coop::net::VrPalm wire[2]{};
 Palm data{};
 assert(pack(data,{0,1.7f,0},{1,0,0,0},{.3f,1.5f,-.5f},{1,0,0,0}));
 std::memcpy(&wire[1],&data,16);
 r.Receive(wire,100);
 r.Draw(object,{0,0,170},90,100,false);
 assert(std::abs(at.X+30)<.01&&std::abs(at.Y-50)<.01&&std::abs(at.Z-150)<.01);
 assert(made==1&&sections==1&&shown==1);
 wire[1].p[0]=700;wire[1].q[3]=-32767;
 r.Receive(wire,110);r.Draw(object,{0,0,170},90,110,false);
 assert(at.Y>50&&at.Y<70&&sections==1);
 for(int i=1;i<=3;++i){
  wire[1].buttons=i;r.Receive(wire,120+i);r.Draw(object,{0,0,170},90,120+i,false);
 }
 assert(sections==4&&made==1);
 r.Draw(object,{},90,474,false);
 assert(hidden==1&&!r.Active());
 wire[0]=wire[1];wire[1].q[3]=0;
 r.Receive(wire,500);r.Draw(object,{},0,500,true);
 assert(made==2&&shown==2);
 r.Hide();assert(hidden==2);
}
'''
    test=root/'run.cpp'
    test.write_text(code)
    subprocess.run(['g++','-std=c++20','-D__declspec(x)=','-I'+str(root),'-I'+str(src),'-Ienhanced/bridge',str(test),'-o',str(root/'test')],check=True)
    subprocess.run([root/'test'],check=True)
    print('PASS: bridge, decoder, geometry, interpolation, timeout and teardown')

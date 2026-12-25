#include "coop/player/vr_hands.h"
#include "ue_wrap/core/call.h"
#include "ue_wrap/core/reflection.h"
#include "ue_wrap/core/log.h"
#include "ue_wrap/engine/engine.h"
#include "ue_wrap/engine/engine_component.h"
#include <vector>
namespace coop::vrhands {
namespace {
namespace refl=ue_wrap::reflection;
namespace eng=ue_wrap::engine;
using Vec=ue_wrap::FVector;
#include "coop/player/vr_geometry.inc"
void* Component(void* actor){
    auto cls=refl::FindClass(L"ProceduralMeshComponent");
    if(!cls)return nullptr;
    auto fn=refl::FindDispatchFunctionCached(refl::ClassOf(actor),L"AddComponentByClass");
    ue_wrap::ParamFrame f(fn);
    if(!fn||!f.valid()||!f.Set<void*>(L"Class",cls)||!f.Set<bool>(L"bManualAttachment",true)||
       !f.Set<ue_wrap::FTransform>(L"RelativeTransform",ue_wrap::FTransform{})||
       !ue_wrap::Call(actor,f))return nullptr;
    auto mesh=f.Get<void*>(L"ReturnValue");
    if(mesh)eng::SetComponentCastShadow(mesh,false);
    return mesh;
}
struct Array {void* ptr;int32_t count,capacity;};
template<class T> Array View(std::vector<T>& v){return {v.data(),int32_t(v.size()),int32_t(v.size())};}
bool Shape(void* mesh,int side,int buttons){
    auto fn=refl::FindDispatchFunctionCached(refl::ClassOf(mesh),L"CreateMeshSection_LinearColor");
    ue_wrap::ParamFrame f(fn);
    if(!fn||!f.valid())return false;
    std::vector<Vec> vertices,normals;
    std::vector<int32_t> faces;
    vertices.reserve(456);faces.reserve(2508);
    for(auto& row:glove){
        auto v=row+((buttons&row[6])?3:0);
        vertices.push_back(Vec{v[0]*.01f,v[1]*(side?.01f:-.01f),v[2]*.01f});
    }
    normals.resize(vertices.size());
    for(auto& tri:indices){
        int i=tri[0],j=tri[side?1:2],k=tri[side?2:1];
        faces.insert(faces.end(),{i,j,k});
        auto a=vertices[i],b=vertices[j],c=vertices[k];
        Vec u{c.X-a.X,c.Y-a.Y,c.Z-a.Z},v{b.X-a.X,b.Y-a.Y,b.Z-a.Z};
        Vec n{u.Y*v.Z-u.Z*v.Y,u.Z*v.X-u.X*v.Z,u.X*v.Y-u.Y*v.X};
        for(int index:{i,j,k}){auto& m=normals[index];m.X+=n.X;m.Y+=n.Y;m.Z+=n.Z;}
    }
    for(auto& n:normals){
        float inv=1.f/std::sqrt(n.X*n.X+n.Y*n.Y+n.Z*n.Z+.0000001f);
        n.X*=inv;n.Y*=inv;n.Z*=inv;
    }
    return f.Set<int32_t>(L"SectionIndex",0)&&f.Set<Array>(L"Vertices",View(vertices))&&
        f.Set<Array>(L"Triangles",View(faces))&&f.Set<Array>(L"Normals",View(normals))&&
        f.Set<bool>(L"bCreateCollision",false)&&ue_wrap::Call(mesh,f);
}
void Off(Hand& h){
    if(h.visible)if(auto m=h.mesh.Get())eng::SetComponentVisible(m,false,false);
    h.visible=false;
}
}
void Rig::Hide(){
    for(auto& h:hands){Off(h);h.goal={};}
}
void Rig::Draw(void* actor,Vec head,float yaw,uint64_t now,bool local){
    if(!actor||now-last>350||!std::isfinite(yaw)||!std::isfinite(head.X)||!std::isfinite(head.Y)||!std::isfinite(head.Z)){
        Hide();return;
    }
    if(!owner.Is(actor)){
        for(auto& h:hands){Off(h);h.mesh.Reset();h.retry=0;h.shape=-1;}
        owner.Set(actor);
    }
    const float a=yaw*.01745329252f,c=std::cos(a),s=std::sin(a);
    const float smooth=1.f-std::exp(-float(now-frame)*.035f);
    frame=now;
    for(int i=0;i<2;i++){
        auto& h=hands[i];auto& p=h.goal;
        if(!p.tracked){Off(h);continue;}
        if(now<h.retry)continue;
        void* m=h.mesh.Get();
        if(!m){
            m=Component(actor);
            if(!m){h.retry=now+5000;UE_LOGW("vrhands: cannot create procedural component");continue;}
            h.mesh.Set(m);h.shape=-1;h.visible=false;
        }
        if(h.shape!=p.buttons){
            if(!Shape(m,i,p.buttons)){Off(h);h.retry=now+5000;UE_LOGW("vrhands: mesh section failed");continue;}
            h.shape=p.buttons;
        }
        const float t=local||!h.visible?1.f:smooth;
        h.x+=(p.p[0]*.1f-h.x)*t;h.y+=(p.p[1]*.1f-h.y)*t;h.z+=(p.p[2]*.1f-h.z)*t;
        float dot=0,n=0;
        for(int j=0;j<4;j++)dot+=p.q[j]*h.q[j];
        for(int j=0;j<4;j++){
            h.q[j]+=(p.q[j]*(dot<0?-1.f:1.f)/32767.f-h.q[j])*t;
            n+=h.q[j]*h.q[j];
        }
        if(n<.001f){Off(h);continue;}
        for(auto& v:h.q)v/=std::sqrt(n);
        float x=h.q[0],y=h.q[1],z=h.q[2],w=h.q[3],pitch=2*(x*z-w*y);
        pitch=pitch>1?1:(pitch< -1?-1:pitch);
        constexpr float deg=57.29578f;
        ue_wrap::FRotator rot{deg*std::asin(pitch),yaw+deg*std::atan2(2*(w*z+x*y),1-2*(y*y+z*z)),
            deg*std::atan2(-2*(w*x+y*z),1-2*(x*x+y*y))};
        Vec at{head.X+c*h.x-s*h.y,head.Y+s*h.x+c*h.y,head.Z+h.z};
        if(!eng::SetComponentWorldLocationAndRotation(m,at,rot)){Off(h);continue;}
        if(!h.visible)h.visible=eng::SetComponentVisible(m,true,false);
    }
}
}

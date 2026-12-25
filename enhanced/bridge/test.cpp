#include "OnyxHands.cpp"
#include "coop/net/protocol.h"
#include <cassert>
#include <limits>
int main(){
    static_assert(sizeof(coop::net::PosePacket)==104);
    Palm a{};
    Q id{1,0,0,0};
    assert(pack(a,{0,1.7f,0},id,{.3f,1.5f,-.5f},id));
    assert(a.p[0]==500&&a.p[1]==300&&a.p[2]==-200&&a.q[3]==32767);
    Q yaw{.70710678f,0,.70710678f,0};
    assert(pack(a,{0,0,0},yaw,{-.5f,0,-.3f},yaw));
    assert(a.p[0]==500&&a.p[1]==300&&a.q[2]==0);
    assert(!pack(a,{},id,{3,0,0},id));
    assert(!pack(a,{},id,{.3f,0,0},{}));
    assert(!pack(a,{},id,{std::numeric_limits<float>::quiet_NaN(),0,0},id));
    coop::net::PosePacket pkt{};
    std::memcpy(&pkt.pose.palms[1],&a,16);
    unsigned char wire[104];std::memcpy(wire,&pkt,sizeof(pkt));
    coop::net::PosePacket remote{};std::memcpy(&remote,wire,sizeof(remote));
    assert(remote.pose.palms[0].tracked==0&&remote.pose.palms[1].p[0]==500);
}

"""Compile the production recovery paths against small engine and network doubles."""
from pathlib import Path
import tempfile
import subprocess

src = Path("src/votv-coop/src/coop/interactables")


def body(file, start):
    code = (src / (file + ".cpp")).read_text()
    pos = code.index(start)
    brace = code.index("{", pos)
    level = 1
    end = brace + 1
    while level:
        level += int(code[end] == "{") - int(code[end] == "}")
        end += 1
    return code[pos:end]


code = """
#include <cassert>
#include <cstdint>
#define UE_LOGW(...) ((void)0)
enum class Role { Host, Client };
namespace coop::net {
using Role = ::Role;
struct Session {Role mode; Role role(){return mode;}};
struct DeskPingVerdictPayload {int op, reason; uint8_t pinger; uint32_t seq;};
}
namespace PV { enum { kOpRefused,kOpProgress,kProgressEnded }; }
struct Run {uint8_t slot; uint32_t seq; bool queued; uint64_t queuedAtMs;};
using HostRun = Run;
Run g_run{2,88,true,1};
bool g_mirrorActive=true;
int g_mirrorSlot=3, sent=0, broadcasts=0;
uint32_t g_mirrorSeq=11;
uint64_t g_lastMirrorMs=1, kQueueLimitMs=5000, kMirrorSilenceMs=5000;
void Send(coop::net::Session*,int slot,int op,uint32_t seq){
 assert(slot==2 && op==PV::kOpRefused && seq==88); ++sent;
}
void TakeProgress(coop::net::DeskPingVerdictPayload p,bool active){
 assert(!active && p.pinger==3 && p.seq==11 && p.reason==PV::kProgressEnded);
 g_mirrorActive=false;
}
void BroadcastProgress(coop::net::Session*,coop::net::DeskPingVerdictPayload,int except){
 assert(except==3); ++broadcasts;
}
""" + body("desk_ping_sync", "void RecoverIdleDesk(") + """
namespace CD {
bool running=false;
struct Scalars {bool coordIsPing;};
bool ReadScalars(Scalars& sc){sc.coordIsPing=running;return true;}
}
CD::Scalars g_baseline;
bool g_primed=false;
int g_pingSetterSlot=0, g_primedRunSlot=1, g_nextPrimedSlot=2;
void solo(coop::net::Session* s){
 CD::Scalars cur;
""" + body("desk_input_sync", "if (CD::ReadScalars(cur)) {\n            g_baseline = cur;") + """
}
int main(){
 coop::net::Session h{Role::Host}, c{Role::Client};
 RecoverIdleDesk(&h,5000);
 assert(g_run.queued && g_mirrorActive);
 RecoverIdleDesk(&c,5001);
 assert(g_run.queued && !g_mirrorActive && !broadcasts);
 g_mirrorActive=true;
 RecoverIdleDesk(&h,5001);
 RecoverIdleDesk(&h,6000);
 assert(sent==1 && broadcasts==1 && !g_run.queued && !g_mirrorActive);
 solo(&c);
 assert(g_pingSetterSlot==0);
 CD::running=true;
 solo(&h);
 assert(g_nextPrimedSlot==2);
 CD::running=false;
 solo(&h);
 assert(g_pingSetterSlot==255 && g_primedRunSlot==255 && g_nextPrimedSlot==255);
}
"""
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "desk"
    subprocess.run(["g++", "-std=c++20", "-Wall", "-Wextra", "-x", "c++", "-", "-o", exe],
                   input=code, text=True, check=True)
    subprocess.run([exe], check=True)
print("Desk recovery fixtures passed")

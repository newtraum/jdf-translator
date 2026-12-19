#include <mmsystem.h>
#include <wchar.h>
static int track,playing,paused;
static const WCHAR *names[]={L"01   /   JDFLAG — МЬЮТИМ",L"02   /   JDFLAG — RAZГАR ТУSЫ",L"03   /   RЭП КИLLA"};
static DWORD mci(PCWSTR s){return mciSendStringW(s,0,0,0);}
static void stop(void){
 KillTimer(panel,2);
 mci(L"close jdfmusic");
 playing=0;
}
static void play(int start){
 stop();
 HMODULE module=NULL;
 WCHAR file[MAX_PATH+16],cmd[MAX_PATH+96];
 if(!GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS|GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,(LPCWSTR)&track,&module))return;
 DWORD len=GetModuleFileNameW(module,file,MAX_PATH);
 if(!len||len>=MAX_PATH)return;
 WCHAR *tail=wcsrchr(file,L'\\');
 if(!tail)return;
 for(int i=0;i<3;i++){
  track=(start+i)%3;
  wsprintfW(tail+1,L"%d.mp3",track+1);
  wsprintfW(cmd,L"open \"%s\" type mpegvideo alias jdfmusic",file);
  if(mci(cmd))continue;
  if(!mci(L"play jdfmusic from 0")){
   playing=1;paused=0;SetTimer(panel,2,500,NULL);break;
  }
  mci(L"close jdfmusic");
 }
 InvalidateRect(panel,NULL,FALSE);
}
static void musicClick(int k){
 if(k==4)play(track+1);
 else if(!playing)play(track);
 else if(paused){if(mci(L"play jdfmusic"))play(track);else paused=0;}
 else if(!mci(L"pause jdfmusic"))paused=1;
 else stop();
 InvalidateRect(panel,NULL,FALSE);
}
static void tick(void){
 if(!playing||paused)return;
 WCHAR state[40]={0};
 if(!mciSendStringW(L"status jdfmusic mode",state,40,0)&&!lstrcmpiW(state,L"stopped"))play(track+1);
}

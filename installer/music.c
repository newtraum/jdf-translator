#define UNICODE
#include <windows.h>
#include <commctrl.h>
#include "logo.h"
static HWND host,panel,bar;
static int page,w,h,hover,down,last;
static WNDPROC original;
#include "sound.h"
static int X(int x){return MulDiv(x,w,560);}
static int Y(int y){return MulDiv(y,h,440);}
static void rect(HDC dc,int x,int y,int width,int height,COLORREF c){
 RECT r={X(x),Y(y),X(x+width),Y(y+height)};
 SetDCBrushColor(dc,c);FillRect(dc,&r,GetStockObject(DC_BRUSH));
}
static void label(HDC dc,PCWSTR s,int x,int y,int width,int size,int weight,COLORREF color,UINT align){
 HFONT f=CreateFontW(-Y(size),0,0,0,weight,0,0,0,DEFAULT_CHARSET,0,0,CLEARTYPE_QUALITY,0,L"Segoe UI");
 HGDIOBJ prev=SelectObject(dc,f);
 RECT r={X(x),Y(y-18),X(x+width),Y(y+18)};
 SetTextColor(dc,color);
 DrawTextW(dc,s,-1,&r,DT_SINGLELINE|DT_VCENTER|DT_NOPREFIX|align);
 SelectObject(dc,prev);DeleteObject(f);
}
#define WHITE RGB(255,255,255)
#define RED RGB(248,29,41)
#define GRAY RGB(186,179,183)
static int percent(void){
 if(!IsWindow(bar))return 0;
 int max=SendMessage(bar,PBM_GETRANGE,FALSE,0);
 return max?MulDiv(SendMessage(bar,PBM_GETPOS,0,0),100,max):0;
}
static void draw(HDC dc){
 SetBkMode(dc,TRANSPARENT);
 rect(dc,0,0,560,440,0);
 label(dc,L"JDF",30,33,45,20,800,RED,0);
 label(dc,L"TRANSLATOR",71,33,220,20,700,WHITE,0);
 label(dc,L"УSTANOVKA   /   1.0",305,33,225,12,600,GRAY,DT_RIGHT);
 rect(dc,30,62,500,1,RGB(56,44,47));
 BITMAPINFO b={0};b.bmiHeader.biSize=40;b.bmiHeader.biWidth=228;b.bmiHeader.biHeight=-258;
 b.bmiHeader.biPlanes=1;b.bmiHeader.biBitCount=24;
 SetStretchBltMode(dc,HALFTONE);SetBrushOrgEx(dc,0,0,NULL);
 StretchDIBits(dc,X(216),Y(76),X(128),Y(145),0,0,228,258,pixels,&b,DIB_RGB_COLORS,SRCCOPY);
 for(int i=0;i<4;i++){
 int x=i&1?529:30,y=i&2?215:80;
 rect(dc,i&1?x-12:x,y,13,2,RGB(142,25,34));
 rect(dc,x,i&2?y-11:y,1,13,RGB(142,25,34));
 }
 label(dc,page==0?L"Уstanovka JDF Translator":page==1?L"Уstanavlиvaem JDF Translator":L"JDF Translator уstanovlen",0,245,560,24,700,WHITE,DT_CENTER);
 label(dc,page==0?L"Zakroй пroшlую versию. Nastroйkи soxranяtsя.":page==1?L"Koпиrуem фaйlы и sozdaёm яrlыkи.":L"Яrlыkи ужe na raбoчem stole и v menю «Пуsk».",0,275,560,15,400,GRAY,DT_CENTER);
 rect(dc,30,304,500,40,RGB(25,13,16));
 label(dc,playing?names[track]:L"Net zvуka",42,324,268,14,600,WHITE,0);
 rect(dc,312,304,104,40,hover==3?RED:RGB(160,10,22));
 rect(dc,422,304,108,40,hover==4?RED:RGB(160,10,22));
 label(dc,paused||!playing?L"Игratь":L"Пaуza",312,324,104,15,600,WHITE,DT_CENTER);
 label(dc,L"Dalee  >>",422,324,108,15,600,WHITE,DT_CENTER);
 if(page==1){
 int n=percent();if(n>100)n=100;if(n<0)n=0;
 rect(dc,30,382,500,8,RGB(54,24,27));rect(dc,30,382,5*n,8,RED);
 }else{
 rect(dc,30,362,157,50,down==1?RGB(112,6,12):hover==1?RGB(196,15,28):RGB(158,10,22));
 rect(dc,199,362,331,50,down==2?RGB(163,7,18):hover==2?RED:RGB(222,12,25));
 label(dc,page==0?L"Otmena":L"Zakrыtь",30,387,157,17,600,WHITE,DT_CENTER);
 label(dc,page==0?L"Уstanovиtь":L"Zaпуstиtь",199,387,331,18,700,WHITE,DT_CENTER);
 }
}
static int hit(void){
 POINT p;GetCursorPos(&p);ScreenToClient(panel,&p);
 if(p.y>=Y(304)&&p.y<Y(344)){if(p.x>=X(312)&&p.x<X(416))return 3;if(p.x>=X(422)&&p.x<X(530))return 4;}
 if(page==1||p.y<Y(362)||p.y>=Y(412))return 0;
 if(p.x>=X(30)&&p.x<X(187))return 1;
 return p.x>=X(199)&&p.x<X(530)?2:0;
}
static LRESULT CALLBACK proc(HWND wnd,UINT msg,WPARAM wp,LPARAM lp){
 switch(msg){
 case WM_ERASEBKGND:return 1;
 case WM_PAINT:{
 PAINTSTRUCT ps;HDC dc=BeginPaint(wnd,&ps),mem=CreateCompatibleDC(dc);
 HBITMAP buffer=CreateCompatibleBitmap(dc,w,h);HGDIOBJ old=SelectObject(mem,buffer);
 draw(mem);BitBlt(dc,0,0,w,h,mem,0,0,SRCCOPY);SelectObject(mem,old);
 DeleteObject(buffer);DeleteDC(mem);EndPaint(wnd,&ps);return 0;}
 case WM_SETCURSOR:SetCursor(LoadCursor(NULL,hit()?IDC_HAND:IDC_ARROW));return TRUE;
 case WM_DESTROY:stop();break;
 case WM_TIMER:{
 if(wp==2){tick();return 0;}
 if(GetWindow(host,GW_CHILD)!=panel)SetWindowPos(panel,HWND_TOP,0,0,w,h,SWP_NOACTIVATE);
 int n=page==1?percent():0,m=hit();
 if(n!=last||m!=hover){last=n;hover=m;InvalidateRect(wnd,NULL,FALSE);}return 0;}
 case WM_LBUTTONDOWN:down=hit();if(down)SetCapture(wnd);InvalidateRect(wnd,NULL,FALSE);return 0;
 case WM_LBUTTONUP:{
 int k=down;down=0;if(GetCapture()==wnd)ReleaseCapture();InvalidateRect(wnd,NULL,FALSE);
 if(k&&k==hit()){
 if(k>=3){musicClick(k);return 0;}
 if(page==2&&k==2)SetPropW(host,L"JDFStart",(HANDLE)1);
 PostMessage(GetDlgItem(host,page==0&&k==1?IDCANCEL:IDOK),BM_CLICK,0,0);
 }return 0;}
 case WM_CAPTURECHANGED:down=0;return 0;
 }
 return CallWindowProc(original,wnd,msg,wp,lp);
}
__declspec(dllexport) void __stdcall Skin(HWND parent,int stage,HWND progress){
 host=parent;page=stage;bar=progress;hover=down=0;last=-1;
 RECT r;GetClientRect(host,&r);w=r.right;h=r.bottom;
 if(!panel){
 panel=CreateWindowExW(0,L"STATIC",L"",WS_CHILD|WS_CLIPSIBLINGS|SS_NOTIFY,0,0,w,h,host,(HMENU)9081,GetModuleHandle(NULL),NULL);
 if(!panel)return;
 original=(WNDPROC)SetWindowLongPtr(panel,GWLP_WNDPROC,(LONG_PTR)proc);
 SetTimer(panel,1,50,NULL);play(0);
 }
 for(HWND a=GetWindow(host,GW_CHILD);a;a=GetWindow(a,GW_HWNDNEXT))
 if(a!=panel)SetWindowLong(a,GWL_STYLE,GetWindowLong(a,GWL_STYLE)|WS_CLIPSIBLINGS);
 SetWindowPos(panel,HWND_TOP,0,0,w,h,SWP_SHOWWINDOW|SWP_NOACTIVATE);
 InvalidateRect(panel,NULL,FALSE);UpdateWindow(panel);
}

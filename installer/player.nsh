Var SkinLib
Var SkinFn
Function SkinWelcome
  InitPluginsDir
  File "/oname=$PLUGINSDIR\1.mp3" "music/1.mp3"
  File "/oname=$PLUGINSDIR\2.mp3" "music/2.mp3"
  File "/oname=$PLUGINSDIR\3.mp3" "music/3.mp3"
  File "/oname=$PLUGINSDIR\Skin.dll" "Skin.dll"
  System::Call 'kernel32::LoadLibraryW(w "$PLUGINSDIR\Skin.dll") p.s'
  Pop $SkinLib
  System::Call 'kernel32::GetProcAddress(p $SkinLib, m "Skin@12") p.s'
  Pop $SkinFn
  StrCmp $SkinFn 0 +2
  System::Call '::$SkinFn(p $HWNDPARENT,i 0,p 0)v'
FunctionEnd
Function SkinInstall
  StrCmp $SkinFn 0 +2
  System::Call '::$SkinFn(p $HWNDPARENT,i 1,p $mui.InstFilesPage.ProgressBar)v'
FunctionEnd
Function SkinFinish
  StrCmp $SkinFn 0 +2
  System::Call '::$SkinFn(p $HWNDPARENT,i 2,p 0)v'
FunctionEnd
Function SkinDone
  System::Call 'user32::GetPropW(p $HWNDPARENT,w "JDFStart") p.s'
  Pop $0
  StrCmp $0 1 0 +2
  Exec '"$INSTDIR\JDF Translator.exe"'
FunctionEnd
Function .onGUIEnd
  StrCmp $SkinLib 0 end
  StrCmp $SkinLib "" end
  System::Call 'user32::GetDlgItem(p $HWNDPARENT,i 9081) p.s'
  Pop $0
  StrCmp $0 0 +2
  System::Call 'user32::DestroyWindow(p r0)'
  System::Call 'kernel32::FreeLibrary(p $SkinLib)'
  end:
FunctionEnd

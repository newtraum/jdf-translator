Unicode true
!include "MUI2.nsh"
!include "x64.nsh"
Name "JDF Translator"
Caption "JDF TRANSLATOR  /  УSTANOVKA"
UninstallCaption "JDF TRANSLATOR  /  УDALENИE"
OutFile "../JDF_Translator_Music_Setup_x64.exe"
InstallDir "$LOCALAPPDATA\Programs\JDF Translator"
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 16
ManifestDPIAware true
VIProductVersion "1.0.0.0"
VIAddVersionKey "ProductName" "JDF Translator"
VIAddVersionKey "FileDescription" "Уstanovka JDF Translator"
VIAddVersionKey "FileVersion" "1.0"
VIAddVersionKey "LegalCopyright" "JDF"
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\JDFTranslator"
!define MUI_ICON "app/JDF.ico"
!define MUI_UNICON "app/JDF.ico"
!define MUI_WELCOMEPAGE_TITLE "Уstanovka JDF Translator"
!define MUI_WELCOMEPAGE_TEXT "Пrиloжenиe уstanovиtsя dlя tekущeгo пolьzovatelя. Яrlыkи пoяvяtsя na raбoчem stole и v menю «Пуsk». $\r$\n$\r$\nPython и vse neoбxodиmыe komпonentы ужe v komпlekte. Nastroйkи пredыdущeй versии soxranяtsя.$\r$\n$\r$\nZakroйte пredыdущую versию пered уstanovkoй."
!define MUI_PAGE_CUSTOMFUNCTION_SHOW SkinWelcome
!insertmacro MUI_PAGE_WELCOME
!define MUI_PAGE_CUSTOMFUNCTION_SHOW SkinInstall
!insertmacro MUI_PAGE_INSTFILES
!define MUI_PAGE_CUSTOMFUNCTION_SHOW SkinFinish
!define MUI_PAGE_CUSTOMFUNCTION_LEAVE SkinDone
!insertmacro MUI_PAGE_FINISH
!define MUI_UNCONFIRMPAGE_TEXT_TOP "Уdalиtь JDF Translator? Nastroйkи soxranяtsя."
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Russian"
!include player.nsh
!macro checkRunning
System::Call 'kernel32::OpenMutexW(i 0x100000, i 0, w "Local\JDF.Translator.App.1") p.r0'
StrCmp $0 0 done
System::Call 'kernel32::CloseHandle(p r0)'
MessageBox MB_ICONSTOP "Snaчala zakroйte JDF Translator." /SD IDOK
Abort
done:
!macroend
Function .onInit
${IfNot} ${RunningX64}
MessageBox MB_ICONSTOP "Treбуetsя 64-razrяdnaя versия Windows." /SD IDOK
Abort
${EndIf}
!insertmacro checkRunning
FunctionEnd
Function un.onInit
!insertmacro checkRunning
FunctionEnd
Section
SetShellVarContext current
SetOutPath "$INSTDIR"
File /r "app\*.*"
WriteUninstaller "$INSTDIR\Uninstall.exe"
CreateShortcut "$DESKTOP\JDF Translator.lnk" "$INSTDIR\JDF Translator.exe" "" "$INSTDIR\JDF.ico"
CreateShortcut "$SMPROGRAMS\JDF Translator.lnk" "$INSTDIR\JDF Translator.exe" "" "$INSTDIR\JDF.ico"
WriteRegStr HKCU "${KEY}" "DisplayName" "JDF Translator"
WriteRegStr HKCU "${KEY}" "DisplayVersion" "1.0"
WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\JDF.ico"
WriteRegStr HKCU "${KEY}" "InstallLocation" "$INSTDIR"
WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
WriteRegDWORD HKCU "${KEY}" "NoModify" 1
WriteRegDWORD HKCU "${KEY}" "NoRepair" 1
SectionEnd
Section "Uninstall"
SetShellVarContext current
Delete "$DESKTOP\JDF Translator.lnk"
Delete "$SMPROGRAMS\JDF Translator.lnk"
DeleteRegKey HKCU "${KEY}"
!include "remove.nsh"
Delete "$INSTDIR\Uninstall.exe"
RMDir "$INSTDIR"
SectionEnd



Unicode true
Name "JDF Translator"
OutFile "app/JDF Translator.exe"
Icon "app/JDF.ico"
RequestExecutionLevel user
SilentInstall silent
AutoCloseWindow true
VIProductVersion "1.0.0.0"
VIAddVersionKey "ProductName" "JDF Translator"
VIAddVersionKey "FileDescription" "JDF Translator"
VIAddVersionKey "LegalCopyright" "JDF"
VIAddVersionKey "FileVersion" "1.0"
Section
SetOutPath "$EXEDIR"
Exec '"$EXEDIR\runtime\pythonw.exe" -I -B "$EXEDIR\main.pyw"'
IfErrors 0 +2
MessageBox MB_ICONSTOP "Ne уdalosь zaпуstиtь JDF Translator. Пereуstanovиte пrиloжenиe."
SectionEnd

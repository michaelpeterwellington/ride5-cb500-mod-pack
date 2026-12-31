; setup.nsi: Windows installer. Builds the mod on the player's PC from their own game; nothing from the game is inside.
Unicode true
!include MUI2.nsh
!include LogicLib.nsh
!include nsDialogs.nsh
!include FileFunc.nsh
!include WordFunc.nsh
!include TextFunc.nsh
!macro Opt NAME VAR ; reads /NAME="a b" and "/NAME=a b" (some shells quote the whole option)
  ${GetParameters} $0
  ${GetOptions} $0 "/${NAME}=" ${VAR}
  ${If} ${VAR} == ""
    ${WordFind2X} "$0" '"/${NAME}=' '"' "+1" ${VAR}
    ${If} ${VAR} == $0
      StrCpy ${VAR} ""
    ${EndIf}
  ${EndIf}
!macroend
Var Rider
Var Me
Var hList
Var hName
Var Num
Var hNum
Var Given ; 1 = the choice came from the command line
Var Last ; 1 = the page is filled in from the last install
Var Place ; the random grid places of the last install
Var Utf16
Name "CB500 mod pack for RIDE 5"
OutFile "${OUT}"
RequestExecutionLevel user
SetCompressor /SOLID lzma
InstallDir ""
!define MUI_WELCOMEPAGE_TEXT "This adds the Honda CB500, five British circuits (Pembrey, Darley Moor, Lydden Hill, Anglesey, Mallory Park) and two race seasons to RIDE 5: British Historic Racing 2027 and Bemsee 2027, with their riders.$\r$\n$\r$\nIt builds the mod from your own copy of the game, so you need RIDE 5 installed and about 6 GB free. It takes a few minutes.$\r$\n$\r$\nUse it offline only, with RIDE 5 closed. Free, for private use, not made or endorsed by Milestone. Do not re-upload the built mod file."
!define MUI_DIRECTORYPAGE_TEXT_TOP "Choose the folder RIDE 5 is installed in (the one with ride5.exe)."
!define MUI_FINISHPAGE_TEXT "The mod is installed. To remove it, run 'Uninstall CB500 mod.exe' in the RIDE 5 folder.$\r$\n$\r$\nTo race a season: Race > Race Creator > My Competitions."
!insertmacro MUI_PAGE_WELCOME
!define MUI_PAGE_CUSTOMFUNCTION_LEAVE CheckGame
!insertmacro MUI_PAGE_DIRECTORY
Page custom RiderPage RiderLeave
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define PAK "ride5\Content\Paks\pakchunk999-WindowsNoEditor_P.pak"
!define NOTLISTED "I'm not on the list"
!define SAVES "$LOCALAPPDATA\Ride5\Saved\SaveGames\RCPersonalPresets.sav"
; one line of the last install's choice.txt, from the open file $R0 into VAR (the file is UTF-16 or UTF-8)
!macro ReadChoice VAR
  ${If} $Utf16 = 1
    FileReadUTF16LE $R0 $R1
  ${Else}
    FileRead $R0 $R2
    System::Call 'kernel32::MultiByteToWideChar(i 65001, i 0, m R2, i -1, w .R1, i ${NSIS_MAX_STRLEN})'
  ${EndIf}
  ${TrimNewLines} "$R1" ${VAR}
!macroend
Function LastChoice ; what was chosen in the version that is installed now, unless the command line says otherwise
  StrCpy $Place ""
  ${If} $Given = 1
  ${OrIfNot} ${FileExists} "$INSTDIR\BHRmod\season\choice.txt"
    Return
  ${EndIf}
  ClearErrors
  FileOpen $R0 "$INSTDIR\BHRmod\season\choice.txt" r
  ${If} ${Errors}
    Return
  ${EndIf}
  FileReadByte $R0 $R1
  StrCpy $Utf16 0
  ${If} $R1 = 255
    StrCpy $Utf16 1
  ${EndIf}
  FileSeek $R0 0 SET
  !insertmacro ReadChoice $R3
  !insertmacro ReadChoice $R4
  !insertmacro ReadChoice $R5
  !insertmacro ReadChoice $Place
  FileClose $R0
  ${If} $R3 == ""
    StrCpy $R3 "${NOTLISTED}"
  ${EndIf}
  ${If} $Last <> 1 ; going back and forth in the pages keeps what was typed
    StrCpy $Rider $R3
    StrCpy $Me $R4
    StrCpy $Num $R5
    StrCpy $Last 1
  ${EndIf}
FunctionEnd
Function RiderPage
  ${If} $Last = 1
    !insertmacro MUI_HEADER_TEXT "Still the same rider?" "This is what you chose last time. Press Install to keep it, or change it."
  ${Else}
    !insertmacro MUI_HEADER_TEXT "Are you one of these riders?" "If you are, you ride your own bike and number. If not, tell us your number."
  ${EndIf}
  nsDialogs::Create 1018
  Pop $0
  ${NSD_CreateLabel} 0 0 100% 28u "If your name is on the list, pick it. You then ride as yourself with your number, and Michael Wellington (159) joins the grid. If it is not, leave this as it is and give your own number: it is painted on your bike."
  Pop $0
  ${NSD_CreateDropList} 0 34u 70% 160u ""
  Pop $hList
  ${NSD_CB_AddString} $hList "${NOTLISTED}"
  !include "${PACK}\riders.nsh"
  ${NSD_CB_SelectString} $hList "$Rider"
  ${NSD_OnChange} $hList RiderPicked
  ${NSD_CreateLabel} 0 60u 100% 10u "Your name, as it should show in the races:"
  Pop $0
  ${NSD_CreateText} 0 72u 70% 13u "$Me"
  Pop $hName
  ${NSD_SetTextLimit} $hName 32
  ${NSD_CreateLabel} 0 92u 100% 10u "Your race number, 1 to 999 (leave it empty for a random one):"
  Pop $0
  ${NSD_CreateNumber} 0 104u 20% 13u "$Num"
  Pop $hNum
  ${NSD_SetTextLimit} $hNum 3
  ${If} $Rider != "${NOTLISTED}"
    EnableWindow $hNum 0
  ${EndIf}
  nsDialogs::Show
FunctionEnd
Function RiderPicked
  Pop $0
  ${NSD_GetText} $hList $1
  ${If} $1 != "${NOTLISTED}"
    ${NSD_SetText} $hName $1
    ${NSD_SetText} $hNum ""
    EnableWindow $hNum 0
  ${Else}
    ${NSD_SetText} $hName ""
    EnableWindow $hNum 1
  ${EndIf}
FunctionEnd
Function RiderLeave
  ${NSD_GetText} $hList $Rider
  ${NSD_GetText} $hName $Me
  ${If} $Me == ""
    MessageBox MB_OK|MB_ICONINFORMATION "Type the name you want to race under."
    Abort
  ${EndIf}
  ${NSD_GetText} $hNum $Num
  ${If} $Rider == "${NOTLISTED}"
  ${AndIf} $Num != ""
    IntOp $0 $Num + 0
    ${If} $0 < 1
    ${OrIf} $0 = 159
      MessageBox MB_OK|MB_ICONINFORMATION "Pick a number from 1 to 999, but not 159: that is Michael Wellington's."
      Abort
    ${EndIf}
  ${EndIf}
FunctionEnd
Function .onInit
  !insertmacro Opt RIDER $Rider
  !insertmacro Opt NAME $Me
  !insertmacro Opt NUMBER $Num
  StrCpy $Given 0
  StrCpy $Last 0
  ${If} "$Rider$Me$Num" != ""
    StrCpy $Given 1
  ${EndIf}
  ${If} $Rider == ""
    StrCpy $Rider "${NOTLISTED}"
  ${EndIf}
  ${If} $INSTDIR == ""
    ReadRegStr $0 HKLM "SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Steam App 1650010" "InstallLocation"
    ${If} $0 == ""
      SetRegView 64
      ReadRegStr $0 HKLM "SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Steam App 1650010" "InstallLocation"
    ${EndIf}
    ${If} $0 == ""
      StrCpy $0 "C:\Program Files (x86)\Steam\steamapps\common\RIDE 5"
    ${EndIf}
    StrCpy $INSTDIR $0
  ${EndIf}
FunctionEnd
Function CheckGame
  ${IfNot} ${FileExists} "$INSTDIR\ride5\Content\Paks\pakchunk0-WindowsNoEditor.pak"
    MessageBox MB_OK|MB_ICONEXCLAMATION "RIDE 5 is not in that folder. Choose the folder that has ride5.exe in it." /SD IDOK
    Abort
  ${EndIf}
  ${IfNot} ${FileExists} "${SAVES}"
    MessageBox MB_OK|MB_ICONINFORMATION "RIDE 5 has no saved game on this PC yet, so the two seasons have nowhere to go.$\r$\n$\r$\nStart RIDE 5 once, get to its main menu and close it. Then come back here and press Next again." /SD IDOK
    Abort
  ${EndIf}
  Call LastChoice
FunctionEnd
Section
  ${IfNot} ${FileExists} "$INSTDIR\ride5\Content\Paks\pakchunk0-WindowsNoEditor.pak"
    DetailPrint "RIDE 5 is not in $INSTDIR"
    SetErrorLevel 3
    Abort "RIDE 5 is not in that folder. Nothing was changed."
  ${EndIf}
  ${IfNot} ${FileExists} "${SAVES}"
    SetErrorLevel 7
    Abort "RIDE 5 has no saved game yet. Start it once, close it, then run this again. Nothing was changed."
  ${EndIf}
  ${If} ${FileExists} "$INSTDIR\${PAK}"
  ${AndIfNot} ${FileExists} "$INSTDIR\BHRmod\installed.txt"
    SetErrorLevel 4
    Abort "Another mod already uses pakchunk999. Move it away first. Nothing was changed."
  ${EndIf}
  Call LastChoice
  InitPluginsDir
  SetOutPath "$PLUGINSDIR\pack"
  File /r "${PACK}\*.*"
  SetOutPath "$PLUGINSDIR\py"
  File /r "${PY}\*.*"
  SetOutPath "$PLUGINSDIR"
  FileOpen $1 "$PLUGINSDIR\choice.txt" w
  FileWriteUTF16LE /BOM $1 "$Rider$\r$\n$Me$\r$\n$Num$\r$\n$Place$\r$\n"
  FileClose $1
  DetailPrint "Building the mod from your game. This takes a few minutes..."
  nsExec::ExecToLog '"$PLUGINSDIR\py\python.exe" -u "$PLUGINSDIR\pack\build_mod.py" "$INSTDIR" "$INSTDIR\BHRmod\build" --choice "$PLUGINSDIR\choice.txt"'
  Pop $0
  ${If} $0 != "0"
    RMDir /r "$INSTDIR\BHRmod\build"
    SetErrorLevel 5
    Abort "The mod could not be built; the reason is in the list above. Your game was not changed."
  ${EndIf}
  ClearErrors
  Delete "$INSTDIR\${PAK}"
  Rename "$INSTDIR\BHRmod\build\pakchunk999-WindowsNoEditor_P.pak" "$INSTDIR\${PAK}"
  ${If} ${Errors}
    SetErrorLevel 6
    Abort "The finished mod could not be put in the Paks folder. Close RIDE 5 and try again."
  ${EndIf}
  RMDir /r "$INSTDIR\BHRmod\build"
  SetOutPath "$INSTDIR\BHRmod"
  File "${PACK}\README.txt"
  SetOutPath "$INSTDIR\BHRmod\season"
  File "${PACK}\season.py"
  File "${PACK}\season.bin"
  File "${PACK}\empty.bin"
  SetOutPath "$INSTDIR\BHRmod\season\scripts"
  File "${PACK}\scripts\seasonlib.py"
  File "${PACK}\scripts\riders.py"
  SetOutPath "$INSTDIR\BHRmod\season\py"
  File "${PYMIN}\*.*"
  SetOutPath "$INSTDIR\BHRmod"
  CopyFiles /SILENT "$PLUGINSDIR\choice.txt" "$INSTDIR\BHRmod\season\choice.txt"
  DetailPrint "Adding the two seasons to your Race Creator competitions..."
  nsExec::ExecToLog '"$INSTDIR\BHRmod\season\py\python.exe" "$INSTDIR\BHRmod\season\season.py" add --choice "$INSTDIR\BHRmod\season\choice.txt"'
  Pop $0
  ${If} $0 != "0"
    MessageBox MB_OK|MB_ICONEXCLAMATION "The bike and tracks are installed, but the two seasons could not be added. Close RIDE 5 and run this installer again to add them." /SD IDOK
    SetErrorLevel 8
  ${EndIf}
  FileOpen $1 "$INSTDIR\BHRmod\installed.txt" w
  FileWrite $1 "CB500 mod pack, version ${VER}"
  FileClose $1
  Delete "$INSTDIR\Uninstall BHR mod.exe"
  WriteUninstaller "$INSTDIR\Uninstall CB500 mod.exe"
SectionEnd
Section Uninstall
  ${If} ${FileExists} "$INSTDIR\BHRmod\installed.txt"
    nsExec::ExecToLog '"$INSTDIR\BHRmod\season\py\python.exe" "$INSTDIR\BHRmod\season\season.py" remove'
    Pop $0
    Delete "$INSTDIR\${PAK}"
    RMDir /r "$INSTDIR\BHRmod\season"
    Delete "$INSTDIR\BHRmod\installed.txt"
    Delete "$INSTDIR\BHRmod\README.txt"
    RMDir "$INSTDIR\BHRmod"
  ${EndIf}
  Delete "$INSTDIR\Uninstall CB500 mod.exe"
SectionEnd

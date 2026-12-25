[Setup]
AppId=CutLedger.Desktop
AppName=CutLedger
AppVersion=0.7.1
AppPublisher=AayuKu
DefaultDirName={localappdata}\Programs\CutLedger
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
DisableWelcomePage=yes
DisableDirPage=yes
DisableReadyPage=yes
DisableProgramGroupPage=yes
DisableFinishedPage=yes
SetupIconFile={#BuildDir}\payload\cutledger.ico
UninstallDisplayIcon={app}\CutLedger.exe
OutputDir=..\..
OutputBaseFilename=CutLedger-Setup-0.7.1-x64
Compression=lzma2/fast
SolidCompression=yes
[Files]
Source: "{#BuildDir}\payload\*"; DestDir: "{app}"; Excludes: "Test7.exe,*.pyc,__pycache__"; Flags: recursesubdirs ignoreversion
[Icons]
Name: "{autoprograms}\CutLedger"; Filename: "{app}\CutLedger.exe"
Name: "{autodesktop}\CutLedger"; Filename: "{app}\CutLedger.exe"
[Run]
Filename: "{app}\CutLedger.exe"; Flags: nowait skipifsilent

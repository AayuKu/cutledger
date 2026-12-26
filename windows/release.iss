[Setup]
AppId=CutLedger.Desktop
AppName=CutLedger
AppVersion=0.7.2
AppPublisher=AayuKu
AppPublisherURL=https://github.com/AayuKu/cutledger
DefaultDirName={localappdata}\Programs\CutLedger
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
DisableWelcomePage=yes
DisableDirPage=yes
DisableProgramGroupPage=yes
DisableFinishedPage=yes
SetupIconFile={#BuildDir}\public\cutledger.ico
UninstallDisplayIcon={app}\CutLedger.exe
OutputDir=..\..
OutputBaseFilename=CutLedger-Setup-0.7.2-x64
Compression=lzma2/fast
SolidCompression=yes
ExtraDiskSpaceRequired=1350000000
Uninstallable=not TestMode
UsePreviousAppDir=no

[Messages]
ReadyLabel1=Install CutLedger for your Windows account
ReadyLabel2a=Stay online while Setup downloads and verifies the video and speech tools. Click Install to continue.

[Files]
Source: "{#BuildDir}\Unpack.exe"; Flags: dontcopy
Source: "{tmp}\ready\*"; DestDir: "{app}"; Flags: external recursesubdirs ignoreversion
Source: "{#BuildDir}\public\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\CutLedger"; Filename: "{app}\CutLedger.exe"; Check: not TestMode
Name: "{autodesktop}\CutLedger"; Filename: "{app}\CutLedger.exe"; Check: not TestMode

[Run]
Filename: "{app}\CutLedger.exe"; Flags: nowait skipifsilent

[Code]
var
  Page: TDownloadWizardPage;
  Prepared: Boolean;
function TestMode: Boolean;
begin
  Result := ExpandConstant('{param:CLTEST|0}') = '1';
end;
procedure InitializeWizard;
begin
  Page := CreateDownloadPage('Downloading CutLedger components', 'Keep your internet connection active until installation finishes.', nil);
  Page.ShowBaseNameInsteadOfUrl := True;
end;
function PrepareToInstall(var NeedsRestart: Boolean): String;
var Code: Integer; Detail: AnsiString;
begin
  Result := '';
  if Prepared then exit;
  Page.Clear;
  #include BuildDir + "\downloads.iss"
  Page.Show;
  try
    try
      Page.Download;
      Page.SetText('Preparing video tools and local analysis libraries…', '');
      ExtractTemporaryFile('Unpack.exe');
      if not Exec(ExpandConstant('{tmp}\Unpack.exe'), '', ExpandConstant('{tmp}'), SW_HIDE, ewWaitUntilTerminated, Code) or (Code <> 0) then begin
        LoadStringFromFile(ExpandConstant('{tmp}\unpack-error.txt'), Detail);
        Result := 'Could not prepare the runtime. Check free disk space. ' + String(Detail);
      end else Prepared := True;
    except
      Result := Page.LastBaseNameOrUrl + ' - ' + GetExceptionMessage;
    end;
  finally
    Page.Hide;
  end;
end;

# Windows x64 public build

For end users see the [installation guide](../docs/INSTALL.md). The public release uses release.iss and public_build.py. The older stage.py and setup.iss are private development tools. Their offline payload must stay local.

## Prepare

Use a new build folder, Python 3.12, Windows curl, .NET Framework 4.8 and Inno Setup 7.1.1. Use trusted inputs and check provenance before a release. Set CUTLEDGER_BUILD to the absolute build folder, RESOLVE_MCP_ROOT to a clean [Resolve MCP](https://github.com/samuelgursky/davinci-resolve-mcp/tree/f06df4336f0d7fca5d2af425509a7342a01e703d) checkout at that commit and ISCC to your compiler executable.

- Extract [WebView2 SDK 1.0.2903.40](https://www.nuget.org/packages/Microsoft.Web.WebView2/1.0.2903.40) under webview/ inside the build folder.
- Put README.md, config.json, model.bin, vocabulary.txt and tokenizer.json from [faster-whisper-tiny](https://huggingface.co/Systran/faster-whisper-tiny/tree/d90ca5fe260221311c53c58e660288d3deb8d356) under tiny/ there.

## Compile

Run from the repository in PowerShell. The output goes one level above the repository.

    $b = $env:CUTLEDGER_BUILD
    $d = "$b\public"
    $csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
    python -B windows/public_build.py $b $env:RESOLVE_MCP_ROOT
    if ($LASTEXITCODE) { throw 'Staging failed' }
    & $csc /target:winexe /platform:x64 "/win32icon:$d\cutledger.ico" "/out:$d\CutLedger.exe" "/r:$d\Microsoft.Web.WebView2.Core.dll" "/r:$d\Microsoft.Web.WebView2.WinForms.dll" /r:System.Web.Extensions.dll windows\Launcher.cs
    if ($LASTEXITCODE) { throw 'Launcher build failed' }
    & $csc /target:winexe /platform:x64 "/out:$b\Unpack.exe" /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll windows\Unpack.cs
    if ($LASTEXITCODE) { throw 'Extractor build failed' }
    & $env:ISCC "/DBuildDir=$b" windows\release.iss

The [third-party inventory](THIRD-PARTY.md) explains which files ship inside the installer. Only publish the compiled release installer and its checksum. Do not upload the installed folder, the private payload or reports.

## Test

To test the Scripts menu alongside an older version without that menu, pass `/DPreview` to ISCC. This creates a separate local preview with its own uninstall entry and no desktop shortcuts. Only one build should own the Resolve menu entry at a time. Uninstall the preview before installing a release with the same menu. The default build uses the normal CutLedger application ID. Both install the script for the current user. The /CLTEST=1 mode skips script and registry registration.

Run `python -B windows/test_menu.py "path to installed app"` to exercise the packaged connector against an in-memory sample. It checks blocked write calls, timeline detection, report generation and session cleanup. For a live test, restart Resolve and launch CutLedger from Workspace → Scripts with a timeline open.

Use a fresh directory with /CLTEST=1 /VERYSILENT /NORESTART /SUPPRESSMSGBOXES /DIR="absolute path" to suppress shortcut creation and uninstall registration. Run the following from the repository in a new PowerShell window, using the actual install path. The smoke test creates synthetic media and checks detection, audio analysis, speech timing and MCP tool discovery without reading a timeline.

    $env:Path = "$env:SystemRoot\System32;$env:SystemRoot"
    $env:HF_HUB_OFFLINE = "1"
    & "$env:LOCALAPPDATA\Programs\CutLedger\runtime\python.exe" -B windows/smoke.py

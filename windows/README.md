# Private Windows x64 build

Use an empty build directory and a trusted CPython 3.12 x64 installation with packaging, Pillow, scikit-learn (for the Microsoft runtime DLL), numpy, opencv-python and faster-whisper installed. Supply a reviewed davinci-resolve-mcp 5.14.65 checkout with its own clean Python 3.12 venv and a Gyan FFmpeg 9.1 full build directory. The package includes files from both environments. Inspect components.txt and licenses before distribution.

Extract the Microsoft.Web.WebView2 1.0.2903.40 NuGet package into webview/ in the build folder. The target requires the Windows WebView2 Runtime. Place config.json, vocabulary.txt, tokenizer.json, model.bin and README.md from Systran/faster-whisper-tiny revision d90ca5fe260221311c53c58e660288d3deb8d356 under an empty build folder in tiny/. The staging script checks the weight digest. Set the four environment variables below to absolute paths. Run PowerShell from the project root.

    $build = $env:CUTLEDGER_BUILD
    python -B windows/stage.py $build $env:RESOLVE_MCP_ROOT $env:FFMPEG_ROOT
    if ($LASTEXITCODE) { throw 'Staging failed' }
    & "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /target:winexe /platform:x64 "/win32icon:$build\payload\cutledger.ico" "/out:$build\payload\CutLedger.exe" "/r:$build\payload\Microsoft.Web.WebView2.Core.dll" "/r:$build\payload\Microsoft.Web.WebView2.WinForms.dll" /r:System.Web.Extensions.dll windows\Launcher.cs
    if ($LASTEXITCODE) { throw 'Launcher build failed' }
    & $env:ISCC "/DBuildDir=$build" windows\setup.iss

Use Inno Setup 7.1.1. The unsigned installer goes one level above the project. Keep the staging folder private. Verify installed behavior on clean Windows before public release. Collect required license notices, corresponding sources and redistribution permissions for all included components before sharing binaries. The project MIT license applies to CutLedger code only.

## Installed test

Run from the project root in a fresh PowerShell window. This generates a temporary two-second test clip, verifies freeze, black and silence detection, exercises local speech timing, checks MCP tool discovery and creates a hidden review window. No timeline is read.

    $env:Path = "$env:SystemRoot\System32;$env:SystemRoot"
    $env:HF_HUB_OFFLINE = "1"
    & "$env:LOCALAPPDATA\Programs\CutLedger\runtime\python.exe" -B windows/smoke.py

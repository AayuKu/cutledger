# Install CutLedger on Windows

You need a 64-bit Windows PC, an internet connection for setup and about 2 GB of free space. You can try the app without a GitHub account, DaVinci Resolve or an AI key.

## 1. Download

[![Download for Windows x64](download.svg)](https://github.com/AayuKu/cutledger/releases/download/v0.7.2/CutLedger-Setup-0.7.2-x64.exe)

Open **Downloads** and find **CutLedger-Setup-0.7.2-x64.exe**. If you downloaded a ZIP by mistake, use the button above.

## 2. Install

Double-click the installer. Select **Install** and stay online until setup finishes. It downloads about 277 MB of tools from Python.org, GitHub and PyPI and checks the files automatically. You do not need to install Python or type commands.

The installer is unsigned. Windows may show a warning. If you are unsure, cancel and check the [official release](https://github.com/AayuKu/cutledger/releases/tag/v0.7.2) and its SHA-256 checksum. Keep Windows security protections enabled.

## 3. Try the sample

CutLedger opens automatically. You can also open it from the desktop or Start menu. Click **Demo & snapshot** on the left. The sample edit is called **After hours**.

![The sample timeline with its checklist](demo.png)

Find the **Picture gap** row. Click the timecode to copy it. A flag means “take a look here”. It could be an intentional cut or fade.

## 4. Check your own video

1. Click **Scan video**.
2. Pick an exported MP4 or MOV and click **Open**.
3. Wait for the report. Click a time in the list below the player and press Play to check the moment.

![Video report using a synthetic test clip](scan.png)

Your report saves automatically. Click **Home** to find it again under **Recent reports**.

## Optional features

- **Review timeline** reads the current edit in DaVinci Resolve. Open Resolve and your timeline first, then press **Refresh** in CutLedger. When the name appears, click **Review active timeline**. Live review needs working scripting access or a compatible [Resolve bridge](https://github.com/samuelgursky/davinci-resolve-mcp). Exported video scans work without that connection.
- **AI review** requires a separate FreeLLMAPI gateway and key. Check the provider and quota before approving uploads. Local video scans work without AI.

## If something goes wrong

| What you see | What to do |
|---|---|
| Setup cannot download a file | Check your internet connection and try again. If a hash check fails repeatedly, stop and [report the filename](https://github.com/AayuKu/cutledger/issues). |
| The app needs WebView2 | Install Microsoft's [Evergreen WebView2 Runtime](https://developer.microsoft.com/en-us/microsoft-edge/webview2/) and reopen CutLedger. |
| Missing MSVCP140.dll | Install Microsoft's [Visual C++ x64 runtime](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist) and try again. |
| No timeline detected | Use **Scan video** to check an export, or check Resolve scripting and click **Refresh**. |

To uninstall, open **Windows Settings → Apps → Installed apps**, find **CutLedger** and choose **Uninstall**. Your reports stay on your PC. Use **Reports folder** in CutLedger to find them before uninstalling. Keep reports private because they can contain clip names and notes.

# CutLedger

Review DaVinci Resolve edits locally, with an optional FreeLLMAPI vision pass. Find uncovered frames across stacked tracks, compare source ranges, export review notes and scan a finished render. The Resolve integration reads timeline information without changing the edit.

![CutLedger showing the fictional After hours edit with six review flags](review.png)

## Try the demo in a minute

1. Select **Code → Download ZIP** on GitHub and extract the folder.
2. Open **index.html** in a browser. The demo works offline without Resolve, Python or an API key.
3. Choose **Picture gap** to find a missing frame. Click the timecode to copy it.

For your own footage, see the [desktop launcher](#desktop-launcher) and [render checks](#check-a-finished-render). This first public version ships as source. The Windows installer is still in private testing.

## Windows x64 preview

[Windows build instructions](windows/README.md) are available for developers. The following describes the packaged preview.

Run CutLedger Setup once. It installs for your account and adds desktop and Start menu shortcuts. Open a timeline in Resolve, launch CutLedger and click **Review active timeline**. The app checks the current timeline again at review time. Use **Refresh** after switching edits. **Scan video** takes one exported file. The built-in viewer uses the Microsoft Edge WebView2 Runtime. Reports appear inside the app. **Home** lists the latest 50 reports. **Reports folder** opens %LOCALAPPDATA%\CutLedger\Reports, which also holds timeline JSON snapshots. Reports may include clip names and notes. They remain on disk after uninstall. The AI tab requires explicit confirmation before sending frames. The default gateway URL is editable. The separate Python source launcher below still uses a browser.

The installer includes Python, Tcl/Tk, FFmpeg, FFprobe, the Resolve MCP server and the local analysis libraries. Optional speech timing uses the packaged faster-whisper Tiny CPU model. No separate pip install or model download is needed. Live capture requires Resolve with working scripting access or a compatible bridge. Cloud review requires your own running FreeLLMAPI gateway URL and key. The instructions below for installing dependencies apply to source users.

## Automatic model picker

The desktop AI screen looks up the authenticated ready catalog after you pause typing. Only five exact Google model IDs are eligible. The two Flash-Lite options are first, followed by Gemini 3.5, 3.7 and 3.8 Flash. FreeLLMAPI unified catalogs also need a connected Google provider. When the gateway omits vision flags, the shortlist uses known image-input models from [Models.dev](https://models.dev/). A catalog match cannot guarantee quota or image support on a particular route. CutLedger tests the chosen Google route with a synthetic image before sending video samples. Refresh models to check availability again.

## Start in a browser

Open **index.html** in the extracted folder. No build or server is needed. The demo includes six review flags across four tracks. Try selecting **Picture gap** in the filter. The missing frame falls at **01:00:03:18**. Click the timecode to copy it, tick the row and use **Unreviewed only** to hide it.

- **Review** groups possible problems into a checklist. Changing the short-cut threshold recalculates it. Review ticks last until you open another snapshot or reload. Export CSV to preserve the current filtered view.
- **Clips** shows the source frame range and timeline timecodes separately. A source frame is counted at the source rate. All out points are exclusive.
- **Markers** converts timeline-relative offsets to timeline timecodes and includes notes in the CSV.
- **EDL inspector** works without MCP. See the [EDL guide](EDL.md) for the CMX 3600 workflow and its limits.

## Desktop launcher

With Python 3.10+ and Tk installed, run `python desktop.py`. Choose a private report folder outside the repository. Keep the project folder together. The HTML reports open in your browser.

### Capture the active timeline

Use a trusted local davinci-resolve-mcp installation exposing the compound tools timeline and timeline_markers. Open your project and make the intended timeline active. Start the in-app bridge if your setup requires it. Keep that timeline active until the check completes.

The launcher runs the selected MCP server locally. Only choose a server script you trust. Set CUTLEDGER_SERVER to its src/server.py and CUTLEDGER_PYTHON to its environment's Python executable, or select the script when prompted and launch desktop.py with a Python environment containing the server dependencies. Set DAVINCI_RESOLVE_BRIDGE=1 if your installation requires bridge mode.

For command-line capture, run this with the server's Python environment and a new output path.

```sh
python capture.py "/path/to/davinci-resolve-mcp/src/server.py" "../private-review.json"
```

Open the JSON in index.html. The launcher also creates an HTML copy. Refresh by capturing again. The capture makes four read calls, for timeline structure, rate, markers and current timeline identity. No edits, relinks or marker writes are requested.

### Check a finished render

Install FFmpeg and FFprobe on PATH, then choose **Scan a rendered video** or run the following command.

```sh
python render_check.py "my-export.mp4" "../render-review.html"
```

Choose the same file in the report to enable local playback. Click a start time to seek to a quarter second before a flag. Browser codec support varies. The report contains the filename and findings, without a copy of the video.

## Deep review

### Framing and caption checks

Use Deep with a matching snapshot for measured title durations. The toolkit asks the vision model to transcribe visible title overlays. It accepts text only for a known title start overlapping that sheet. Verify spelling and simultaneous titles by eye. For each recognized title it suggests the longest of 0.50 seconds, one second per three words, or one second per 15 non-space characters, rounded up to a whole frame. These are conservative editorial defaults. Very short generated titles are flagged even if the transcription fails. The detector cannot measure full-opacity time or read baked-in captions from the snapshot.

Motion checks track local image features inside shots on V1, or between inferred cuts without a snapshot. A sustained movement and reversal can trigger a wider 16-frame review instead of a consecutive burst. When an initial frontal face is detected, the toolkit follows features toward the frame edge. Losing most tracked points near an edge raises a separate warning even if the AI reports no problem. It does not identify people. Motion blur, profile views and deliberate pans can affect results. A slow one-way drift may be missed.

Install optional dependencies with `python -m pip install -r requirements-deep.txt`. Use a trusted local, constant-frame-rate render up to three minutes. Open **AI review via FreeLLMAPI** in the desktop launcher. Choose **Deep**, pick a style and select the render. Choose a matching CutLedger snapshot when prompted or cancel the snapshot picker to estimate hard cuts visually. Check the edit version yourself. Duration and rate checks cannot distinguish different edits with identical lengths.

- **Scene sampling.** The first pass selects up to 96 frames. Frames on both sides of video and title boundaries take priority. Remaining samples fill long intervals. If the boundary list exceeds the budget it is subsampled. The report shows coverage.
- **Style.** Choose Goofy, Cinematic, Anime, Gaming, Montage or Dialogue. Style changes the critique prompt, without changing measured durations or source overlaps.
- **Timeline context.** Snapshot mode supplies anonymous video track ranges and durations. Local checks look for short titles, uncovered frames, single-frame holds, source overlap, mirrored repeats, monochrome changes and dark ramps. These are metadata and pixel inferences. The app does not read a full Resolve effects or transition graph.
- **Sound.** FFmpeg decodes a local mono mix. Silero VAD via faster-whisper estimates vocal intervals. Spectral flux estimates an overall pulse grid, and the report counts V1 cuts within 80 ms. Quiet music, tempo changes and singing can mislead these measurements. No raw audio or transcript is sent. For optional local word timing, install `openai-whisper` and cache the official Tiny model at `~/.cache/whisper/tiny.pt` before enabling the checkbox. Word counts and possible mid-word cuts stay local. The default pass does not transcribe words.
- **Verification.** Up to three priority windows get 16 frames each. Short shots, title duration, camera motion, source reuse and uncovered frames compete with AI timestamps. Nearby flags share a window. The earlier model comments are not passed to the verifier. Scores in the report are the model's subjective confidence, not calibrated probabilities. Evidence and inferred intent can disagree.
- **Privacy and cost.** Deep sends a synthetic probe and up to nine JPEG sheets (144 tiles total, including repeats) plus numeric context and style. Each begins at the approved gateway. Cloud services may retain input or use paid quota. Prefer a provider-qualified model ID when privacy requires one provider. Google Gemini requests require a matching route header. The header is checked after each response, so use only a trusted gateway.

## Optional AI review via FreeLLMAPI

The browser tools and technical scans work offline. Only the desktop AI option connects to a gateway. It works on an existing video file and never needs access to Resolve.

1. Start your [FreeLLMAPI gateway](https://github.com/tashfeenahmed/freellmapi) and configure a vision provider. Confirm which providers may process your footage, what they retain and which quota applies. A local gateway can still send images to a cloud service.
2. Run `python desktop.py` with Tk, FFmpeg and FFprobe available. Choose **AI review via FreeLLMAPI**. Enter the gateway URL ending in `/v1`. The default is `http://127.0.0.1:3001/v1`. Change the port to match your installation, or set CUTLEDGER_GATEWAY to the base URL. Remote gateways require HTTPS.
3. Enter a **unified gateway key** from the gateway's Keys page. The supported models load automatically. Use **Refresh models** to retry. This step sends no footage. The key is held in memory for the window session. Changing the endpoint clears the field. Use only a trusted gateway.
4. Pick a vision model. Only the supported Gemini shortlist appears. Bare IDs starting with `gemini-` are sent as `google:gemini-…`. This requires a gateway supporting provider-qualified IDs and a matching X-Routed-Via header.  Your gateway controls routing. Confirm your provider restrictions there before using private media.
5. Choose 9, 27 or 45 samples. Select a video. The Windows app saves the report automatically. Check the destination and model before approving. The synthetic red-image test runs first. If it fails, no video frames are sent. Each subsequent request carries one 3 × 3 JPEG with nine reduced stills and approximate elapsed times. The 45-frame option uses six requests including the probe. No audio, filename or original video is included in those requests.
6. Review the report locally. Token figures come from individual gateway responses and exclude the probe. They are not a billing estimate. Each completed sheet is saved immediately. If a later request fails, completed sheets remain in a partial report. Stop takes effect between requests. There is no automatic retry.

Choose Deep instead of a uniform sample count for the two-pass workflow above. Fast cuts, single-frame glitches and action repeated across sheets can still be missed. Timing and model judgments can be wrong. Use the local render and timeline checks as well.

### Testing and contributions

Run `python -B -m unittest discover` and `node --test test.cjs review.test.cjs`. The vision tests use a loopback HTTP server and a dummy credential. No API subscription, footage or live Resolve project is required. When reporting issues, use synthetic examples and redact credentials, file paths, provider responses and project names. Check staged files before committing. Ignore rules cannot protect secrets pasted into source files.

## How to interpret a flag

| Check | What to verify |
| --- | --- |
| Picture or audio gap | No item covers the range on any track of that type. Look for one-frame holes, intentional pauses or missing tails. |
| Overlap | Two items intersect on one track. Check transitions and audio layering. |
| Source reuse | Video items sharing a source ID and rate intersect in source frames. One example is shown per detected overlap. Retimes may change which frames appear. |
| Mixed FPS or short cut | Check playback cadence or a possible flash. Defaults to fewer than 12 timeline frames. |
| Missing file or unverified | Confirm drives, image sequences, proxies and nested media in Resolve. A present file can still fail to decode. |
| Render flags | Inspect fades, stills and quiet passages. Near black requires 98% dark pixels. Freeze and silence use 0.5 s thresholds at −60 and −50 dB respectively. |

The timeline map uses item positions, including any disabled items returned by the server. It cannot resolve mute, opacity, nested edits, compositing or actual pixel coverage. Snapshot times use the displayed start timecode and frame offsets. Semicolons indicate drop frame. Common rates from 23.976 to 120 are supported. Capture expects integer frame positions and complete MCP structure data.

The render pass checks the first video and first audio stream. Times are approximate elapsed seconds relative to each stream's start. The last detected black frame can be reported as the end. Do a playback pass before delivery.

## Privacy and testing

Snapshots omit media paths and Resolve identifiers but retain names and marker notes. Desktop HTML may include a local link to the EDL inspector. Keep snapshots, reports and exports private. Use invented names and synthetic cases for bug reports.

Run `node --test test.cjs review.test.cjs` with Node 20+ and `python -m unittest test_tools` with Python and Tk. No Resolve session is needed for these tests. For changes to capture, compare the clip count, boundaries and marker offsets with a disposable test timeline.

Independent project by [AayuKu](https://github.com/AayuKu). MIT license.

Version 0.2.1 identifies native Text+ titles without source paths or media IDs as generated. Recapture older snapshots to refresh their file status.

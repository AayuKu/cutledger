# CutLedger

Inspect a DaVinci Resolve edit decision list (EDL) in your browser. Find flash frames, match timeline positions to source timecodes and hand off selected cuts as CSV. The app runs locally, without network requests, dependencies or access to your Resolve project.

![CutLedger showing a six-cut demo with two short cuts highlighted](preview.png)

## Try it

1. Download and extract the project ZIP. Double-click **edl.html** in the extracted folder.
2. In the demo, tick **Short only**. You should see Salt spray (10 frames) and Shutter (6 frames).
3. Click **Export CSV** to save those two rows. Clear the checkbox to see all six again.

## Use your edit

1. In Resolve, export a **CMX 3600 EDL** for the video track you want to check. Include clip names if available.
2. Open the EDL in CutLedger and set **FPS** to match your timeline. The default is 24. EDL files often omit the actual rate, so a wrong selection can produce plausible but incorrect results.
3. Search by clip name or event number. The orange segments mark cuts strictly shorter than your frame threshold. Hover a segment for its name and duration.
4. Review warnings before exporting. The summary and strip cover all parsed cuts in file order. CSV includes only visible rows. Import timecode and event columns as text in spreadsheets to preserve leading zeros.

**Source in/out** are timecodes from the source reel, which may start above zero. **Timeline in/out** are positions in the edit. Out points are exclusive. For example, a cut from 01:00:00:00 to 01:00:00:10 lasts ten frames.

## EDL scope

- Designed for UTF-8 CMX-style video cuts up to 5 MB. Uses reel IDs when clip names are missing. Ignores audio-only events. Unsupported transitions and invalid numeric events can leave gaps in the results.
- Supports non-drop timecode and 29.97/59.94 drop frame. The FCM header takes precedence over semicolons. Source and record use the same rate and counting mode.
- Durations use timeline frames. Total time sums cuts without gaps. Motion events or unequal durations trigger a speed check. No retime reconstruction, midnight rollover, track compositing or media verification.
- Tested with synthetic examples. Real-world exports may have other formats. Check against Resolve before using for a conform.

## Contributing

Run `node --test test.cjs review.test.cjs` with Node.js 20 or later. No install step is required. For parser changes, include a small synthetic EDL case and expected frame counts. For bug reports, include the browser, export settings and FPS. Replace client names, paths and footage identifiers with fictional values.

Independent project by [AayuKu](https://github.com/AayuKu). MIT license.

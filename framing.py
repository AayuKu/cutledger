"""Review cues, not automatic edits. Frame ranges are zero-based and end-exclusive."""
import math
import re
import cv2
import numpy as np


def displacement(before, after):
    """Median sparse optical flow in units of image width and height."""
    points = cv2.goodFeaturesToTrack(before, 80, .01, 4)
    if points is None or len(points) < 8:
        return (0., 0.)
    dest, ok, err = cv2.calcOpticalFlowPyrLK(
        before, after, points, None, winSize=(11, 11), maxLevel=2)
    valid = (ok.ravel() > 0) & (err.ravel() < 28)
    vectors = (dest - points).reshape(-1, 2)[valid]
    if len(vectors) < 6:
        return (0., 0.)
    return np.median(vectors, axis=0) / [before.shape[1], before.shape[0]]


def excursion(steps, fps):
    """Find a sustained move followed by opposite motion within the same shot."""
    path = np.cumsum(np.vstack(([0., 0.], steps)), axis=0)
    span = max(4, round(.6 * fps))
    lag = max(2, round(.25 * fps))
    look = round(1.7 * fps)
    best = None
    for peak in range(span, len(path)-lag):
        start = peak-span
        move = path[peak] - path[start]
        dist = float(np.linalg.norm(move))
        if dist < .58:
            continue
        unit = move / dist
        if np.count_nonzero(steps[start:peak] @ unit > .012) < 4:
            continue
        back = (path[peak] - path[peak+lag:peak+look+1]) @ unit
        end = peak + lag + int(np.argmax(back))
        returned = float(back.max())
        if returned < max(.32, .33 * dist):
            continue
        if np.count_nonzero(steps[peak:end] @ unit < -.012) < 3:
            continue
        score = min(dist, 2.) * min(returned, 1.)
        if best is None or score > best[0]:
            best = (score, start, peak, end)
    return best


def drift_windows(frames, bounds, fps):
    result = {}
    gray = [cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) for frame in frames]
    for a,b in zip(bounds, bounds[1:]):
        if b-a < max(16, round(fps*1.2)):
            continue
        steps = np.array([displacement(gray[i-1],gray[i]) for i in range(a+1,b)])
        match = excursion(steps, fps)
        if match:
            strength, start, peak, end = match
            left = max(a, a+start-round(.35*fps))
            right = min(b-1, a+end+round(.4*fps))
            if right-left >= 15:
                result[a+peak] = (strength,np.linspace(left,right,16).round().astype(int).tolist())
    return result


def reading_budget(text, frames, fps):
    """Conservative house thresholds for short captions, not language standards."""
    if fps <= 0 or frames < 1 or not text.strip():
        raise ValueError('Caption needs text, a positive duration and a frame rate.')
    words = len(re.findall(r'\w+', text, flags=re.UNICODE))
    chars = sum(not c.isspace() for c in text)
    duration = frames/fps
    target = max(.5, chars/15, words/3)
    return dict(seconds=duration, chars=chars, words=words, cps=chars/duration,
                target_frames=math.ceil(target*fps), short=duration < target)


def caption_checks(clips, batches, fps):
    """Accept one transcript per real title start, constrained to the visible sheet."""
    titles = {a:b-a for a,b,_,_,_,_,title in clips if title}
    observed = {}
    for batch in batches:
        for f,text in re.findall(r'(?im)^\s*CAPTION\s+F(\d{1,8})\s*\|\s*([^\n]{1,180})$', batch['text']):
            f = int(f)
            if f not in titles or not any(f <= i < f+titles[f] for i in batch['frames']):
                continue
            if text.strip() and text.strip().upper() not in ('UNKNOWN','UNREADABLE'):
                observed[f] = text.strip()
    lines = []
    for f,length in sorted(titles.items()):
        prefix = f'{f/fps:.3f}s · F{f} · {length}f ({length/fps:.3f}s)'
        if f not in observed:
            lines.append(prefix + (' · CHECK below 0.50s floor' if length/fps < .5 else ' · Verify wording manually'))
            continue
        text = observed[f]
        b = reading_budget(text,length,fps)
        flag = 'CHECK' if b['short'] else 'Within timing budget'
        lines.append(f'{prefix} · {flag} · “{text}” · {b["cps"]:.1f} non-space chars/s · '
                     f'target ≥{b["target_frames"]}f')
    return lines


def face_exit(frames, group):
    """Track facial features to an edge without inferring identity or intent."""
    detector = cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
    if detector.empty():
        return None

    def gray(i):
        return cv2.resize(cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY), (192,240))

    start = group[0]
    prev = gray(start)
    boxes = detector.detectMultiScale(cv2.equalizeHist(prev), 1.05, 4, minSize=(38,38))
    if not len(boxes):
        return None
    x,y,w,h = max(boxes, key=lambda b: b[2])
    mask = np.zeros_like(prev)
    mask[y:y+h,x:x+w] = 255
    pts = cv2.goodFeaturesToTrack(prev, 90, .005, 4, mask=mask)
    if pts is None or len(pts)<10:
        return None
    initial=len(pts)
    direction=None
    for i in range(start+1,group[-1]+1):
        cur=gray(i)
        nxt,status,err=cv2.calcOpticalFlowPyrLK(prev,cur,pts,None,winSize=(17,17),maxLevel=3)
        inside=(nxt[:,:,0]>=0)&(nxt[:,:,0]<192)&(nxt[:,:,1]>=0)&(nxt[:,:,1]<240)
        keep=(status>0)&(err<30)&inside
        pts=nxt[keep.ravel()]
        if len(pts)<max(4,.2*initial):
            if direction:
                return i,direction
            break
        cx,cy=np.median(pts.reshape(-1,2),axis=0)/[192,240]
        distances=[cx,1-cx,cy,1-cy]
        if min(distances)<.15:
            direction=['left','right','top','bottom'][int(np.argmin(distances))]
        elif min(distances)>.25:
            direction=None
        prev=cur
    return None

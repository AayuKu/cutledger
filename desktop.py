"""Local launcher for the browser tools and optional integrations."""
from pathlib import Path
from datetime import datetime
import base64
import json
import os
import subprocess
import sys
import threading
import webbrowser
from render_check import scan, report

ROOT = Path(__file__).resolve().parent


def standalone(snapshot):
    page = (ROOT / 'index.html').read_text('utf-8-sig')
    page = page.replace('<link rel="stylesheet" href="review.css">',
                        '<style>'+(ROOT / 'review.css').read_text('utf-8-sig')+'</style>')
    page = page.replace('href="edl.html"', 'href="'+(ROOT / 'edl.html').as_uri()+'"')
    for name in ['review.js', 'app.js']:
        page = page.replace(f'<script src="{name}"></script>',
                            '<script>'+(ROOT / name).read_text('utf-8-sig')+'</script>')
    payload = base64.b64encode(json.dumps(snapshot, ensure_ascii=True).encode()).decode()
    return page.replace('</body>', "<script>try{load(JSON.parse(atob('"+payload+
                        "')))}catch(e){document.body.textContent=e.message}</script></body>")


def save(path, text):
    with path.open('x', encoding='utf-8') as f:
        f.write(text)


def launch():
    import tkinter as tk
    from tkinter import filedialog, messagebox
    from vision_ui import open_review
    window = tk.Tk()
    bundled = Path(sys.prefix).parent if (Path(sys.prefix)/'python312._pth').exists() else None
    if bundled:
        window.iconbitmap(str(bundled/'cutledger.ico'))
    window.title('CutLedger • 0.7.2')
    window.configure(bg='#101318', padx=26, pady=24)
    window.resizable(False, False)
    status = tk.StringVar(value='Local analysis  •  Cloud review is optional')
    buttons = []

    def task(action):
        if action == "vision":
            return open_review(window)
        if action in ('index.html', 'edl.html'):
            webbrowser.open((ROOT/action).as_uri())
            return
        if action == 'render':
            source = filedialog.askopenfilename(title='Choose a local video render')
            if not source:
                return
        else:
            server = str(bundled/'resolve/src/server.py') if bundled else os.getenv('CUTLEDGER_SERVER') or filedialog.askopenfilename(
                title='Choose your trusted Resolve MCP src/server.py (will run locally)')
            if not server:
                return
            python = str(bundled/'runtime/python.exe') if bundled else os.getenv('CUTLEDGER_PYTHON', sys.executable)
        dest = filedialog.askdirectory(title='Choose a private folder for reports')
        if not dest:
            return
        base = Path(dest)/datetime.now().strftime('CutLedger-%Y%m%d-%H%M%S')
        target = base.with_suffix('.html')
        status.set('Checking… Keep this window open.')
        for button in buttons:
            button.configure(state='disabled')
        errors = []

        def work():
            try:
                if action == 'render':
                    path = Path(source)
                    save(target, report(path, scan(path)))
                else:
                    data = base.with_suffix('.json')
                    subprocess.run([python, "-B", str(ROOT/'capture.py'), server, str(data)],
                                   check=True, timeout=120, creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                    save(target, standalone(json.loads(data.read_text('utf-8'))))
            except Exception as exc:
                errors.append(str(exc))

        worker = threading.Thread(target=work)
        worker.start()

        def poll():
            if worker.is_alive():
                window.after(200, poll)
                return
            for button in buttons:
                button.configure(state='normal')
            if errors:
                status.set('Check dependencies and file access.')
                messagebox.showerror('Could not complete check', errors[0])
            else:
                status.set('Saved '+target.name)
                webbrowser.open(target.as_uri())
        poll()

    tk.Label(window, text='///  CutLedger', fg='#7cede0', bg='#101318',
             font=('Segoe UI', 20, 'bold')).pack(anchor='w', pady=10)
    for title, action in [('Review active Resolve timeline', 'capture'),
                          ('Scan a rendered video', 'render'),
                          ('Open demo or snapshot', 'index.html'),
                          ('Inspect an EDL', 'edl.html'), ('AI review via FreeLLMAPI', 'vision')]:
        b = tk.Button(window, text=title, width=36, command=lambda a=action: task(a),
                      font=('Segoe UI', 11), bg='#222b38', fg='white', relief='flat', pady=8)
        b.pack(pady=4)
        buttons.append(b)
    tk.Label(window, textvariable=status, bg='#101318', fg='#a9b5c9').pack(pady=10)
    window.mainloop()


if __name__ == '__main__':
    launch()

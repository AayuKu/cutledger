"""Desktop-only key entry. The offline HTML app never receives credentials."""
import os
from pathlib import Path
import queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import webbrowser

from vision import Gateway, ReviewError, ReportWriter, review


def open_review(parent):
    win = tk.Toplevel(parent)
    win.title('CutLedger • FreeLLMAPI')
    win.configure(bg='#101318', padx=24, pady=18)
    win.transient(parent)
    win.grab_set()
    win.resizable(False, False)
    status = tk.StringVar(value='Paste your key to look up available Google models.')
    url = tk.StringVar(value=os.getenv('CUTLEDGER_GATEWAY', 'http://127.0.0.1:3001/v1'))
    secret = tk.StringVar()
    model = tk.StringVar()
    count = tk.StringVar(value='27')
    style = tk.StringVar(value='Goofy')
    events = queue.Queue()
    running = False

    def label(text, color='#b8c4d6', size=10):
        tk.Label(win, text=text, font=('Segoe UI',size), bg='#101318', fg=color,
                 justify='left', wraplength=460).pack(anchor='w', pady=(8,3))

    label('///  AI video review', '#79ecdc', 17)
    label('FreeLLMAPI gateway URL • Use your trusted /v1 endpoint')
    endpoint = ttk.Entry(win, textvariable=url, width=61)
    endpoint.pack(fill='x')
    label('Unified key • held in memory until this window closes')
    field = ttk.Entry(win, textvariable=secret, show='*', exportselection=False)
    field.pack(fill='x')
    url.trace_add('write', lambda *_: secret.set(''))
    label('Available Google Gemini models')
    picker = ttk.Combobox(win, textvariable=model, state="readonly")
    picker.pack(fill='x')
    label('Only supported Google routes are shown. Refresh if availability changes.')
    label('Uniform samples or Deep • scene cuts, audio metrics and second pass')
    amount = ttk.Combobox(win, textvariable=count, values=('9','27','45','Deep'), state='readonly')
    amount.pack(fill='x')
    label('Deep style • optional snapshot selected after choosing your video')
    styles = ttk.Combobox(win, textvariable=style, state='readonly',
                          values=('Goofy','Cinematic','Anime','Gaming','Montage','Dialogue'))
    styles.pack(fill='x')
    speech = tk.BooleanVar(value=False)
    word_check = ttk.Checkbutton(win,text='Deep only · optional local Whisper word timing',variable=speech)
    word_check.pack(anchor='w',pady=4)
    label('Cloud review sends stills to the gateway and providers. They may retain images or charge for usage. No raw audio, paths or Resolve access.')
    actions = tk.Frame(win, bg='#101318')
    actions.pack(fill='x', pady=12)
    tk.Label(win, textvariable=status, wraplength=460, fg='#79ecdc',
             bg='#101318', justify='left').pack(anchor='w')

    def close():
        if running:
            messagebox.showinfo('Review running','Wait for the current request to finish or stop after this sheet.',parent=win)
            return
        secret.set('')
        win.destroy()

    stop = threading.Event()

    def begin(test):
        nonlocal running
        if running:
            return
        try:
            client = Gateway(url.get(),secret.get())
        except ReviewError as err:
            status.set(str(err))
            return
        choice = model.get().strip()
        deep = count.get() == 'Deep'
        frames = 144 if deep else int(count.get())
        selected_style = style.get()
        timing = speech.get()
        snapshot = None
        if not test:
            if not choice:
                status.set('Choose a model first.')
                return
            source = filedialog.askopenfilename(parent=win,title='Choose your local video')
            if not source:
                return
            if deep:
                snapshot = filedialog.askopenfilename(parent=win,
                    title='Matching CutLedger JSON • Cancel for visual cut detection',
                    filetypes=[('CutLedger snapshot','*.json')]) or None
            output = filedialog.asksaveasfilename(parent=win, title='New private report outside the repository',
                       defaultextension='.html', filetypes=[('HTML report','*.html')], initialfile='Vision-review.html')
            if not output:
                return
            if Path(output).exists() or Path(output).suffix.lower()!='.html':
                status.set('Choose a new .html file. Existing files are never overwritten.')
                return
            route = 'google:'+choice if choice.startswith('gemini-') else choice
            payload = (f'Up to 144 stills in 9 sheets, {selected_style} style, anonymous cut timings '
                       'and audio measurements' if deep else f'{frames} reduced stills in {frames//9} sheets')
            if not messagebox.askyesno('Approve cloud review',
                    f'{Path(source).name}\n{client.base}\nRoute: {route}\n\n'
                    f'Send a synthetic test image and {payload}? '
                    'The provider may retain images or use paid quota. No sound is sent.', parent=win):
                return
        running = True
        stop.clear()
        for widget in controls:
            widget.configure(state='disabled')
        cancel.configure(state='normal' if not test else 'disabled')
        status.set('Connecting…')

        def progress(text):
            if stop.is_set():
                raise ReviewError('Stopped. Completed requests may have used quota.')
            events.put(('progress',text))

        def worker():
            try:
                if test:
                    events.put(('models',client.models()))
                else:
                    if deep:
                        try:
                            from deep_review import deep_review
                            import faster_whisper.vad
                        except ImportError:
                            raise ReviewError('Install the optional requirements-deep.txt dependencies first.')
                        data = deep_review(client,choice,Path(source),selected_style,snapshot,
                                           progress,ReportWriter(output),speech=timing)
                    else:
                        data = review(client,choice,Path(source),frames,progress,ReportWriter(output))
                    events.put(('report',(output, bool(data.get('incomplete')))))
            except ReviewError as err:
                events.put(('error',str(err)))
            except Exception:
                events.put(('error','Could not complete review. Check files and gateway access.'))

        def poll():
            nonlocal running
            try:
                kind, value = events.get_nowait()
            except queue.Empty:
                win.after(120,poll)
                return
            if kind=='progress':
                status.set(value)
                win.after(50,poll)
                return
            running = False
            for widget in controls:
                widget.configure(state='normal')
            picker.configure(state='readonly')
            amount.configure(state='readonly')
            styles.configure(state='readonly')
            cancel.configure(state='disabled')
            if kind=='models':
                picker.configure(values=value)
                model.set(value[0] if value else "")
                status.set(f'Connected · {len(value)} candidates. Vision is checked before upload.')
            elif kind=='report':
                filename, partial = value
                status.set('Partial review saved.' if partial else 'Private review saved.')
                webbrowser.open(Path(filename).resolve().as_uri())
            else:
                status.set(value)
        threading.Thread(target=worker,daemon=True).start()
        poll()

    test_button = ttk.Button(actions,text='Refresh models',command=lambda:begin(True))
    start = ttk.Button(actions,text='Choose video and review',command=lambda:begin(False))
    cancel = ttk.Button(actions,text='Stop after request',command=stop.set,state='disabled')
    for widget in (test_button,start,cancel):
        widget.pack(side='left',padx=4)
    controls = (test_button,start,endpoint,field,picker,amount,styles,word_check)
    pending = []
    def key_changed(*_):
        model.set('')
        picker.configure(values=())
        if pending:
            win.after_cancel(pending.pop())
        if secret.get().strip():
            def load_models():
                pending.clear()
                begin(True)
            pending.append(win.after(850,load_models))
    secret.trace_add('write',key_changed)
    field.focus_set()
    win.protocol('WM_DELETE_WINDOW',close)

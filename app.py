import os, sys, threading, queue, subprocess, shutil, traceback
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP="Lecture Transcription Studio"
def data_dir():
    p=Path(os.environ.get("LOCALAPPDATA",str(Path.home())))/"LectureTranscriptionStudio"
    p.mkdir(parents=True,exist_ok=True); return p
def bundled(name):
    base=Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parent))
    candidate=base/"ffmpeg"/name
    return str(candidate if candidate.exists() else name)

class Studio(tk.Tk):
    def __init__(self):
        super().__init__(); self.title(APP); self.geometry("850x690"); self.minsize(760,600)
        self.q=queue.Queue(); self.audio=tk.StringVar(); self.out=tk.StringVar(value=str(Path.home()/"Documents"/"Lecture Transcripts"))
        self.model=tk.StringVar(value="base"); self.lang=tk.StringVar(value="Auto-detect")
        self.translate=tk.BooleanVar(value=False); self.remove=tk.BooleanVar(value=False)
        self.threshold=tk.StringVar(value="-35"); self.duration=tk.StringVar(value="1.0"); self.padding=tk.StringVar(value="0.25")
        self._ui(); self.after(150,self._poll)
    def _ui(self):
        st=ttk.Style(self)
        try: st.theme_use("vista")
        except tk.TclError: pass
        f=ttk.Frame(self,padding=20); f.pack(fill="both",expand=True)
        ttk.Label(f,text=APP,font=("Segoe UI",20,"bold")).pack(anchor="w")
        ttk.Label(f,text="Private, on-device lecture transcription • OpenAI Whisper",foreground="#526174").pack(anchor="w",pady=(2,15))
        a=ttk.LabelFrame(f,text="1. Recording",padding=10); a.pack(fill="x",pady=5)
        r=ttk.Frame(a); r.pack(fill="x"); ttk.Entry(r,textvariable=self.audio).pack(side="left",fill="x",expand=True,padx=(0,8))
        ttk.Button(r,text="Browse…",command=self.pick).pack(side="right")
        s=ttk.LabelFrame(f,text="2. Transcription",padding=10); s.pack(fill="x",pady=5)
        r=ttk.Frame(s); r.pack(fill="x")
        ttk.Label(r,text="Model").grid(row=0,column=0,sticky="w",padx=5,pady=5)
        ttk.Combobox(r,textvariable=self.model,values=("tiny","base","small","medium"),state="readonly",width=13).grid(row=0,column=1,sticky="w")
        ttk.Label(r,text="Language").grid(row=0,column=2,sticky="w",padx=(20,5))
        ttk.Combobox(r,textvariable=self.lang,values=("Auto-detect","English","German","Hindi","French","Spanish","Italian","Portuguese","Japanese","Chinese"),state="readonly",width=17).grid(row=0,column=3,sticky="w")
        ttk.Checkbutton(s,text="Translate speech into English (instead of transcribing in its original language)",variable=self.translate).pack(anchor="w",pady=5)
        sil=ttk.LabelFrame(f,text="3. Optional silence removal",padding=10); sil.pack(fill="x",pady=5)
        ttk.Checkbutton(sil,text="Remove long silent sections before transcription (original recording is preserved)",variable=self.remove).pack(anchor="w")
        r=ttk.Frame(sil); r.pack(anchor="w",pady=6)
        for label,var,width in (("Threshold (dB)",self.threshold,8),("Min silence (sec)",self.duration,8),("Speech padding (sec)",self.padding,8)):
            ttk.Label(r,text=label).pack(side="left",padx=(0,4)); ttk.Entry(r,textvariable=var,width=width).pack(side="left",padx=(0,14))
        ttk.Label(sil,text="Conservative defaults: -35 dB, 1.0 second, 0.25 second padding. Review output for clipped quiet speech.",foreground="#526174").pack(anchor="w")
        o=ttk.LabelFrame(f,text="4. Output folder",padding=10); o.pack(fill="x",pady=5)
        r=ttk.Frame(o); r.pack(fill="x"); ttk.Entry(r,textvariable=self.out).pack(side="left",fill="x",expand=True,padx=(0,8))
        ttk.Button(r,text="Choose…",command=self.pickout).pack(side="right")
        ttk.Label(o,text="Exports TXT, SRT, VTT, TSV and JSON. Model weights download on first use.",foreground="#526174").pack(anchor="w",pady=(5,0))
        r=ttk.Frame(f); r.pack(fill="x",pady=10); self.go=ttk.Button(r,text="Start transcription",command=self.start); self.go.pack(side="left")
        ttk.Button(r,text="Open output folder",command=self.openout).pack(side="left",padx=8)
        self.pb=ttk.Progressbar(r,mode="indeterminate",length=180); self.pb.pack(side="right")
        box=ttk.LabelFrame(f,text="Activity",padding=8); box.pack(fill="both",expand=True)
        self.log=tk.Text(box,height=9,wrap="word",font=("Consolas",9),relief="flat"); self.log.pack(fill="both",expand=True)
        self.write("Ready. Choose a recording to begin.")
        self.status=ttk.Label(f,text="Ready",foreground="#526174"); self.status.pack(anchor="w",pady=(6,0))
    def write(self,msg):
        self.log.insert("end",datetime.now().strftime("[%H:%M:%S] ")+msg+"\n"); self.log.see("end")
    def pick(self):
        p=filedialog.askopenfilename(filetypes=[("Audio and video","*.mp3 *.wav *.m4a *.flac *.ogg *.wma *.mp4 *.mkv *.mov"),("All files","*.*")])
        if p:self.audio.set(p)
    def pickout(self):
        p=filedialog.askdirectory()
        if p:self.out.set(p)
    def openout(self):
        p=Path(self.out.get()); p.mkdir(parents=True,exist_ok=True); os.startfile(str(p))
    def start(self):
        p=Path(self.audio.get().strip('"')); out=Path(self.out.get())
        if not p.is_file(): messagebox.showerror(APP,"Select an existing recording."); return
        try:
            t=float(self.threshold.get()); d=float(self.duration.get()); pad=float(self.padding.get())
            if not (-80<=t<=-5 and d>=0.1 and 0<=pad<=5): raise ValueError()
        except ValueError: messagebox.showerror(APP,"Use threshold -80 to -5 dB, silence duration at least 0.1 sec, and padding 0–5 sec."); return
        out.mkdir(parents=True,exist_ok=True); self.go.configure(state="disabled"); self.pb.start(12); self.status.configure(text="Working…")
        threading.Thread(target=self.worker,args=(p,out,t,d,pad),daemon=True).start()
    def worker(self,p,out,threshold,duration,padding):
        try:
            import torch, whisper
            from whisper.utils import get_writer
            torch.set_num_threads(4)
            modeldir=data_dir()/"models"; modeldir.mkdir(exist_ok=True)
            self.q.put(("log","Loading Whisper model (first use downloads model weights)."))
            model=whisper.load_model(self.model.get(),device="cpu",download_root=str(modeldir))
            source=p
            if self.remove.get():
                ff=bundled("ffmpeg.exe")
                if shutil.which(ff) is None and not Path(ff).is_file(): raise RuntimeError("FFmpeg was not found. Rebuild with FFmpeg bundled or install FFmpeg and add it to PATH.")
                processed=out/(p.stem+"_silence_removed.wav")
                # Keep short handles around speech; silenceremove trims long quiet runs.
                filt=f"silenceremove=start_periods=1:start_duration={duration}:start_threshold={threshold}dB:stop_periods=-1:stop_duration={duration}:stop_threshold={threshold}dB:stop_silence={padding}"
                self.q.put(("log","Removing long silent sections; preserving original recording."))
                cmd=[ff,"-y","-i",str(p),"-af",filt,"-ac","1","-ar","16000","-c:a","pcm_s16le",str(processed)]
                run=subprocess.run(cmd,capture_output=True,text=True)
                if run.returncode: raise RuntimeError("FFmpeg silence removal failed: "+run.stderr[-1800:])
                source=processed
            lang={"Auto-detect":None,"English":"en","German":"de","Hindi":"hi","French":"fr","Spanish":"es","Italian":"it","Portuguese":"pt","Japanese":"ja","Chinese":"zh"}.get(self.lang.get())
            self.q.put(("log","Transcribing on CPU. Processing time depends on recording length and model."))
            result=model.transcribe(str(source),language=lang,task="translate" if self.translate.get() else "transcribe",fp16=False,verbose=False)
            for fmt in ("txt","srt","vtt","tsv","json"):
                get_writer(fmt,str(out))(result,str(out/p.stem),{"max_line_width":100,"max_line_count":2,"highlight_words":False})
            self.q.put(("done",f"Finished. Files saved to: {out}"))
        except Exception as e:self.q.put(("error",f"{type(e).__name__}: {e}\n\n{traceback.format_exc()}"))
    def _poll(self):
        try:
            while True:
                kind,msg=self.q.get_nowait()
                if kind=="log":self.write(msg)
                else:
                    self.pb.stop(); self.go.configure(state="normal"); self.status.configure(text="Ready"); self.write(msg)
                    (messagebox.showinfo if kind=="done" else messagebox.showerror)(APP,msg)
        except queue.Empty:pass
        self.after(150,self._poll)
if __name__=="__main__": Studio().mainloop()

import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext
import subprocess
import threading
import os
import sys

# ── Palette ──────────────────────────────────────────────────────────────────
BG        = "#0f1117"   # near-black
SURFACE   = "#1a1d27"   # card surface
BORDER    = "#2a2d3a"   # subtle border
ACCENT    = "#1d9bf0"   # Twitter blue
ACCENT_HO = "#1a8cd8"   # hover
TEXT      = "#e7e9ea"   # primary text
MUTED     = "#71767b"   # secondary text
SUCCESS   = "#00ba7c"   # green
ERROR     = "#f4212e"   # red
FONT_UI   = ("Segoe UI", 10)
FONT_MONO = ("Consolas", 9)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("X / Twitter Media Downloader")
        self.geometry("680x560")
        self.minsize(560, 480)
        self.configure(bg=BG)
        self.resizable(True, True)

        self._process = None
        self._build_ui()

    # ── UI ───────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Header ──
        hdr = tk.Frame(self, bg=BG, pady=18)
        hdr.pack(fill="x", padx=28)

        tk.Label(hdr, text="⬇", font=("Segoe UI", 22), bg=BG,
                 fg=ACCENT).pack(side="left", padx=(0, 10))
        title_col = tk.Frame(hdr, bg=BG)
        title_col.pack(side="left")
        tk.Label(title_col, text="Media Downloader", font=("Segoe UI", 15, "bold"),
                 bg=BG, fg=TEXT).pack(anchor="w")
        tk.Label(title_col, text="Download ảnh & video từ trang X / Twitter",
                 font=FONT_UI, bg=BG, fg=MUTED).pack(anchor="w")

        sep = tk.Frame(self, bg=BORDER, height=1)
        sep.pack(fill="x", padx=28)

        # ── Form ──
        form = tk.Frame(self, bg=BG)
        form.pack(fill="x", padx=28, pady=18)

        # Username
        self._field(form, "Tên người dùng (username)", row=0)
        self.var_user = tk.StringVar()
        ue = self._entry(form, self.var_user, "@username", row=0)
        ue.focus()

        # Output folder
        self._field(form, "Thư mục lưu file", row=1)
        folder_row = tk.Frame(form, bg=BG)
        folder_row.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(2, 10))
        form.columnconfigure(1, weight=1)

        self.var_folder = tk.StringVar(value=os.path.expanduser("~/Downloads/twitter_media"))
        fe = tk.Entry(folder_row, textvariable=self.var_folder,
                      bg=SURFACE, fg=TEXT, insertbackground=TEXT,
                      relief="flat", font=FONT_UI, bd=0,
                      highlightthickness=1, highlightbackground=BORDER,
                      highlightcolor=ACCENT)
        fe.pack(side="left", fill="x", expand=True, ipady=7, ipadx=8)

        btn_browse = tk.Button(folder_row, text="Chọn…", command=self._browse,
                               bg=SURFACE, fg=TEXT, relief="flat", font=FONT_UI,
                               cursor="hand2", bd=0,
                               highlightthickness=1, highlightbackground=BORDER,
                               activebackground=BORDER, activeforeground=TEXT,
                               padx=12)
        btn_browse.pack(side="left", padx=(4, 0), ipady=7)

        # Cookies file (optional)
        self._field(form, "File cookies.txt  (tuỳ chọn — cần nếu tài khoản riêng tư)", row=2)
        cookie_row = tk.Frame(form, bg=BG)
        cookie_row.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(2, 10))

        self.var_cookie = tk.StringVar()
        ce = tk.Entry(cookie_row, textvariable=self.var_cookie,
                      bg=SURFACE, fg=TEXT, insertbackground=TEXT,
                      relief="flat", font=FONT_UI, bd=0,
                      highlightthickness=1, highlightbackground=BORDER,
                      highlightcolor=ACCENT)
        ce.pack(side="left", fill="x", expand=True, ipady=7, ipadx=8)

        btn_cookie = tk.Button(cookie_row, text="Chọn…", command=self._browse_cookie,
                               bg=SURFACE, fg=TEXT, relief="flat", font=FONT_UI,
                               cursor="hand2", bd=0,
                               highlightthickness=1, highlightbackground=BORDER,
                               activebackground=BORDER, activeforeground=TEXT,
                               padx=12)
        btn_cookie.pack(side="left", padx=(4, 0), ipady=7)

        # ── Download button ──
        self.btn_dl = tk.Button(self, text="⬇  Bắt đầu Download",
                                command=self._toggle,
                                bg=ACCENT, fg="#ffffff",
                                relief="flat", font=("Segoe UI", 11, "bold"),
                                cursor="hand2", bd=0,
                                activebackground=ACCENT_HO, activeforeground="#ffffff",
                                padx=20, pady=10)
        self.btn_dl.pack(padx=28, fill="x")
        self._bind_hover(self.btn_dl, ACCENT, ACCENT_HO)

        # ── Progress bar ──
        self.progress = ttk.Progressbar(self, mode="indeterminate")
        style = ttk.Style(self)
        style.theme_use("default")
        style.configure("TProgressbar", troughcolor=SURFACE, background=ACCENT,
                        bordercolor=BORDER, lightcolor=ACCENT, darkcolor=ACCENT)
        self.progress.pack(padx=28, fill="x", pady=(10, 0))

        # ── Log ──
        tk.Label(self, text="Log", font=("Segoe UI", 9), bg=BG,
                 fg=MUTED).pack(anchor="w", padx=28, pady=(12, 2))

        self.log = scrolledtext.ScrolledText(
            self, bg=SURFACE, fg=TEXT, insertbackground=TEXT,
            relief="flat", font=FONT_MONO, bd=0,
            highlightthickness=1, highlightbackground=BORDER,
            state="disabled", wrap="word"
        )
        self.log.pack(padx=28, pady=(0, 18), fill="both", expand=True)
        self.log.tag_config("ok",  foreground=SUCCESS)
        self.log.tag_config("err", foreground=ERROR)
        self.log.tag_config("dim", foreground=MUTED)

    # ── Helpers ──────────────────────────────────────────────────────────────

    def _field(self, parent, label, row):
        tk.Label(parent, text=label, font=("Segoe UI", 9),
                 bg=BG, fg=MUTED).grid(row=row*2, column=0, columnspan=2,
                                        sticky="w", pady=(0, 2))

    def _entry(self, parent, var, placeholder, row):
        e = tk.Entry(parent, textvariable=var,
                     bg=SURFACE, fg=TEXT, insertbackground=TEXT,
                     relief="flat", font=FONT_UI, bd=0,
                     highlightthickness=1, highlightbackground=BORDER,
                     highlightcolor=ACCENT)
        e.grid(row=row*2+1, column=0, columnspan=2, sticky="ew", ipady=7, ipadx=8,
               pady=(0, 10))
        parent.columnconfigure(1, weight=1)
        return e

    def _bind_hover(self, widget, normal, hover):
        widget.bind("<Enter>", lambda _: widget.config(bg=hover))
        widget.bind("<Leave>", lambda _: widget.config(bg=normal))

    def _browse(self):
        d = filedialog.askdirectory()
        if d:
            self.var_folder.set(d)

    def _browse_cookie(self):
        f = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All", "*.*")])
        if f:
            self.var_cookie.set(f)

    # ── Log helpers ──────────────────────────────────────────────────────────

    def _log(self, text, tag=None):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n", tag or "")
        self.log.see("end")
        self.log.config(state="disabled")

    def _clear_log(self):
        self.log.config(state="normal")
        self.log.delete("1.0", "end")
        self.log.config(state="disabled")

    # ── Download logic ────────────────────────────────────────────────────────

    def _toggle(self):
        if self._process and self._process.poll() is None:
            self._process.terminate()
            self._log("⛔ Đã dừng.", "err")
            self._reset_ui()
        else:
            self._start_download()

    def _start_download(self):
        username = self.var_user.get().strip().lstrip("@")
        folder   = self.var_folder.get().strip()
        cookie   = self.var_cookie.get().strip()

        if not username:
            self._log("❌ Vui lòng nhập username.", "err")
            return

        os.makedirs(folder, exist_ok=True)
        self._clear_log()
        self._log(f"▶ Bắt đầu download media của @{username} …", "dim")
        self._log(f"📁 Lưu vào: {folder}\n", "dim")

        cmd = [
            sys.executable, "-m", "gallery_dl",
            f"https://x.com/{username}/media",
            "-d", folder,
        ]
        if cookie:
            cmd += ["--cookies", cookie]

        self.btn_dl.config(text="⏹  Dừng lại", bg=ERROR)
        self._bind_hover(self.btn_dl, ERROR, "#c0392b")
        self.progress.start(12)

        def run():
            try:
                self._process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )
                for line in self._process.stdout:
                    line = line.rstrip()
                    if not line:
                        continue
                    tag = "ok" if ("[download]" in line or "Downloading" in line) else \
                          "err" if ("error" in line.lower() or "warning" in line.lower()) else None
                    self.after(0, self._log, line, tag)

                self._process.wait()
                rc = self._process.returncode
                if rc == 0:
                    self.after(0, self._log, f"\n✅ Hoàn thành! File lưu tại:\n   {folder}", "ok")
                    self.after(0, lambda: os.startfile(folder) if sys.platform == "win32" else None)
                else:
                    self.after(0, self._log, f"\n⚠️  Kết thúc với mã lỗi {rc}.", "err")
            except FileNotFoundError:
                self.after(0, self._log,
                           "❌ Không tìm thấy gallery-dl. Chạy: pip install gallery-dl", "err")
            except Exception as ex:
                self.after(0, self._log, f"❌ Lỗi: {ex}", "err")
            finally:
                self.after(0, self._reset_ui)

        threading.Thread(target=run, daemon=True).start()

    def _reset_ui(self):
        self.progress.stop()
        self.btn_dl.config(text="⬇  Bắt đầu Download", bg=ACCENT)
        self._bind_hover(self.btn_dl, ACCENT, ACCENT_HO)
        self._process = None


if __name__ == "__main__":
    app = App()
    app.mainloop()

import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import time
import sys
import io
import queue

try:
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

BG      = "#0d1117"
PANEL   = "#161b22"
BORDER  = "#21262d"
GREEN   = "#2ea043"
GREEN_H = "#3fb950"
RED     = "#da3633"
YELLOW  = "#d29922"
TEXT    = "#e6edf3"
MUTED   = "#8b949e"
ACCENT  = "#58a6ff"

log_queue = queue.Queue()

class QueueStream(io.TextIOBase):
    def write(self, text):
        if text.strip():
            log_queue.put(("log", text.rstrip()))
        return len(text)
    def flush(self): pass


class WhatsAppGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("WhatsApp Sender")
        self.configure(bg=BG)

        W, H = 900, 680
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = max(0, (sw - W) // 2)
        y  = max(0, (sh - H) // 2)
        self.geometry(f"{W}x{H}+{x}+{y}")
        self.minsize(W, H)
        self.resizable(True, True)
        self.grid_propagate(False)

        try:
            self.iconbitmap("whatsapp.ico")
        except Exception:
            pass

        self._running = False
        self._thread  = None

        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=0)
        self.rowconfigure(2, weight=0)
        self.rowconfigure(3, weight=0)
        self.rowconfigure(4, weight=1)
        self.rowconfigure(5, weight=0)
        self.rowconfigure(6, weight=0)
        self.columnconfigure(0, weight=1)

        self._build_ui()
        self._poll_queue()

    def _build_ui(self):
        PAD = 28

        hdr = tk.Frame(self, bg=BG, pady=14)
        hdr.grid(row=0, column=0, sticky="ew", padx=PAD)
        tk.Label(hdr, text="WhatsApp Sender",
                 font=("Consolas", 20, "bold"), bg=BG, fg=TEXT).pack(side="left")

        tk.Frame(self, bg=BORDER, height=1).grid(
            row=1, column=0, sticky="ew", padx=PAD)

        info = tk.Frame(self, bg=PANEL, pady=10, padx=18,
                        highlightbackground=BORDER, highlightthickness=1)
        info.grid(row=2, column=0, sticky="ew", padx=PAD, pady=(12, 0))
        info.columnconfigure(0, weight=1)
        info.columnconfigure(1, weight=1)
        info.columnconfigure(2, weight=1)

        for col, lbl_text, attr, color in [
            (0, "DATABASE",         "lbl_db",     ACCENT),
            (1, "PENDING MESSAGES", "lbl_count",  YELLOW),
            (2, "STATUS",           "lbl_status", MUTED),
        ]:
            tk.Label(info, text=lbl_text, font=("Consolas", 8),
                     bg=PANEL, fg=MUTED).grid(row=0, column=col, sticky="w")
            lv = tk.Label(info, text="—", font=("Consolas", 12, "bold"),
                          bg=PANEL, fg=color)
            lv.grid(row=1, column=col, sticky="w")
            setattr(self, attr, lv)

        self.lbl_status.config(text="Ready")

        tk.Label(self, text="ACTIVITY LOG", font=("Consolas", 8),
                 bg=BG, fg=MUTED).grid(
            row=3, column=0, sticky="w", padx=PAD, pady=(12, 3))

        self.log_box = scrolledtext.ScrolledText(
            self, bg="#0a0e14", fg=TEXT, insertbackground=TEXT,
            font=("Consolas", 10), bd=0, relief="flat", wrap="word",
            state="disabled",
            highlightbackground=BORDER, highlightthickness=1)
        self.log_box.grid(row=4, column=0, sticky="nsew", padx=PAD)

        self.log_box.tag_config("ok",     foreground=GREEN)
        self.log_box.tag_config("err",    foreground=RED)
        self.log_box.tag_config("warn",   foreground=YELLOW)
        self.log_box.tag_config("info",   foreground=ACCENT)
        self.log_box.tag_config("dim",    foreground=MUTED)
        self.log_box.tag_config("normal", foreground=TEXT)

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("g.Horizontal.TProgressbar",
                        troughcolor=PANEL, background=GREEN,
                        darkcolor=GREEN, lightcolor=GREEN,
                        bordercolor=BORDER, thickness=6)
        self.progress = ttk.Progressbar(
            self, style="g.Horizontal.TProgressbar", mode="indeterminate")
        self.progress.grid(row=5, column=0, sticky="ew", padx=PAD, pady=(8, 0))

        btn_frame = tk.Frame(self, bg=BG, height=72)
        btn_frame.grid(row=6, column=0, sticky="ew", padx=PAD, pady=(6, 12))
        btn_frame.grid_propagate(False)
        btn_frame.pack_propagate(False)

        self.btn = tk.Button(
            btn_frame,
            text="START SENDING",
            font=("Consolas", 13, "bold"),
            bg=GREEN, fg="#0d1117",
            activebackground=GREEN_H, activeforeground="#0d1117",
            bd=0, cursor="hand2",
            relief="flat",
            width=36,
            command=self._toggle)
        self.btn.place(relx=0.5, rely=0.5, anchor="center")

        self._load_db_info()

    def _load_db_info(self):
        try:
            from db_reader import get_db_name, get_pending_messages
            db   = get_db_name()
            msgs = get_pending_messages()
            self.lbl_db.config(text=db, fg=ACCENT)
            self.lbl_count.config(text=str(len(msgs)),
                                  fg=GREEN if msgs else MUTED)
            self._log(f"DB: {db}  —  {len(msgs)} pending message(s)", "info")
        except Exception as e:
            self.lbl_db.config(text="Config error", fg=RED)
            self._log(f"Cannot read config: {e}", "err")
            

    def _toggle(self):
        if not self._running:
            self._start()

    def _start(self):
        self._running = True
        self.btn.config(
            text="SENDING…", state="disabled",
            bg=BORDER, fg=MUTED, width=36)
        self.lbl_status.config(text="In progress", fg=YELLOW)
        self.progress.start(12)
        self._log("─" * 60, "dim")
        self._log("Starting sending…", "info")
        sys.stdout = QueueStream()
        self._thread = threading.Thread(target=self._run_sender, daemon=True)
        self._thread.start()

    def _run_sender(self):
        try:
            from db_reader import get_pending_messages, mark_as_sent
            from whatsapp_sender import (init_browser, open_chat,
                                         send_text, send_file, close_browser)

            messages = get_pending_messages()
            log_queue.put(("log", f"{len(messages)} message(s) found"))

            if not messages:
                log_queue.put(("log", "No pending messages."))
                log_queue.put(("done", "ok"))
                return

            log_queue.put(("log", "Opening WhatsApp Web…"))
            init_browser()
            log_queue.put(("ok", "WhatsApp Web ready!"))

            ok_count = err_count = 0
            for msg in messages:
                msg_id, phone, msg_text, attachment = msg[0], msg[1], msg[2], msg[3]
                log_queue.put(("info", f"Sending → +{phone}"))
                try:
                    open_chat(phone)
                    if msg_text and str(msg_text).strip():
                        send_text(msg_text)
                        log_queue.put(("ok", "   ✓ Text message sent"))
                    if attachment and str(attachment).strip():
                        send_file(attachment)
                        log_queue.put(("ok", f"   ✓ File: {attachment}"))
                    mark_as_sent(msg_id)
                    log_queue.put(("ok", f"+{phone}  →  success"))
                    ok_count += 1
                except Exception as e:
                    log_queue.put(("err", f"+{phone}  →  {e}"))
                    err_count += 1

            close_browser()
            log_queue.put(("dim", "─" * 60))
            log_queue.put(("ok", f"Done  ✓ {ok_count} sent   ✗ {err_count} failed"))
            log_queue.put(("done", "ok"))

        except Exception as e:
            log_queue.put(("err", f"Critical error: {e}"))
            log_queue.put(("done", "err"))

    def _poll_queue(self):
        try:
            while True:
                kind, text = log_queue.get_nowait()
                if kind == "done":
                    self._finish(text)
                else:
                    tag = kind if kind in ("ok","err","warn","info","dim") else "normal"
                    self._log(text, tag)
        except queue.Empty:
            pass
        finally:
            self.after(100, self._poll_queue)

    def _finish(self, status):
        sys.stdout = sys.__stdout__
        self._running = False
        self.progress.stop()
        if status == "ok":
            self.btn.config(
                text="✔   DONE  —  Run again?", state="normal",
                bg=GREEN, fg="#0d1117", width=36, command=self._restart)
            self.lbl_status.config(text="Done ✓", fg=GREEN)
        else:
            self.btn.config(
                text="⚠   ERROR  —  Retry?", state="normal",
                bg=RED, fg="#ffffff", width=36, command=self._restart)
            self.lbl_status.config(text="Error ✗", fg=RED)

    def _restart(self):
        self._load_db_info()
        self.btn.config(
            text="▶   START SENDING", command=self._toggle,
            bg=GREEN, fg="#0d1117", width=36)
        self.lbl_status.config(text="Ready", fg=MUTED)
        self._start()

    def _log(self, text, tag="normal"):
        ts = time.strftime("%H:%M:%S")
        self.log_box.config(state="normal")
        self.log_box.insert("end", f"[{ts}]  ", "dim")
        self.log_box.insert("end", text + "\n", tag)
        self.log_box.config(state="disabled")
        self.log_box.see("end")


if __name__ == "__main__":
    app = WhatsAppGUI()
    app.mainloop()
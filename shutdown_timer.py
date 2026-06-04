import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import threading
import time
import sys

# ── Palette ────────────────────────────────────────────────────────────────────
BG          = "#0f0f13"
SURFACE     = "#1a1a24"
SURFACE2    = "#22222f"
ACCENT      = "#e05c5c"
ACCENT2     = "#ff8080"
TEXT        = "#f0eef6"
TEXT_DIM    = "#7a7890"
BORDER      = "#2e2e40"
GREEN       = "#5ce08a"
YELLOW      = "#e0c05c"

# ── Fonts ──────────────────────────────────────────────────────────────────────
FONT_DISPLAY  = ("Segoe UI", 42, "bold")
FONT_LABEL    = ("Segoe UI", 9)
FONT_INPUT    = ("Segoe UI", 22, "bold")
FONT_HEADING  = ("Segoe UI", 12, "bold")
FONT_SMALL    = ("Segoe UI", 8)
FONT_BTN      = ("Segoe UI", 10, "bold")


class ShutdownTimer(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Shutdown Timer")
        self.resizable(False, False)
        self.configure(bg=BG)

        # State
        self._remaining  = 0          # seconds left
        self._running    = False
        self._cancelled  = False
        self._tick_thread = None

        self._build_ui()
        self._center()

    # ── Layout ─────────────────────────────────────────────────────────────────

    def _build_ui(self):
        root_pad = dict(padx=28, pady=20)

        # ── Header ──
        hdr = tk.Frame(self, bg=BG)
        hdr.pack(fill="x", padx=28, pady=(24, 0))

        tk.Label(hdr, text="⏻", font=("Segoe UI", 20), fg=ACCENT,
                 bg=BG).pack(side="left")
        tk.Label(hdr, text="  Shutdown Timer", font=FONT_HEADING,
                 fg=TEXT, bg=BG).pack(side="left")

        # ── Divider ──
        self._divider(self)

        # ── Time input card ──
        card = tk.Frame(self, bg=SURFACE, highlightbackground=BORDER,
                        highlightthickness=1)
        card.pack(fill="x", padx=28, pady=(0, 4))

        tk.Label(card, text="SET TIMER", font=FONT_SMALL,
                 fg=TEXT_DIM, bg=SURFACE).pack(anchor="w", padx=18, pady=(14, 2))

        inp_row = tk.Frame(card, bg=SURFACE)
        inp_row.pack(padx=18, pady=(0, 16))

        # Hours
        hbox = tk.Frame(inp_row, bg=SURFACE)
        hbox.pack(side="left")
        tk.Label(hbox, text="HH", font=FONT_SMALL, fg=TEXT_DIM,
                 bg=SURFACE).pack()
        self.hours_var = tk.StringVar(value="0")
        self._spinbox(hbox, self.hours_var, 0, 99).pack()

        tk.Label(inp_row, text=":", font=("Segoe UI", 30, "bold"),
                 fg=ACCENT, bg=SURFACE, width=2).pack(side="left", pady=(14, 0))

        # Minutes
        mbox = tk.Frame(inp_row, bg=SURFACE)
        mbox.pack(side="left")
        tk.Label(mbox, text="MM", font=FONT_SMALL, fg=TEXT_DIM,
                 bg=SURFACE).pack()
        self.mins_var = tk.StringVar(value="5")
        self._spinbox(mbox, self.mins_var, 0, 59).pack()

        # Total label
        self.total_lbl = tk.Label(card, text="",
                                   font=FONT_LABEL, fg=TEXT_DIM, bg=SURFACE)
        self.total_lbl.pack(pady=(0, 10))
        self.hours_var.trace_add("write", self._update_total)
        self.mins_var.trace_add("write",  self._update_total)
        self._update_total()

        # ── Countdown display ──
        cd_frame = tk.Frame(self, bg=BG)
        cd_frame.pack(pady=10)

        self.countdown_var = tk.StringVar(value="--:--:--")
        self.countdown_lbl = tk.Label(cd_frame, textvariable=self.countdown_var,
                                       font=FONT_DISPLAY, fg=TEXT_DIM, bg=BG)
        self.countdown_lbl.pack()

        self.status_var = tk.StringVar(value="Idle")
        self.status_lbl = tk.Label(cd_frame, textvariable=self.status_var,
                                    font=FONT_SMALL, fg=TEXT_DIM, bg=BG)
        self.status_lbl.pack()

        # ── Progress bar ──
        self._prog_total = 1
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Red.Horizontal.TProgressbar",
                        troughcolor=SURFACE2, background=ACCENT,
                        bordercolor=SURFACE2, lightcolor=ACCENT, darkcolor=ACCENT)
        self.progress = ttk.Progressbar(self, style="Red.Horizontal.TProgressbar",
                                         orient="horizontal", length=340, mode="determinate")
        self.progress.pack(padx=28, pady=(0, 4))
        self.progress["value"] = 0

        # ── Divider ──
        self._divider(self)

        # ── Buttons ──
        btn_row = tk.Frame(self, bg=BG)
        btn_row.pack(padx=28, pady=(4, 24), fill="x")

        self.start_btn = self._btn(btn_row, "▶  Start", self._start, ACCENT, TEXT)
        self.start_btn.pack(side="left", expand=True, fill="x", padx=(0, 6))

        self.cancel_btn = self._btn(btn_row, "✕  Cancel", self._cancel,
                                     SURFACE2, TEXT_DIM)
        self.cancel_btn.pack(side="left", expand=True, fill="x", padx=(6, 0))
        self.cancel_btn.configure(state="disabled")

        # ── Footer ──
        tk.Label(self, text="Scheduled shutdown will close all open applications.",
                  font=FONT_SMALL, fg=TEXT_DIM, bg=BG).pack(pady=(0, 12))

    # ── Helpers ────────────────────────────────────────────────────────────────

    def _spinbox(self, parent, var, lo, hi):
        sb = tk.Spinbox(parent, from_=lo, to=hi, textvariable=var,
                        width=4, font=FONT_INPUT,
                        bg=SURFACE2, fg=TEXT, insertbackground=TEXT,
                        buttonbackground=SURFACE,
                        relief="flat", highlightthickness=0,
                        justify="center", wrap=True,
                        disabledbackground=SURFACE2)
        return sb

    def _btn(self, parent, label, cmd, bg, fg):
        return tk.Button(parent, text=label, font=FONT_BTN,
                         bg=bg, fg=fg, activebackground=ACCENT2,
                         activeforeground=TEXT, relief="flat",
                         padx=14, pady=10, cursor="hand2",
                         command=cmd)

    def _divider(self, parent):
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=28, pady=8)

    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_reqwidth(), self.winfo_reqheight()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    # ── Total label ────────────────────────────────────────────────────────────

    def _update_total(self, *_):
        try:
            h = int(self.hours_var.get() or 0)
            m = int(self.mins_var.get()  or 0)
        except ValueError:
            self.total_lbl.config(text="")
            return
        total = h * 60 + m
        if total == 0:
            self.total_lbl.config(text="")
        else:
            self.total_lbl.config(
                text=f"= {total} minute{'s' if total != 1 else ''} total",
                fg=TEXT_DIM)

    # ── Timer logic ────────────────────────────────────────────────────────────

    def _start(self):
        try:
            h = max(0, int(self.hours_var.get() or 0))
            m = max(0, int(self.mins_var.get()  or 0))
        except ValueError:
            messagebox.showerror("Invalid input", "Please enter valid numbers.")
            return

        total_seconds = (h * 60 + m) * 60
        if total_seconds <= 0:
            messagebox.showwarning("Invalid time", "Please set at least 1 minute.")
            return

        self._remaining   = total_seconds
        self._prog_total  = total_seconds
        self._running     = True
        self._cancelled   = False

        self.start_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.countdown_lbl.configure(fg=ACCENT)
        self.status_var.set("Shutdown scheduled…")
        self.status_lbl.configure(fg=YELLOW)

        # Schedule OS shutdown (seconds)
        subprocess.run(
            ["shutdown", "/s", "/t", str(total_seconds)],
            creationflags=subprocess.CREATE_NO_WINDOW
        )

        self._tick_thread = threading.Thread(target=self._tick, daemon=True)
        self._tick_thread.start()

    def _tick(self):
        while self._remaining > 0 and self._running:
            time.sleep(1)
            self._remaining -= 1
            self.after(0, self._refresh_ui)
        if self._running and not self._cancelled:
            self.after(0, self._on_done)

    def _refresh_ui(self):
        secs = self._remaining
        hh   = secs // 3600
        mm   = (secs % 3600) // 60
        ss   = secs % 60
        self.countdown_var.set(f"{hh:02d}:{mm:02d}:{ss:02d}")

        pct = 100 * (self._prog_total - secs) / max(self._prog_total, 1)
        self.progress["value"] = pct

        # Colour shift in last 60 s
        if secs <= 60:
            self.countdown_lbl.configure(fg=YELLOW if secs > 10 else ACCENT2)

    def _cancel(self):
        if not self._running:
            return
        self._running   = False
        self._cancelled = True
        subprocess.run(
            ["shutdown", "/a"],
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        self._reset_ui()
        messagebox.showinfo("Cancelled", "Shutdown has been cancelled.")

    def _on_done(self):
        self._reset_ui()

    def _reset_ui(self):
        self._running = False
        self.countdown_var.set("--:--:--")
        self.countdown_lbl.configure(fg=TEXT_DIM)
        self.status_var.set("Idle")
        self.status_lbl.configure(fg=TEXT_DIM)
        self.progress["value"] = 0
        self.start_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")


if __name__ == "__main__":
    app = ShutdownTimer()
    app.mainloop()

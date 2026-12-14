"""Snow & Clawd settings panel.

One small window that controls both: whether they start with Claude Code;
snow on or off, how much snow, how see-through, how fast, how big, whether some
flakes are turning crystals, and how calm the middle of the window (where you
read) stays; Clawd on or off, what he is doing, and in "Surprise me" how long
he keeps each activity. Every change is saved at once to settings.json in
%USERPROFILE%\\.claude\\snowy-clawd, and the snow and Clawd pick it up within a
second. Switching the snow or Clawd off here keeps them off at the next start.
While this window is in front the snow and Clawd stay visible, so you can
watch the change.

Run: pythonw panel.pyw   (or type /snowy in Claude Code, or right-click Clawd
and choose "Snow & Clawd settings…")
Opening it again brings the open one to the front.
"""

import ctypes
import importlib.util
import os
import tkinter as tk
from tkinter import ttk

HERE = os.path.dirname(os.path.abspath(__file__))


def load_module(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, file))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


snow = load_module("snow_overlay", "snow_overlay.pyw")
clawd = load_module("clawd_overlay", "clawd_overlay.pyw")

READING = [("faint", "Faint snow there (calmest to read)"), ("clear", "No snow there"), ("same", "Same as the sides")]


def seconds_text(value):
    value = int(value)
    if value < 60:
        return f"{value} s"
    minutes, seconds = divmod(value, 60)
    return f"{minutes} min" + (f" {seconds} s" if seconds else "")


class Panel:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(snow.PANEL_TITLE)
        self.root.resizable(False, False)
        self.root.attributes("-topmost", True)  # above Clawd and the snow, which stay on top of other windows
        style = ttk.Style(self.root)
        if "vista" in style.theme_names():
            style.theme_use("vista")
        style.configure("Note.TLabel", foreground="#5f6368")
        style.configure("Head.TLabel", font=("Segoe UI Semibold", 12))
        style.configure("Big.TCheckbutton", font=("Segoe UI Semibold", 11))
        self.settings = snow.load_settings()
        self.pending = None
        self.hold_running_check = 0

        body = ttk.Frame(self.root, padding=16)
        body.grid(sticky="nsew")
        body.columnconfigure(1, weight=1)

        s = self.settings["snow"]
        c = self.settings["clawd"]
        self.snow_on = tk.BooleanVar(value=snow.is_running(snow.read_pid()))
        self.clawd_on = tk.BooleanVar(value=clawd.is_running(clawd.read_pid()))
        self.amount = tk.DoubleVar(value=s["amount"])
        self.opacity = tk.DoubleVar(value=s["opacity"])
        self.speed = tk.DoubleVar(value=s["speed"])
        self.size = tk.DoubleVar(value=s["size"])
        self.crystals = tk.BooleanVar(value=s["crystals"])
        self.reading = tk.StringVar(value=s["reading_area"])
        self.snow_always = tk.BooleanVar(value=s["always"])
        self.clawd_always = tk.BooleanVar(value=c["always"])
        self.choices = [clawd.SCENES[0]] + [(key, f"{group}: {label}") for group, items in clawd.GROUPS for key, label in items]
        labels = dict(self.choices)
        self.scene = tk.StringVar(value=labels.get(c["scene"], labels["auto"]))
        self.change = tk.DoubleVar(value=c["change_every"])
        self.autostart = tk.BooleanVar(value=self.settings["startup"]["with_claude_code"])

        row = 0
        ttk.Checkbutton(body, text="Start with Claude Code", variable=self.autostart, command=self.changed,
                        style="Big.TCheckbutton").grid(row=row, column=0, columnspan=3, sticky="w")
        row += 1
        ttk.Label(body, text="Each time a Claude Code session starts, the snow and Clawd start too "
                             "(whichever are switched on below). Type /snowy in Claude Code to open this panel.",
                  style="Note.TLabel", wraplength=420).grid(row=row, column=0, columnspan=3, sticky="w", pady=(2, 0))
        row += 1
        ttk.Separator(body).grid(row=row, column=0, columnspan=3, sticky="ew", pady=14)
        row += 1
        ttk.Label(body, text="Snow", style="Head.TLabel").grid(row=row, column=0, columnspan=3, sticky="w")
        row += 1
        ttk.Checkbutton(body, text="Snow falling", variable=self.snow_on, command=self.toggle_snow).grid(
            row=row, column=0, columnspan=3, sticky="w", pady=(6, 4))
        row += 1
        self.value_labels = {}
        for name, text, var, low, high, show in (
            ("amount", "Amount", self.amount, 5, 150, lambda v: f"{int(v)} flakes"),
            ("opacity", "Opacity", self.opacity, 10, 100, lambda v: f"{int(v)}%"),
            ("speed", "Speed", self.speed, 20, 200, lambda v: f"{int(v)}%"),
            ("size", "Flake size", self.size, 50, 200, lambda v: f"{int(v)}%"),
        ):
            row = self.slider(body, row, text, var, low, high, show)
        ttk.Checkbutton(body, text="Some big flakes are slowly turning snow crystals", variable=self.crystals,
                        command=self.changed).grid(row=row, column=0, columnspan=3, sticky="w", pady=(6, 2))
        row += 1
        ttk.Label(body, text="The middle of the window, where you read:").grid(row=row, column=0, columnspan=3, sticky="w", pady=(8, 2))
        row += 1
        for value, text in READING:
            ttk.Radiobutton(body, text=text, value=value, variable=self.reading, command=self.changed).grid(
                row=row, column=0, columnspan=3, sticky="w", padx=(18, 0))
            row += 1
        ttk.Checkbutton(body, text="Always on top: snow over the whole screen, even when Claude isn't in front",
                        variable=self.snow_always, command=self.changed).grid(
            row=row, column=0, columnspan=3, sticky="w", pady=(8, 0))
        row += 1

        ttk.Separator(body).grid(row=row, column=0, columnspan=3, sticky="ew", pady=14)
        row += 1
        ttk.Label(body, text="Clawd", style="Head.TLabel").grid(row=row, column=0, columnspan=3, sticky="w")
        row += 1
        ttk.Checkbutton(body, text="Clawd on screen", variable=self.clawd_on, command=self.toggle_clawd).grid(
            row=row, column=0, columnspan=3, sticky="w", pady=(6, 4))
        row += 1
        ttk.Checkbutton(body, text="Always on top: over every window, and drag him anywhere",
                        variable=self.clawd_always, command=self.changed).grid(
            row=row, column=0, columnspan=3, sticky="w", pady=(0, 6))
        row += 1
        ttk.Label(body, text="What he's doing").grid(row=row, column=0, sticky="w", padx=(0, 12))
        choose = ttk.Combobox(body, textvariable=self.scene, values=[label for _, label in self.choices], height=24,
                              state="readonly", width=34)
        choose.grid(row=row, column=1, columnspan=2, sticky="w", pady=4)
        choose.bind("<<ComboboxSelected>>", lambda _: self.changed())
        row += 1
        row = self.slider(body, row, "Switch every", self.change, 5, 300, seconds_text)
        ttk.Label(body, text="How long he keeps one activity in “Surprise me”. While Claude is working he types.",
                  style="Note.TLabel", wraplength=420).grid(row=row, column=0, columnspan=3, sticky="w")
        row += 1
        ttk.Label(body, text="Tip: drag Clawd to move him, click him for hearts, right-click him for quick choices.",
                  style="Note.TLabel", wraplength=420).grid(row=row, column=0, columnspan=3, sticky="w", pady=(10, 0))
        row += 1

        buttons = ttk.Frame(body)
        buttons.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(16, 0))
        ttk.Button(buttons, text="Calm snow defaults", command=self.calm_defaults).pack(side="left")
        ttk.Button(buttons, text="Close", command=self.root.destroy).pack(side="right")

        self.root.update_idletasks()
        width, height = self.root.winfo_reqwidth(), self.root.winfo_reqheight()
        x = (self.root.winfo_screenwidth() - width) // 2
        y = (self.root.winfo_screenheight() - height) // 3
        self.root.geometry(f"+{x}+{y}")
        self.root.after(1500, self.check_running)

    def slider(self, parent, row, text, var, low, high, show):
        ttk.Label(parent, text=text).grid(row=row, column=0, sticky="w", padx=(0, 12))
        value = ttk.Label(parent, text=show(var.get()), width=12)
        scale = ttk.Scale(parent, from_=low, to=high, variable=var, length=260,
                          command=lambda _: (value.configure(text=show(var.get())), self.changed()))
        scale.grid(row=row, column=1, sticky="ew", pady=3)
        value.grid(row=row, column=2, sticky="w", padx=(10, 0))
        self.value_labels[text] = (value, var, show)
        return row + 1

    def changed(self):
        if self.pending:
            self.root.after_cancel(self.pending)
        self.pending = self.root.after(250, self.save)

    def save(self):
        self.pending = None
        settings = snow.load_settings()
        settings["snow"].update(
            amount=int(self.amount.get()), opacity=int(self.opacity.get()), speed=int(self.speed.get()),
            size=int(self.size.get()), crystals=bool(self.crystals.get()), reading_area=self.reading.get(),
            always=bool(self.snow_always.get()))
        keys = {label: key for key, label in self.choices}
        settings["clawd"].update(scene=keys.get(self.scene.get(), "auto"), change_every=int(self.change.get()),
                                 always=bool(self.clawd_always.get()))
        settings["startup"]["with_claude_code"] = bool(self.autostart.get())
        snow.save_settings(settings)

    def remember(self, part, on):
        settings = snow.load_settings()
        settings["startup"][part] = on
        snow.save_settings(settings)

    def calm_defaults(self):
        calm = snow.DEFAULTS["snow"]
        self.amount.set(calm["amount"])
        self.opacity.set(calm["opacity"])
        self.speed.set(calm["speed"])
        self.size.set(calm["size"])
        self.crystals.set(calm["crystals"])
        self.reading.set(calm["reading_area"])
        for value, var, show in self.value_labels.values():
            value.configure(text=show(var.get()))
        self.changed()

    def toggle_snow(self):
        self.hold_running_check = 4
        self.remember("snow", bool(self.snow_on.get()))
        clawd.launch("snow_overlay.pyw", "start" if self.snow_on.get() else "stop")

    def toggle_clawd(self):
        self.hold_running_check = 4
        self.remember("clawd", bool(self.clawd_on.get()))
        clawd.launch("clawd_overlay.pyw", "start" if self.clawd_on.get() else "stop")

    def check_running(self):
        if self.hold_running_check:
            self.hold_running_check -= 1
        else:
            self.snow_on.set(snow.is_running(snow.read_pid()))
            self.clawd_on.set(clawd.is_running(clawd.read_pid()))
        self.root.after(1500, self.check_running)

    def run(self):
        self.root.mainloop()


def main():
    user32 = ctypes.windll.user32
    user32.FindWindowW.restype = ctypes.c_void_p
    existing = user32.FindWindowW(None, snow.PANEL_TITLE)
    if existing:
        user32.ShowWindow(ctypes.c_void_p(existing), 9)  # SW_RESTORE
        user32.SetForegroundWindow(ctypes.c_void_p(existing))
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except OSError:
        pass
    Panel().run()


if __name__ == "__main__":
    main()

# ❄️ Snowy Clawd

**Gentle snow and a cozy little pixel Clawd for the Claude desktop app on Windows.**

Snow drifts over the Claude window while you work, and Clawd sits in the corner doing his own thing: warming up by the fireplace, sipping hot chocolate, staring at the Christmas lights with big shiny eyes, napping in bed, or typing away on his laptop whenever Claude is busy. Drag him anywhere, click him for hearts, right-click him to choose what he does.

<p align="center">
  <img src="docs/images/snow.gif" alt="Calm snow falling over a mock-up of an app window: flakes at the sides, faint ones in the middle" width="720">
</p>

<p align="center">
  <img src="docs/images/clawd_fireplace.gif" alt="Clawd wrapped in a red blanket next to a crackling fireplace" width="400">
  <img src="docs/images/clawd_lights.gif" alt="Clawd gazing up at colour-changing Christmas lights with big sparkly eyes" width="400">
</p>

> **Unofficial fan project.** Not made, endorsed or supported by Anthropic. Claude and Clawd belong to Anthropic; this is just a bit of winter cheer for people who like them.

---

## ✨ What you get

- **Snow that doesn't get in your way.** Soft, slightly see-through flakes with a faint shadow, so they show on light and dark themes. A few of the bigger ones are six-armed crystals that slowly turn. The middle of the window, where you read, stays calm: faint snow, no snow, or the same as the sides, your choice.
- **Almost no processor use.** The snow is handed to Windows' own screen compositor once, and Windows plays it on the graphics chip by itself. The program just sleeps.
- **Clawd, the cozy desk buddy.** He lives in a little see-through window over Claude's. You can drag him anywhere over it, click him for hearts, or right-click him for a menu.
- **He knows when Claude is working.** In *Surprise me*, while Claude Code is writing in any chat, he types on his laptop. When it finishes, he celebrates.
- **One settings panel for both.** Snow on or off, amount, opacity, speed, flake size, crystals, the calm reading area, Clawd on or off, his scene, and how often he switches activities. Every change shows within a second.
- **Out of the way.** Clicks, typing and scrolling go straight through the snow to Claude. Both hide when Claude isn't the window in front (or is minimised), and switch themselves off 30 seconds after Claude closes.

## 🎄 Clawd's scenes

Pick one to keep on a loop, or choose **Surprise me** to let him do a bit of everything.

| | | |
|:---:|:---:|:---:|
| <img src="docs/images/clawd_fireplace.gif" width="260"><br>**By the fireplace, in a blanket** | <img src="docs/images/clawd_cocoa_sip.gif" width="260"><br>**Sipping hot chocolate** | <img src="docs/images/clawd_cocoa_hold.gif" width="260"><br>**Holding hot chocolate** |
| <img src="docs/images/clawd_lights.gif" width="260"><br>**Watching the Christmas lights** | <img src="docs/images/clawd_bed.gif" width="260"><br>**Asleep in bed** | <img src="docs/images/clawd_type.gif" width="260"><br>**Typing on his laptop** |
| <img src="docs/images/clawd_tree.gif" width="260"><br>**Decorating the tree** | <img src="docs/images/clawd_dance.gif" width="260"><br>**Dancing** | <img src="docs/images/clawd_sheet.png" width="260"><br>**…and more** |

Under **More activities**: building a snowman, catching a snowflake, drinking coffee, reading a book, napping in his beanie and waving. In **Surprise me** he also hops, walks, thinks and yawns.

## 📦 Install

You need:

- **Windows 10 or 11**
- **The Claude desktop app**
- **Python 3.10 or newer** from [python.org](https://www.python.org/downloads/windows/). The standard installer includes everything these scripts use (tkinter is part of it). No extra packages are needed.

Then get the files, either way:

- **Download:** click the green **Code** button above → **Download ZIP**, and unzip it somewhere permanent, for example `Documents\snowy-clawd`.
- **Or clone it:**
  ```powershell
  git clone https://github.com/paulgegenyi/snowy-clawd.git
  ```

## ▶️ Start and stop

Open the Claude desktop app first, then double-click:

| File | What it does |
|---|---|
| `snow_overlay.pyw` | Turns the snow **on**, or off if it is already on |
| `clawd_overlay.pyw` | Turns Clawd **on**, or off if he is already on |
| `panel.pyw` | Opens the **settings panel** |

`.pyw` files run without a console window. If double-clicking opens an editor instead, right-click the file → **Open with** → **Python**. You can also run them from PowerShell:

```powershell
pythonw snow_overlay.pyw start   # or: stop
pythonw clawd_overlay.pyw start  # or: stop
pythonw panel.pyw
```

Handy: right-click each file → **Show more options** → **Create shortcut**, and put the shortcuts on your desktop.

Both switch themselves off 30 seconds after Claude closes, so start them once Claude is open. Starting automatically with Windows isn't built in.

## 🖱️ Using Clawd

| Do this | What happens |
|---|---|
| **Drag** him | He dangles ("wee!"), lands with a little dizzy wobble, and remembers the new spot |
| **Click** him | Hearts and a happy hop |
| **Right-click** him | His menu: pick a scene, turn the snow on or off, open the settings, put him back in the top-right corner, or hide him |

<p align="center">
  <img src="docs/images/menu.png" alt="Clawd's right-click menu" width="280">
  &nbsp;&nbsp;
  <img src="docs/images/panel.png" alt="The Snow & Clawd settings panel" width="400">
</p>

## 🎛️ Settings

Everything is in the panel (`panel.pyw`, or right-click Clawd → **Snow & Clawd settings…**). It is saved to `settings.json` next to the scripts. **Calm snow defaults** puts the snow back to these:

| Setting | Default | Range | What it changes |
|---|---|---|---|
| Amount | 45 flakes | 5 – 150 | How many flakes are on screen at once |
| Opacity | 45% | 10 – 100% | How see-through the snow is |
| Speed | 60% | 20 – 200% | How fast flakes fall and sway |
| Flake size | 100% | 50 – 200% | How big the flakes are |
| Turning crystals | on | on / off | Whether some big flakes are slowly turning six-armed crystals |
| The middle of the window | faint | faint / none / same | How much snow falls where the chat usually sits |
| What Clawd is doing | Surprise me | any scene | One scene on a loop, or a bit of everything |
| Switch every | 30 s | 5 s – 5 min | In *Surprise me*, how long he keeps one activity |

While the panel or Clawd's menu is open, the snow and Clawd stay visible, so you can watch each change land.

## ⚙️ How it works

**The snow** draws each kind of flake once, smoothly anti-aliased and with a soft shadow. It then describes every flake's endless fall to [DirectComposition](https://learn.microsoft.com/windows/win32/directcomp/directcomposition-portal), the compositor Windows itself uses to put windows on screen: where each flake starts, how fast it falls, how it sways, how a crystal turns. Windows loops those animations on the graphics chip, so the Python program only wakes a few times a second to follow the Claude window.

Measured on a laptop with Intel Iris Xe graphics (1920 × 1080 at 60 Hz) with the default settings:

| | Load |
|---|---|
| The snow program | about 1% of one processor core (about 0.2% of the whole laptop) |
| Windows' compositor (`dwm.exe`) | about 4 – 14% of one core while the snow is showing |
| The graphics chip | about 5% |

When Claude isn't the window in front, the snow window is hidden, and the program only checks a few times a second whether Claude is back.

**Clawd** is a small window with a see-through background, drawn in chunky pixels on a Tk canvas about nine times a second. He counts Claude Code as "working" while any conversation file under `%USERPROFILE%\.claude\projects` has been written in the last 20 seconds. He only looks at the files' modification times, never at what's in them.

**Files written next to the scripts:** `settings.json` (your settings), `clawd_spot.json` (where you left Clawd), `status.json` and `clawd_status.json` (what each program sees, handy when something looks off), and `*.pid` (so a second double-click turns a program off instead of starting another copy). They are safe to delete; they come back with defaults.

## 🛠️ Troubleshooting

- **No snow and no Clawd:** they only show while the Claude app is the window in front. Click into Claude.
- **Still nothing:** open `status.json` (snow) or `clawd_status.json` (Clawd). `claude_found` should be `true`, and the snow's `error` should be `null`.
- **Too much snow:** lower Amount or Opacity, or set the middle of the window to *No snow there*.
- **Clawd covers something:** drag him away, or right-click him → *Back to the top-right corner*.
- **Uninstall:** turn both off, then delete the folder. Nothing is installed anywhere else.

## 🧪 For tinkerers

The `checks/` folder has the scripts used to test this. They need [Pillow](https://pypi.org/project/pillow/) (`pip install pillow`):

- `compositor_test.py` shows a test copy of the snow and measures its processor use.
- `clawd_preview.py` renders every scene to a contact sheet and GIFs (that's where the pictures above come from).
- `snow_preview.py` renders the snow GIF.
- `clawd_menu_test.py` and `logic_test.py` check the menu, the scene timing and live settings.
- `snow_measure.py` and `zorder_check.py` check processor use, click-through and stacking.

All of Clawd's scenes are plain lists of coloured rectangles in `clawd_overlay.pyw` (`scene()`), so adding your own is mostly a matter of drawing with numbers.

## 📄 License

[MIT](LICENSE). Have fun with it.

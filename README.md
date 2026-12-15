# ❄️ Snowy Clawd

**Gentle snow and a cozy little pixel Clawd for the Claude desktop app on Windows, as a Claude Code plugin.**

Install it once and it starts with Claude Code. Snow drifts over the Claude window while you work, and Clawd sits in the corner doing his own thing: warming up by the fireplace, sipping hot chocolate, staring at the Christmas lights with big shiny eyes, napping in bed, or typing away on his laptop whenever Claude is busy. Drag him anywhere, click him for hearts, right-click him to choose what he does. Type `/snowy` for the settings.

<p align="center">
  <img src="docs/images/snow.gif" alt="Calm snow falling over a mock-up of an app window: flakes at the sides, faint ones in the middle" width="720">
</p>

<p align="center">
  <img src="docs/images/clawd_fireplace.gif" alt="Clawd wrapped in a red blanket next to a crackling fireplace" width="400">
  <img src="docs/images/clawd_lights.gif" alt="Clawd gazing up at colour-changing Christmas lights with big sparkly eyes" width="400">
</p>

> **Unofficial fan project.** Not made, endorsed or supported by Anthropic. Claude and Clawd belong to Anthropic; this is just a bit of winter cheer for people who like them.

---

## 📦 Install

**1. Have Python 3 for Windows.** Skip this step if you already have it. If not, get it from [python.org](https://www.python.org/downloads/windows/) and run the installer with its default options. Snowy Clawd uses nothing beyond what that installer includes.

**2. Add the plugin.** Pick whichever way you use Claude:

- **Claude desktop app:** click **+** next to the message box → **Plugins** → **Add marketplace**, enter `paulgegenyi/snowy-clawd`, then **Add plugin** next to **Snowy Clawd**.
- **Claude Code in a terminal:** type this, answer `y`, and press Enter for the scope:
  ```
  /plugin install snowy-clawd --marketplace paulgegenyi/snowy-clawd
  ```
- **Or from PowerShell:**
  ```powershell
  claude plugin install snowy-clawd --marketplace paulgegenyi/snowy-clawd
  ```

**3. Start a new chat.** The snow and Clawd appear over the Claude desktop app. That's it.

## 🎚️ Switching it on and off

Type these in Claude Code (they answer instantly, without starting a turn):

| Type | What happens |
|---|---|
| `/snowy` | Opens the **Snow & Clawd** settings window |
| `/snowy off` | Switches the snow and Clawd off, and they **stay off** when Claude Code starts |
| `/snowy on` | Switches them back on (and they start with Claude Code again) |
| `/snowy ontop on` | **Clawd always on top**: he stays over every window, whatever app is in front, and you can drag him anywhere (`/snowy always on top on` works too) |
| `/snowy ontop off` | Clawd shows only while the Claude app is in front |
| `/snowy autostart off` | They no longer start with Claude Code; `/snowy on` still starts them by hand |
| `/snowy autostart on` | They start with Claude Code again |
| `/snowy status` | Says what is running and what starts with Claude Code |

The settings window has the same switches: **Start with Claude Code** at the top, then **Snow falling** and **Clawd on screen**. Whatever you switch off stays off at the next start, so if you only want Clawd, untick the snow once.

## ✨ What you get

- **Snow that doesn't get in your way.** Soft, slightly see-through flakes with a faint shadow, so they show on light and dark themes. A few of the bigger ones are six-armed crystals that slowly turn. The middle of the window, where you read, stays calm: faint snow, no snow, or the same as the sides, your choice.
- **Almost no processor use.** The snow is handed to Windows' own screen compositor once, and Windows plays it on the graphics chip by itself. The program just sleeps.
- **Clawd, the cozy desk buddy.** He lives in a little see-through window over Claude's, with a very slight drop shadow so he stands out on light backgrounds. You can drag him anywhere over it, click him for hearts, or right-click him for a menu.
- **He knows when Claude is working.** In *Surprise me*, while Claude Code is writing in any chat, he types on his laptop. When it finishes, he celebrates.
- **One settings window for everything.** Start with Claude Code, snow on or off, amount, opacity, speed, flake size, crystals, the calm reading area, Clawd on or off, his scene, and how often he switches activities. Every change shows within a second.
- **Out of the way.** The snow always falls inside the Claude window, also while you work in another app beside it, but it sits directly on top of Claude only: any window you put in front of Claude covers the snow too, so it never shows over your other apps. Clicks, typing and scrolling go straight through it to Claude. Clawd shows while Claude is the window in front. Both switch themselves off 30 seconds after Claude closes.
- **Or Clawd always on top, if you like.** One switch keeps Clawd over every window, your browser included, and lets you drag him anywhere on the screen.

## 🎄 Clawd's scenes

**39 scenes** in five groups. They aren't little stories: each is one calm, cozy moment that just keeps quietly looping, so Clawd is good company in the corner of your screen rather than something to watch. Right-click him, open a group, and **hover any scene to watch a little preview of it** before you pick it. Pick one to keep it on a loop, or choose **Surprise me** to let him do a bit of everything.

<p align="center">
  <img src="docs/images/menu.png" alt="Clawd's right-click menu with the Cozy group open and a live preview card playing a scene" width="760">
</p>

| | | |
|:---:|:---:|:---:|
| <img src="docs/images/clawd_fireplace.gif" width="260"><br>**By the fireplace, in a blanket** | <img src="docs/images/scenes/cozy_window.gif" width="260"><br>**Watching the snow from the window** | <img src="docs/images/scenes/cozy_kitten.gif" width="260"><br>**A kitten asleep on his lap** |
| <img src="docs/images/scenes/cozy_bake.gif" width="260"><br>**Cookies warm from the oven** | <img src="docs/images/scenes/cozy_knit.gif" width="260"><br>**Knitting a striped scarf** | <img src="docs/images/clawd_read.gif" width="260"><br>**Reading a book** |
| <img src="docs/images/clawd_lights.gif" width="260"><br>**Watching the Christmas lights** | <img src="docs/images/scenes/cute_bird.gif" width="260"><br>**A robin on his paw** | <img src="docs/images/scenes/cute_stars.gif" width="260"><br>**Stargazing** |
| <img src="docs/images/scenes/funny_marshmallow.gif" width="260"><br>**Toasting a marshmallow** | <img src="docs/images/scenes/funny_fishing.gif" width="260"><br>**Ice fishing (caught a boot)** | <img src="docs/images/scenes/funny_twin.gif" width="260"><br>**With his snow twin** |
| <img src="docs/images/scenes/winter_igloo.gif" width="260"><br>**Peeking out of his igloo** | <img src="docs/images/scenes/winter_skate.gif" width="260"><br>**Gliding on the ice** | <img src="docs/images/scenes/winter_penguin.gif" width="260"><br>**With his penguin friend** |
| <img src="docs/images/clawd_type.gif" width="260"><br>**Typing on his laptop** | <img src="docs/images/scenes/funny_tangled.gif" width="260"><br>**Tangled in fairy lights** | <img src="docs/images/scenes/cute_teddy.gif" width="260"><br>**Hugging his teddy** |

**All of them:**

- **Cozy (16):** By the fireplace, in a blanket · Sipping hot chocolate · Holding hot chocolate · Asleep in bed · Reading a book · Drinking coffee · Napping in his beanie · Knitting a striped scarf · Watching the snow from the window · Cookies warm from the oven · Writing to Santa by candlelight · Shaking a wrapped present · A kitten asleep on his lap · Listening to music · Doing a jigsaw puzzle · Pouring a cup of tea
- **Cute (8):** Watching the Christmas lights · Catching a snowflake · Waving · Dancing · A robin on his paw · Hugging his teddy · Holding a heart balloon · Stargazing
- **Funny (8):** Toasting a marshmallow · Tangled in fairy lights · A ladybug on his nose · A tiny snowman on his head · Lazy juggling · On a sled that never goes · Ice fishing (caught a boot) · With his snow twin
- **Winter fun (6):** Decorating the tree · Building a snowman · Lying in a snow angel · Gliding on the ice · With his penguin friend · Peeking out of his igloo
- **Working (1):** Typing on his laptop (in *Surprise me* he types whenever Claude Code is busy)

In **Surprise me** he also hops, walks, thinks and yawns in between.

## 🖱️ Using Clawd

| Do this | What happens |
|---|---|
| **Drag** him | He reacts to whatever he was doing. Wrapped in his blanket he shivers ("brr!") with his feet sticking out. Holding hot chocolate, he lifts the mug up high to keep it safe ("my cocoa!"); in the middle of a sip, he just keeps sipping ("slurp"). In bed he keeps sleeping, hugging his pillow. His scene (fireplace, lights, bed, desk, tree…) comes along while you carry him, so you see how much room he'll take. Let go and he's straight back in it, and remembers the new spot |
| **Click** him | Each scene has its own reaction: hearts over his blanket by the fire, a marshmallow popping out of his mug, every Christmas light flashing at once, one sleepy eye opening in bed, a heart on his laptop screen… |
| **Right-click** him | His menu: the scenes by group (hover one for a live preview), **Stop the snow** (or Start the snow), **Clawd always on top**, open the settings, put him back in the top-right corner, **Stop Clawd**, or **Stop the snow and Clawd**. Whatever you stop stays off at the next start; type `/snowy on` to bring them back |

<p align="center">
  <img src="docs/images/reactions.png" alt="Clawd picked up and clicked in six scenes: fireplace, hot chocolate, Christmas lights, bed, laptop and tree" width="640">
</p>

<p align="center">
  <img src="docs/images/panel.png" alt="The Snow & Clawd settings window" width="400">
</p>

## 🎛️ Settings

Everything is in the settings window (`/snowy`, or right-click Clawd → **Snow & Clawd settings…**). **Calm snow defaults** puts the snow back to these:

| Setting | Default | Range | What it changes |
|---|---|---|---|
| Start with Claude Code | on | on / off | Whether the snow and Clawd start when a Claude Code session starts |
| Amount | 45 flakes | 5 – 150 | How many flakes are on screen at once |
| Opacity | 45% | 10 – 100% | How see-through the snow is |
| Speed | 60% | 20 – 200% | How fast flakes fall and sway |
| Flake size | 100% | 50 – 200% | How big the flakes are |
| Turning crystals | on | on / off | Whether some big flakes are slowly turning six-armed crystals |
| The middle of the window | faint | faint / none / same | How much snow falls where the chat usually sits |
| What Clawd is doing | Surprise me | any scene | One scene on a loop, or a bit of everything |
| Switch every | 30 s | 5 s – 5 min | In *Surprise me*, how long he keeps one activity |
| Clawd always on top | off | on / off | Clawd stays on screen over every app (your browser too) and can be dragged anywhere on the screen |

While the settings window or Clawd's menu is open, the snow and Clawd stay visible, so you can watch each change land. Your settings live in `%USERPROFILE%\.claude\snowy-clawd`, so updating the plugin never resets them.

## ⚙️ How it works

**Starting with Claude Code.** When a Claude Code session starts, the plugin runs a tiny launcher (`snowy.py`). The launcher starts the snow and Clawd as programs of their own, then exits straight away, so your chat never waits on it. If they're already running, nothing happens, and they never start twice. They keep running between chats, and they switch themselves off 30 seconds after the Claude app closes.

**The snow** draws each kind of flake once, smoothly anti-aliased and with a soft shadow. It then describes every flake's endless fall to [DirectComposition](https://learn.microsoft.com/windows/win32/directcomp/directcomposition-portal), the compositor Windows itself uses to put windows on screen: where each flake starts, how fast it falls, how it sways, how a crystal turns. Windows loops those animations on the graphics chip, so the Python program only wakes a few times a second to follow the Claude window.

Measured on a laptop with Intel Iris Xe graphics (1920 × 1080 at 60 Hz) with the default settings:

| | Load |
|---|---|
| The snow program | about 1% of one processor core (about 0.1% of the whole laptop) |
| Windows' compositor (`dwm.exe`) | about 4 – 14% of one core while the snow is showing |
| The graphics chip | about 5% |

**Clawd** is a small window with a see-through background, drawn in chunky pixels about nine times a second. He counts Claude Code as "working" while any conversation file under `%USERPROFILE%\.claude\projects` has been written in the last 20 seconds. He only looks at the files' modification times, never at what's in them.

## 🔄 Update or remove

```powershell
claude plugin update snowy-clawd@snowy-clawd      # get the newest version (then start a new chat)
claude plugin disable snowy-clawd@snowy-clawd     # keep it installed but switched off
claude plugin uninstall snowy-clawd@snowy-clawd   # remove it
```

In the desktop app, you can manage it from the same **+ → Plugins** menu. Run `/snowy off` first if they're running, or close and reopen the Claude app. To remove your settings too, delete `%USERPROFILE%\.claude\snowy-clawd`.

## 🧰 Without the plugin

The scripts also work on their own. Download the ZIP (green **Code** button → **Download ZIP**), unzip it somewhere permanent, open the Claude app, and double-click:

| File | What it does |
|---|---|
| `snow_overlay.pyw` | Turns the snow on, or off if it's on |
| `clawd_overlay.pyw` | Turns Clawd on, or off if he's on |
| `panel.pyw` | Opens the settings window |

If double-clicking opens an editor instead, right-click the file → **Open with** → **Python**.

## 🛠️ Troubleshooting

- **Nothing appears after installing:** start a *new* chat; the plugin starts them when a session starts. Then type `/snowy status`.
- **`/snowy` says it needs Python:** install Python 3 from python.org (step 1), then type `/snowy on`.
- **No snow and no Clawd, but status says on:** they only show while the Claude desktop app is the window in front. Click into Claude.
- **Still nothing:** open `%USERPROFILE%\.claude\snowy-clawd\status.json` (snow) or `clawd_status.json` (Clawd). `claude_found` should be `true`, and the snow's `error` should be `null`.
- **Too much snow:** lower Amount or Opacity, or set the middle of the window to *No snow there*.
- **Clawd covers something:** drag him away, or right-click him → *Back to the top-right corner*.

## 🧪 For tinkerers

The `checks/` folder has the scripts used to test this. They need [Pillow](https://pypi.org/project/pillow/) (`pip install pillow`):

- `compositor_test.py` shows a test copy of the snow and measures its processor use.
- `clawd_preview.py` renders every scene to a contact sheet and GIFs (the pictures above come from it).
- `snow_preview.py` renders the snow GIF, and `make_icon.py` renders the plugin icon.
- `reactions_preview.py` renders every scene's pickup and click reaction.
- `filmstrip.py` renders one scene (playing, carried or clicked) frame by frame, and `sweep_sheet.py` renders every scene at real size, four moments of its loop plus carried and clicked, for a look-over.
- `clawd_menu_test.py`, `logic_test.py` and `reaction_logic_test.py` check the menu, the scene timing, live settings, and that a pickup or click returns him to his scene.
- `anywhere_test.py` checks where he may be dropped: inside the Claude window, or anywhere on the screen when always on top.
- `snow_measure.py` and `zorder_check.py` check processor use, click-through and stacking.

- `scene_preview.py` renders any scene (or a whole scene file) to a contact sheet and GIFs, and `scene_sweep.py` runs every frame of every scene, pickup and click looking for errors.

The plugin itself is `hooks/register.ts`: it runs `snowy.py session-start` when a session starts and answers `/snowy`.

**Add your own scene:** every scene is a few plain functions that draw coloured rectangles. Drop a `.py` file into `clawd_scenes/` with a `SCENES` list. Each scene needs its loop, what happens when he's carried, and what happens when he's clicked. He'll show it in his menu, with its preview, the next time he starts. `clawd_scenes/README.md` explains the format, `clawd_kit.py` has the colours and helpers, and `clawd_scenes/cozy_tea.py` is a short, complete example.

## 📄 License

[MIT](LICENSE). Have fun with it.

# Funny Sound Schemes NVDA

* Author: Muhammed Musthafa RV Edappal
* Homepage: [https://github.com/muhammedmusthafarvedappal](https://github.com/muhammedmusthafarvedappal)
* NVDA compatibility: 2023.1 to 2026.1

Funny Sound Schemes NVDA plays cartoon-style comedy sounds as you move through objects.
Whenever the keyboard focus (Tab, arrow keys, Alt+Tab and so on) or the NVDA navigator object (object navigation)
lands on a control, a sound for that type of control plays. NVDA still speaks everything as usual.
It works immediately after installation (once NVDA restarts). There is no settings panel and no typing sounds.

## The comedy scheme

| Control | Sound |
|---|---|
| Button | Boing |
| Toggle button, switch | Double boing |
| Split, menu and drop-down buttons | Falling boing |
| Link | Slide whistle going up |
| Edit field, terminal | Duck quack |
| Password field | Sneaky "shh" and tiptoes |
| Document, article | Cartoon bonk |
| Check box | Squeaky toy |
| Radio button | Kazoo |
| Combo box | Spring wobble |
| List | Bubbles |
| List item | Bubble pop |
| Menu bar, menu | Cuckoo clock |
| Menu item | "Coo" |
| Tab | Clown horn honk |
| Toolbar | Double honk |
| Dialog, alert | Sad trombone |
| Window, pane | Whoosh |
| Heading | Kazoo "ta-da" |
| Slider, scroll bar, spin button, progress bar | Slide whistle up and down |
| Tree view item | Bloop |
| Table, table cell | Tiptoe |
| Graphic, icon | Camera pop |
| Status bar | Raspberry |
| Tooltip | Sparkle squeak |
| Grouping, section, landmark | Rubber band twang |
| Anything else (text, labels...) | Pop |

The sounds are WAV files in `globalPlugins/funnySoundSchemesNVDA/sounds` and can be replaced with your own WAV files of the same names.
The mapping is in `rolemap.py`.

## Building from source

1. Install Python 3.13, SCons and Markdown: `pip install scons markdown`
2. Optionally regenerate the sounds: `pip install numpy scipy`, then `python tools/generateSounds.py`
3. Run `scons` in the source folder. The package `funnySoundSchemesNVDA-1.0.0.nvda-addon` is created.

## Changes

### 1.0.0

* Initial release.

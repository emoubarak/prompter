---
name: prompter
description: Open a Markdown script as a full-screen teleprompter on the second monitor. Use when the user wants to read a script aloud for a voice-over or a talking-head recording, or asks to prepare one for reading.
---

# prompter

| Need | Command |
|---|---|
| Open a script | `prompter script.md` |
| Choose screen or speed | `prompter script.md --screen DP-1 --wpm 140` |
| Check the cleaned text without opening | `prompter script.md --no-open --text` |
| Why does it not open | `prompter doctor --json` |

Opening it takes over a monitor: do it when the user asks, not to test.

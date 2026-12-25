# prompter

![prompter: the script scrolls full screen at your speaking pace after a 3 second countdown, up arrow speeds it up to 190 words per minute; it starts from one command](docs/demo.gif)

[![tests](https://github.com/emoubarak/prompter/actions/workflows/tests.yml/badge.svg)](https://github.com/emoubarak/prompter/actions/workflows/tests.yml)

**Read your script to camera: one command turns a Markdown file into a full-screen teleprompter on your second monitor.**

- Speed in words per minute, with a countdown, paragraph jumps for retakes and a mirror mode.
- Headings, bracketed cues and prep notes are removed; the words of your sentences stay as written.
- Can follow your voice through a transcription server you run.

For people who record voice-overs or talking-head videos on Linux. Place a small monitor above or below the main
screen and run one command. A single Python file builds a page from the script and opens it full screen in a
separate Chromium window on that monitor.

## Install

Needs Linux, Python 3.10+ and a Chromium-based browser (Brave, Chromium, Chrome or Edge). Monitor detection on GNOME
uses PyGObject; other X11 desktops use `xrandr`.

```
git clone https://github.com/emoubarak/prompter.git
cd prompter
./install.sh          # links prompter into ~/.local/bin
prompter examples/sample.md
```

To build the page without opening a window:

```
$ prompter examples/sample.md --no-open
Page: ~/.local/share/prompter/sample.html  (137 words, about 0.9 min at 150 words/min)
```

## What it does

- **Cleans the script for reading.** Headings, cue lines such as `**[Intro]**` or `[B-roll]`, the prep
  notes above the first `---`, HTML comments (including `<!-- … -->` notes left for yourself) and code
  blocks in a programming language are removed. Bold, links and code marks are stripped. Each sentence gets its own line,
  never split after a title or an initial (`Dr. Smith`, `J. R. R. Tolkien`), and paragraphs are spaced
  for breathing, with a faint `• • •` marking each new section. The words of the sentences are left
  as written.
- **Opens on the right screen.** It finds your external monitor (GNOME through Mutter, other X11
  desktops through `xrandr`) and opens a full-screen window there. Pick another one with
  `--screen DP-2`, by model name, `--screen U2720Q`, or by the start of either (`--screen u27`);
  `prompter --list-screens` prints what is plugged in.
- **Scrolls at your speaking pace.** Speed is set in words per minute, not in pixels, so it stays
  right when you change the text size. The time left is shown on demand.
- **Stays out of the way.** Black background, a reading line marked by two arrows, text already read
  dims, the cursor hides itself, the screen does not go to sleep. Speed and text size are remembered
  per script.

## Keys

| Key | Action |
| --- | --- |
| Space or click | Play / pause, with a 3 second countdown before it starts |
| ↑ / ↓ | Faster / slower (10 words per minute per step) |
| ← / → | Previous / next paragraph, handy to redo a take |
| Mouse wheel | Scroll by hand |
| + / − | Text size |
| Home / End | Start / end of the script |
| M | Mirror (for a beam-splitter glass) |
| N | Narrow column: 3 or 4 words a line, reading line near the top, so your eyes barely move |
| V | Follow the voice / timed scroll (when a transcription server is set) |
| F | Toggle full screen |
| H | Show or hide the help |

Close the window with Alt+F4.

## Use

```
prompter script.md                  open on the external monitor
prompter script.md --screen DP-1    pick a monitor (connector or model name)
prompter script.md --wpm 140        starting speed, 20 to 600 words per minute
prompter script.md --size 64        starting text size, 28 to 140 pixels
prompter script.md --narrow        narrow column near the lens
prompter script.md --stt ws://…    follow the voice through a streaming transcription server
prompter script.md --no-stt        timed scroll only
prompter script.md --text           also write the cleaned script to script.prompter.txt
prompter script.md --no-open        only build the page
prompter script.md --lang fr        interface in French (or set PROMPTER_LANG=fr)
prompter script.md -- --kiosk       extra flags passed to the browser
prompter --list-screens             print the monitors found, then exit
prompter --version                  print the version
```

A number outside its range is refused with the flag named, rather than silently ignored: a speed of
`0` would otherwise look like "no speed set" and quietly fall back to 150. A script that cannot be
read (missing, a directory, not UTF-8) or a transcription server that is not a `ws://`/`wss://` URL
is reported in one line and exits with status 2, never a traceback.

`PROMPTER_BROWSER` picks the browser command. The page and the browser profile live in
`~/.local/share/prompter/`, apart from your usual browser profile.

## Follow the voice

With a streaming transcription server, the text follows what you say instead of a fixed speed: it moves on
when you speak, waits when you pause or improvise, and keeps the line you are reading on the reading line.
Space starts and pauses, V switches between voice and timed scroll, ← → and the wheel re-place you after a retake.

The page sends the microphone (16 kHz PCM) to a WebSocket that speaks the OpenAI realtime transcription events
(`session.update`, then `*.delta` text pieces), such as `nemo-speech serve` from
[NeMo-Speech.cpp](https://github.com/NVIDIA/NeMo-Speech.cpp) with a Nemotron streaming model. Each heard word is
matched against the next words of the script, with room for misheard and skipped words.

Run the server on the machine that records if you can: a busy remote server lags behind, a local one keeps up.
The config file (below) sets it once; servers are tried in order, and `stt_server` starts a local one
with the window and stops it when the last prompter window closes. `screen` names the monitor to prefer when it
is plugged in. The microphone is allowed once in the prompter's own browser profile, so it never asks:

```toml
screen = "U2720Q"
wpm = 150
size = 54
narrow = false
lang = "en"
stt = ["ws://127.0.0.1:8097/v1/audio/transcriptions/realtime",
       "ws://other-machine:8093/v1/audio/transcriptions/realtime"]
stt_lang = "fr-FR"
stt_server = ["nemo-speech", "serve", "--no-ui", "--threads", "4", "--host", "127.0.0.1", "--port", "8097",
              "--device", "cpu", "--asr-model", "/path/to/nemotron-3.5-asr-streaming-0.6b.q8_0.gguf"]
```

`wpm`, `size`, `narrow` and `lang` are what a new script opens with; a speed or a size you change with
the arrow keys is still remembered per script and wins over them, and a flag on the command line wins
over both. A value of the wrong type or outside its range is reported and ignored, so a typo in this
file never stops a recording.

## Configuration

`~/.config/prompter/config.toml`, or `config.toml` in the folder `PROMPTER_HOME`, or the file `PROMPTER_CONFIG`
names. Every key is optional. The `config.json` of earlier versions is still read while there is no `config.toml`;
Python 3.10 reads only the JSON form. `prompter install` writes a commented file, `prompter doctor` checks it,
`prompter config` shows it. There is no service: `status` lists none and `--enable` does nothing.


## Writing a script

See [examples/sample.md](examples/sample.md). Anything above the first `---` (if it comes in the
first 15 lines) is treated as notes to yourself. Put a cue on its own line in brackets to mark a
section for the edit: it is hidden from the prompter and becomes a section break. HTML comments,
code blocks that name a language and `[//]: # (…)` comments are notes too, and are never read aloud.

```markdown
# Episode 1

Notes for me: B-roll list is in the shot doc.

---

**[Hook]**

You spent a whole weekend on your first video. Twelve people watched it.
```

## Notes on Wayland

Wayland does not let an app choose where its window goes, so on a Wayland session prompter starts
the browser through Xwayland (`--ozone-platform=x11`), which does. It also avoids flicker on some
60 Hz USB-C monitors placed next to a high refresh rate laptop screen.

## Scope

- Owns: cleaning a Markdown script and scrolling it full screen on a chosen monitor.
- Does not: record audio or video, rewrite your sentences, or ship a transcription model.

## Works with

- Works with a streaming transcription server to follow your voice, if one is configured. Without one, it scrolls at a fixed speed and does not open the microphone.

## Data sources

External pages checked 2026-12-24.

- Script and settings: local files.
- Voice (optional): your microphone, streamed to the WebSocket address you configure, such as [NeMo-Speech.cpp](https://github.com/NVIDIA/NeMo-Speech.cpp) on your machine. A remote address receives your audio.

## Tests

```
python3 -m unittest discover -s tests
```

The tests cover script cleaning, sentence splitting and monitor selection. GitHub Actions runs them on Python 3.10
and 3.13. The page's scrolling and voice following have no automated test.

## Design choices

- One file with no dependency to install: the page, its CSS and its JavaScript are embedded in the Python script.
- A browser does the rendering, with its own profile in `~/.local/share/prompter/`, so the microphone permission and
  the saved speed stay out of your everyday profile.
- Speed is stored in words per minute and converted to pixels from the current layout.
- The microphone is read with `ScriptProcessor`, a deprecated API, because an `AudioWorklet` module cannot be loaded
  from a `file://` page.

## Limits

- Linux and Chromium-based browsers only.
- A horizontal rule in the first 15 lines hides everything above it, whether or not it was meant as notes.
- Sentence splitting and the narrow column's line breaks are heuristics written for English and French.
- Voice following needs a transcription server that you run yourself.
- The help panel does not wrap: on a 1280 px wide window its ends are cut off.

## License

MIT

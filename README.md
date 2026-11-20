# Shadowrun: Hong Kong - Extended Edition: static recompilation

Shadowrun: Hong Kong - Extended Edition (Harebrained Schemes, 2015) recompiled with
[netrecomp](https://github.com/sp00nznet/netrecomp): all of the game's C# (and the
Unity engine's managed side and the class library) is compiled ahead of time to native
code, and Unity's player runs it through a drop-in `mono.dll` instead of mono's JIT.
The **Steam** release (3.1.2, Unity 4.6.2f1) is supported.

This repo carries the setup and the per-title notes; the compiler and runtime live in
netrecomp, which follows the house style of [pcrecomp](https://github.com/sp00nznet/pcrecomp).
It follows [Shadowrun Returns](https://github.com/sp00nznet/shadowrun-returns-recomp) and
shadowrun-dragonfall-recomp, and is laid out the same way.

**Generated source is not distributed, and neither is any game data.** You supply your own
copy of the game; the recompiler runs on your machine and writes into gitignored folders.

## Status

**v0.1.0-dev, pre-alpha. In game: New Game through character creation into the first scene.**

| Step | Steam 3.1.2 |
|---|---|
| Version detection (Assembly-CSharp.dll SHA-256) | yes |
| Managed code lifted to C | 111105/111106 methods (5197 icalls, 450/451 P/Invokes) |
| Generated C compiles | yes (~164 MB) |
| `mono.dll` links and Unity's player loads it | yes: the 4.6 player asks for 206 exports, 25 more than 4.2/4.3; netrecomp now has them |
| Main menu, windowed | yes (screenshot below) |
| In game | yes: the Extended Edition notice, campaign select, difficulty, character creation (gender, race, archetype, karma, etiquette, first/last/street name typed into Unity 4.6 input fields), the painted intro and title, the Hard Landing briefing loads (`a1_Docks_s1`) and autosaves, and the docks scene plays with its opening dialogue. Combat not reached yet |

Runtime work it needed (in netrecomp, branch `sr-dfhk`): the Unity 4.5/4.6 exports: per-class
userdata that the player reads at a fixed offset, the split liveness API (allocate, stop the
world, roots, finalize, start the world, free), `mono_runtime_invoke_array`, attribute
construction and `unity_mono_method_is_generic`/`_inflated`.

The one method that doesn't lift is `WinFuncs.GetTouchPoint`, a P/Invoke for Windows touch
input that takes a struct with a `bool` by value (the same one as in Returns and Dragonfall).

Known gaps (the game carries on past each): sockets have no internal calls yet (a `UdpClient`
throws `MissingMethodException` for `Socket_internal`), and Steamworks rejects two cloud
callback structs because `Marshal.SizeOf` ignores `[MarshalAs]` layouts.

## Screenshots

Steam 3.1.2, 1280x720 windowed, recompiled `mono.dll`. Taken by the game itself
(`NR_INPUT` `shot`) on a hidden desktop.

![Main menu](docs/screenshots/main-menu-steam.png)

New Game, character creation:

![Character creation](docs/screenshots/new-game-steam.png)

The intro:

![Intro](docs/screenshots/intro-steam.png)

The first scene, the docks at Victoria Harbour, and its opening dialogue:

![Arrival](docs/screenshots/arrival-steam.png)

![First scene](docs/screenshots/first-scene-steam.png)

## Getting Started

You need your own copy of Shadowrun: Hong Kong - Extended Edition from Steam.

### Quick start

1. Download this repo (Code > Download ZIP) and unzip it anywhere.
2. Double-click **`Setup.cmd`**. It checks for Python, the .NET 8 SDK, the Visual Studio
   C++ build tools, LLVM and Git, and asks before installing any of them (with sizes). It
   then finds the game in your Steam library, copies it into `game\<version>\`, recompiles
   it and installs the result into that copy. Your own install is never changed.
3. Run **`Play Shadowrun Hong Kong (steam-3.1.2).cmd`**. The Steam client needs to be running.

A failed run stops with one sentence saying what to do, and writes details to `setup.log`.
Running it again skips what's done.

### Step by step

The same steps by hand. Prerequisites: Python 3.10+, .NET 8 SDK, Visual Studio 2022 with
"Desktop development with C++", LLVM 18+ (`C:\Program Files\LLVM`), Git.

1. Get netrecomp next to this repo:
   ```
   git clone https://github.com/sp00nznet/netrecomp ..\netrecomp
   ```
2. Copy the game somewhere writable, e.g. `game\steam-3.1.2\`, and put `steam_appid.txt`
   (`346940`) beside `SRHK.exe`.
3. Recompile the managed code:
   ```
   dotnet build -c Release ..\netrecomp\tools\netrecomp
   dotnet ..\netrecomp\tools\netrecomp\bin\Release\net8.0\netrecomp.dll lift game\steam-3.1.2\SRHK_Data\Managed -o work\steam-3.1.2\gen
   ```
   Expected: `lifted 111105/111106 methods (5197 icalls, 450/451 pinvokes) in 27s -> work\steam-3.1.2\gen`
4. Compile `mono.dll` (10-20 minutes on a desktop; it is ~164 MB of C):
   ```
   py -3 ..\netrecomp\tools\build.py --gen work\steam-3.1.2\gen --out work\steam-3.1.2\mono.dll
   ```
5. Replace `game\steam-3.1.2\SRHK_Data\Mono\mono.dll` with it (keep the original).

Usual trip-ups: `python` opening the Microsoft Store means the Store alias is on, so use
`py`. A new PATH needs a new terminal window. In Git Bash, pass `--opt=-O1`, not `/O1`.

## Usage

```
SRHK.exe                                  normal run (from game\<version>\)
set NR_DEBUG=1                                  print every managed throw and fault with a native stack
set NR_INPUT=input.txt                          play from a command file (click X Y, key VK, wait MS, shot PATH)
set NR_MUTE=1                                   mute the game's own audio
```

### Test runs on a hidden desktop

`tools\hiddenrun.py` runs the copy on a private desktop (nothing appears on your screens and
focus is never taken), muted, with scripted input, and has the game save screenshots itself:

```
py -3 tools\hiddenrun.py --prefs "Harebrained Schemes\SRHK" --pref Settings.IsFullScreen=0 --pref Settings.ResolutionFullScreen=0 --secs 300 --shot 60 --out work\run -- game\steam-3.1.2\SRHK.exe -force-d3d11 -screen-width 1280 -screen-height 720
```

- `-force-d3d11`: D3D9 can't create a device on a desktop that isn't shown, and Unity's
  OpenGL fallback renders black there.
- `--pref`: Hong Kong keeps its own fullscreen setting in PlayerPrefs and defaults to
  fullscreen at the desktop resolution, which a hidden desktop can't do. The values are set
  for the run and put back afterwards.
- Append commands to `work\run_input.txt` while it runs. `tools\newgame-input.txt` is the
  command list that goes from the main menu through character creation into the first scene
  at 1280x720 (its first click dismisses the one-time Extended Edition notice).

## Building from source

`tools/setup.py` is the build: it drives netrecomp's translator and `build.py`
(clang-cl, x86). `tools/versions.json` maps `Assembly-CSharp.dll` hashes to versions, and the
built `mono.dll` checks the hash of each assembly Unity loads against the one it was compiled
from. See [docs/versions.md](docs/versions.md).

## License

MIT, see [LICENSE](LICENSE). Shadowrun: Hong Kong is (c) Harebrained Holdings; nothing from
it is in this repo.

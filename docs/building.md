# Building and running Shadowrun: Hong Kong - Extended Edition

## Step by step

The same steps by hand. Prerequisites: Python 3.10+, .NET 8 SDK, Visual Studio 2022 with
"Desktop development with C++", LLVM 18+ (`C:\Program Files\LLVM`), Git.

1. Get netrecomp next to this repo:
   ```
   git clone -b sr-dfhk https://github.com/sp00nznet/netrecomp ..\netrecomp
   ```
2. Copy the game somewhere writable, e.g. `game\steam-3.1.2\`, and put `steam_appid.txt`
   (the game's Steam app id, from `tools/versions.json`) beside `SRHK.exe`.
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

- Every run sets `NR_NO_STEAM=1` (the Steam API reports not running, so nothing reaches
  Steam Cloud) and `NR_DATA_DIR=work\userdata` (saves and per-user folders stay in the
  repo). netrecomp's network policy allows loopback only unless `NR_NET_ALLOW` says more.
- `-force-d3d11`: D3D9 can't create a device on a desktop that isn't shown, and Unity's
  OpenGL fallback renders black there.
- `--pref`: Hong Kong keeps its own fullscreen setting in PlayerPrefs and defaults to
  fullscreen at the desktop resolution, which a hidden desktop can't do. The values are set
  for the run and put back afterwards.
- Append commands to `work\run_input.txt` while it runs. `tools\newgame-input.txt` is the
  command list that goes from the main menu through character creation into the first scene
  at 1280x720 (its first click dismisses the one-time Extended Edition notice).
- `tools/smoke.sh` plays that list load-tolerantly: it starts once the log shows the main
  menu, feeds one command at a time with every wait scaled (2.5x on a busy machine), and has
  the game screenshot itself once the first map loads:
  `bash tools/smoke.sh "$PWD" "Harebrained Schemes\SRHK" game/steam-3.1.2/SRHK.exe steam-3.1.2/SRHK_Data run 600 2.5`

## Building from source

`tools/setup.py` is the build: it drives netrecomp's translator and `build.py`
(clang-cl, x86). `tools/versions.json` maps `Assembly-CSharp.dll` hashes to versions, and the
built `mono.dll` checks the hash of each assembly Unity loads against the one it was compiled
from. See [docs/versions.md](docs/versions.md).

## Runtime notes

Runtime work it needed (in netrecomp, branch `sr-dfhk`): the Unity 4.5/4.6 exports: per-class
userdata that the player reads at a fixed offset, the split liveness API (allocate, stop the
world, roots, finalize, start the world, free), `mono_runtime_invoke_array`, attribute
construction and `unity_mono_method_is_generic`/`_inflated`.

The one method that doesn't lift is `WinFuncs.GetTouchPoint`, a P/Invoke for Windows touch
input that takes a struct with a `bool` by value (the same one as in Returns and Dragonfall).

Known gaps (the game carries on past each): sockets have no internal calls yet (a `UdpClient`
throws `MissingMethodException` for `Socket_internal`), and Steamworks rejects two cloud
callback structs because `Marshal.SizeOf` ignores `[MarshalAs]` layouts.


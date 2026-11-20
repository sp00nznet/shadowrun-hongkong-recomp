# Versions

| File | Steam 3.1.2 |
|---|---|
| Player (`SRHK.exe`) | Unity 4.6.2f1 |
| `Assembly-CSharp.dll` | `b31caf95...` |
| `Assembly-CSharp-firstpass.dll` | `a5619e21...` |
| `Assembly-UnityScript.dll` | `55800491...` |
| `UnityEngine.dll` | `1d2deb3f...` |
| `Mono/mono.dll` (the one replaced) | `1febd1e5...` |

(full hash of `Assembly-CSharp.dll` in `tools/versions.json`). Setup picks the version from
that hash, and the built `mono.dll` checks each assembly Unity loads against the one it was
compiled from. `Managed` also holds `UnityEngine.UI.dll` (Unity 4.6's new UI), which is lifted
with the rest.

The Steam copy keeps Steam integration (`SteamworksManaged.dll` P/Invokes into
`SteamworksNative.dll`); a copy outside the Steam folder starts with `steam_appid.txt`
(346940) beside the exe while the Steam client runs. Setup leaves out the `Soundtrack`
folder, which the game doesn't read.

The 4.6 player asks `mono.dll` for 206 exports; 4.2 and 4.3 ask for 181. The new ones are
listed in netrecomp's `docs/unity-host.md`. The player keeps its PlayerPrefs under
`HKCU\Software\Harebrained Schemes\SRHK`.

A GOG release exists; its hashes aren't in `versions.json` yet.

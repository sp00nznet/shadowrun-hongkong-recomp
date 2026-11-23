# Shadowrun: Hong Kong - Extended Edition — Static Recompilation

Static recompilation of **Shadowrun: Hong Kong - Extended Edition** (Harebrained
Schemes, 2015), the Steam release 3.1.2 (Unity 4.6.2f1). All of the game's C#,
Unity's managed side and the class library are compiled ahead of time to C, and
Unity's player runs it through a drop-in `mono.dll` instead of mono's JIT. It
builds on [netrecomp](https://github.com/sp00nznet/netrecomp), branch `sr-dfhk`,
not pcrecomp: it runs the game's own code, recompiled.

![The docks](docs/screenshots/arrival-steam.png)

## What it adds

- **A recompiled `mono.dll`**: the game's managed code runs as native code, with no JIT.
- **One-click setup**: `Setup.cmd` finds the game, works on a copy, and never changes your install.
- **A version check**: the built `mono.dll` checks each assembly Unity loads against the one it was compiled from ([docs/versions.md](docs/versions.md)).

## Getting Started

You need **your own copy**: the Steam build of *Shadowrun: Hong Kong -
Extended Edition*. Nothing from the game is in this repository; everything is
built on your machine from your copy, into gitignored folders.

1. Download this repository (Code > Download ZIP) and unzip it anywhere.
2. Double-click **`Setup.cmd`**. It checks for Python, the .NET 8 SDK, the
   Visual Studio C++ build tools, LLVM and Git, and asks before installing any
   of them (with sizes). It then finds the game in your Steam library, copies
   it into `game\<version>\`, recompiles it and installs the result into that copy.
3. Run **`Play Shadowrun Hong Kong (steam-3.1.2).cmd`** with the Steam client running.

A failed run stops with one sentence saying what to do, and writes details to
`setup.log`. Running it again skips what's done. Building by hand, usage and
hidden-desktop test runs are in **[docs/building.md](docs/building.md)**.

## Status

**v0.1.0-dev, pre-alpha. In game:** the Extended Edition notice, campaign
select, difficulty, character creation, the painted intro and title, the Hard
Landing briefing loads and autosaves, and the docks scene plays with its
opening dialogue. Combat not reached yet.

| | Steam 3.1.2 |
|---|---|
| Methods lifted to C | 111,105 of 111,106 (5,197 icalls, 450 of 451 P/Invokes) |
| Generated C | compiles, about 164 MB |
| Unity 4.6 exports | 206, 25 more than 4.2/4.3; netrecomp now has them |
| How far it plays | New Game to the docks scene's opening dialogue (`a1_Docks_s1`) |
| Retest 2026-11-23 | netrecomp `sr-dfhk` 01c987e (Chronicles/BATTLETECH runtime fixes, fail-closed network policy, Steam API off): New Game to the Hard Landing briefing in `a1_Docks_s1` again, autosave in `work/userdata` ([screenshot](docs/screenshots/retest-sr-dfhk.png)) |

The runtime work it needed and the known gaps are in
[docs/building.md](docs/building.md#runtime-notes); [ROADMAP.md](ROADMAP.md) is what comes next.

## Screenshots

Steam 3.1.2, 1280x720 windowed, recompiled `mono.dll`, taken by the game itself
on a hidden desktop.

| | |
|---|---|
| ![Main menu](docs/screenshots/main-menu-steam.png) | ![Character creation](docs/screenshots/new-game-steam.png) |
| ![Intro](docs/screenshots/intro-steam.png) | ![First scene](docs/screenshots/first-scene-steam.png) |

## Documentation

- [docs/building.md](docs/building.md): building by hand, usage, hidden-desktop test runs, runtime notes
- [docs/versions.md](docs/versions.md): supported versions and their hashes
- [ROADMAP.md](ROADMAP.md), [CHANGELOG.md](CHANGELOG.md), [CONTRIBUTING.md](CONTRIBUTING.md)

## Related

Other Unity games on netrecomp:
[Shadowrun Returns](https://github.com/sp00nznet/shadowrun-returns-recomp),
[Dragonfall](https://github.com/sp00nznet/shadowrun-dragonfall-recomp),
[Chronicles](https://github.com/sp00nznet/shadowrun-chronicles-recomp),
[Wasteland 2](https://github.com/sp00nznet/wasteland2-recomp),
[BATTLETECH](https://github.com/sp00nznet/battletech-recomp),
[Despotism 3k](https://github.com/sp00nznet/despotism3k-recomp).

## License

MIT for this repository's own code ([LICENSE](LICENSE)). Shadowrun: Hong Kong
is © Harebrained Holdings; none of its files, and nothing generated from them,
is in this repository.

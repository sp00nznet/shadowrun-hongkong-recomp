# Changelog

All notable changes to this project. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
versions: [SemVer](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-04

### Added
- `launcher/launcher.json` and a hand-run installer workflow for
  recomp-launcher (it builds on pushes and `v*` tags, and a tag's release carries the installers).
- `Setup.cmd` and `tools/setup.py` (from shadowrun-returns-recomp): prerequisites (asking
  before installing), finds the game in the Steam library, identifies it by the SHA-256 of
  `Assembly-CSharp.dll`, copies it to `game\<version>\`, recompiles it with netrecomp,
  installs the built `mono.dll` into the copy and writes a launcher.
- `tools/versions.json`: Steam 3.1.2 (Unity 4.6.2f1).
- Lifts 111105/111106 methods; the generated C compiles and the 4.6 player loads `mono.dll`
  (after netrecomp gained the 25 exports Unity 4.5/4.6 added).
- Main menu, New Game, character creation, the intro and the first scene (the docks) with
  its opening dialogue, on Steam 3.1.2. Screenshots in `docs/screenshots/`.
- `tools/hiddenrun.py`: runs the copy on a hidden desktop, muted, with scripted input and
  in-game screenshots; `tools/newgame-input.txt`, the scripted New Game.

### Changed
- README in the house order: the setup and version check under Getting Started, the
  other netrecomp games in the introduction.

### Fixed
- `Setup.cmd` returns `tools\setup.py`'s exit code, and under recomp-launcher
  (`RECOMP_LAUNCHER=1`) it waits for no key and installs Python without
  asking: it always paused at the end and always exited 0, so a failed setup
  looked like a finished one.


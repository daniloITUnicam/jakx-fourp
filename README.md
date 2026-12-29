# FourP for Jak X

Play offline Exhibition with three or four players on one PC. This experimental Windows x64 build targets OpenGOAL v0.4.3 and adapts [Jak X 4P for PCSX2](https://github.com/daniloITUnicam/jak-x-4p).

## Install

Add this mod source in OpenGOAL Launcher, then install FourP under Jak X.

```text
https://raw.githubusercontent.com/daniloITUnicam/jakx-fourp/main/mods.json
```

For manual installation, [download JakX-FourP.zip](https://github.com/daniloITUnicam/jakx-fourp/releases/download/v0.3.0/JakX-FourP.zip) and import it from local files in the Jak X Mods menu. Both methods require your own installed copy of Jak X.

## Play

1. Connect three or four SDL-compatible controllers before starting the game.
2. Launch FourP from the Jak X Mods menu.
3. Choose Exhibition, Offline, then **Multiplayer**.
4. In event setup, choose a race supporting CPU opponents. The **Players** row replaces Screen Mode just below Performance. Press **Right** once to change 2 to 3 or twice for 4. Left steps back. Both new labels follow the in-game text language across all 22 options.
5. Confirm P1 and P2. The garage opens again for P3 and, in a four-player race, P4. Each player can cycle through unlocked drivers and choose a car. Confirm with Cross. Triangle from P3 returns to P2, and Triangle from P4 returns to P3. A driver already taken by another player cannot be confirmed.
6. The CPUs setting counts computer opponents only. Choose zero for a human-only grid.

### Offline Deathmatch in v0.3.0

Offline Deathmatch arenas with the standard five-CPU limit support up to eight competitors. Four people can play against four CPUs, or three against five. CPUs can use locked drivers without changing your save. Each CPU gets a distinct driver. The two extra cars share existing chassis resources. The engine only loads six driver models, so the two additional drivers may be missing from the cockpit. Other modes keep their original grid limits.

Each screen has its own score and weapon state. Sound positioning uses the upper pair of cameras for a stable stereo mix. Health markers use the driver's seat as an anchor. The minimum size at distance is 82% of the close-up size.

Deathmatch shows the arena intro on both rows. In shared columns, FourP disables the original kill banner and pickup pulses to prevent them from appearing on the wrong screen. Personal fades only affect the upper driver. The game still has two profile balances. Extra players can see their match statistics but do not earn separate profile credits.

P1 and P2 occupy the top row. P3 is centered underneath in 3P. In 4P the lower row shows P3 on the left and P4 on the right. To disable the mod, launch the standard game.

## Alpha limitations

- The engine renders two views per frame. Each row updates at half the game frame rate.
- P3 and P4 use a fixed chase camera and P1's control scheme. During garage selection, P1 can also operate P3's menu and P2 can operate P4's. Some HUD elements, team assignments, finish conditions and labels still follow the underlying CPU or two-player rules.
- Extended play is limited to offline Exhibition. Adventure, LAN and online do not activate the extra drivers.
- Physical controller routing, event compatibility and complete races still need playtesting. Try a standard circuit first. Search for `[FourP]` in the session log to check the selected drivers and active cameras.

## Build from source

Use the OpenGOAL v0.4.3 source tree (6e5d189a), Visual Studio 2022 x64 C++ tools, CMake 3.31, Ninja, NASM and Python 3.10 or later. Run these commands in a VS x64 developer prompt from this directory, with a clean OpenGOAL checkout in the sibling directory `jak-project`.

```powershell
git -C ../jak-project apply ../FourP/engine.patch
cmake -S ../jak-project -B ../build-fourp -G Ninja -DCMAKE_BUILD_TYPE=Release -DSTATICALLY_LINK=ON
cmake --build ../build-fourp --target gk --parallel 6
python build.py --tools "C:/path/to/versions/official/v0.4.3" --runtime ../build-fourp/bin/gk.exe
```

The archive contains the modified runtime, standard tools, libraries and patched GOAL sources. No ISO, extracted game files, saves or emulator files are included. For a development test only, append `tests/check.gc` to a disposable copy of `levels/common/jakx-init.gc` before compilation. Search the boot log for `FOUR`. Keep that test out of release builds.

See [NOTICE.md](NOTICE.md) for credits and licenses.

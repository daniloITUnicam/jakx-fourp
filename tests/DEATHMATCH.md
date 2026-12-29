# Offline Deathmatch checks

Use a separate local profile and a copy of the build with test input. Keep all test input, temporary scores and timing probes out of the launcher archive.

1. In Exhibition > Offline, select Clifftop Battlefield and four local players. Increase CPUs to four. Check that the eight competitors have distinct drivers.
2. Watch the opening sequence in all four panels. The establishing shots are shared. Check the last camera movement and the transition to each car.
3. Give P1 through P4 one, two, three and four kills, respectively. Set health to 24%, 48%, 72% and 96%. Check each panel against the underlying vehicle and score.
4. Check camera markers on a straight, in a turn and after a respawn. For each viewer, record all seven other live player IDs. A target outside the viewport should show a direction arrow.
5. Apply the black screen filter to P2, then let P1 crash. Check that P3 and P4 remain visible and their HUDs continue to update. The original shared-column kill banners are disabled.
6. Let the clock expire. Verify all eight ranking rows, placement text and the two profile payouts. The two overflow slots do not have portrait textures.
7. Repeat with three players and five CPUs. Check that P3 is centered, and P2 has no shared lower panel.
8. Verify the clean build with `python tests/verify.py <compiled-game-folder> <archive.zip>`.

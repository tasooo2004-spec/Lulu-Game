LULU - CAT ADVENTURE
====================

1) Install pygame:
   python -m pip install pygame-ce

2) Run:
   python main.py

THE STORY
Grumpy the evil cat locked Mimi in a cage. Collect 3 keys to free her!
Each level gives one key. Level 2 and 3 are locked until you finish the
level before them. Your keys are saved in progress.json (Settings ->
Reset Progress starts over).

LEVEL 1 - Falling Stars
  Catch 20 stars with the basket. A missed star = lose 1 heart.
  After 20 stars a golden KEY falls - catch it to win.
  Magnet: catch it, then press M (or the magnet button) to pull stars in.
  A pink heart sometimes falls to give a heart back.

LEVEL 2 - Danger Sky
  Catch 20 stars, then the key. Missed stars are OK here, but:
  BOMB   = lose ALL hearts (game over)
  SPIKES = lose 1 heart

LEVEL 3 - Cat Duel
  A cute fight with Grumpy. Throw hearts until his Grumpy meter is empty.
  He becomes friendly and drops the last key - grab it to open the cage!

CONTROLS
  Left / Right or A / D ... move
  M or SPACE (levels 1-2) .. use magnet
  UP or W (level 3) ........ jump over yarn balls
  SPACE or X (level 3) ..... throw hearts
  ESC or P ................. pause
  The on-screen buttons work with the mouse too.

OOP STRUCTURE
main.py: entry point
app.py: App, screens and game loop
level.py: abstract Level, shared finish behavior
catch_level.py: CatchLevel (levels 1 and 2)
duel_level.py: DuelLevel (level 3)
player.py: Player
faller.py: Faller
effects.py: Effects (particles)
ui.py: UI and drawing helpers
hud.py: in-game HUD
assets.py: images and font helpers
audio.py: AudioManager and sound resources
progress.py: ProgressStore
config.py: shared settings and Pygame display

Both level subclasses implement update, draw and on_key; App uses the
same interface for either level. Audio settings are held by AudioManager.
Original image/audio assets and progress.json are retained.

# Handoff: make "The Eighth God" film on the user's own PC

You are Claude Code running LOCALLY on the user's Windows laptop (ASUS TUF Gaming FX505GT: NVIDIA GTX 1650 4 GB (not Ti) + Intel UHD 630, i5-9300H, 16 GB RAM, ~830 GB free).
The earlier work was done in a cloud session with no graphics card; the user moved here so Blender can
draw on the GPU. Read CLAUDE.md first (beginner user: plain, friendly words; do the work for them).

## 1. Set up (do it for the user, one step at a time)
1. Get the code: `git clone -b claude/elevenlabs-model-setting https://github.com/Ricky-001-2/town-story-engine .`
   (into the empty folder the user chose). If git is missing, install Git for Windows (winget install Git.Git).
2. Install Blender 4.2 LTS or newer (winget install BlenderFoundation.Blender, or blender.org). Python 3.11+.
3. Run `python setup_check.py --fix`. It writes settings.json (finds Blender).
4. keys.env: the user must paste their own ElevenLabs key as `ELEVENLABS_API_KEY=...` (never in chat).
   Voice: "Little Dude II" id fBD19tfE58bkETeiwUoC, model eleven_v3 (see settings.json / audio_tools).
5. Graphics driver: check the installed NVIDIA driver (`nvidia-smi`, or Device Manager) and compare it with
   the newest **NVIDIA Studio Driver** for the GTX 1650 (notebook, not Ti) on nvidia.com/drivers or in the
   NVIDIA app. The user wants the Studio driver (not Game Ready). Tell them the current and newest version;
   they click the installer themselves (it may restart the screen). Re-check `nvidia-smi` afterwards.
6. GPU: EEVEE uses the GPU automatically. In Blender Preferences > System make sure the NVIDIA card is
   used (Windows: Settings > Display > Graphics > Blender > High performance). Check a test frame's speed.

## 2. The film (16:9 YouTube short film, cinematic)
- Story: "The Eighth God: The Boy With Nothing" (based on the user's brother's reel on his account
  crazyrobloxtown; Part 1 of 5). Seven gods give powers at 13 (Pyros fire, Maris water, Terran earth,
  Zephra wind, Voltus lightning, Sylva life, Solarn king). Tobi gets nothing; little sister Pip; bread;
  "When you get your power, can we have a house?" "With a door and everything." Then a purple light on
  the forbidden hill: the eighth god. The user wants A/B choices in it later.
- Sample clip: `bounce/clips/god1` (make_plan.py, plan.json, cards.json later, audio/music.wav from
  ElevenLabs music). Previous sample: ROBLOX_CONTENT_FACTORY/07_FILMS/EIGHTH_GOD_SAMPLE.mp4.
- The user's verdict: "his graphics are next level, ours aren't". Match the brother's look:
  1. Detailed statues (feathered wings, curved horns, halo rings with orbs, twisted tree god, spiral
     water god, sun disk + crown + cape for Solarn). Current simple ones: `_god()` in bounce/render/proplib.py.
  2. Rune circle + Cinzel name cards ("PYROS / God of Fire"): done in bounce/tools/film_post.py
     (card_layer). Put them in `<clip>/cards.json`: [{"t0","t1","name","title","color","x","y","r"}].
  3. Real stone plaza floor texture (bounce/render/setlib/god_plaza.py), softer haze, bloom, depth of field.
  4. Tobi with big spiky hair (new_character.py / CHARACTERS.md).
  5. Now that there is a GPU: render with `--quality final` and more samples (~32) and `--dof`.

## 3. Film commands
```
set BOUNCE_ASPECT=1.7778            (PowerShell: $env:BOUNCE_ASPECT="1.7778")  16:9 camera framing
python bounce/clips/god1/make_plan.py bounce/clips/god1/plan.json
python make_video.py check god1                      must say 0 problems
python bounce/tools/story_render.py bounce/clips/god1 --res 1920x1080 --samples 32 --quality final --jobs 1
set FILM=1  then  --only-post --music-db 10          letterbox bars, sentence subtitles, name cards
```
Shots take film camera extras (see make_plan.py presets push/pull/orbit: decay 0.955, dolly 0.75,
drift 0.18, orbit/orbit_drift). Cut every 1-2 s, vary size/angle, eyeline cuts, open loops (the
user asked for "excellent cuts" and a "full cinematic feel").

## 4. House rules
- Never post or upload anything without the user's permission. End updates with "Nothing has been posted."
- Times in EST only. Plain English. You cannot hear audio: ask the user to listen.
- Commit and push after each delivery (branch claude/elevenlabs-model-setting). Never commit keys.env.

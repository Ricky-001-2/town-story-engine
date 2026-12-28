# PlushPop 3D (style for the user's OTHER channel)

Saved 2026-12-28. This is "Style 1 / 3D Cartoon" from the style samples: round, soft, Pixar-like
characters (big heads, big shiny eyes, squash-and-stretch bounce), soft pastel light, depth of field,
3 camera cuts per few seconds with the camera always moving (the user asked for that).

The user said: "Style 1 is perfect but that is for another channel... I'll tell you what we gonna do with it."
So: do NOT use it for the Roblox "In this town" channel, and do not start anything with it until the user
says what the channel is for. Wait for their plan.

Files:
- sample.mp4: the 4.6 s sample the user approved (with sound).
- sample_scene.py: the Blender script that drew it:
  `blender -b -P sample_scene.py -- cartoon3d <outdir> [frame]` (style name inside the script is "cartoon3d").
  Fast settings: Eevee, 8 samples, no ray tracing, 540x960 (50%) -> about 20-60 s a frame on this box.
- mix_sound.sh: adds voice + music + whooshes + label to the frames.

Still to build when the user is ready: real faces (brows, expressions, lip sync), walking/pointing
poses, more characters, sets, and a plan format like the Roblox engine's.

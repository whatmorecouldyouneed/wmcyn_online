# Claude critique notes (2027-01-01)

Claude (Sonnet, Gio's Claude Pro, in Edge on Gio's PC) reviewed the scene
description first, then the actual front render image.

## First pass (description only)
- Wrote an upgrade script (v1). Later scrapped by Claude itself: DO NOT RUN v1.
  It would swap the camera, paint lane stripes over the radial floor, drop a
  wrong-sized Earth in, replace world/compositor, and switch to AgX (dulls
  the pinks).
- Ideas kept: 10s seamless loop, 300 frames at 30fps, 120 BPM (20 beats) so
  band rotation can hit the beat; optional NASA Blue Marble texture through
  sphere UVs into a day/night shader, credit NASA; dedicated vertical camera
  1080x1920 instead of center crop (crop keeps only ~607px / 32% width, loses
  speakers, pillars, ring edges, maybe laptop/controller); move speakers
  inward/back; keep avatar face and WMCYN text out of top 10% and bottom 30%
  (TikTok UI/chat zones).

## Second pass (actual render image)
- Biggest problem: avatar lands on top of the booth and on top of the WMCYN
  text as a single background.
- Fix: split render into two layers. Background (Earth, band, rings, pillars,
  floor) behind the avatar; booth layer (booth, controller, laptop, speakers)
  in front of the avatar, so he stands behind the decks.
- Avatar placement target (1920x1080): center x=960, top of head ~y=200,
  chin ~y=440, shoulders ~x=700-1220, booth hides him from ~y=620 down.
- "Raise the band above his head" does not work; ceiling rings fill that space.
- v2 script (dj_upgrade.py, replaced in Claude chat "Blender DJ stream
  background"): edits the existing scene in place, keeps camera, floor
  geometry, world, view transform, compositor. Work on a COPY of the .blend.
  Run once as-is: changes nothing, prints object names. Fill CFG with our
  object names (globe, wire, band, text, booth, panel, controller, laptop,
  speaker_L/R), run again, then render_layers() writes bg.png and booth.png
  to a layers folder beside the .blend. Vertical camera keeps objects the
  same pixel size as front view, showing x=420-1500 with more above/below.
- Limits Claude flagged: tested on a rough look-alike, not our file; check
  controller/laptop/speaker positions by eye. Animates only the band for now;
  clouds, ring pulses, floor motion next once the still looks right.

## Muse next steps in Blender
1. Get v2 script text from Claude chat, adapt CFG to our object names.
2. Render bg.png + booth.png layers, composite in OBS: Background, Avatar,
   Booth foreground. Verify avatar sits behind decks, WMCYN readable.
3. Animated loop: WMCYN band rotating around Earth, 10s/120BPM, then clouds,
   ring pulses, floor motion.
4. Vertical 1080x1920 version for TikTok LIVE.

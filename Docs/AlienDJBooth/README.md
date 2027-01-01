# Alien Spaceship DJ Booth (Blender)

VTuber DJ stream background built procedurally in Blender 5.3 (Eevee, 1920x1080).
Alien spaceship DJ booth: Earth window with wireframe globe lines and a black
WMCYN band around the equator, curved sculptural booth, two round speaker pods,
Roland DJ-202 style controller, laptop on a stand facing the DJ, glowing
ceiling rings, neon pillars, reflective floor with light strips.

## Files
- `alien_booth.py` - procedural scene build script (pass 4). Run in Blender's
  Scripting console. Renders four camera angles for OBS scene cuts:
  front, left, right, hero.

## Status (2027-01-01)
- Pass 4 stills rendered and approved by Gio.
- Claude critique (with render image): avatar would cover the booth and WMCYN
  text as a single background. Fix: split into two layers, background behind
  the avatar and booth in front, so the avatar stands behind the decks.
  Claude's v2 upgrade script edits the scene in place and animates the WMCYN
  band; do not run its v1 script.
- Next: layered render, animated looping background (band rotating around
  Earth), vertical 1080x1920 TikTok version, OBS camera-cut scenes.

## Notes
- Render PNGs and the .blend live on Gio's PC (Documents/alien-dj-booth-*.png,
  Alien DJ Booth.blend); binary files are not in this commit.
- GPU: GTX 1070. Keep Eevee render cost in check; OBS/VNyan closed during
  heavy renders.

## Update 2027-01-01 layer split
Claude layer split applied in Blender. Script now also renders alien-dj-booth-bg.png (Earth, WMCYN band, rings, pillars, floor) and alien-dj-booth-foreground.png (transparent booth, speakers, DJ-202, laptop) for OBS avatar sandwich. Renders stay on Gio PC, script in repo.

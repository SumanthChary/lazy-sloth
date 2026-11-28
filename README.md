# Do Nothing Sloth

A 3D browser game where you hang out with a sloth and do absolutely nothing.

**Objective:** none. **Controls:** optional.

The sloth hangs from a branch, eats leaves, slow-blinks and thinks very small thoughts while the sky drifts from morning to golden hour to a firefly night.

## What you can do (if you must)

- **Nothing.** Your timer and Nothing Points go up while you do nothing.
- **Click the sloth** to pet it. It notices about 2.5 seconds later.
- **Click anything else** and your Chill drops. The sloth notices, eventually, and does nothing about it.
- **Feed a leaf.** It flies over very slowly.
- **Change the sky** between morning, golden hour, night and dawn.
- **Record clip** saves a 10-second video with a watermark (and sound, if it's on).
- **Post to X** writes a caption with your time and points.

## Run it locally

It's a single static page, so any static server works:

```bash
npx serve .
```

Live at https://lazy-sloth.vercel.app. Locally, open the address `npx serve` prints. To regenerate the link-preview image, open `/?poster=1` in a 1200×630 window and take a screenshot as `og.png`.

## Tech

- [three.js](https://threejs.org/) r128 from cdnjs, with no build step
- Every model is built in code from simple shapes (no 3D files)
- Sound is generated live with the Web Audio API
- Static hosting on Vercel

#DoNothingSloth

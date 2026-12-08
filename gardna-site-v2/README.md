# Gardna site v2 (small-batch launch)

A separate build. The original site in `gardna-site/` is untouched.

Static site, no build step: `index.html`, `styles.css`, `site.js`, `pods3d.js` (the 3D viewer), `assets/` (with the 3D models in `assets/3d/`).
Three.js is loaded from cdnjs and jsdelivr.
(`preview.html` is only for the Claude preview link; it isn't needed on the live site.)

## Things you'll edit, all at the top of `site.js`

- **The batch:** `SITE.batch` sets the number, how many kits, and its status:
  `waitlist`, `priority` (48 hours for the priority list), `open`, `soldout`, `making` or `shipped`.
  The hero pill, the batch tracker and the sign-up form all follow it. When a batch is `soldout`,
  the form turns into the priority list and tags sign-ups `source: priority`.
- **Kits and prices:** `SITE.kits` (guide prices: £105, £165, £310).
- **Where sign-ups go:** they go to your existing Formspree form until you set `SITE.KIT_FORM_ID`,
  then they go to Kit. Each sign-up carries `source`, `kit`, `country`, `ref` and `batch`.

## Bigger walls (installation enquiries)

The "Bigger walls" section (`#installations`) has its own enquiry form for organisations and big projects.
Enquiries go to the same Formspree form as the waitlist, with `source: installation` and an email subject
starting "Bigger wall enquiry", so they're easy to spot and filter. Each one carries name, organisation, email,
phone, type of space, rough size, town, timing, message and `ref` (campaign tags). Like the waitlist,
nothing is sent from preview links. It's linked from the nav, the kit card, the gallery, the FAQ and the footer,
and choosing "a bigger wall" in the waitlist form points people to it.

## Tracking campaigns

Add UTM tags to any link you share, and every sign-up from that visit records it in `ref`:

    https://gardna.co/?utm_source=instagram&utm_campaign=italy-post

## Going live (when you're happy)

1. Copy this folder into the repo as `gardna-site-v2/` (keep `gardna-site/` as it is).
2. In Vercel, point the project's root directory at `gardna-site-v2`, or create a second project for it
   and swap the domain over. Either way the old build stays in the repo, so you can switch back.
3. Sign-ups only send on `gardna.co` and `www.gardna.co`; previews never send.

## The 3D viewer

`pods3d.js` shows one pod or a Trio, Five or Ten on a wall, with five plant styles, an x-ray of the water tank,
and "See it on your wall" (a photo upload that never leaves the visitor's phone). Tapping a note in "Meet the pod"
moves the camera to that feature. If WebGL isn't available it quietly falls back to the pod photo.
The models come from the CAD: `assets/3d/pod.json`, `node.json` and `layout.json`.

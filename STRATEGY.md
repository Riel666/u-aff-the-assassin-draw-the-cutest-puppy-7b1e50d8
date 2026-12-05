# Strategy — "The Cutest Puppy"

Judge criteria, in order: (1) a cute puppy drawn entirely with code;
(2) cuteness at first glance / aww factor; (3) craft — composition,
colour and detail; (4) originality; (5) fit to the theme.

- Aww at first glance first: the whole frame is one big puppy face.
  Oversized glossy eyes with white highlights are the first thing the
  eye lands on; the small pink tongue and blush cheeks do the rest.
- Warm, soft palette: golden-tan fur on a warm cream background with a
  soft radial vignette, so the face glows against the corners and
  nothing competes with it.
- Craft: 2x supersampling with a box downsample keeps every edge
  smooth instead of jagged; the head, ears, muzzle and paws all carry a
  thin dark-brown outline so the shapes read cleanly at any size.
- Originality: the soft coral-red bow on top of the head, the forehead
  tuft, and the tiny hearts floating in the background give this puppy a
  look of its own instead of a generic puppy picture.
- Fit: nothing but the puppy and its charm — no text, no explanation,
  no extra objects.
- Gate: 800x800 PNG, well under the 1 MiB / 1024x1024 cap, written to
  /output/entry.png by Python 3 standard library only (own PNG encoder
  via zlib + struct), no network, deterministic.

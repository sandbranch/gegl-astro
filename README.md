# gegl-astro

Astrophotography finishing tools for GIMP 3 as GEGL operations: sky
gradient removal, star mask, star reduction, star colour and astro
stretches, as editable (non-destructive) filters under
**Filters > Astronomy**.

**Status: first version (0.1.0).** Five filters: `astro:background`
(Remove Sky Background), `astro:stretch` (Astro Stretch: GHS and
arcsinh), `astro:star-mask` (Star Mask), `astro:star-reduce` (Reduce
Stars) and `astro:star-color` (Star Colour), tested on synthetic and
real images and in GIMP's window. More (star rounding, user sample
points) is planned in [PLAN.md](PLAN.md). The
research behind it (Georg Hennig's GIMP 2 astronomy plug-ins, Siril,
the methods, licences, patents) is in [docs/research.md](docs/research.md).

![Filters > Astronomy in GIMP 3.2.6](docs/astronomy-menu.png)

## Remove Sky Background (`astro:background`), first version

Fits a smooth surface to the sky between the stars and subtracts it
(light pollution, sky glow) or divides by it (vignetting); the sky keeps
its mean brightness. The sky level is measured on a grid of cells with
sigma-clipped medians, so stars do not count; cells much brighter than
the rest (nebulae, galaxies) and cells far off the fitted surface are
left out. The surface is a polynomial of degree 0 to 4. "Show: background
model" shows the fitted surface itself. "Tolerance" (default 5) sets how
much brighter than the typical cell a cell may be and still count: lower
(about 2) when a large galaxy or nebula bends the background, high for
strong light pollution, whose brightest part would otherwise be left
out (measured on synthetic scenes and real images, PLAN.md op 1).

![The dialog in GIMP 3.2.6](docs/background-dialog.png)

On synthetic star fields (`tests/check.c`), the fitted surface is
within 0.5 % of a known quadratic gradient's amplitude, star flux is
kept to 0.05 %, and a nebula as bright as the gradient moves the surface
by 2.2 %. Large nebulae that fill much of the frame, and gradients that
change within a few cells (near a horizon), need the planned spline
surface and sample points (PLAN.md).

"Leave out stars" samples the sky between the stars of the star mask
(below), for dense star fields such as the Milky Way, where stars fill
so much of each cell that they raise its sky level: on a synthetic band
of 9600 stars the model error drops from 21 % to 3 % of the gradient.

The filter needs the whole layer (the fit depends on all of it), so a
changed setting recomputes the whole layer: 0.12 s on a 24 megapixel
image here (1.07 s with the stars left out).

## Astro Stretch (`astro:stretch`)

Filters > Astronomy > Stretch... brings out the faint parts of linear
data (a stacked image from Siril or DeepSkyStacker, before any
stretching):

- **Generalised hyperbolic stretch (GHS)**, with its five settings:
  stretch (ln (D + 1)), local intensity (b), symmetry point, shadow and
  highlight protection, and the inverse transform. The maths is ported
  from Siril's `ght.c`; the same numbers as Siril's GHS command give the
  same curve.
- **Arcsinh stretch** (Lupton et al. 2004) with one strength.
- A black point, and colour kept (one factor from the luminance for all
  three channels) or each channel stretched alone.
- Automatic black point and symmetry point from the image's median and
  noise (then the filter reads the whole layer).

The curves match an independent implementation of the published GHS
equations to under 1e-6 (tests/stretch-reference.py). The filter works
in linear light by default, so the same settings do not look the same
as in Siril, which stretches a file's numbers as they are. "Work on
encoded values (as Siril)" applies the curve to the encoded values
instead: on an image in GIMP's "perceptual gamma" precision (as an 8
bit JPEG or PNG loads), the same settings then give the same result as
Siril (PLAN.md, op 5 and question 7).

## Star Mask (`astro:star-mask`) and Reduce Stars (`astro:star-reduce`)

**Star Mask** marks the stars (white) and nothing else: small,
concentrated points of light above the noise. Wide structures (nebulae,
galaxy cores, anything wider than "Largest star" at half its peak) are
left out, and stars on a nebula are still found. Show it as a grey mask
(to copy into a layer mask) or in red over the image.

**Reduce Stars** makes the stars smaller and fainter under that mask
with a morphological filter (erosion, or a gentler rank "selection"),
so nebulae and galaxies stand out. Outside the mask not a single pixel
changes, the result never goes below the local sky (no dark rings), and
"Keep star colour" shrinks the brightness only.

On synthetic star fields (tests/check-stars.c): every star with a peak
of at least 12 noise sigmas is found, about 4 false detections per
megapixel of pure noise; the default reduction takes the stars' FWHM to
0.87 x, erosion at 100 % to 0.66 x. Both filters need the whole layer;
on 24 megapixels, Star Mask takes 1.0 s and Reduce Stars 1.2 s here.

## Star Colour (`astro:star-color`)

Filters > Astronomy > Star Colour... raises the stars' saturation under
the same star mask while keeping each pixel's brightness exactly; pixels
darker than the sky's median plus a sigma (times a factor, as in Siril)
stay as they are, so the sky's noise does not get coloured. "Fill
clipped cores" gives the white, clipped cores of bright stars the colour
of the ring around them (our own idea; it needs a look on real images).
On synthetic fields the star chroma goes up by exactly the set share and
the sky's chroma moves by 0.2 % of its noise; 1.1 s on 24 megapixels.

## Download

[Release 0.1.0](https://github.com/sandbranch/gegl-astro/releases/tag/v0.1.0) has a build for Linux
x86_64, [`gegl-astro-0.1.0-linux-x86_64.tar.gz`](https://github.com/sandbranch/gegl-astro/releases/download/v0.1.0/gegl-astro-0.1.0-linux-x86_64.tar.gz).
Extract it into your home folder and restart GIMP:

```sh
tar -xzf gegl-astro-0.1.0-linux-x86_64.tar.gz -C ~
```

It was built on Ubuntu 26.04.1 LTS (x86_64) against GIMP 3.2.8 and GEGL
0.4.72, for the native GIMP (not the Flatpak or Snap), and checked only
there. On other systems, or to build it yourself, build from source as below.

## Build and install

Needs GEGL 0.4.62 or newer and babl with their development files,
meson and a C compiler; for use in GIMP, the native GIMP 3. On Debian and
Ubuntu:

```sh
sudo apt install gimp libgimp-3.0-dev meson ninja-build
```

For your own user, into `~/.local/share/gegl-0.4/plug-ins`, where GIMP
loads GEGL operations from at start:

```sh
meson setup build -Dmoduledir=$HOME/.local/share/gegl-0.4/plug-ins
ninja -C build install
```

or the same through `../gimp-devtools/gimp-build.sh`, which finds that
folder (`$GEGL_OPDIR`):

```sh
../gimp-devtools/gimp-build.sh . 'meson setup build -Dmoduledir=$GEGL_OPDIR && ninja -C build install'
```

Without `-Dmoduledir`, `ninja -C build install` installs into GEGL's
system folder of operations.

## Tests

All tests run isolated from your own GIMP folders (`tests/isolate.sh`, a
copy of `gimp-devtools/isolate.sh`: a throwaway home and profile in
`tests/output`) and check that nothing in your folders of GIMP and other
apps changed.

- `tests/check.sh`: builds against the system's GEGL and runs the
  numerical checks on synthetic star fields, again under AddressSanitizer
  and UndefinedBehaviorSanitizer (`tests/check.sh quick`: without).
  The GHS results are also checked against an independent Python
  implementation of the published equations (`tests/stretch-reference.py`).
- `tests/gimp-check.sh`: the filters in the native GIMP without a window:
  a non-destructive filter on every precision and grayscale, settings
  kept through XCF, the same pixels as plain GEGL and the `gegl` command
  line (skipped without the `gegl` command, on Debian and Ubuntu the
  package `gegl`).
- `tests/bench.sh`: how long each filter takes on a 24 megapixel
  synthetic star field.
- `tests/real.sh [part]`: the filters on seven real astrophotos (CC0,
  from Wikimedia Commons; `tests/images/manifest.json` names each file's
  page, author and the licence read there) and on synthetic scenes:
  measurements and before / after JPEGs in `tests/output/real`, not a
  pass or fail test. `tests/images/fetch.py` downloads the images into
  `tests/output/images` and checks their SHA-256; they are not in git.
  Needs numpy and scipy.
- `tests/gui/dialogs.sh`: opens each filter's dialog from Search
  Actions in GIMP on a Broadway display and leaves screenshots in
  `tests/output/gui`.
- `tests/gui/look.sh [steps]`: GIMP (`--new-instance`) on a Broadway
  display with a generated star field, driven by a headless Chrome
  (`gimp-devtools/gui/cdp.mjs`), leaves a screenshot in
  `tests/output/gui/look.png`.

The pass or fail tests use generated star fields only; the real images
are fetched for `tests/real.sh` and stay out of the repository. Their
authors are credited in the manifest (CC0 needs no credit; it is given
anyway).

## Credits and licence

GPL-3.0-or-later (COPYING).

The GHS in `astro:stretch` is ported from Siril's `src/filters/ght.c`
(GPL-3.0-or-later; Copyright (C) 2005-2011 Francois Meyer, Copyright (C)
2012-2026 team free-astro, <https://siril.org>), with its copyright lines
kept in `operations/stretch.c`. The GHS equations are by Dave Payne and
Mike Cranfield (<https://www.ghsastro.co.uk>). The arcsinh stretch follows
Lupton et al., "Preparing Red-Green-Blue Images from CCD Data" (2004).

The background factor of `astro:star-color` follows Siril's saturation
tool (`src/filters/saturation.c`), written anew.

The real test images (fetched, not shipped; `tests/images/manifest.json`)
are CC0 photographs by Giuseppe Donatiello, Stephen Rahn and Kees
Scherer, from Wikimedia Commons.

The sampling of `astro:background` follows
Georg Hennig's Background Gradient plug-in (gimp-plugin-astronomy,
GPL-2.0-or-later) and the sample rejection Siril's background extraction
(GPL-3.0-or-later); no code of either is copied into it. The test harness
follows gegl-presence.

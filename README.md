# draw-icon

![A yellow lemon laughing with closed eyes, and beside it the circles, centres, axis and shared radii it is built from](draw-icon/example/lemon-sheet.png)

A skill that has an AI agent draw an app icon, a tray mark or a logo as clean SVG, and a script that shows how the icon is built. The right half of the picture is not drawn by hand: the script reads it from the icon's own file.

## What the skill does

1. It draws three to six alternatives that differ in idea, and shows them at the sizes they will be used.
2. It pushes the one you pick further, until you ask for no more changes.
3. It rebuilds that one from circles and arcs with shared radii, on a grid.
4. It draws a simpler version for 32 pixels and below, and the one-colour marks for a tray or menu bar.
5. It delivers the icon with its construction sheet.

It is not for stock glyphs, detailed illustrations, charts or whole screens.

## Install

Copy the folder `draw-icon` to where your agent looks for skills. For Claude Code that is `~/.claude/skills/`:

```bash
mkdir -p ~/.claude/skills
cp -R draw-icon ~/.claude/skills/
```

Then ask for an icon. For another agent, have it read `draw-icon/SKILL.md`.

## Use the script on its own

It needs Python 3.9 or later and nothing else.

```bash
python3 draw-icon/scripts/construction_sheet.py draw-icon/example/lemon.svg -o sheet.svg --upright --grid 64
```

- Each circle and arc in the SVG is drawn whole, with its centre. Circles that share a radius share a colour.
- The dashed line is an axis, drawn when at least two thirds of the centres agree on it.
- A curve that is not part of a circle is drawn in red and counted as `free_curves`.
- `--upright` draws the right side without the icon's rotation, and the sheet says so.

To see icons from 256 down to 16 pixels, on light and on dark:

```bash
python3 draw-icon/scripts/construction_sheet.py --sizes draw-icon/example/lemon.svg draw-icon/example/lemon-small.svg -o sizes.html
```

### Limits

- It reads paths, circles, ellipses, rectangles, lines, polygons and `use`. It skips text, and it does not apply clips or masks: a clipped shape is shown whole.
- It stops at a skew, and at a minified path whose arc flags have no spaces.
- An ellipse, or a circle stretched by an uneven scale, counts as a free curve.

## Licence

Copyright 2026 Smitner Studio. The code and the text are under the [Apache License 2.0](LICENSE). The lemon is not: it is the mark of [Tap to Yap](https://github.com/Smitner-Studio/taptoyap). You may show it, but not use it as a logo of your own. The terms are in [draw-icon/example/LICENSE.md](draw-icon/example/LICENSE.md).

---
name: draw-icon
description: 'Design an app icon, tray mark or logo as clean SVG: drawn alternatives, a rebuild from circles, true-size checks, a construction sheet. Use on "make an icon", "logo", "app icon", "menu bar mark".'
---

# Draw an icon: choose it by eye, then build it from circles

An icon is chosen among drawn alternatives at the size it will be used, then rebuilt from circles and arcs so that it stays clean at every size. The **construction sheet**, finished icon left and its circles right, is always part of the delivery. Look at [example/lemon-sheet.png](example/lemon-sheet.png) before you start.

Do not use this skill for a stock glyph (take one from the platform's or the project's icon set), a detailed illustration or a photo-like picture, a vendor's logo (use their file), a chart or a whole screen.

## Steps

1. **Read the place it lives in.** Today's icon, the app's look and jokes, where the file is used, and which states the tray or menu bar shows. Done when you can list every size and every state.
2. **Collect ideas, throw away the generic ones.** Aim at one image that joins two facts about the product (a lemon laughing with its mouth wide open, for a cheeky app that types what you say). An idea that would suit any other app goes.
3. **Show a round.** Draw three to six alternatives that differ in idea or character, not in millimetres, all by yourself, never traced. Look at each one at every size (below) and drop what fails before the owner sees it. Give each alternative one picture, with the icon large and at 32 and 16 px, on light and on dark, and say which one you would take and why.
4. **Push the chosen one further.** Do exactly what the owner's comment says before you add an idea of your own, and show the next round as steps of the same drawing: calm, middle, exaggerated. Repeat until they pick one and ask for no change. One round may be enough; keep a pick once it is made.
5. **Rebuild it from geometry.** Free curves found the character; now replace every one:
   - Draw on a 1024 canvas and put centres and radii on a grid of 32, or 16 for small parts.
   - Build outlines from circles joined by tangent arcs, and let every join of one kind share one radius.
   - Keep one axis of symmetry and draw upright; put any lean in a single `rotate()` round the finished group.
   - Use one or two stroke widths, with round ends.
   - Compute the touching points, never eyeball them: `ends` and `grin` in [example/lemon.py](example/lemon.py) are two joins that come up often: small circles on a round body, and rounded corners on an arc.

   Done when the sheet reports `free_curves=0`, or you can say why a curve stays.
6. **Draw the small one separately.** At 32 px and below, take out what turns into a smudge, enlarge what carries the idea, set it upright, and put edges on whole pixels (a pixel is 64 units at 16 px). Compare [lemon.svg](example/lemon.svg) with [lemon-small.svg](example/lemon-small.svg).
7. **Draw the marks.** A tray or menu bar mark is one colour, about 18 px, and shares the icon's outline. Tell the states apart by shape as well as by colour: outline, filled, struck through, exclamation mark.
8. **Make the construction sheet** and deliver it with the icon.

## Construction sheet

```bash
python3 scripts/construction_sheet.py icon.svg -o sheet.svg --upright --grid 64
```

The script reads the SVG's own arcs, circles and corners, so the right side shows what is really there: each circle with its centre, one colour per shared radius, the axis when at least two thirds of the centres agree on it, and in red every curve that is no circular arc. It prints one line, `sheet: ok circles=18 radii=8 shared=5 free_curves=0; axis x=512 ...`. Red on the sheet is work left in step 5. Change the icon, never the sheet.

`--upright` leaves `rotate()` out on the right and says so on the sheet. The script needs only Python; it stops at a minified path or a skew.

## Look at every size

```bash
python3 scripts/construction_sheet.py --sizes icon.svg icon-small.svg -o sizes.html
```

Turn either file into a PNG with a headless Chrome or Chromium (`--headless=new --hide-scrollbars --window-size=1120,600 --screenshot=out.png file:///abs/sheet.svg`; for the sizes, 640 wide and 280 high per icon and background), then open it and look. Check each size on light and on dark:

- At 16 px the idea still reads in one glance, not only the colour.
- Nothing disappears into either background.
- The weight sits in the middle to the eye, also when it leans.
- It is not mistaken for something else. Say aloud what a stranger would call it.

Then check with the tool that ships it: on a Mac, `sips` makes the sizes for `iconutil`; masks and clips can differ from the browser.

## Where the files go

- **macOS**: a 1024 canvas with an 824 rounded square in the middle, corner radius about 186. The iconset takes the small drawing for every file of 32 pixels or less, `16x16@2x` included.
- **Linux**: the same SVG with a tighter `viewBox` (`84 84 856 856`), as `hicolor/scalable/apps/<name>.svg`.
- **macOS menu bar**: a template image, 18 points, with 18 and 36 pixel drawings; only its alpha is read.

## The example is not a template

The lemon is the mark of [Tap to Yap](https://github.com/Smitner-Studio/taptoyap). Learn from how it is built and draw your own; its terms are in [example/LICENSE.md](example/LICENSE.md).

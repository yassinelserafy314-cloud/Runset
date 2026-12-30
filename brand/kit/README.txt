RUNSET LOGO KIT  ·  version 1  ·  December 2026

The logo: the readiness lap (mark) with the runset wordmark, both leaning 12 degrees.
Read guidelines/runset-logo-guidelines.pdf before using it.

WHAT IS IN HERE
logo/            Master SVG files. Use these whenever you can; they scale to any size.
                 mark/                the lap on its own
                 wordmark/            the word on its own
                 lockup-horizontal/   mark + word side by side (the main logo)
                 lockup-stacked/      mark above the word
                 Each comes in: light (for light backgrounds), dark (for ink), black, white, lime-on-ink.
                 mark/ also has two "-transparent" files where the r is see-through instead of a solid colour,
                 and runset-mark-small-dark.svg, a heavier cut for sizes under 48 px.
logo-png/        The same files as PNG, at 1x and 4x, for apps that do not take SVG.
app-icon/ios/    iPhone app icon (see below).
web/             Favicons and web app icons (see below).
social/          avatar-1024.png for profile pictures, og-image-1200x630.png for link previews.
guidelines/      The usage guide, as PDF and HTML.
presentation/    The final logo and mockups, for sharing.

IPHONE APP ICON
Option A, simplest (works in Xcode 16 and later):
  Copy AppIcon-1024.png, AppIcon-dark-1024.png, AppIcon-tinted-1024.png and Contents.json into
  the iOS project's Assets.xcassets/AppIcon.appiconset/ folder (replace what is there).
  Default is opaque with no rounded corners (iPhone adds them). Dark has a see-through background.
  Tinted is grayscale on black.
Option B, best for iOS 26 and later (Liquid Glass), needs a Mac with Xcode 26.
  Not tried yet: check these steps on the Mac with the next TestFlight build.
  Open Icon Composer, start a new icon called AppIcon, set the background to solid #0e0f0c,
  then drag in icon-composer-layers/2-lap-done.svg and 1-lap-to-go.svg (lap-done on top).
  Set the lap-to-go layer to 25 % opacity. For Dark, keep the same. For Mono, set lap-done to white
  and lap-to-go to 30 % white. Save AppIcon.icon into the Xcode project and choose it as the app icon.

WEB
Keep the site's existing manifest (manifest.webmanifest): the app relies on it. Only merge the "icons" list
from site.webmanifest into it, and keep its file names consistent with the PNGs you copy.
Replace the existing icon PNGs with the ones in web/, add favicon.ico and favicon.svg, and add the favicon
lines from head-snippet.html to <head> (skip its manifest line; the existing one stays).

COLOURS
Lime #c8ee27 · Ink #0e0f0c · Paper #f4f5f0 · Olive #3f5200 (lime's stand-in on light backgrounds)
Faded r as solid colours: #3d4713 on ink, #bbbcb7 on paper.

FONTS
Wordmark: Archivo Wide ExtraBold with a custom r, outlined in the files (no font needed to use the logo).
Archivo is free under the SIL Open Font License.

STILL TO DO
A trademark search on the name and the mark before wide use.

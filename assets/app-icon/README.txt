The icon for the app on phones' home screens and in browser tabs.

icon-round  = the round museum logo (browser tabs, computers)
icon-full   = the same logo filling a square (phones cut it to their own
              shape: a circle on most Android phones, rounded corners on iPhone)

To use a different picture, replace the .png files and keep the same names
and sizes (the number in each name is its width and height in pixels). Keep
anything important in icon-full near the middle, away from the corners.
Phones that already have the app only notice a new picture if its address
changes, so also add ?v=2 (then ?v=3, and so on) after each .png name in
manifest.json. The .svg files are the originals the .png files were made from.

The names and colours used when the app is installed are in manifest.json.
The museum logo on the kiosk screens is separate and does not change.

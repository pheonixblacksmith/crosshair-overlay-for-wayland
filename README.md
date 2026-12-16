# Crosshair Overlay for Wayland

A configurable crosshair overlay for KDE Plasma on Wayland. Hooks to Wayland compositor via QT. This allow it to run foreground of almost all Xwayland/wayland run apps. I made this to run above steam as that uses priority compositing and I could not get any crosshair apps to run otherwise. 

## Build and install with Flatpak

Requirements: Flatpak, `flatpak-builder`, and a configured Flathub remote.

From the project directory, run:

    flatpak-builder --user --install-deps-from=flathub --force-clean \
      ../crosshair-overlay-build \
      io.github.pheonixblacksmith.CrosshairOverlay.yml

Launch the app with:

    flatpak run --user io.github.pheonixblacksmith.CrosshairOverlay

The manifest builds LayerShellQt and packages the app. The first build may take a while.

## Native run

To run the Python app directly, the system needs PySide6 and KDE LayerShell QML components compatible with its Qt version:

    python3 crosshair_app.py

## Notes

Overlay behavior may vary by game and desktop setup. Check a game's rules before using an overlay with it.

## License

Licensed under the GNU General Public License, version 3 or any later version. See [LICENSE](LICENSE).

## Screenshots

![Crosshair Overlay screenshot 1](screenshots/Screenshot_20261216_182655.png)

![Crosshair Overlay screenshot 2](screenshots/Screenshot_20261216_182728.png)

![Crosshair Overlay screenshot 3](screenshots/Screenshot_20261216_182747.png)

![Crosshair Overlay screenshot 4](screenshots/Screenshot_20261216_182822.png)

![Crosshair Overlay screenshot 5](screenshots/Screenshot_20261216_182827.png)

![Crosshair Overlay screenshot 6](screenshots/Screenshot_20261216_182837.png)

![Crosshair Overlay screenshot 7](screenshots/Screenshot_20261216_182846.png)

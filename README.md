# py2deb — Python to .deb Packager

A PyQt5 GUI tool that packages any Python project into a `.deb` file with a
self-contained virtualenv, wrapper script, desktop entry, and manual dependency
management.

## Features

- **Config tab** — package name, version, maintainer, description, entry point,
  icon, terminal command
- **Files tab** — target directory, ignore patterns (glob), file tree preview
- **Dependencies tab** — edit `requirements.txt` (pip) and `dependencies.txt`
  (apt) side by side
- **Build tab** — one-click build, live log, cancel support
- **System icon browser** — visual grid of installed icons (hicolor + other
  themes) with search
- **Bilingual UI** — toggle between English and Vietnamese
- **Help dialog** — built-in quick-start guide and troubleshooting

## Requirements

- Python 3.6+
- PyQt5
- `dpkg-dev` (for building `.deb` files)

```bash
sudo apt install python3-pyqt5 dpkg-dev
```

## Usage

```bash
python3 main.py
```

1. Click **Browse** and select your Python project folder.
2. Fill in the package info (Config tab).
3. Configure files, ignore patterns, and dependencies.
4. Click **Build .deb Package**.
5. Install the result with `sudo dpkg -i <package>_<version>_all.deb`.

## How It Works

The build process:

1. Creates a temporary directory with `DEBIAN/` and the target folder.
2. Copies project files (minus ignored patterns).
3. Generates `DEBIAN/control`, `postinst`, and `prerm` scripts.
4. Creates `/usr/bin/<command>` wrapper and `.desktop` entry.
5. Runs `dpkg-deb --build` to produce the `.deb`.

On the target system, `postinst` creates a virtualenv (with
`--system-site-packages`) and installs pip dependencies. `prerm` cleans up the
virtualenv on uninstall or upgrade.

## License

GNU General Public License v3.0 or later — see [LICENSE](LICENSE).

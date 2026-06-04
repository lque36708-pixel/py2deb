import copy
import subprocess
from pathlib import Path
from fnmatch import fnmatch

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QTabWidget, QLineEdit, QTextEdit, QPushButton, QLabel,
    QTreeWidget, QTreeWidgetItem, QListWidget, QListWidgetItem,
    QPlainTextEdit, QFileDialog, QGroupBox, QComboBox, QStatusBar,
    QMenu, QMessageBox, QDialog, QCheckBox, QProgressBar,
)
from PyQt5.QtCore import Qt, QUrl, QSize, QTimer
from PyQt5.QtGui import QDesktopServices, QIcon

from builder import ProjectConfig, BuildWorker

_LANG = {
    "en": {
        "project": "Project:",
        "browse": "Browse",
        "save_config": "Save Config",
        "help": "Help",
        "select_project": "Select Python project directory...",
        "package_info": "Package Information",
        "project_files": "Project Files",
        "pkg_name": "Package Name:",
        "version": "Version:",
        "maintainer": "Maintainer:",
        "description": "Description:",
        "terminal_cmd": "Terminal Command:",
        "entry_point": "Entry Point:",
        "icon": "Icon:",
        "system_icons": "System Icons",
        "run_in_terminal": "Run in Terminal:",
        "target_dir": "Target Directory",
        "target_dir_label": "Base install directory on target system:",
        "edit_ignore": "Edit Ignore Patterns",
        "browse_files": "Browse Files",
        "edit": "Edit",
        "refresh": "Refresh",
        "close": "Close",
        "add": "Add",
        "remove": "Remove",
        "cancel": "Cancel",
        "clear_log": "Clear Log",
        "build_deb": "Build .deb Package",
        "build_log": "Build Log",
        "deps_tab": "Dependencies",
        "pip_section": "requirements.txt — Pip Dependencies",
        "pip_label": "Installed inside virtualenv via pip:",
        "pip_note": "Each line is a pip package, e.g. requests, flask, yt-dlp, python-mpv.\nInstalled into the app's virtualenv when the .deb is installed.",
        "apt_section": "dependencies.txt — System (apt) Dependencies",
        "apt_label": "Installed via apt (goes into Depends: field):",
        "apt_note": "Each line is an apt package, e.g. python3-gi, ffmpeg, libmpv-dev.\nWritten into Depends in DEBIAN/control. The package manager handles it.",
        "ignore_title": "Ignore Patterns",
        "filetree_title": "File Preview",
        "ignore_this": "Ignore \"{}\"",
        "unignore_this": "Unignore \"{}\"",
        "ignore_all_dir": "Ignore all \"{}\" folders",
        "unignore_all_dir": "Unignore all \"{}\" folders",
        "ignore_all_ext": "Ignore all *{} files",
        "unignore_all_ext": "Unignore all *{} files",
        "ignore_all_name": "Ignore all \"{}\" files",
        "unignore_all_name": "Unignore all \"{}\" files",
        "ready": "Ready — select a project to begin",
        "loaded": "Loaded: {}",
        "config_saved": "Config saved.",
        "config_error": "Config Load Error",
        "config_error_msg": "Could not load py2deb.json:\n{}\n\nDefaults applied.",
        "building": "Building...",
        "build_cancelled": "Build cancelled",
        "build_failed": "Build failed",
        "build_complete": "Build complete — config saved",
        "cancelled": "Cancelled.",
        "error": "ERROR: {}",
        "warning_req_empty": "WARNING: requirements.txt is empty — no pip packages will be installed!\n",
        "error_no_project": "No project selected",
        "error_pkg_empty": "Package name is empty",
        "error_entry_empty": "Entry point is empty",
        "error_entry_not_found": "Entry point file not found: {}",
        "error_entry_outside": "ERROR: Entry point must be inside the project directory",
        "warning_req_empty_file": "\u26a0 {} is empty — will be skipped during build!",
        "missing_file": "\u26a0 File {} does not exist — will be skipped during build!",
        "select_project_title": "Select Python Project",
        "select_entry_title": "Select Entry Point",
        "select_icon_title": "Select Icon",
        "select_system_icon_title": "Select System Icon",
        "file_filter_py": "Python Files (*.py)",
        "file_filter_img": "Images (*.png *.svg *.ico)",
        "file_filter_all": "Images (*.png *.svg *.xpm);;All Files (*)",
        "ignore_ph": "e.g. *.pyc",
        "pkg_ph": "e.g. myapp",
        "version_ph": "e.g. 1.0.0",
        "maintainer_ph": "e.g. Name <email>",
        "desc_ph": "Short description",
        "cmd_ph": "e.g. myapp (defaults to package name)",
        "entry_ph": "main.py",
        "icon_ph": "Optional: icon.png (256x256)",
        "config_tab": "Config",
        "files_tab": "Files",
        "build_tab": "Build",
        "project_header": "Project Files",
        "help_title": "py2deb Help",
        "search_icons_ph": "Search icons...",
    },
    "vi": {
        "project": "D\u1ef1 \u00e1n:",
        "browse": "Ch\u1ecdn",
        "save_config": "L\u01b0u Config",
        "help": "Tr\u1ee3 gi\u00fap",
        "select_project": "Ch\u1ecdn th\u01b0 m\u1ee5c Python...",
        "package_info": "Th\u00f4ng tin g\u00f3i",
        "project_files": "T\u1eadp tin d\u1ef1 \u00e1n",
        "pkg_name": "T\u00ean g\u00f3i:",
        "version": "Phi\u00ean b\u1ea3n:",
        "maintainer": "Ng\u01b0\u1eddi duy tr\u00ec:",
        "description": "M\u00f4 t\u1ea3:",
        "terminal_cmd": "L\u1ec7nh Terminal:",
        "entry_point": "T\u1eadp tin ch\u00ednh:",
        "icon": "Bi\u1ec3u t\u01b0\u1ee3ng:",
        "system_icons": "Bi\u1ec3u t\u01b0\u1ee3ng h\u1ec7 th\u1ed1ng",
        "run_in_terminal": "Ch\u1ea1y trong Terminal:",
        "target_dir": "Th\u01b0 m\u1ee5c \u0111\u00edch",
        "target_dir_label": "Th\u01b0 m\u1ee5c c\u00e0i \u0111\u1eb7t tr\u00ean m\u00e1y \u0111\u00edch:",
        "edit_ignore": "Ch\u1ec9nh s\u1eeda Ignore",
        "browse_files": "Duy\u1ec7t t\u1eadp tin",
        "edit": "S\u1eeda",
        "refresh": "L\u00e0m m\u1edbi",
        "close": "\u0110\u00f3ng",
        "add": "Th\u00eam",
        "remove": "X\u00f3a",
        "cancel": "H\u1ee7y",
        "clear_log": "X\u00f3a log",
        "build_deb": "Build .deb Package",
        "build_log": "Build Log",
        "deps_tab": "Ph\u1ee5 thu\u1ed9c",
        "pip_section": "requirements.txt \u2014 Pip Dependencies",
        "pip_label": "C\u00e0i trong virtualenv qua pip:",
        "pip_note": "M\u1ed7i d\u00f2ng l\u00e0 m\u1ed9t pip package, v\u00ed d\u1ee5: requests, flask, yt-dlp, python-mpv.\nC\u00e1c package n\u00e0y s\u1ebd \u0111\u01b0\u1ee3c c\u00e0i v\u00e0o virtualenv c\u1ee7a app khi c\u00e0i .deb.",
        "apt_section": "dependencies.txt \u2014 System (apt) Dependencies",
        "apt_label": "C\u00e0i qua apt (ghi v\u00e0o tr\u01b0\u1eddng Depends:):",
        "apt_note": "M\u1ed7i d\u00f2ng l\u00e0 m\u1ed9t apt package, v\u00ed d\u1ee5: python3-gi, ffmpeg, libmpv-dev.\n\u0110\u01b0\u1ee3c ghi v\u00e0o Depends trong DEBIAN/control. Tr\u00ecnh qu\u1ea3n l\u00fd g\u00f3i s\u1ebd t\u1ef1 x\u1eed l\u00fd.",
        "ignore_title": "Ignore Patterns",
        "filetree_title": "Xem t\u1eadp tin",
        "ignore_this": "Ignore \"{}\"",
        "unignore_this": "B\u1ecf ignore \"{}\"",
        "ignore_all_dir": "Ignore t\u1ea5t c\u1ea3 th\u01b0 m\u1ee5c \"{}\"",
        "unignore_all_dir": "B\u1ecf ignore t\u1ea5t c\u1ea3 th\u01b0 m\u1ee5c \"{}\"",
        "ignore_all_ext": "Ignore t\u1ea5t c\u1ea3 t\u1eadp *{}",
        "unignore_all_ext": "B\u1ecf ignore t\u1ea5t c\u1ea3 t\u1eadp *{}",
        "ignore_all_name": "Ignore t\u1ea5t c\u1ea3 t\u1eadp \"{}\"",
        "unignore_all_name": "B\u1ecf ignore t\u1ea5t c\u1ea3 t\u1eadp \"{}\"",
        "ready": "S\u1eb5n s\u00e0ng \u2014 ch\u1ecdn d\u1ef1 \u00e1n \u0111\u1ec3 b\u1eaft \u0111\u1ea7u",
        "loaded": "\u0110\u00e3 t\u1ea3i: {}",
        "config_saved": "\u0110\u00e3 l\u01b0u config.",
        "config_error": "L\u1ed7i t\u1ea3i config",
        "config_error_msg": "Kh\u00f4ng th\u1ec3 t\u1ea3i py2deb.json:\n{}\n\n\u0110\u00e3 d\u00f9ng m\u1eb7c \u0111\u1ecbnh.",
        "building": "\u0110ang build...",
        "build_cancelled": "\u0110\u00e3 h\u1ee7y build",
        "build_failed": "Build th\u1ea5t b\u1ea1i",
        "build_complete": "Build xong \u2014 \u0111\u00e3 l\u01b0u config",
        "cancelled": "\u0110\u00e3 h\u1ee7y.",
        "error": "L\u1ed6I: {}",
        "warning_req_empty": "C\u1ea3NH B\u00c1O: requirements.txt tr\u1ed1ng \u2014 s\u1ebd kh\u00f4ng c\u00f3 pip package n\u00e0o \u0111\u01b0\u1ee3c c\u00e0i!\n",
        "error_no_project": "Ch\u01b0a ch\u1ecdn d\u1ef1 \u00e1n",
        "error_pkg_empty": "T\u00ean g\u00f3i tr\u1ed1ng",
        "error_entry_empty": "T\u1eadp tin ch\u00ednh tr\u1ed1ng",
        "error_entry_not_found": "Kh\u00f4ng t\u00ecm th\u1ea5y t\u1eadp tin ch\u00ednh: {}",
        "error_entry_outside": "L\u1ed6I: T\u1eadp tin ch\u00ednh ph\u1ea3i n\u1eb1m trong th\u01b0 m\u1ee5c d\u1ef1 \u00e1n",
        "warning_req_empty_file": "\u26a0 {} \u0111ang tr\u1ed1ng \u2014 s\u1ebd b\u1ecf qua khi build!",
        "missing_file": "\u26a0 T\u1eadp tin {} kh\u00f4ng t\u1ed3n t\u1ea1i \u2014 s\u1ebd b\u1ecf qua khi build!",
        "select_project_title": "Ch\u1ecdn d\u1ef1 \u00e1n Python",
        "select_entry_title": "Ch\u1ecdn t\u1eadp tin ch\u00ednh",
        "select_icon_title": "Ch\u1ecdn bi\u1ec3u t\u01b0\u1ee3ng",
        "select_system_icon_title": "Ch\u1ecdn bi\u1ec3u t\u01b0\u1ee3ng h\u1ec7 th\u1ed1ng",
        "file_filter_py": "Python Files (*.py)",
        "file_filter_img": "Images (*.png *.svg *.ico)",
        "file_filter_all": "Images (*.png *.svg *.xpm);;All Files (*)",
        "ignore_ph": "V\u00ed d\u1ee5: *.pyc",
        "pkg_ph": "V\u00ed d\u1ee5: myapp",
        "version_ph": "V\u00ed d\u1ee5: 1.0.0",
        "maintainer_ph": "V\u00ed d\u1ee5: T\u00ean <email>",
        "desc_ph": "M\u00f4 t\u1ea3 ng\u1eafn",
        "cmd_ph": "V\u00ed d\u1ee5: myapp (m\u1eb7c \u0111\u1ecbnh l\u00e0 t\u00ean g\u00f3i)",
        "entry_ph": "main.py",
        "icon_ph": "T\u00f9y ch\u1ecdn: icon.png (256x256)",
        "config_tab": "C\u1ea5u h\u00ecnh",
        "files_tab": "T\u1eadp tin",
        "build_tab": "Build",
        "project_header": "T\u1eadp tin d\u1ef1 \u00e1n",
        "help_title": "H\u01b0\u1edbng d\u1eabn py2deb",
        "search_icons_ph": "T\u00ecm icon...",
    },
    "en_help": """
py2deb — Python to .deb Packager
================================================================================

py2deb packages any Python project into a .deb file with a self-contained
virtualenv and proper application menu integration.

================================================================================
QUICK START
================================================================================

  1. Click "Browse" and select your Python project folder.
  2. Go to the "Config" tab and fill in:
       - Package Name   (e.g. myapp)
       - Version        (e.g. 1.0.0)
       - Maintainer     (e.g. Your Name <email>)
       - Description    (short description of your app)
       - Terminal Command  (the command name users will type, e.g. myapp)
       - Entry Point    (the Python file to run, e.g. main.py)
       - Icon           (optional, a 256x256 PNG/SVG)
  3. Go to the "Files" tab to configure:
       - Target Directory  (where to install — opt is recommended)
       - Ignore Patterns   (files/folders to skip, e.g. __pycache__)
       - Browse Files      (preview what will be included)
  4. Go to the "Dependencies" tab:
       - Edit requirements.txt    (pip packages for the virtualenv)
       - Edit dependencies.txt    (apt packages, written into Depends:)
  5. Go to the "Build" tab and click "Build .deb Package".
  6. Install the .deb on any Debian/Ubuntu system:
       sudo dpkg -i yourpackage_1.0.0_all.deb
       sudo apt-get install -f   # if auto-fix is needed

================================================================================
HOW IT WORKS
================================================================================

  - Build process:
      1. Create a temporary directory with DEBIAN/ and target folder.
      2. Copy all project files (minus ignored patterns).
      3. Generate DEBIAN/control from package info.
      4. Generate DEBIAN/postinst  — creates virtualenv, installs pip deps.
      5. Generate DEBIAN/prerm     — removes virtualenv on uninstall.
      6. Create /usr/bin/<command> wrapper script.
      7. Create .desktop file in /usr/share/applications/.
      8. Optionally copy icon to /usr/share/icons/.
      9. Run dpkg-deb --build to produce the .deb.

  - On target installation:
      - prerm runs FIRST (if upgrading): removes old virtualenv.
      - postinst runs: creates fresh virtualenv with --system-site-packages,
        installs pip packages from requirements.txt.
      - update-desktop-database registers the app in the menu.

  - Virtualenv uses --system-site-packages so system-installed apt packages
    (like python3-gi for GTK, python3-qtpy, etc.) are visible.

================================================================================
IMPORTANT NOTES
================================================================================

  - requirements.txt and dependencies.txt are MANUAL.
    py2deb does NOT auto-scan your imports.
    Create/edit these files via the "Edit" button in the Dependencies tab.

  - The .deb is saved in your project folder as:
        <package-name>_<version>_all.deb

  - If you upgrade the .deb, the old virtualenv is deleted and recreated.
    All pip packages are re-installed fresh.

  - dpkg-dev is required on the build machine:
        sudo apt install dpkg-dev

================================================================================
FILE REFERENCE
================================================================================

  py2deb.json        — saved project configuration (auto-created on build)
  requirements.txt   — one pip package per line
  dependencies.txt   — one apt package per line

================================================================================
TROUBLESHOOTING
================================================================================

  "dpkg-deb not found"
      → Install dpkg-dev:  sudo apt install dpkg-dev

  "ModuleNotFoundError: No module named 'gi'"
      → gi is PyGObject, an apt package. Add to dependencies.txt:
            python3-gi
            gir1.2-gtk-3.0   (depending on your toolkit)

  "Permission denied" when installing .deb
      → Use sudo:  sudo dpkg -i <file>.deb

  App does not appear in application menu
      → Run:  sudo update-desktop-database
      → Or log out and log back in.
""",
    "vi_help": """
py2deb — \u0110\u00f3ng g\u00f3i Python th\u00e0nh .deb
================================================================================

py2deb \u0111\u00f3ng g\u00f3i b\u1ea5t k\u1ef3 d\u1ef1 \u00e1n Python n\u00e0o th\u00e0nh file .deb
c\u00f3 virtualenv ri\u00eang v\u00e0 t\u00edch h\u1ee3p v\u00e0o menu \u1ee9ng d\u1ee5ng.

================================================================================
B\u1eaeT \u0110\u1ea6U NHANH
================================================================================

  1. B\u1ea5m "Ch\u1ecdn" v\u00e0 ch\u1ecdn th\u01b0 m\u1ee5c d\u1ef1 \u00e1n Python.
  2. Sang tab "C\u1ea5u h\u00ecnh" v\u00e0 \u0111i\u1ec1n:
       - T\u00ean g\u00f3i         (vd: myapp)
       - Phi\u00ean b\u1ea3n       (vd: 1.0.0)
       - Ng\u01b0\u1eddi duy tr\u00ec    (vd: T\u00ean <email>)
       - M\u00f4 t\u1ea3           (m\u00f4 t\u1ea3 ng\u1eafn \u1ee9ng d\u1ee5ng)
       - L\u1ec7nh Terminal    (t\u00ean l\u1ec7nh ng\u01b0\u1eddi d\u00f9ng g\u00f5, vd: myapp)
       - T\u1eadp tin ch\u00ednh    (file Python ch\u1ea1y ch\u00ednh, vd: main.py)
       - Bi\u1ec3u t\u01b0\u1ee3ng       (t\u00f9y ch\u1ecdn, PNG/SVG 256x256)
  3. Sang tab "T\u1eadp tin" \u0111\u1ec3 c\u1ea5u h\u00ecnh:
       - Th\u01b0 m\u1ee5c \u0111\u00edch      (n\u01a1i c\u00e0i \u0111\u1eb7t \u2014 khuy\u00ean d\u00f9ng opt)
       - Ignore Patterns   (file/th\u01b0 m\u1ee5c b\u1ecf qua, vd: __pycache__)
       - Duy\u1ec7t t\u1eadp tin    (xem tr\u01b0\u1edbc nh\u1eefng g\u00ec s\u1ebd \u0111\u01b0\u1ee3c \u0111\u00f3ng g\u00f3i)
  4. Sang tab "Ph\u1ee5 thu\u1ed9c":
       - S\u1eeda requirements.txt   (pip package cho virtualenv)
       - S\u1eeda dependencies.txt   (apt package, ghi v\u00e0o Depends:)
  5. Sang tab "Build" v\u00e0 b\u1ea5m "Build .deb Package".
  6. C\u00e0i .deb tr\u00ean m\u00e1y Debian/Ubuntu:
       sudo dpkg -i ten-goi_1.0.0_all.deb
       sudo apt-get install -f   (n\u1ebfu c\u1ea7n t\u1ef1 \u0111\u1ed9ng s\u1eeda l\u1ed7i)

================================================================================
C\u00c1CH HO\u1ea0T \u0110\u1ed8NG
================================================================================

  - Qu\u00e1 tr\u00ecnh build:
      1. T\u1ea1o th\u01b0 m\u1ee5c t\u1ea1m ch\u1ee9a DEBIAN/ v\u00e0 th\u01b0 m\u1ee5c \u0111\u00edch.
      2. Copy t\u1ea5t c\u1ea3 file d\u1ef1 \u00e1n (tr\u1eeb nh\u1eefng m\u1ee5c b\u1ecb ignore).
      3. T\u1ea1o DEBIAN/control t\u1eeb th\u00f4ng tin g\u00f3i.
      4. T\u1ea1o DEBIAN/postinst  \u2014 t\u1ea1o virtualenv, c\u00e0i pip deps.
      5. T\u1ea1o DEBIAN/prerm     \u2014 x\u00f3a virtualenv khi g\u1ee1 c\u00e0i \u0111\u1eb7t.
      6. T\u1ea1o /usr/bin/<l\u1ec7nh> script wrapper.
      7. T\u1ea1o file .desktop trong /usr/share/applications/.
      8. Copy icon v\u00e0o /usr/share/icons/ (n\u1ebfu c\u00f3).
      9. Ch\u1ea1y dpkg-deb --build \u0111\u1ec3 t\u1ea1o file .deb.

  - Khi c\u00e0i \u0111\u1eb7t tr\u00ean m\u00e1y \u0111\u00edch:
      - prerm ch\u1ea1y tr\u01b0\u1edbc (n\u1ebfu \u0111ang n\u00e2ng c\u1ea5p): x\u00f3a virtualenv c\u0169.
      - postinst ch\u1ea1y: t\u1ea1o virtualenv m\u1edbi v\u1edbi --system-site-packages,
        c\u00e0i pip packages t\u1eeb requirements.txt.
      - update-desktop-database \u0111\u0103ng k\u00fd \u1ee9ng d\u1ee5ng v\u00e0o menu.

  - Virtualenv d\u00f9ng --system-site-packages \u0111\u1ec3 th\u1ea5y c\u00e1c apt package
    \u0111\u00e3 c\u00e0i tr\u00ean h\u1ec7 th\u1ed1ng (nh\u01b0 python3-gi, python3-qtpy...).

================================================================================
L\u01afU \u00dd QUAN TR\u1eccNG
================================================================================

  - requirements.txt v\u00e0 dependencies.txt l\u00e0 TH\u1ee6 C\u00d4NG.
    py2deb KH\u00d4NG t\u1ef1 \u0111\u1ed9ng qu\u00e9t import.
    T\u1ea1o/s\u1eeda c\u00e1c file n\u00e0y qua n\u00fat "S\u1eeda" trong tab Ph\u1ee5 thu\u1ed9c.

  - File .deb \u0111\u01b0\u1ee3c l\u01b0u trong th\u01b0 m\u1ee5c d\u1ef1 \u00e1n v\u1edbi t\u00ean:
        <t\u00ean-g\u00f3i>_<phi\u00ean-b\u1ea3n>_all.deb

  - N\u1ebfu n\u00e2ng c\u1ea5p .deb, virtualenv c\u0169 b\u1ecb x\u00f3a v\u00e0 t\u1ea1o l\u1ea1i.
    T\u1ea5t c\u1ea3 pip packages \u0111\u01b0\u1ee3c c\u00e0i l\u1ea1i m\u1edbi.

  - C\u1ea7n c\u00e0i dpkg-dev tr\u00ean m\u00e1y build:
        sudo apt install dpkg-dev

================================================================================
DANH S\u00c1CH FILE
================================================================================

  py2deb.json            \u2014 c\u1ea5u h\u00ecnh d\u1ef1 \u00e1n (t\u1ef1 t\u1ea1o khi build)
  requirements.txt       \u2014 m\u1ed7i d\u00f2ng m\u1ed9t pip package
  dependencies.txt       \u2014 m\u1ed7i d\u00f2ng m\u1ed9t apt package

================================================================================
KH\u1eaeC PH\u1ee4C S\u1ef0 C\u1ed0
================================================================================

  "dpkg-deb not found"
      \u2192 C\u00e0i dpkg-dev:  sudo apt install dpkg-dev

  "ModuleNotFoundError: No module named 'gi'"
      \u2192 gi l\u00e0 PyGObject, m\u1ed9t apt package. Th\u00eam v\u00e0o dependencies.txt:
            python3-gi
            gir1.2-gtk-3.0   (t\u00f9y toolkit b\u1ea1n d\u00f9ng)

  "Permission denied" khi c\u00e0i .deb
      \u2192 D\u00f9ng sudo:  sudo dpkg -i <file>.deb

  \u1ee8ng d\u1ee5ng kh\u00f4ng xu\u1ea5t hi\u1ec7n trong menu
      \u2192 Ch\u1ea1y:  sudo update-desktop-database
      \u2192 Ho\u1eb7c logout r\u1ed3i login l\u1ea1i.
""",
}

_current_lang = "vi"


def _(key, *args):
    val = _LANG[_current_lang].get(key) or _LANG["en"].get(key, key)
    return val.format(*args) if args else val


def _is_ignored(rel, patterns):
    parts = rel.replace("\\", "/").split("/")
    for pat in patterns:
        if fnmatch(rel, pat) or any(fnmatch(part, pat) for part in parts):
            return pat
    return None


class IgnoreDialog(QDialog):
    def __init__(self, ignore_patterns, parent=None):
        super().__init__(parent)
        self._ignore_patterns = list(ignore_patterns)
        self.setWindowTitle(_("ignore_title"))
        self.setMinimumSize(400, 350)
        self.resize(450, 400)
        self._build_ui()
        self._populate_list()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        self.ignore_list = QListWidget()
        self.ignore_list.setMinimumHeight(200)
        layout.addWidget(self.ignore_list, stretch=1)
        rw = QHBoxLayout()
        self.ignore_input = QLineEdit()
        self.ignore_input.setPlaceholderText(_("ignore_ph"))
        self.add_btn = QPushButton(_("add"))
        self.remove_btn = QPushButton(_("remove"))
        rw.addWidget(self.ignore_input)
        rw.addWidget(self.add_btn)
        rw.addWidget(self.remove_btn)
        layout.addLayout(rw)
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        close_btn = QPushButton(_("close"))
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)
        self.add_btn.clicked.connect(self._on_add)
        self.remove_btn.clicked.connect(self._on_remove)

    def _populate_list(self):
        self.ignore_list.clear()
        for p in self._ignore_patterns:
            QListWidgetItem(p, self.ignore_list)

    def _on_add(self):
        t = self.ignore_input.text().strip()
        if t and t not in self._ignore_patterns:
            QListWidgetItem(t, self.ignore_list)
            self.ignore_input.clear()
            self._sync()

    def _on_remove(self):
        for item in self.ignore_list.selectedItems():
            self.ignore_list.takeItem(self.ignore_list.row(item))
        self._sync()

    def _sync(self):
        seen = set()
        unique = []
        for i in range(self.ignore_list.count()):
            t = self.ignore_list.item(i).text()
            if t not in seen:
                seen.add(t)
                unique.append(t)
        self._ignore_patterns = unique
        self._populate_list()

    def get_ignore_patterns(self):
        return list(self._ignore_patterns)


class FileTreeDialog(QDialog):
    def __init__(self, project_dir, ignore_patterns, parent=None):
        super().__init__(parent)
        self.project_dir = project_dir
        self._ignore_patterns = list(ignore_patterns)
        self.setWindowTitle(_("filetree_title"))
        self.setMinimumSize(500, 400)
        self.resize(600, 500)
        self._build_ui()
        self._refresh_tree()
        self.file_tree.expandToDepth(0)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        self.file_tree = QTreeWidget()
        self.file_tree.setHeaderLabel(_("project_header"))
        self.file_tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.file_tree.customContextMenuRequested.connect(self._on_tree_context_menu)
        layout.addWidget(self.file_tree, stretch=1)
        btn_row = QHBoxLayout()
        self.refresh_btn = QPushButton(_("refresh"))
        self.refresh_btn.clicked.connect(self._refresh_tree)
        btn_row.addWidget(self.refresh_btn)
        btn_row.addStretch()
        close_btn = QPushButton(_("close"))
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

    def _expanded_paths(self, parent=None):
        paths = set()
        w = parent or self.file_tree
        n = w.topLevelItemCount() if parent is None else w.childCount()
        get = w.topLevelItem if parent is None else w.child
        for i in range(n):
            item = get(i)
            if item.isExpanded():
                rel = item.data(0, Qt.ItemDataRole.UserRole) or ""
                paths.add(rel)
            paths |= self._expanded_paths(item)
        return paths

    def _restore_expanded(self, paths, parent=None):
        w = parent or self.file_tree
        n = w.topLevelItemCount() if parent is None else w.childCount()
        get = w.topLevelItem if parent is None else w.child
        for i in range(n):
            item = get(i)
            rel = item.data(0, Qt.ItemDataRole.UserRole) or ""
            if rel in paths:
                item.setExpanded(True)
            self._restore_expanded(paths, item)

    def _refresh_tree(self):
        expanded = self._expanded_paths()
        self.file_tree.clear()
        if not self.project_dir:
            return
        self._populate(self.file_tree, Path(self.project_dir), self.project_dir, self._ignore_patterns)
        self._restore_expanded(expanded)

    def _populate(self, parent, path, base_dir, patterns):
        try:
            items = sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
        except PermissionError:
            return
        for p in items:
            rel = str(p.relative_to(base_dir))
            ignored = _is_ignored(rel, patterns) is not None
            item = QTreeWidgetItem(parent)
            item.setText(0, p.name)
            item.setData(0, Qt.ItemDataRole.UserRole, rel)
            item.setToolTip(0, rel)
            if ignored:
                item.setForeground(0, Qt.gray)
            try:
                is_dir = p.is_dir()
            except OSError:
                is_dir = False
            if is_dir:
                self._populate(item, p, base_dir, patterns)

    def _on_tree_context_menu(self, pos):
        item = self.file_tree.itemAt(pos)
        if not item:
            return
        rel = item.data(0, Qt.ItemDataRole.UserRole)
        if not rel:
            return

        full_path = Path(self.project_dir, rel)
        ext = full_path.suffix
        parts = rel.replace("\\", "/").split("/")

        def pattern_key():
            if full_path.is_dir():
                return item.text(0)
            return f"*{ext}" if ext else item.text(0)

        ignored = _is_ignored(rel, self._ignore_patterns)

        menu = QMenu()
        if ignored:
            action_single = menu.addAction(_("unignore_this", item.text(0)))
            if full_path.is_dir():
                action_all = menu.addAction(_("unignore_all_dir", item.text(0)))
            elif ext:
                action_all = menu.addAction(_("unignore_all_ext", ext))
            else:
                action_all = menu.addAction(_("unignore_all_name", item.text(0)))
        else:
            action_single = menu.addAction(_("ignore_this", item.text(0)))
            if full_path.is_dir():
                action_all = menu.addAction(_("ignore_all_dir", item.text(0)))
            elif ext:
                action_all = menu.addAction(_("ignore_all_ext", ext))
            else:
                action_all = menu.addAction(_("ignore_all_name", item.text(0)))

        action = menu.exec(self.file_tree.viewport().mapToGlobal(pos))

        if action == action_single:
            if ignored:
                self._ignore_patterns = [p for p in self._ignore_patterns if p != ignored]
            else:
                self._ignore_patterns.append(rel)
            self._refresh_tree()
        elif action == action_all:
            pk = pattern_key()
            if ignored:
                pat = _is_ignored(pk, self._ignore_patterns)
                if pat:
                    self._ignore_patterns = [p for p in self._ignore_patterns if p != pat]
            else:
                self._ignore_patterns.append(pk)
            self._refresh_tree()

    def get_ignore_patterns(self):
        return list(self._ignore_patterns)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config = ProjectConfig()
        self._builder = None
        self._spinner_timer = QTimer()
        self._spinner_idx = 0
        self._ui_widgets = []
        self._build_ui()
        self._connect_ui()
        self._set_ui_enabled(False)

    def _build_ui(self):
        self.setWindowTitle("py2deb - Python to .deb Packager")
        self.setMinimumSize(900, 680)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(12, 12, 12, 12)

        bar = QHBoxLayout()
        self._project_label = QLabel(_("project"))
        bar.addWidget(self._project_label)
        self.project_path = QLineEdit()
        self.project_path.setReadOnly(True)
        self.project_path.setPlaceholderText(_("select_project"))
        bar.addWidget(self.project_path)
        self.browse_btn = QPushButton(_("browse"))
        self.save_btn = QPushButton(_("save_config"))
        self.save_btn.setEnabled(False)
        self.lang_btn = QPushButton("VI" if _current_lang == "en" else "EN")
        self.lang_btn.setFixedWidth(50)
        self.help_btn = QPushButton(_("help"))
        bar.addWidget(self.browse_btn)
        bar.addWidget(self.save_btn)
        bar.addStretch()
        bar.addWidget(self.help_btn)
        bar.addWidget(self.lang_btn)
        layout.addLayout(bar)

        self.tabs = QTabWidget()
        self._build_config_tab()
        self._build_files_tab()
        self._build_deps_tab()
        self._build_build_tab()
        layout.addWidget(self.tabs, stretch=1)

        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage(_("ready"))

    def _build_config_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        g1 = QGroupBox(_("package_info"))
        f = QFormLayout(g1)
        self.pkg_name = QLineEdit(); self.pkg_name.setPlaceholderText(_("pkg_ph"))
        self.version = QLineEdit(); self.version.setPlaceholderText(_("version_ph"))
        self.maintainer = QLineEdit(); self.maintainer.setPlaceholderText(_("maintainer_ph"))
        self.description = QTextEdit(); self.description.setPlaceholderText(_("desc_ph"))
        self.description.setMaximumHeight(80)
        f.addRow(_("pkg_name"), self.pkg_name)
        f.addRow(_("version"), self.version)
        f.addRow(_("maintainer"), self.maintainer)
        f.addRow(_("description"), self.description)
        layout.addWidget(g1)

        g2 = QGroupBox(_("project_files"))
        f2 = QFormLayout(g2)

        crow = QWidget(); cbox = QHBoxLayout(crow); cbox.setContentsMargins(0,0,0,0)
        self.command_name = QLineEdit()
        self.command_name.setPlaceholderText(_("cmd_ph"))
        cbox.addWidget(self.command_name)
        f2.addRow(_("terminal_cmd"), crow)

        self.run_in_terminal = QCheckBox()
        f2.addRow(_("run_in_terminal"), self.run_in_terminal)

        erow = QWidget(); ebox = QHBoxLayout(erow); ebox.setContentsMargins(0,0,0,0)
        self.entrypoint = QLineEdit(); self.entrypoint.setPlaceholderText(_("entry_ph"))
        self.entry_browse = QPushButton(_("browse"))
        ebox.addWidget(self.entrypoint); ebox.addWidget(self.entry_browse)
        f2.addRow(_("entry_point"), erow)

        irow = QWidget(); ibox = QHBoxLayout(irow); ibox.setContentsMargins(0,0,0,0)
        self.icon_path = QLineEdit(); self.icon_path.setPlaceholderText(_("icon_ph"))
        self.icon_browse = QPushButton(_("browse"))
        self.icon_system = QPushButton(_("system_icons"))
        ibox.addWidget(self.icon_path); ibox.addWidget(self.icon_browse); ibox.addWidget(self.icon_system)
        f2.addRow(_("icon"), irow)
        layout.addWidget(g2)
        layout.addStretch()
        self.tabs.addTab(tab, _("config_tab"))

    def _build_files_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        g = QGroupBox(_("target_dir"))
        gl = QVBoxLayout(g)
        self.target_combo = QComboBox()
        self.target_combo.addItems(["opt", "usr/local", "usr/lib"])
        self.target_combo.setCurrentText("opt")
        gl.addWidget(QLabel(_("target_dir_label")))
        gl.addWidget(self.target_combo)
        layout.addWidget(g)

        self.ignore_btn = QPushButton(_("edit_ignore"))
        self.ignore_btn.setMinimumHeight(36)
        layout.addWidget(self.ignore_btn)

        self.filetree_btn = QPushButton(_("browse_files"))
        self.filetree_btn.setMinimumHeight(36)
        layout.addWidget(self.filetree_btn)

        layout.addStretch()
        self.tabs.addTab(tab, _("files_tab"))

    def _build_deps_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        top = QHBoxLayout()
        top.addStretch()
        self.refresh_deps_btn = QPushButton(_("refresh"))
        top.addWidget(self.refresh_deps_btn)
        layout.addLayout(top)

        g1 = QGroupBox(_("pip_section"))
        g1l = QVBoxLayout(g1)

        h1 = QHBoxLayout()
        h1.addWidget(QLabel(_("pip_label")))
        h1.addStretch()
        self.req_edit_btn = QPushButton(_("edit"))
        h1.addWidget(self.req_edit_btn)
        g1l.addLayout(h1)

        self.req_view = QTextEdit()
        self.req_view.setReadOnly(True)
        self.req_view.setMaximumHeight(120)
        self.req_view.setStyleSheet("font-family: monospace; font-size: 12px;")
        g1l.addWidget(self.req_view)

        self.req_warning = QLabel()
        self.req_warning.setStyleSheet("color: #c0392b; font-weight: bold;")
        g1l.addWidget(self.req_warning)

        req_note = QLabel(_("pip_note"))
        req_note.setWordWrap(True)
        req_note.setStyleSheet("color: #666; font-size: 11px;")
        g1l.addWidget(req_note)

        layout.addWidget(g1)

        g2 = QGroupBox(_("apt_section"))
        g2l = QVBoxLayout(g2)

        h2 = QHBoxLayout()
        h2.addWidget(QLabel(_("apt_label")))
        h2.addStretch()
        self.deps_edit_btn = QPushButton(_("edit"))
        h2.addWidget(self.deps_edit_btn)
        g2l.addLayout(h2)

        self.deps_view = QTextEdit()
        self.deps_view.setReadOnly(True)
        self.deps_view.setMaximumHeight(120)
        self.deps_view.setStyleSheet("font-family: monospace; font-size: 12px;")
        g2l.addWidget(self.deps_view)

        self.deps_warning = QLabel()
        self.deps_warning.setStyleSheet("color: #c0392b; font-weight: bold;")
        g2l.addWidget(self.deps_warning)

        deps_note = QLabel(_("apt_note"))
        deps_note.setWordWrap(True)
        deps_note.setStyleSheet("color: #666; font-size: 11px;")
        g2l.addWidget(deps_note)

        layout.addWidget(g2)
        layout.addStretch()
        self.tabs.addTab(tab, _("deps_tab"))

    def _build_build_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Progress area (hidden until build starts)
        self.progress_widget = QWidget()
        pw = QVBoxLayout(self.progress_widget)
        pw.setContentsMargins(0, 0, 0, 0)

        self.task_label = QLabel()
        self.task_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        pw.addWidget(self.task_label)

        progress_row = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFixedHeight(24)
        progress_row.addWidget(self.progress_bar, stretch=1)

        self.spinner_label = QLabel()
        self.spinner_label.setFixedWidth(24)
        self.spinner_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        progress_row.addWidget(self.spinner_label)
        pw.addLayout(progress_row)

        detail_row = QHBoxLayout()
        self.detail_btn = QPushButton("Detail \u25bc")
        self.detail_btn.setFixedWidth(80)
        detail_row.addWidget(self.detail_btn)
        detail_row.addStretch()
        pw.addLayout(detail_row)

        self.progress_widget.setVisible(False)
        layout.addWidget(self.progress_widget)

        # Buttons
        bw = QHBoxLayout()
        self.build_btn = QPushButton(_("build_deb"))
        self.build_btn.setStyleSheet("font-weight: bold; padding: 10px 24px; font-size: 14px;")
        self.cancel_btn = QPushButton(_("cancel")); self.cancel_btn.setEnabled(False)
        self.clear_btn = QPushButton(_("clear_log"))
        bw.addWidget(self.build_btn); bw.addWidget(self.cancel_btn); bw.addWidget(self.clear_btn)
        bw.addStretch()
        layout.addLayout(bw)

        # Log (hidden by default)
        self.log_output = QPlainTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setStyleSheet(
            "font-family: 'JetBrains Mono', 'Consolas', 'Courier New', monospace;"
            " font-size: 12px; background-color: #1e1e1e; color: #d4d4d4;"
        )
        self.log_output.setVisible(False)
        layout.addWidget(self.log_output, stretch=1)

        layout.addStretch()
        self.tabs.addTab(tab, _("build_tab"))

    def _connect_ui(self):
        self.browse_btn.clicked.connect(self._on_browse)
        self.save_btn.clicked.connect(self._on_save)
        self.lang_btn.clicked.connect(self._toggle_lang)
        self.help_btn.clicked.connect(self._on_help)
        self._connect_tab_signals()

    def _connect_tab_signals(self):
        self.entry_browse.clicked.connect(self._on_browse_entry)
        self.icon_browse.clicked.connect(self._on_browse_icon)
        self.icon_system.clicked.connect(self._on_browse_system_icon)
        self.ignore_btn.clicked.connect(self._open_ignore_dialog)
        self.filetree_btn.clicked.connect(self._open_filetree_dialog)
        self.req_edit_btn.clicked.connect(lambda: self._open_file("requirements.txt"))
        self.deps_edit_btn.clicked.connect(lambda: self._open_file("dependencies.txt"))
        self.refresh_deps_btn.clicked.connect(self._load_dep_files)
        self.detail_btn.clicked.connect(self._toggle_detail)
        self.build_btn.clicked.connect(self._on_build)
        self.cancel_btn.clicked.connect(self._on_cancel)
        self.clear_btn.clicked.connect(self._on_clear)

    # ── Language ──

    def _toggle_lang(self):
        global _current_lang
        _current_lang = "en" if _current_lang == "vi" else "vi"
        self.lang_btn.setText("EN" if _current_lang == "vi" else "VI")
        self._reinit_ui()

    def _reinit_ui(self):
        self.window().setWindowTitle("py2deb - Python to .deb Packager")
        self._project_label.setText(_("project"))
        self.project_path.setPlaceholderText(_("select_project"))
        self.browse_btn.setText(_("browse"))
        self.save_btn.setText(_("save_config"))
        self.lang_btn.setText("EN" if _current_lang == "vi" else "VI")
        self.help_btn.setText(_("help"))
        self.tabs.clear()
        self._build_config_tab()
        self._build_files_tab()
        self._build_deps_tab()
        self._build_build_tab()
        self._connect_tab_signals()
        self.tabs.setCurrentIndex(0)
        self.status.showMessage(_("ready"))
        if self.project_path.text():
            self._populate_ui()
        else:
            self._set_ui_enabled(False)

    # ── Handlers ──

    def _on_browse(self):
        d = QFileDialog.getExistingDirectory(self, _("select_project_title"))
        if d:
            self._load_project(d)

    def _load_project(self, directory):
        self.project_path.setText(directory)
        try:
            self.config = ProjectConfig.load(directory)
        except Exception as e:
            self.config = ProjectConfig(project_dir=directory)
            QMessageBox.warning(self, _("config_error"),
                                _("config_error_msg", str(e)))
        self._populate_ui()

    def _set_ui_enabled(self, enabled):
        for tab_idx in range(self.tabs.count()):
            self.tabs.widget(tab_idx).setEnabled(enabled)
        self.save_btn.setEnabled(enabled)

    def _populate_ui(self):
        c = self.config
        self.pkg_name.setText(c.package_name)
        self.command_name.setText(c.command_name)
        self.version.setText(c.version)
        self.maintainer.setText(c.maintainer)
        self.description.setPlainText(c.description)
        self.entrypoint.setText(c.entrypoint)
        self.icon_path.setText(c.icon)
        self.run_in_terminal.setChecked(c.terminal)
        self.target_combo.setCurrentText(c.target_base)
        self._set_ui_enabled(True)
        self._load_dep_files()
        self.status.showMessage(_("loaded", c.project_dir))

    def _on_save(self):
        self._sync_config()
        self.config.save()
        self.status.showMessage(_("config_saved"))

    def _sync_config(self):
        self.config.package_name = self.pkg_name.text().strip()
        self.config.command_name = self.command_name.text().strip()
        self.config.version = self.version.text().strip()
        self.config.maintainer = self.maintainer.text().strip()
        self.config.description = self.description.toPlainText().strip()
        self.config.entrypoint = self.entrypoint.text().strip()
        self.config.icon = self.icon_path.text().strip()
        self.config.terminal = self.run_in_terminal.isChecked()
        self.config.target_base = self.target_combo.currentText().strip().lstrip("/")

    def _on_browse_entry(self):
        if not self.project_path.text():
            return
        f, _ok = QFileDialog.getOpenFileName(self, _("select_entry_title"), self.project_path.text(), _("file_filter_py"))
        if f:
            try:
                rel = str(Path(f).relative_to(Path(self.project_path.text())))
            except ValueError:
                QMessageBox.warning(self, _("error"), _("error_entry_outside"))
                return
            self.entrypoint.setText(rel)

    def _on_browse_icon(self):
        f, _ok = QFileDialog.getOpenFileName(self, _("select_icon_title"), "", _("file_filter_img"))
        if f:
            self.icon_path.setText(f)

    def _on_browse_system_icon(self):
        dlg = IconPickerDialog(self)
        if dlg.exec() == QDialog.Accepted:
            path = dlg.selected_icon_path()
            if path:
                self.icon_path.setText(path)

    def _load_dep_files(self):
        base = Path(self.project_path.text()) if self.project_path.text() else None
        if not base or not base.is_dir():
            return

        for name, view, warn in [
            ("requirements.txt", self.req_view, self.req_warning),
            ("dependencies.txt", self.deps_view, self.deps_warning),
        ]:
            f = base / name
            if f.exists():
                content = f.read_text()
                if content.strip():
                    warn.clear()
                else:
                    warn.setText(_("warning_req_empty_file", name))
            else:
                content = ""
                warn.setText(_("missing_file", name))
            view.setPlainText(content)

    def _open_file(self, filename):
        f = Path(self.project_path.text()) / filename
        if not f.exists():
            f.write_text("")
        subprocess.Popen(["xdg-open", str(f)])

    def _open_ignore_dialog(self):
        dlg = IgnoreDialog(self.config.ignore_patterns, self)
        if dlg.exec() == QDialog.Accepted:
            self.config.ignore_patterns = dlg.get_ignore_patterns()

    def _open_filetree_dialog(self):
        dlg = FileTreeDialog(
            self.project_path.text(),
            self.config.ignore_patterns,
            self,
        )
        if dlg.exec() == QDialog.Accepted:
            self.config.ignore_patterns = dlg.get_ignore_patterns()

    def _toggle_detail(self):
        visible = not self.log_output.isVisible()
        self.log_output.setVisible(visible)
        self.detail_btn.setText("Detail \u25b2" if visible else "Detail \u25bc")

    def _update_spinner(self):
        chars = ["\u25d0", "\u25d3", "\u25d1", "\u25d2"]
        idx = getattr(self, "_spinner_idx", 0)
        self._spinner_idx = (idx + 1) % len(chars)
        self.spinner_label.setText(chars[self._spinner_idx])

    def _on_progress(self, step, step_progress, message):
        total_pct = int(step / 5 * 100 + step_progress / 5 * 100)
        self.progress_bar.setValue(total_pct)
        self.task_label.setText(f"\u23f3 {message}")
        self.log_output.appendPlainText(message)

    def _on_help(self):
        dlg = HelpDialog(self)
        dlg.exec()

    def _on_build(self):
        self._sync_config()
        self._load_dep_files()
        errors = []
        if not self.config.project_dir:
            errors.append(_("error_no_project"))
        if not self.config.package_name:
            errors.append(_("error_pkg_empty"))
        if not self.config.entrypoint:
            errors.append(_("error_entry_empty"))
        elif self.project_path.text():
            ep = Path(self.project_path.text()) / self.config.entrypoint
            if not ep.exists():
                errors.append(_("error_entry_not_found", self.config.entrypoint))
        if errors:
            QMessageBox.warning(self, _("error"), "\n".join(errors))
            return
        self.log_output.clear()
        req_file = Path(self.project_path.text()) / "requirements.txt"
        if not req_file.exists() or not req_file.read_text().strip():
            self.log_output.appendPlainText(_("warning_req_empty"))
        self.build_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.status.showMessage(_("building"))
        self.progress_widget.setVisible(True)
        self.detail_btn.setText("Detail \u25bc")
        self.log_output.setVisible(False)
        self.log_output.clear()
        self._spinner_idx = 0
        self.spinner_label.setText("\u25d0")
        self._spinner_timer = QTimer()
        self._spinner_timer.timeout.connect(self._update_spinner)
        self._spinner_timer.start(100)
        self.progress_bar.setValue(0)
        self.task_label.setText("\u23f3 Starting...")
        self._builder = BuildWorker(copy.deepcopy(self.config))
        self._builder.progress.connect(self._on_progress)
        self._builder.finished.connect(self._on_build_done)
        self._builder.error.connect(self._on_build_error)
        self._builder.start()

    def _on_clear(self):
        self.log_output.clear()
        self.progress_bar.setValue(0)
        self.task_label.setText("")
        self.spinner_label.clear()
        self.progress_widget.setVisible(False)

    def _on_cancel(self):
        if self._builder and self._builder.isRunning():
            self._builder.cancel()
            self._builder.wait()
        self._spinner_timer.stop()
        self.spinner_label.clear()
        self.build_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)

    def _on_build_done(self, path):
        self._spinner_timer.stop()
        self.spinner_label.clear()
        self.progress_bar.setValue(100)
        self.task_label.setText(f"\u2705 Build complete: {path}")
        self.build_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.config.save()
        self.log_output.appendPlainText(f"\nDone: {path}")
        self.log_output.appendPlainText("Config saved to py2deb.json — next time just open project and rebuild.")
        self.status.showMessage(_("build_complete"))

    def _on_build_error(self, msg):
        self._spinner_timer.stop()
        self.spinner_label.clear()
        self.progress_bar.setValue(0)
        self.task_label.setText(f"\u274c Build failed")
        self.build_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        if msg == "Cancelled":
            self.log_output.appendPlainText(_("cancelled"))
            self.status.showMessage(_("build_cancelled"))
        else:
            self.log_output.appendPlainText(_("error", msg))
            self.status.showMessage(_("build_failed"))


class HelpDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(_("help_title"))
        self.setMinimumSize(720, 540)
        self.resize(780, 620)
        layout = QVBoxLayout(self)

        text = QPlainTextEdit()
        text.setReadOnly(True)
        text.setStyleSheet(
            "font-family: 'JetBrains Mono', 'Consolas', 'Courier New', monospace;"
            " font-size: 12px;"
        )
        lang_key = _current_lang + "_help"
        text.setPlainText(_LANG.get(lang_key, _LANG["en_help"]))
        layout.addWidget(text, stretch=1)

        close_btn = QPushButton(_("close"))
        close_btn.clicked.connect(self.accept)
        hbox = QHBoxLayout()
        hbox.addStretch()
        hbox.addWidget(close_btn)
        layout.addLayout(hbox)


class IconPickerDialog(QDialog):
    _SIZES = ["scalable", "256x256", "128x128", "96x96", "64x64", "48x48"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(_("select_system_icon_title"))
        self.setMinimumSize(650, 500)
        self.resize(750, 550)
        layout = QVBoxLayout(self)

        self.search = QLineEdit()
        self.search.setPlaceholderText(_("search_icons_ph"))
        layout.addWidget(self.search)

        self.list_widget = QListWidget()
        self.list_widget.setViewMode(QListWidget.IconMode)
        self.list_widget.setIconSize(QSize(48, 48))
        self.list_widget.setResizeMode(QListWidget.Adjust)
        self.list_widget.setGridSize(QSize(72, 78))
        self.list_widget.setWordWrap(True)
        self.list_widget.setSpacing(4)
        layout.addWidget(self.list_widget, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        ok_btn = QPushButton("OK")
        cancel_btn = QPushButton(_("cancel"))
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

        self._selected_path = ""
        self._all_icons = []
        self._load_icons()
        self.search.setFocus()

        self.search.textChanged.connect(self._filter)
        ok_btn.clicked.connect(self._on_ok)
        cancel_btn.clicked.connect(self.reject)
        self.list_widget.itemDoubleClicked.connect(self._on_ok)

    def _load_icons(self):
        seen = set()
        self._all_icons = []
        base = Path("/usr/share/icons")

        if not base.is_dir():
            return

        themes = ["hicolor"]
        for d in sorted(base.iterdir()):
            if d.is_dir() and d.name not in themes and (d / "index.theme").exists():
                themes.append(d.name)

        for theme in themes:
            theme_dir = base / theme
            if not theme_dir.is_dir():
                continue
            for size in self._SIZES:
                apps_dir = theme_dir / size / "apps"
                if apps_dir.is_dir():
                    for icon_file in sorted(apps_dir.iterdir()):
                        if icon_file.suffix.lower() in (".png", ".svg", ".xpm"):
                            name = icon_file.stem
                            if name not in seen:
                                seen.add(name)
                                self._all_icons.append((name, str(icon_file)))
                            if len(seen) >= 1000:
                                break
                if len(seen) >= 1000:
                    break
            if len(seen) >= 1000:
                break

        self._all_icons.sort(key=lambda x: x[0])
        self._populate(self._all_icons)

    def _populate(self, icons):
        self.list_widget.clear()
        for name, path in icons:
            item = QListWidgetItem(name)
            item.setIcon(QIcon(path))
            item.setData(Qt.UserRole, path)
            item.setToolTip(path)
            item.setSizeHint(QSize(68, 68))
            self.list_widget.addItem(item)

    def _filter(self, text):
        if not text:
            self._populate(self._all_icons)
        else:
            filtered = [(n, p) for n, p in self._all_icons if text.lower() in n.lower()]
            self._populate(filtered)

    def _on_ok(self):
        item = self.list_widget.currentItem()
        if item:
            self._selected_path = item.data(Qt.UserRole)
        self.accept()

    def selected_icon_path(self):
        return self._selected_path

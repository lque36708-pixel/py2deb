import copy
from pathlib import Path
from fnmatch import fnmatch

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QTabWidget, QLineEdit, QTextEdit, QPushButton, QLabel,
    QTreeWidget, QTreeWidgetItem, QListWidget, QListWidgetItem,
    QPlainTextEdit, QFileDialog, QGroupBox, QComboBox, QStatusBar,
    QMenu, QMessageBox, QDialog,
)
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QDesktopServices

from builder import ProjectConfig, BuildWorker

_LANG = {
    "en": {
        "project": "Project:",
        "browse": "Browse",
        "save_config": "Save Config",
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
        "ready": "Ready",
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
    },
    "vi": {
        "project": "D\u1ef1 \u00e1n:",
        "browse": "Ch\u1ecdn",
        "save_config": "L\u01b0u Config",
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
        "ready": "S\u1eb5n s\u00e0ng",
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
        "warning_req_empty": "C\u1ea2NH B\u00c1O: requirements.txt tr\u1ed1ng \u2014 s\u1ebd kh\u00f4ng c\u00f3 pip package n\u00e0o \u0111\u01b0\u1ee3c c\u00e0i!\n",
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
    },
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
        self._build_ui()
        self._connect_ui()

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
        self.lang_btn.setFixedWidth(40)
        bar.addWidget(self.browse_btn)
        bar.addWidget(self.save_btn)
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

        g = QGroupBox(_("build_log"))
        gl = QVBoxLayout(g)
        self.log_output = QPlainTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setStyleSheet(
            "font-family: 'JetBrains Mono', 'Consolas', 'Courier New', monospace;"
            " font-size: 12px; background-color: #1e1e1e; color: #d4d4d4;"
        )
        gl.addWidget(self.log_output, stretch=1)
        layout.addWidget(g, stretch=1)

        bw = QHBoxLayout()
        self.build_btn = QPushButton(_("build_deb"))
        self.build_btn.setStyleSheet("font-weight: bold; padding: 10px 24px; font-size: 14px;")
        self.cancel_btn = QPushButton(_("cancel")); self.cancel_btn.setEnabled(False)
        self.clear_btn = QPushButton(_("clear_log"))
        bw.addWidget(self.build_btn); bw.addWidget(self.cancel_btn); bw.addWidget(self.clear_btn)
        bw.addStretch()
        layout.addLayout(bw)
        self.tabs.addTab(tab, _("build_tab"))

    def _connect_ui(self):
        self.browse_btn.clicked.connect(self._on_browse)
        self.save_btn.clicked.connect(self._on_save)
        self.lang_btn.clicked.connect(self._toggle_lang)
        self.entry_browse.clicked.connect(self._on_browse_entry)
        self.icon_browse.clicked.connect(self._on_browse_icon)
        self.icon_system.clicked.connect(self._on_browse_system_icon)
        self.ignore_btn.clicked.connect(self._open_ignore_dialog)
        self.filetree_btn.clicked.connect(self._open_filetree_dialog)
        self.req_edit_btn.clicked.connect(lambda: self._open_file("requirements.txt"))
        self.deps_edit_btn.clicked.connect(lambda: self._open_file("dependencies.txt"))
        self.refresh_deps_btn.clicked.connect(self._load_dep_files)
        self.build_btn.clicked.connect(self._on_build)
        self.cancel_btn.clicked.connect(self._on_cancel)
        self.clear_btn.clicked.connect(self.log_output.clear)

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
        self.tabs.clear()
        self._build_config_tab()
        self._build_files_tab()
        self._build_deps_tab()
        self._build_build_tab()
        self.tabs.setCurrentIndex(0)
        self.status.showMessage(_("ready"))
        if self.project_path.text():
            self._load_project(self.project_path.text())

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

    def _populate_ui(self):
        c = self.config
        self.pkg_name.setText(c.package_name)
        self.command_name.setText(c.command_name)
        self.version.setText(c.version)
        self.maintainer.setText(c.maintainer)
        self.description.setPlainText(c.description)
        self.entrypoint.setText(c.entrypoint)
        self.icon_path.setText(c.icon)
        self.target_combo.setCurrentText(c.target_base)
        self.save_btn.setEnabled(bool(c.project_dir))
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
        self.config.target_base = self.target_combo.currentText().strip().lstrip("/")

    def _on_browse_entry(self):
        if not self.project_path.text():
            return
        f, _ = QFileDialog.getOpenFileName(self, _("select_entry_title"), self.project_path.text(), _("file_filter_py"))
        if f:
            try:
                rel = str(Path(f).relative_to(Path(self.project_path.text())))
            except ValueError:
                self.log_output.appendPlainText(_("error_entry_outside"))
                return
            self.entrypoint.setText(rel)

    def _on_browse_icon(self):
        f, _ = QFileDialog.getOpenFileName(self, _("select_icon_title"), "", _("file_filter_img"))
        if f:
            self.icon_path.setText(f)

    def _on_browse_system_icon(self):
        icons_dir = "/usr/share/icons"
        if Path(icons_dir).is_dir():
            f, _ = QFileDialog.getOpenFileName(
                self, _("select_system_icon_title"), icons_dir, _("file_filter_all")
            )
            if f:
                self.icon_path.setText(f)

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
        if f.exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(f)))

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
            for e in errors:
                self.log_output.appendPlainText(_("error", e))
            return
        self.log_output.clear()
        req_file = Path(self.project_path.text()) / "requirements.txt"
        if not req_file.exists() or not req_file.read_text().strip():
            self.log_output.appendPlainText(_("warning_req_empty"))
        self.build_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.status.showMessage(_("building"))
        self._builder = BuildWorker(copy.deepcopy(self.config))
        self._builder.progress.connect(self.log_output.appendPlainText)
        self._builder.finished.connect(self._on_build_done)
        self._builder.error.connect(self._on_build_error)
        self._builder.start()

    def _on_cancel(self):
        if self._builder and self._builder.isRunning():
            self._builder.cancel()
            self._builder.wait()
        self.build_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)

    def _on_build_done(self, path):
        self.build_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.config.save()
        self.log_output.appendPlainText(f"\nDone: {path}")
        self.log_output.appendPlainText("Config saved to py2deb.json — next time just open project and rebuild.")
        self.status.showMessage(_("build_complete"))

    def _on_build_error(self, msg):
        self.build_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        if msg == "Cancelled":
            self.log_output.appendPlainText(_("cancelled"))
            self.status.showMessage(_("build_cancelled"))
        else:
            self.log_output.appendPlainText(_("error", msg))
            self.status.showMessage(_("build_failed"))

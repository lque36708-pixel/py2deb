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


class FileManagerDialog(QDialog):
    def __init__(self, project_dir, ignore_patterns, parent=None):
        super().__init__(parent)
        self.project_dir = project_dir
        self._ignore_patterns = list(ignore_patterns)
        self.setWindowTitle("File Manager")
        self.setMinimumSize(700, 500)
        self.resize(800, 600)
        self._build_ui()
        self._populate_ignore_list()
        self._refresh_tree()
        self.file_tree.expandToDepth(0)

    def _build_ui(self):
        layout = QVBoxLayout(self)

        g1 = QGroupBox("Ignore Patterns")
        g1l = QVBoxLayout(g1)
        self.ignore_list = QListWidget()
        g1l.addWidget(self.ignore_list)
        rw = QHBoxLayout()
        self.ignore_input = QLineEdit()
        self.ignore_input.setPlaceholderText("e.g. *.pyc")
        self.add_ignore_btn = QPushButton("Add")
        self.remove_ignore_btn = QPushButton("Remove")
        rw.addWidget(self.ignore_input)
        rw.addWidget(self.add_ignore_btn)
        rw.addWidget(self.remove_ignore_btn)
        g1l.addLayout(rw)
        layout.addWidget(g1)

        g2 = QGroupBox("File Preview")
        g2l = QVBoxLayout(g2)
        self.file_tree = QTreeWidget()
        self.file_tree.setHeaderLabel("Project Files")
        self.file_tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.file_tree.customContextMenuRequested.connect(self._on_tree_context_menu)
        self.refresh_btn = QPushButton("Refresh Preview")
        g2l.addWidget(self.file_tree, stretch=1)
        g2l.addWidget(self.refresh_btn)
        layout.addWidget(g2, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

        self.add_ignore_btn.clicked.connect(self._on_add_ignore)
        self.remove_ignore_btn.clicked.connect(self._on_remove_ignore)
        self.refresh_btn.clicked.connect(self._refresh_tree)

    def _populate_ignore_list(self):
        self.ignore_list.clear()
        for p in self._ignore_patterns:
            QListWidgetItem(p, self.ignore_list)

    def _on_add_ignore(self):
        t = self.ignore_input.text().strip()
        if t:
            QListWidgetItem(t, self.ignore_list)
            self.ignore_input.clear()
            self._sync_patterns()
            self._refresh_tree()

    def _on_remove_ignore(self):
        for item in self.ignore_list.selectedItems():
            self.ignore_list.takeItem(self.ignore_list.row(item))
        self._sync_patterns()
        self._refresh_tree()

    def _sync_patterns(self):
        self._ignore_patterns = [self.ignore_list.item(i).text() for i in range(self.ignore_list.count())]

    def get_ignore_patterns(self):
        return list(self._ignore_patterns)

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
            parts = rel.replace("\\", "/").split("/")
            ignored = any(
                fnmatch(rel, pat) or
                any(fnmatch(part, pat) for part in parts)
                for pat in patterns
            )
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

        menu = QMenu()
        full_path = Path(self.project_dir, rel)

        ignore_this = menu.addAction(f"Ignore \"{item.text(0)}\"")
        ignore_all = None
        if full_path.is_dir():
            ignore_all = menu.addAction(f"Ignore all \"{item.text(0)}\" folders")
        else:
            ext = full_path.suffix
            if ext:
                ignore_all = menu.addAction(f"Ignore all *{ext} files")
            else:
                ignore_all = menu.addAction(f"Ignore all \"{item.text(0)}\" files")

        action = menu.exec(self.file_tree.viewport().mapToGlobal(pos))

        if action == ignore_this:
            if full_path.is_dir():
                QListWidgetItem(item.text(0), self.ignore_list)
            else:
                QListWidgetItem(rel, self.ignore_list)
            self._sync_patterns()
            self._refresh_tree()
        elif action == ignore_all:
            if full_path.is_dir():
                QListWidgetItem(item.text(0), self.ignore_list)
            else:
                ext = full_path.suffix
                QListWidgetItem(f"*{ext}" if ext else item.text(0), self.ignore_list)
            self._sync_patterns()
            self._refresh_tree()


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

        # ── Top bar ──
        bar = QHBoxLayout()
        bar.addWidget(QLabel("Project:"))
        self.project_path = QLineEdit()
        self.project_path.setReadOnly(True)
        self.project_path.setPlaceholderText("Select Python project directory...")
        bar.addWidget(self.project_path)
        self.browse_btn = QPushButton("Browse")
        self.save_btn = QPushButton("Save Config")
        self.save_btn.setEnabled(False)
        bar.addWidget(self.browse_btn)
        bar.addWidget(self.save_btn)
        layout.addLayout(bar)

        # ── Tabs ──
        self.tabs = QTabWidget()
        self._build_config_tab()
        self._build_files_tab()
        self._build_deps_tab()
        self._build_build_tab()
        layout.addWidget(self.tabs, stretch=1)

        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Ready")

    def _build_config_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        g1 = QGroupBox("Package Information")
        f = QFormLayout(g1)
        self.pkg_name = QLineEdit(); self.pkg_name.setPlaceholderText("e.g. myapp")
        self.version = QLineEdit(); self.version.setPlaceholderText("e.g. 1.0.0")
        self.maintainer = QLineEdit(); self.maintainer.setPlaceholderText("e.g. Name <email>")
        self.description = QTextEdit(); self.description.setPlaceholderText("Short description")
        self.description.setMaximumHeight(80)
        f.addRow("Package Name:", self.pkg_name)
        f.addRow("Version:", self.version)
        f.addRow("Maintainer:", self.maintainer)
        f.addRow("Description:", self.description)
        layout.addWidget(g1)

        g2 = QGroupBox("Project Files")
        f2 = QFormLayout(g2)

        crow = QWidget(); cbox = QHBoxLayout(crow); cbox.setContentsMargins(0,0,0,0)
        self.command_name = QLineEdit()
        self.command_name.setPlaceholderText("e.g. myapp (defaults to package name)")
        cbox.addWidget(self.command_name)
        f2.addRow("Terminal Command:", crow)

        erow = QWidget(); ebox = QHBoxLayout(erow); ebox.setContentsMargins(0,0,0,0)
        self.entrypoint = QLineEdit(); self.entrypoint.setPlaceholderText("main.py")
        self.entry_browse = QPushButton("Browse")
        ebox.addWidget(self.entrypoint); ebox.addWidget(self.entry_browse)
        f2.addRow("Entry Point:", erow)

        irow = QWidget(); ibox = QHBoxLayout(irow); ibox.setContentsMargins(0,0,0,0)
        self.icon_path = QLineEdit(); self.icon_path.setPlaceholderText("Optional: icon.png (256x256)")
        self.icon_browse = QPushButton("Browse")
        self.icon_system = QPushButton("System Icons")
        ibox.addWidget(self.icon_path); ibox.addWidget(self.icon_browse); ibox.addWidget(self.icon_system)
        f2.addRow("Icon:", irow)
        layout.addWidget(g2)
        layout.addStretch()
        self.tabs.addTab(tab, "Config")

    def _build_files_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        g = QGroupBox("Target Directory")
        gl = QVBoxLayout(g)
        self.target_combo = QComboBox()
        self.target_combo.addItems(["opt", "usr/local", "usr/lib"])
        self.target_combo.setCurrentText("opt")
        gl.addWidget(QLabel("Base install directory on target system:"))
        gl.addWidget(self.target_combo)
        layout.addWidget(g)

        self.fm_btn = QPushButton("Open File Manager")
        self.fm_btn.setMinimumHeight(40)
        layout.addWidget(self.fm_btn)
        layout.addStretch()
        self.tabs.addTab(tab, "Files")

    def _build_deps_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        top = QHBoxLayout()
        top.addStretch()
        self.refresh_deps_btn = QPushButton("Refresh")
        top.addWidget(self.refresh_deps_btn)
        layout.addLayout(top)

        g1 = QGroupBox("requirements.txt — Pip Dependencies")
        g1l = QVBoxLayout(g1)

        h1 = QHBoxLayout()
        h1.addWidget(QLabel("Installed inside virtualenv via pip:"))
        h1.addStretch()
        self.req_edit_btn = QPushButton("Edit")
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

        req_note = QLabel(
            "Mỗi dòng là một pip package, ví dụ: requests, flask, yt-dlp, python-mpv.\n"
            "Các package này sẽ được cài vào virtualenv của app khi cài .deb."
        )
        req_note.setWordWrap(True)
        req_note.setStyleSheet("color: #666; font-size: 11px;")
        g1l.addWidget(req_note)

        layout.addWidget(g1)

        g2 = QGroupBox("dependencies.txt — System (apt) Dependencies")
        g2l = QVBoxLayout(g2)

        h2 = QHBoxLayout()
        h2.addWidget(QLabel("Installed via apt (goes into Depends: field):"))
        h2.addStretch()
        self.deps_edit_btn = QPushButton("Edit")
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

        deps_note = QLabel(
            "Mỗi dòng là một apt package, ví dụ: python3-gi, ffmpeg, libmpv-dev.\n"
            "Các package này được ghi vào Depends trong DEBIAN/control. "
            "Trình quản lý gói sẽ tự xử lý khi cài .deb."
        )
        deps_note.setWordWrap(True)
        deps_note.setStyleSheet("color: #666; font-size: 11px;")
        g2l.addWidget(deps_note)

        layout.addWidget(g2)
        layout.addStretch()
        self.tabs.addTab(tab, "Dependencies")

    def _build_build_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        g = QGroupBox("Build Log")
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
        self.build_btn = QPushButton("Build .deb Package")
        self.build_btn.setStyleSheet("font-weight: bold; padding: 10px 24px; font-size: 14px;")
        self.cancel_btn = QPushButton("Cancel"); self.cancel_btn.setEnabled(False)
        self.clear_btn = QPushButton("Clear Log")
        bw.addWidget(self.build_btn); bw.addWidget(self.cancel_btn); bw.addWidget(self.clear_btn)
        bw.addStretch()
        layout.addLayout(bw)
        self.tabs.addTab(tab, "Build")

    def _connect_ui(self):
        self.browse_btn.clicked.connect(self._on_browse)
        self.save_btn.clicked.connect(self._on_save)
        self.entry_browse.clicked.connect(self._on_browse_entry)
        self.icon_browse.clicked.connect(self._on_browse_icon)
        self.icon_system.clicked.connect(self._on_browse_system_icon)
        self.fm_btn.clicked.connect(self._open_file_manager)
        self.req_edit_btn.clicked.connect(lambda: self._open_file("requirements.txt"))
        self.deps_edit_btn.clicked.connect(lambda: self._open_file("dependencies.txt"))
        self.refresh_deps_btn.clicked.connect(self._load_dep_files)
        self.build_btn.clicked.connect(self._on_build)
        self.cancel_btn.clicked.connect(self._on_cancel)
        self.clear_btn.clicked.connect(self.log_output.clear)

    # ── Handlers ──

    def _on_browse(self):
        d = QFileDialog.getExistingDirectory(self, "Select Python Project")
        if d:
            self._load_project(d)

    def _load_project(self, directory):
        self.project_path.setText(directory)
        try:
            self.config = ProjectConfig.load(directory)
        except Exception as e:
            self.config = ProjectConfig(project_dir=directory)
            QMessageBox.warning(self, "Config Load Error",
                                f"Could not load py2deb.json:\n{e}\n\nDefaults applied.")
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
        self.status.showMessage(f"Loaded: {c.project_dir}")

    def _on_save(self):
        self._sync_config()
        self.config.save()
        self.status.showMessage("Config saved.")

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
        f, _ = QFileDialog.getOpenFileName(self, "Select Entry Point", self.project_path.text(), "Python Files (*.py)")
        if f:
            try:
                rel = str(Path(f).relative_to(Path(self.project_path.text())))
            except ValueError:
                self.log_output.appendPlainText("ERROR: Entry point must be inside the project directory")
                return
            self.entrypoint.setText(rel)

    def _on_browse_icon(self):
        f, _ = QFileDialog.getOpenFileName(self, "Select Icon", "", "Images (*.png *.svg *.ico)")
        if f:
            self.icon_path.setText(f)

    def _on_browse_system_icon(self):
        icons_dir = "/usr/share/icons"
        if Path(icons_dir).is_dir():
            f, _ = QFileDialog.getOpenFileName(
                self, "Select System Icon", icons_dir,
                "Images (*.png *.svg *.xpm);;All Files (*)"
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
                    warn.setText(f"⚠ {name} đang trống — sẽ bỏ qua bước này khi build!")
            else:
                content = ""
                warn.setText(f"⚠ File {name} không tồn tại — sẽ bỏ qua bước này khi build!")
            view.setPlainText(content)

    def _open_file(self, filename):
        f = Path(self.project_path.text()) / filename
        if f.exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(f)))

    def _open_file_manager(self):
        dlg = FileManagerDialog(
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
            errors.append("No project selected")
        if not self.config.package_name:
            errors.append("Package name is empty")
        if not self.config.entrypoint:
            errors.append("Entry point is empty")
        elif self.project_path.text():
            ep = Path(self.project_path.text()) / self.config.entrypoint
            if not ep.exists():
                errors.append(f"Entry point file not found: {self.config.entrypoint}")
        if errors:
            for e in errors:
                self.log_output.appendPlainText(f"ERROR: {e}")
            return
        self.log_output.clear()
        req_file = Path(self.project_path.text()) / "requirements.txt"
        if not req_file.exists() or not req_file.read_text().strip():
            self.log_output.appendPlainText("WARNING: requirements.txt is empty — no pip packages will be installed!\n")
        self.build_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.status.showMessage("Building...")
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
        self.status.showMessage("Build complete — config saved")

    def _on_build_error(self, msg):
        self.build_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        if msg == "Cancelled":
            self.log_output.appendPlainText("Cancelled.")
            self.status.showMessage("Build cancelled")
        else:
            self.log_output.appendPlainText(f"\nERROR: {msg}")
            self.status.showMessage("Build failed")

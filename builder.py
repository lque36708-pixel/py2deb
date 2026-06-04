import re
import json
import shutil
import tempfile
import subprocess
from pathlib import Path
from fnmatch import fnmatch
from dataclasses import dataclass, asdict
from PyQt5.QtCore import QThread, pyqtSignal


_VERSION_RE = re.compile(r'^\d[a-z0-9.+~-]*$')


def sanitize_name(name: str) -> str:
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9+.-]', '-', name.lower().strip())).strip('-')


@dataclass
class ProjectConfig:
    package_name: str = ""
    command_name: str = ""
    version: str = "1.0.0"
    maintainer: str = ""
    description: str = ""
    entrypoint: str = ""
    target_base: str = "opt"
    ignore_patterns: list = None
    terminal: bool = False
    icon: str = ""
    project_dir: str = ""

    def __post_init__(self):
        if self.ignore_patterns is None:
            self.ignore_patterns = [".*", "__pycache__", "*.pyc", ".git", ".venv", "venv"]

    def save(self, directory=None):
        d = directory or self.project_dir
        if not d:
            return
        data = dict(asdict(self))
        data.pop("project_dir", None)
        data = {k: v for k, v in data.items()
                if k != "ignore_patterns" or v is not None}
        if "ignore_patterns" not in data:
            data["ignore_patterns"] = []
        (Path(d) / "py2deb.json").write_text(
            json.dumps(data, indent=2, ensure_ascii=False)
        )

    @classmethod
    def load(cls, directory):
        path = Path(directory) / "py2deb.json"
        if path.exists():
            data = json.loads(path.read_text())
            data["project_dir"] = directory
            valid = set(cls.__dataclass_fields__.keys())
            filtered = {k: v for k, v in data.items() if k in valid}
            return cls(**filtered)
        return cls(project_dir=directory)


class BuildWorker(QThread):
    progress = pyqtSignal(int, float, str)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self._cancel_requested = False

    def cancel(self):
        self._cancel_requested = True

    def run(self):
        try:
            result = self._build()
            if self._cancel_requested:
                self.error.emit("Cancelled")
            else:
                self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))
        finally:
            tmp = getattr(self, "_tmp", None)
            if tmp is not None:
                shutil.rmtree(tmp, ignore_errors=True)

    def _build(self):
        cfg = self.config

        if not _VERSION_RE.match(cfg.version):
            raise RuntimeError(
                f"Invalid version: {cfg.version!r} — "
                "must start with a digit and only contain [a-z0-9.+~-]"
            )

        app_name = sanitize_name(cfg.package_name)
        cmd_name = sanitize_name(cfg.command_name) or app_name
        target_base = sanitize_name(cfg.target_base).strip("/")
        if not app_name:
            raise RuntimeError("Package name is empty — enter a package name in Config tab")
        if not target_base:
            raise RuntimeError("Target base is invalid")

        self.progress.emit(0, 1.0, "Creating build structure...")
        tmp = Path(tempfile.mkdtemp(prefix="py2deb_"))
        self._tmp = tmp

        (tmp / "DEBIAN").mkdir()
        app_dir = tmp / target_base / app_name
        app_dir.mkdir(parents=True)
        bin_dir = tmp / "usr" / "bin"
        bin_dir.mkdir(parents=True)

        proj = Path(cfg.project_dir)
        if not proj.is_dir():
            raise RuntimeError(f"Project not found: {cfg.project_dir}")

        # Count total files for progress
        total_files = 0
        for p in proj.rglob("*"):
            if p.is_file():
                total_files += 1

        self.progress.emit(1, 0.0, "Copying project files...")
        copied = 0
        for item in proj.iterdir():
            if self._cancel_requested:
                raise RuntimeError("Cancelled")
            if any(fnmatch(item.name, p) for p in cfg.ignore_patterns):
                continue
            if item.is_dir():
                shutil.copytree(item, app_dir / item.name,
                                ignore=lambda d, c: {n for n in c if any(fnmatch(n, p) for p in cfg.ignore_patterns)})
                n = sum(1 for f in item.rglob("*") if f.is_file())
                copied += n
            else:
                shutil.copy2(item, app_dir / item.name)
                copied += 1
            if total_files > 0:
                self.progress.emit(1, min(copied / total_files, 1.0), "Copying project files...")

        proj_dir = Path(cfg.project_dir)

        for name in ("requirements.txt", "dependencies.txt"):
            src = proj_dir / name
            dst = app_dir / name
            if src.exists():
                shutil.copy2(src, dst)
            else:
                dst.write_text("")

        apt_deps = []
        deps_src = proj_dir / "dependencies.txt"
        if deps_src.exists():
            for line in deps_src.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    apt_deps.append(line)

        depends = "python3, python3-venv, python3-pip"
        if apt_deps:
            depends += ", " + ", ".join(apt_deps)

        self.progress.emit(2, 0.0, "Generating control file...")
        (tmp / "DEBIAN" / "control").write_text(
            f"Package: {app_name}\n"
            f"Version: {cfg.version}\n"
            f"Section: utils\nPriority: optional\nArchitecture: all\n"
            f"Depends: {depends}\n"
            f"Maintainer: {cfg.maintainer or 'Unknown'}\n"
            f"Description: {(cfg.description or 'Python app').replace(chr(10), chr(10) + ' ')}\n"
        )

        self.progress.emit(2, 0.25, "Generating postinst script...")
        base = f"/{target_base}/{app_name}"
        postinst = (tmp / "DEBIAN" / "postinst")
        postinst.write_text(
            "#!/bin/bash\nset -e\n"
            f'APP_DIR="{base}"\nVENV_DIR="$APP_DIR/venv"\n'
            'rm -rf "$VENV_DIR"\n'
            'python3 -m venv --system-site-packages "$VENV_DIR"\n'
            'if [ -f "$APP_DIR/requirements.txt" ]; then\n'
            '    "$VENV_DIR/bin/python3" -m pip install --no-input --no-cache-dir -r "$APP_DIR/requirements.txt"\nfi\n'
            "# Register .desktop file in application menu\n"
            "if command -v update-desktop-database &>/dev/null; then\n"
            "    update-desktop-database /usr/share/applications 2>/dev/null || true\n"
            "fi\n"
            "exit 0\n"
        )
        postinst.chmod(0o755)

        self.progress.emit(2, 0.50, "Generating prerm script...")
        prerm = tmp / "DEBIAN" / "prerm"
        prerm.write_text(
            "#!/bin/bash\nset -e\n"
            f'APP_DIR="{base}"\n'
            'case "$1" in\n'
            '    remove|purge|upgrade|deconfigure)\n'
            '        rm -rf "$APP_DIR/venv"\n'
            '        ;;\n'
            'esac\n'
            "exit 0\n"
        )
        prerm.chmod(0o755)

        self.progress.emit(2, 0.65, "Generating wrapper script...")
        entry = cfg.entrypoint or "main.py"
        wrapper = bin_dir / cmd_name
        wrapper.write_text(
            "#!/bin/bash\n"
            f"exec {base}/venv/bin/python3 {base}/{entry} \"$@\"\n"
        )
        wrapper.chmod(0o755)

        self.progress.emit(2, 0.80, "Generating .desktop file...")
        desk = tmp / "usr" / "share" / "applications"
        desk.mkdir(parents=True)
        desktop_content = (
            "[Desktop Entry]\n"
            f"Name={cfg.package_name or app_name}\n"
            f"Comment={(cfg.description or cfg.package_name or app_name).split(chr(10))[0]}\n"
            f"Exec=/usr/bin/{cmd_name}\n"
            f"Terminal={'true' if cfg.terminal else 'false'}\nType=Application\nCategories=Utility;\n"
        )

        if cfg.icon:
            icon_path = Path(cfg.icon)
            if icon_path.exists():
                desktop_content += f"Icon={cmd_name}\n"
                icons = tmp / "usr" / "share" / "icons" / "hicolor" / "256x256" / "apps"
                icons.mkdir(parents=True)
                shutil.copy2(icon_path, icons / f"{cmd_name}{icon_path.suffix}")

        (desk / f"{cmd_name}.desktop").write_text(desktop_content)

        self.progress.emit(3, 0.0, "Building .deb package...")
        output = Path(cfg.project_dir) / f"{app_name}_{cfg.version}_all.deb"
        try:
            r = subprocess.run(["dpkg-deb", "--build", str(tmp), str(output)],
                               capture_output=True, text=True, timeout=120)
            if r.returncode != 0:
                raise RuntimeError(f"dpkg-deb failed: {r.stderr.strip()}")
        except FileNotFoundError:
            raise RuntimeError("dpkg-deb not found — install dpkg-dev")

        self.progress.emit(4, 1.0, f"Done: {output}")
        return str(output)

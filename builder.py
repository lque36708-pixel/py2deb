import os
import stat
import json
import shutil
import tempfile
import subprocess
from pathlib import Path
from fnmatch import fnmatch
from dataclasses import dataclass, asdict
from PyQt5.QtCore import QThread, pyqtSignal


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
    icon: str = ""
    project_dir: str = ""

    def __post_init__(self):
        if self.ignore_patterns is None:
            self.ignore_patterns = ["__pycache__", "*.pyc", ".git", ".venv", "venv"]

    def save(self, directory=None):
        d = directory or self.project_dir
        if not d:
            return
        data = {k: v for k, v in asdict(self).items() if k != "project_dir" and v}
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
    progress = pyqtSignal(str)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config

    def run(self):
        try:
            self.finished.emit(self._build())
        except Exception as e:
            self.error.emit(str(e))

    def _build(self):
        cfg = self.config
        app_name = cfg.package_name.lower().replace(" ", "-")
        cmd_name = (cfg.command_name or app_name).lower().replace(" ", "-")
        self.progress.emit("Creating build structure...")

        tmp = Path(tempfile.mkdtemp(prefix="py2deb_"))
        (tmp / "DEBIAN").mkdir()
        app_dir = tmp / cfg.target_base / app_name
        app_dir.mkdir(parents=True)
        bin_dir = tmp / "usr" / "bin"
        bin_dir.mkdir(parents=True)

        self.progress.emit("Copying project files...")
        proj = Path(cfg.project_dir)
        if not proj.is_dir():
            raise RuntimeError(f"Project not found: {cfg.project_dir}")

        for item in proj.iterdir():
            if any(fnmatch(item.name, p) for p in cfg.ignore_patterns):
                continue
            if item.is_dir():
                shutil.copytree(item, app_dir / item.name,
                                ignore=lambda d, c: {n for n in c if any(fnmatch(n, p) for p in cfg.ignore_patterns)})
            else:
                shutil.copy2(item, app_dir / item.name)

        proj_dir = Path(cfg.project_dir)

        req_src = proj_dir / "requirements.txt"
        deps_src = proj_dir / "dependencies.txt"

        req_dst = app_dir / "requirements.txt"
        deps_dst = app_dir / "dependencies.txt"

        shutil.copy2(req_src if req_src.exists() else Path("/dev/null"), req_dst)
        shutil.copy2(deps_src if deps_src.exists() else Path("/dev/null"), deps_dst)

        apt_deps = []
        if deps_src.exists():
            for line in deps_src.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    apt_deps.append(line)

        depends = "python3, python3-venv, python3-pip"
        if apt_deps:
            depends += ", " + ", ".join(apt_deps)

        self.progress.emit("Generating control file...")
        (tmp / "DEBIAN" / "control").write_text(
            f"Package: {app_name}\n"
            f"Version: {cfg.version}\n"
            f"Section: utils\nPriority: optional\nArchitecture: all\n"
            f"Depends: {depends}\n"
            f"Maintainer: {cfg.maintainer or 'Unknown'}\n"
            f"Description: {cfg.description or 'Python app'}\n"
        )

        self.progress.emit("Generating postinst script...")
        base = f"/{cfg.target_base}/{app_name}"
        postinst = (tmp / "DEBIAN" / "postinst")
        postinst.write_text(
            "#!/bin/bash\nset -e\n"
            f'APP_DIR="{base}"\nVENV_DIR="$APP_DIR/venv"\n'
            'if [ ! -d "$VENV_DIR" ]; then\n'
            '    python3 -m venv "$VENV_DIR"\nfi\n'
            'if [ -f "$APP_DIR/requirements.txt" ]; then\n'
            '    "$VENV_DIR/bin/python3" -m pip install --no-input -r "$APP_DIR/requirements.txt"\nfi\n'
            "# Register .desktop file in application menu\n"
            "if command -v update-desktop-database &>/dev/null; then\n"
            "    update-desktop-database /usr/share/applications 2>/dev/null || true\n"
            "fi\n"
            "exit 0\n"
        )
        postinst.chmod(postinst.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

        entry = cfg.entrypoint or "main.py"
        wrapper = bin_dir / cmd_name
        wrapper.write_text(
            "#!/bin/bash\n"
            f"exec {base}/venv/bin/python3 {base}/{entry} \"$@\"\n"
        )
        wrapper.chmod(wrapper.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

        self.progress.emit("Generating .desktop file...")
        desk = tmp / "usr" / "share" / "applications"
        desk.mkdir(parents=True)
        desktop_content = (
            "[Desktop Entry]\n"
            f"Name={cfg.package_name or app_name}\n"
            f"Comment={(cfg.description or app_name).split(chr(10))[0]}\n"
            f"Exec=/usr/bin/{cmd_name}\n"
            "Terminal=false\nType=Application\nCategories=Utility;\n"
        )

        if cfg.icon:
            icon_path = Path(cfg.icon)
            if icon_path.exists():
                desktop_content += f"Icon={cmd_name}\n"
                icons = tmp / "usr" / "share" / "icons" / "hicolor" / "256x256" / "apps"
                icons.mkdir(parents=True)
                shutil.copy2(icon_path, icons / f"{cmd_name}{icon_path.suffix}")

        (desk / f"{cmd_name}.desktop").write_text(desktop_content)

        self.progress.emit("Building .deb package...")
        output = Path(cfg.project_dir) / f"{app_name}_{cfg.version}_all.deb"
        try:
            r = subprocess.run(["dpkg-deb", "--build", str(tmp), str(output)],
                               capture_output=True, text=True, timeout=120)
            if r.returncode != 0:
                raise RuntimeError(f"dpkg-deb failed: {r.stderr.strip()}")
        except FileNotFoundError:
            raise RuntimeError("dpkg-deb not found — install dpkg-dev")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

        self.progress.emit(f"Done: {output}")
        return str(output)

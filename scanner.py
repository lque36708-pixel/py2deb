import re
import sys
from pathlib import Path
from fnmatch import fnmatch

STDLIB = set()
if hasattr(sys, "stdlib_module_names"):
    STDLIB = sys.stdlib_module_names
else:
    STDLIB = {
        "abc","argparse","array","ast","asyncio","atexit","base64","bdb",
        "binascii","bisect","builtins","bz2","calendar","cgi","cmath","cmd",
        "code","codecs","codeop","collections","colorsys","compileall",
        "concurrent","configparser","contextlib","contextvars","copy","copyreg",
        "cProfile","crypt","csv","ctypes","dataclasses","datetime","dbm",
        "decimal","difflib","dis","doctest","email","encodings","enum","errno",
        "faulthandler","fcntl","filecmp","fileinput","fnmatch","fractions",
        "ftplib","functools","gc","getopt","getpass","gettext","glob","grp",
        "gzip","hashlib","heapq","hmac","html","http","imaplib","imghdr",
        "importlib","inspect","io","ipaddress","itertools","json","keyword",
        "linecache","locale","logging","lzma","mailbox","mailcap","marshal",
        "math","mimetypes","mmap","modulefinder","multiprocessing","netrc",
        "nntplib","numbers","operator","optparse","os","pathlib","pdb",
        "pickle","pickletools","pipes","pkgutil","platform","plistlib","poplib",
        "posix","posixpath","pprint","profile","pstats","pty","pwd",
        "py_compile","pyclbr","pydoc","queue","quopri","random","re","readline",
        "reprlib","resource","rlcompleter","runpy","sched","secrets","select",
        "selectors","shelve","shlex","shutil","signal","site","smtplib",
        "socket","socketserver","sqlite3","ssl","stat","statistics","string",
        "stringprep","struct","subprocess","sunau","symtable","sys","sysconfig",
        "syslog","tabnanny","tarfile","tempfile","termios","test","textwrap",
        "threading","time","timeit","tkinter","token","tokenize","trace",
        "traceback","tracemalloc","tty","turtle","types","typing","unicodedata",
        "unittest","urllib","uu","uuid","venv","warnings","wave","weakref",
        "webbrowser","winreg","wsgiref","xml","xmlrpc","zipapp","zipfile",
        "zipimport","zlib",
    }

IMPORT_MAP = {
    "PyQt6": "PyQt6", "PyQt5": "PyQt5", "PySide6": "PySide6",
    "flask": "Flask", "django": "Django", "fastapi": "fastapi",
    "numpy": "numpy", "pandas": "pandas", "matplotlib": "matplotlib",
    "scipy": "scipy", "sklearn": "scikit-learn", "cv2": "opencv-python",
    "PIL": "Pillow", "tensorflow": "tensorflow", "torch": "torch",
    "requests": "requests", "httpx": "httpx", "urllib3": "urllib3",
    "bs4": "beautifulsoup4", "lxml": "lxml", "yaml": "PyYAML",
    "toml": "toml", "dateutil": "python-dateutil",
    "psycopg2": "psycopg2-binary", "sqlalchemy": "SQLAlchemy",
    "pymongo": "pymongo", "redis": "redis",
    "cryptography": "cryptography", "paramiko": "paramiko",
    "dotenv": "python-dotenv", "jinja2": "Jinja2", "click": "click",
    "rich": "rich", "typer": "typer", "pydantic": "pydantic",
    "zmq": "pyzmq", "nltk": "nltk", "selenium": "selenium",
    "playwright": "playwright", "kivy": "Kivy", "dash": "dash",
    "plotly": "plotly", "bokeh": "bokeh", "seaborn": "seaborn",
    "pytest": "pytest", "celery": "celery", "gunicorn": "gunicorn",
    "uvicorn": "uvicorn", "websockets": "websockets", "grpc": "grpcio",
    "protobuf": "protobuf", "marshmallow": "marshmallow", "attrs": "attrs",
    "sphinx": "Sphinx", "tqdm": "tqdm", "colorama": "colorama",
    "cffi": "cffi", "bcrypt": "bcrypt", "markdown": "Markdown",
    "openpyxl": "openpyxl", "xlrd": "xlrd", "networkx": "networkx",
    "watchdog": "watchdog", "schedule": "schedule",
    "APScheduler": "apscheduler", "paho": "paho-mqtt",
    "jwt": "PyJWT", "bleach": "bleach", "feedparser": "feedparser",
    "shapely": "Shapely", "geopy": "geopy", "folium": "folium",
    "reportlab": "reportlab", "mistune": "mistune",
}


def extract_imports(content):
    content = re.sub(r"\\(\n|\r\n)", " ", content)
    content = re.sub(r"\(\s*\n\s*", "(", content)
    content = re.sub(r",\s*\n\s*", ", ", content)
    imports = set()
    for m in re.finditer(r"^\s*import\s+(.+)$", content, re.MULTILINE):
        for part in m.group(1).split(","):
            mod = part.strip().split()[0]
            if mod and not mod.startswith("."):
                imports.add(mod.split(".")[0])
    for m in re.finditer(r"^\s*from\s+(\S+)\s+import\s+", content, re.MULTILINE):
        mod = m.group(1)
        if mod and not mod.startswith("."):
            imports.add(mod.split(".")[0])
    return imports


def get_local_modules(project_dir):
    local = set()
    proj = Path(project_dir)
    if not proj.is_dir():
        return local
    for py in proj.glob("*.py"):
        name = py.stem
        if name not in ("__init__", "__main__"):
            local.add(name)
    for init in proj.rglob("__init__.py"):
        parts = init.parent.relative_to(proj).parts
        if parts:
            local.add(parts[0])
    return local


def is_ignored(rel_path, patterns):
    for p in patterns:
        if fnmatch(rel_path, p) or fnmatch(rel_path, f"*/{p}") or fnmatch(rel_path, f"{p}/*"):
            return True
    return False


def scan_imports(project_dir, ignore_patterns):
    proj = Path(project_dir)
    if not proj.is_dir():
        return {}
    local = get_local_modules(project_dir)
    result = {}
    seen = set()
    for py_file in sorted(proj.rglob("*.py")):
        rel = str(py_file.relative_to(proj))
        if is_ignored(rel, ignore_patterns):
            continue
        try:
            content = py_file.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for mod in extract_imports(content):
            if mod in seen or mod in STDLIB or mod in local:
                continue
            seen.add(mod)
            result.setdefault(mod, []).append(rel)
    return result


def map_to_packages(modules):
    return [(mod, IMPORT_MAP.get(mod, mod), files) for mod, files in sorted(modules.items())]

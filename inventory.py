import os
import hashlib
import re
import stat
from dataclasses import dataclass, field
from pathlib import Path


IGNORED_FOLDERS = frozenset({".git", ".hg", ".svn", "__pycache__", "node_modules", ".venv"})


@dataclass(frozen=True)
class Item:
    relative: Path
    length: int
    directory: bool

    @property
    def at_root(self):
        return len(self.relative.parts) == 1


@dataclass(frozen=True)
class ScanProblem:
    relative: Path
    operation: str
    reason: str


@dataclass
class Inventory:
    root: Path
    entries: list[Item] = field(default_factory=list)
    ignored_folders: list[Path] = field(default_factory=list)
    skipped_links: list[Path] = field(default_factory=list)
    skipped_special: list[Path] = field(default_factory=list)
    folders_read: int = 0
    problems: list[ScanProblem] = field(default_factory=list)

    @property
    def files(self):
        return [item for item in self.entries if not item.directory]


def path_order(relative):
    text = relative.as_posix()
    return text.casefold(), text


def describe(exc):
    if isinstance(exc, FileNotFoundError):
        return "entry disappeared"
    if isinstance(exc, PermissionError):
        return "permission denied"
    return exc.strerror or type(exc).__name__


def read_folder(folder):
    with os.scandir(folder) as items:
        return sorted(items, key=lambda item: (item.name.casefold(), item.name))


def normal_folder(path):
    # I used to check only is_symlink here. A mapped folder looked ordinary.
    return path.resolve() == path


def add_entry(result, entry, queue):
    path = Path(entry.path)
    relative = path.relative_to(result.root)
    try:
        if entry.is_symlink():
            result.skipped_links.append(relative)
            return

        details = entry.stat(follow_symlinks=False)
        if stat.S_ISDIR(details.st_mode):
            if entry.name.casefold() in IGNORED_FOLDERS:
                result.ignored_folders.append(relative)
                return
            if not normal_folder(path):
                result.skipped_links.append(relative)
                return
            result.entries.append(Item(relative, details.st_size, True))
            queue.append(path)
        elif stat.S_ISREG(details.st_mode):
            if relative == Path(".git"):
                return
            result.entries.append(Item(relative, details.st_size, False))
        else:
            result.skipped_special.append(relative)
    except OSError as exc:
        result.problems.append(ScanProblem(relative, "read details", describe(exc)))
    except RuntimeError:
        result.skipped_links.append(relative)


def collect(root):
    inventory = Inventory(root)
    pending = [root]
    while pending:
        folder = pending.pop()
        try:
            entries = read_folder(folder)
        except OSError as exc:
            if folder == root:
                raise
            inventory.problems.append(
                ScanProblem(folder.relative_to(root), "list folder", describe(exc))
            )
            continue

        inventory.folders_read += 1
        # print(folder, [item.name for item in entries])
        next_folders = []
        for entry in entries:
            add_entry(inventory, entry, next_folders)
        pending.extend(reversed(next_folders))

    inventory.entries.sort(key=lambda item: path_order(item.relative))
    inventory.problems.sort(key=lambda problem: path_order(problem.relative))
    for paths in (inventory.ignored_folders, inventory.skipped_links, inventory.skipped_special):
        paths.sort(key=path_order)
    return inventory

def detect_tests(root):
    test_folders = []
    test_files = []

    for folder, directories, files in os.walk(root):
        directories[:] = [
            d for d in directories
            if d.casefold() not in IGNORED_FOLDERS
            and normal_folder(Path(folder) / d)
        ]

        current = Path(folder)
        relative_folder = current.relative_to(root)

        for directory in directories:
            if directory.casefold() in {"tests", "test"}:
                test_folders.append(
                    (current / directory).relative_to(root).as_posix()
                )

        for file in files:
            name = file.casefold()

            if (
                name.startswith("test_") and name.endswith(".py")
                or name.endswith("_test.py")
                or name.endswith(".test.js")
                or name.endswith(".spec.js")
                or name.endswith(".test.ts")
                or name.endswith(".spec.ts")
            ):
                relative_path = (current / file).relative_to(root)
                test_files.append(relative_path.as_posix())

    return {
        "folders": sorted(set(test_folders)),
        "files": sorted(set(test_files)),
    }

def detect_dependencies(root):
    dependency_files = {
        "requirements.txt": "Python (pip)",
        "pyproject.toml": "Python (pyproject)",
        "Pipfile": "Python (Pipenv)",
        "package.json": "JavaScript/Node.js",
        "package-lock.json": "Node.js (npm)",
        "yarn.lock": "Node.js (Yarn)",
        "pnpm-lock.yaml": "Node.js (pnpm)",
        "Cargo.toml": "Rust (Cargo)",
        "go.mod": "Go",
        "pom.xml": "Java (Maven)",
        "build.gradle": "Java (Gradle)",
        "Gemfile": "Ruby (Bundler)",
        "composer.json": "PHP (Composer)",
    }

    found = []

    for folder, directories, files in os.walk(root):
        directories[:] = [
            d for d in directories
            if d.casefold() not in IGNORED_FOLDERS
            and normal_folder(Path(folder) / d)
        ]

        for file in files:
            path = Path(folder) / file
            if path.is_symlink():
                continue
            if file in dependency_files:
                relative_path = (
                    Path(folder).relative_to(root) / file
                ).as_posix()

                found.append({
                    "file": relative_path,
                    "technology": dependency_files[file],
                })

    return sorted(found, key=lambda item: item["file"].casefold())

def detect_security_risks(root):
    findings = []

    secret_patterns = {
        "Possible API key": r"(?i)(api_key|apikey)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{8,}",
        "Possible password": r"(?i)(password|passwd)\s*[:=]\s*['\"]?.{8,}",
        "Possible secret or token": r"(?i)(secret|access_token|auth_token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{8,}",
        "Private key marker": r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----",
    }

    example_names = {
        ".env.example",
        ".env.sample",
        ".env.template",
    }

    for folder, directories, files in os.walk(root):
        directories[:] = [
            d for d in directories
            if d.casefold() not in IGNORED_FOLDERS
            and normal_folder(Path(folder) / d)
        ]

        for file in files:
            path = Path(folder) / file
            if path.is_symlink():
                continue
            relative_path = path.relative_to(root).as_posix()

            # Check sensitive environment filenames.
            if file.casefold().startswith(".env") and file.casefold() not in example_names:
                findings.append({
                    "file": relative_path,
                    "risk": "Sensitive environment file",
                })

            try:
                if path.stat().st_size > 1024 * 1024:
                    continue

                content = path.read_bytes()

                # Skip binary files.
                if b"\0" in content:
                    continue

                text_content = content.decode("utf-8", errors="ignore")

                for risk, pattern in secret_patterns.items():
                    if re.search(pattern, text_content):
                        findings.append({
                            "file": relative_path,
                            "risk": risk,
                        })

            except OSError:
                continue

    return sorted(
        findings,
        key=lambda item: (item["file"].casefold(), item["risk"])
    )


def detect_duplicates(root):
    file_groups = {}

    for folder, directories, files in os.walk(root):
        directories[:] = [
            d for d in directories
            if d.casefold() not in IGNORED_FOLDERS
            and normal_folder(Path(folder) / d)
        ]

        for file in files:
            path = Path(folder) / file
            if path.is_symlink():
                continue

            try:
                if path.stat().st_size == 0:
                    continue

                file_hash = hashlib.sha256()

                with path.open("rb") as current_file:
                    for chunk in iter(
                        lambda: current_file.read(65536), b""
                    ):
                        file_hash.update(chunk)

                relative_path = path.relative_to(root).as_posix()

                file_groups.setdefault(
                    file_hash.hexdigest(), []
                ).append(relative_path)

            except OSError:
                continue

    duplicates = [
        sorted(paths)
        for paths in file_groups.values()
        if len(paths) > 1
    ]

    return sorted(
        duplicates,
        key=lambda group: group[0].casefold()
    )

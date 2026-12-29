"""Stable KeyGolas releases and verified Windows packages."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import tempfile
from urllib.request import Request, urlopen
import zipfile

from . import __version__

REPOSITORY = "https://github.com/jossmair/KeyGolas"
RELEASES = REPOSITORY + "/releases"
LATEST = "https://api.github.com/repos/jossmair/KeyGolas/releases/latest"
MAX_DOWNLOAD = 300 * 1024**2
MAX_EXTRACTED = 800 * 1024**2


@dataclass(frozen=True)
class Release:
    version: str
    name: str
    url: str
    size: int
    sha256: str


def request(url):
    return urlopen(Request(url, headers={"User-Agent": f"KeyGolas/{__version__}"}), timeout=12)


def version_tuple(version):
    if not re.fullmatch(r"[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}", version):
        raise ValueError("Format de version inattendu.")
    return tuple(map(int, version.split(".")))


def select_release(data, installed, current=__version__):
    tag = data["tag_name"]
    version = tag.removeprefix("v")
    if data["draft"] or data["prerelease"] or version_tuple(version) <= version_tuple(current):
        return None
    suffix = "Setup.exe" if installed else "portable-windows-x64.zip"
    name = f"KeyGolas-{version}-{suffix}"
    url = f"{RELEASES}/download/{tag}/{name}"
    for asset in data["assets"]:
        if asset["name"] != name or asset["browser_download_url"] != url:
            continue
        digest = asset.get("digest") or ""
        if re.fullmatch(r"sha256:[0-9a-f]{64}", digest) and 0 < asset["size"] <= MAX_DOWNLOAD:
            return Release(version, name, url, asset["size"], digest[7:])
    raise ValueError("Le fichier de mise à jour ou son empreinte SHA-256 est indisponible.")


def check(installed):
    with request(LATEST) as response:
        payload = response.read(1024**2 + 1)
    if len(payload) > 1024**2:
        raise ValueError("Réponse GitHub trop volumineuse.")
    return select_release(json.loads(payload), installed)


def prepare(release, installed, current_dir, progress, cancelled):
    with tempfile.TemporaryDirectory(prefix="KeyGolas-update-") as directory:
        archive = Path(directory) / release.name
        digest = hashlib.sha256()
        received = 0
        with request(release.url) as response, archive.open("xb") as file:
            while chunk := response.read(256 * 1024):
                if cancelled.is_set():
                    raise InterruptedError()
                received += len(chunk)
                if received > release.size:
                    raise ValueError("La taille du téléchargement est incorrecte.")
                digest.update(chunk)
                file.write(chunk)
                progress(received * 100 // release.size)
        if received != release.size or digest.hexdigest() != release.sha256:
            raise ValueError("Le téléchargement ne correspond pas à l’empreinte officielle.")
        if installed:
            with tempfile.TemporaryDirectory(prefix="KeyGolas-setup-stage-", dir=current_dir.parent) as stage:
                target = Path(stage) / release.name
                shutil.copyfile(archive, target)
                ready = current_dir.parent / release.name
                target.replace(ready)
                return ready
        return stage_portable(archive, release.version, current_dir.parent, cancelled)


def stage_portable(archive, version, parent, cancelled):
    folder = f"KeyGolas-{version}"
    destination = parent / folder
    if destination.exists():
        raise FileExistsError(f"Le dossier {destination} existe déjà. Déplacez-le avant de réessayer.")
    with zipfile.ZipFile(archive) as package, tempfile.TemporaryDirectory(
        prefix=".KeyGolas-update-", dir=parent
    ) as stage:
        entries = package.infolist()
        if len(entries) > 10000 or sum(item.file_size for item in entries) > MAX_EXTRACTED:
            raise ValueError("Le contenu de l’archive est trop volumineux.")
        visited = set()
        for item in entries:
            if cancelled.is_set():
                raise InterruptedError()
            parts = item.filename.rstrip("/").split("/")
            if parts[0] != folder or any(
                not part or part in (".", "..") or part.endswith((".", " "))
                or re.search(r'[\\:<>"|?*\x00-\x1f]', part) or PurePosixPath(part).name != part
                or re.fullmatch(r"(CON|PRN|AUX|NUL|COM[0-9¹²³]|LPT[0-9¹²³])", part.split(".")[0], re.I)
                for part in parts
            ) or stat.S_ISLNK(item.external_attr >> 16):
                raise ValueError("L’archive contient un chemin non valide.")
            path = Path(stage).joinpath(*parts)
            key = tuple(part.casefold() for part in parts)
            if key in visited:
                raise ValueError("L’archive contient un chemin en double.")
            visited.add(key)
            if item.is_dir():
                path.mkdir(parents=True, exist_ok=True)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                with package.open(item) as source, path.open("xb") as output:
                    while chunk := source.read(256 * 1024):
                        if cancelled.is_set():
                            raise InterruptedError()
                        output.write(chunk)
        prepared = Path(stage) / folder
        if not (prepared / "KeyGolas.exe").is_file() or not (prepared / "_internal").is_dir():
            raise ValueError("L’archive portable est incomplète.")
        prepared.rename(destination)
    return destination / "KeyGolas.exe"


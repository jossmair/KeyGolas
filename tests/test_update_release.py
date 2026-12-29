from pathlib import Path
from threading import Event
import zipfile
import pytest
from fortinatus.update_release import select_release, stage_portable


def release_data(tag="v1.3.20", installed=False):
    suffix = "Setup.exe" if installed else "portable-windows-x64.zip"
    name = f"KeyGolas-{tag[1:]}-{suffix}"
    return {"tag_name": tag, "prerelease": False, "draft": False,
            "assets": [{"name": name, "size": 20, "digest": "sha256:" + "a" * 64,
                        "browser_download_url": f"https://github.com/jossmair/KeyGolas/releases/download/{tag}/{name}"}]}


@pytest.mark.parametrize("installed", [False, True])
def test_select_release(installed):
    release = select_release(release_data(installed=installed), installed)
    assert release.version == "1.3.20"
    assert release.sha256 == "a" * 64
    assert select_release(release_data(tag="v1.3.19", installed=installed), installed) is None


def test_reject_unverified_release():
    data = release_data()
    data["assets"][0]["digest"] = None
    with pytest.raises(ValueError):
        select_release(data, False)


def make_zip(path, unsafe=False):
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("KeyGolas-1.3.20/KeyGolas.exe", b"fixture")
        archive.writestr("KeyGolas-1.3.20/_internal/file.txt", b"fixture")
        if unsafe:
            archive.writestr("KeyGolas-1.3.20/../unwanted.txt", b"bad")


def test_portable_prepares_sibling_without_overwriting(tmp_path):
    archive = tmp_path / "package.zip"
    make_zip(archive)
    prior = tmp_path / "KeyGolas-1.3.19"
    prior.mkdir()
    (prior / "keep.txt").write_text("preferences untouched")
    exe = stage_portable(archive, "1.3.20", tmp_path, Event())
    assert exe.read_bytes() == b"fixture"
    assert (prior / "keep.txt").read_text() == "preferences untouched"
    with pytest.raises(FileExistsError):
        stage_portable(archive, "1.3.20", tmp_path, Event())


def test_portable_rejects_traversal(tmp_path):
    archive = tmp_path / "package.zip"
    make_zip(archive, unsafe=True)
    with pytest.raises(ValueError):
        stage_portable(archive, "1.3.20", tmp_path, Event())
    assert not (tmp_path / "KeyGolas-1.3.20").exists()
    assert not (tmp_path / "unwanted.txt").exists()

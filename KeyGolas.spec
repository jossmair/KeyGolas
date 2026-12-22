import os
from pathlib import Path
from fortinatus import __version__

# Keep unrelated native runtimes from developer tools out of the distribution.
os.environ['PATH'] = os.pathsep.join([
    str(Path(os.environ.get('SystemRoot', 'C:/Windows')) / 'System32'),
    os.environ.get('SystemRoot', 'C:/Windows'),
])

a = Analysis(['run_claviernator.py'], pathex=['.'], binaries=[],
             datas=[('assets/backgrounds/'+n+'.png','assets/backgrounds')
                    for n in ('sanctuary','glyphs','gold','leaf','orb','floating-orb','devices-tree','keyboard-header','vellum')], hiddenimports=[],
             excludes=['PySide6.QtWebEngineCore', 'PySide6.QtWebEngineWidgets', 'PySide6.QtTest',
                       'PySide6.QtPdf', 'PySide6.QtPdfWidgets', 'matplotlib', 'numpy', 'torch',
                       'tensorflow', 'tkinter', 'PIL', 'pytest', 'IPython', 'pyreadline3'],
             noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='KeyGolas', debug=False,
          bootloader_ignore_signals=False, strip=False, upx=False, console=False,
          icon='assets/backgrounds/KeyGolas.ico', version='assets/version_info.txt')
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name=f'KeyGolas-{__version__}')


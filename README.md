# KeyGolas

Clavier virtuel AZERTY et adaptation des commandes pour Windows. KeyGolas permet de réaffecter des touches, de composer des raccourcis et de remplacer des actions de souris.

## Télécharger

- [Installateur Windows](https://github.com/jossmair/KeyGolas/releases/latest)
- [ZIP portable](https://github.com/jossmair/KeyGolas/releases/latest). Extraire le ZIP puis ouvrir **Lancer KeyGolas portable.cmd** pour conserver les réglages dans le dossier `data`.

Le clavier virtuel se redimensionne depuis ses quatre coins. L’orbe se déplace verticalement par glisser-déposer. F12 met les adaptations en pause.

## Compiler sous Windows

Avec Python 3.11 ou supérieur, exécuter `python -m pip install -e ".[dev]"` puis `python -m PyInstaller --noconfirm KeyGolas.spec`. Pour compiler l’installateur, ouvrir `installer/KeyGolas.iss` avec Inno Setup 6 ou supérieur.

Le code hérité de Fortinatus est distribué sous licence MIT. La version compilée inclut PySide6 et Qt.

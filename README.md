# KeyGolas

Adaptez votre clavier et votre souris sous Windows : remappez des touches, utilisez un clavier virtuel AZERTY et faites défiler sans molette.

[Télécharger KeyGolas 1.3.18 : installateur et version portable](https://github.com/jossmair/KeyGolas/releases/tag/v1.3.18) · [Voir La Salle des Boss](https://jossmair.github.io/salle-des-boss/logiciels/keygolas/)

## KeyGolas en images

Captures réelles de la version 1.3.11 avec des réglages de démonstration. Sélectionnez une image pour l’ouvrir en grand.

### Un clavier adapté à votre usage

Retrouvez vos raccourcis et les commandes de souris dans un même profil.

[![Un clavier adapté à votre usage](docs/captures/keygolas-1.3.11-profil-bureautique.webp)](docs/captures/keygolas-1.3.11-profil-bureautique.webp)

### Écrire avec le clavier à l’écran

Saisissez des accents et des symboles avant d’insérer le texte dans votre document.

[![Écrire avec le clavier à l’écran](docs/captures/keygolas-1.3.11-accents-et-symboles.webp)](docs/captures/keygolas-1.3.11-accents-et-symboles.webp)

### Faire défiler sans molette

Dans cet exemple, F10 fait défiler la page vers le bas d’un cran.

[![Faire défiler sans molette](docs/captures/keygolas-1.3.11-defiler-sans-molette.webp)](docs/captures/keygolas-1.3.11-defiler-sans-molette.webp)

### Glisser-déposer avec une touche

Gardez F8 enfoncée pour maintenir le clic gauche, puis relâchez pour déposer.

[![Glisser-déposer avec une touche](docs/captures/keygolas-1.3.11-maintenir-un-clic.webp)](docs/captures/keygolas-1.3.11-maintenir-un-clic.webp)

### Enchaîner des raccourcis

Un seul appui sur F9 lance plusieurs actions dans l’ordre choisi.

[![Enchaîner des raccourcis](docs/captures/keygolas-1.3.11-enchainement.webp)](docs/captures/keygolas-1.3.11-enchainement.webp)

### Changer de profil selon l’activité

Conservez des réglages différents pour écrire, lire ou présenter.

[![Changer de profil selon l’activité](docs/captures/keygolas-1.3.11-claviers-enregistres.webp)](docs/captures/keygolas-1.3.11-claviers-enregistres.webp)

## Guide d’utilisation

Les adaptations sont actives à chaque lancement. Les touches, actions et options enregistrées sont conservées. L’interrupteur **Actif**, en haut, permet de mettre les adaptations en pause sans les effacer.

- **Ajouter une touche** : choisir une touche, puis son action. Par exemple : clic gauche maintenu, double-clic, Ctrl + C ou un texte.
- **Ctrl + V** : le collage reste prioritaire lorsque Ctrl gauche ou droit sert au clic souris. Le clic est relâché et Ctrl agit comme modificateur jusqu’à son relâchement ; les adaptations du clavier sont conservées.
- **Clic gauche** et **Clic droit** : comme une vraie souris, le bouton reste enfoncé tant que la touche est appuyée, pour cliquer ou glisser.
- **Clic gauche maintenu** : garder la touche appuyée pour glisser, puis la relâcher pour déposer.
- **Clic droit maintenu** : même fonctionnement avec le bouton droit.
- **Poubelle**, à droite d’une ligne : supprimer cette ligne. Les autres touches et profils sont conservés. Une sauvegarde est créée avant la suppression.
- **Suite de touches** : enchaîner plusieurs touches ou raccourcis avec un seul appui. Ajouter les étapes dans l’ordre, puis enregistrer. Par exemple : Ctrl + A → Tabulation → Entrée. F12 interrompt la suite.
- **Inverser chiffres et caractères** : taper directement les chiffres de la rangée supérieure. Utiliser Maj pour les symboles AZERTY.
- **Flèches de défilement** : cliquer dans la zone à faire défiler, puis rester sur l’une des flèches en croissant autour de l’orbe. Leur zone de survol mesure 54 × 28 pixels logiques pour faciliter le maintien du pointeur. Le défilement suit la dernière zone cliquée ; survoler une autre zone ne change pas la cible. Quitter la flèche arrête le défilement. Décocher l’option sur l’accueil pour masquer les flèches ; ce choix est mémorisé. La pause arrête aussi le défilement.
- **Clavier virtuel** : afficher ou masquer l’orbe turquoise, au-dessus de celle de Transcrinator.
- **Options → Au démarrage → Démarrer avec Windows** : lancer KeyGolas à l’ouverture de la session.
- **Actif / En pause** : désactiver l’interrupteur pour retrouver le clavier d’origine ; le réactiver pour reprendre les adaptations.
- **Tout réinitialiser** : retrouver tous les réglages d’origine, après confirmation.

Le bouton **Mettre en pause · F12** arrête immédiatement les adaptations et libère les touches et clics maintenus. **F12** fait la même chose depuis le clavier physique. Le bouton affiche **En pause** une fois les adaptations arrêtées.

**Options** regroupe les aides de frappe, la vitesse de la souris et les sauvegardes. **Sauvegarder mes réglages** crée un fichier ; **Charger une sauvegarde** ajoute les claviers sauvegardés et sélectionne celui qui était utilisé, en conservant les claviers déjà présents.

**Claviers enregistrés** permet de garder plusieurs réglages, de les copier ou de changer leur nom. **Dépannage → Relancer les commandes souris** redémarre le service sans changer les affectations. Les remises à zéro sont regroupées dans cette fenêtre.

La fenêtre principale mesure **680 × 550 pixels**, comme Transcrinator, et peut être réduite à 600 × 480. Les fenêtres de réglage ont le même en-tête turquoise ; Échap les ferme.

## Clavier virtuel

L'orbe, les deux flèches et le clavier virtuel restent au-dessus des applications ouvertes sans leur retirer le focus. Les contrôles masqués restent masqués ; les menus et les interfaces de sécurité Windows conservent leur priorité.

**Clic droit sur l’orbe** : retrouver le même menu que près de l’horloge, avec Ouvrir KeyGolas, Mettre en pause / Activer et Quitter KeyGolas.

**Effacer**, en bas du clavier, supprime le caractère avant le curseur dans le champ choisi. Le bouton reste disponible sur toutes les pages et fonctionne même sans texte préparé. Il conserve le texte préparé dans le clavier. **Vider**, en haut, efface ce texte préparé.

**Un champ est caché derrière le clavier ?** Cliquer sur **Choisir où écrire** : le clavier disparaît. Cliquer dans le champ souhaité, ou faire glisser pour sélectionner du texte. Après le relâchement de la souris, le clavier revient automatiquement avec le texte préparé intact. Cliquer ensuite sur **Insérer**. L’orbe permet aussi de revenir au clavier sans choisir un nouveau champ.

1. Cliquer dans votre document et placer le curseur, ou sélectionner le texte à remplacer.
2. Cliquer sur l’orbe turquoise en bas à droite.
3. Préparer le texte avec les touches, les accents, les signes ou les emojis.
4. Cliquer **Insérer** : le texte est collé dans le dernier champ sélectionné.

Le clavier et l’orbe ne prennent pas le focus du document. Vous pouvez sélectionner un autre champ ou une autre application après l’ouverture du clavier, même avec un texte déjà préparé : **Insérer** suit ce nouveau choix, sans rouvrir le clavier. Le texte remplace la sélection du champ choisi. Le presse-papiers est restauré après le collage ; une nouvelle copie effectuée entre-temps est conservée. Si la cible est fermée ou si Windows refuse l’insertion, le brouillon reste dans le clavier.

- **Clavier** : lettres AZERTY, chiffres directs, Maj, Verr. Maj et AltGr. Entrée et Tab ajoutent un saut de ligne ou une tabulation au texte préparé.
- **Caractères** : accents, symboles et emojis en un clic ; **Unicode** permet d’ajouter un caractère par son code, par exemple 20AC pour € ou 1F600 pour 😀.
- **Touches** : navigation, fonctions F1 à F24, pavé numérique, volume et lecture. Ces touches agissent directement dans le document.
- **Ctrl, Alt ou Win puis une touche** : exécuter le raccourci directement dans le document. Les modificateurs se relâchent après la combinaison.
- **F12** garde son rôle de pause des adaptations, y compris sur le clavier virtuel.

Faites glisser la barre **⠿ Clavier** pour déplacer le clavier, y compris sur un autre écran. Les onglets sont à gauche et les actions à droite pour réduire la hauteur. Son format est limité à **900 × 320 pixels logiques** et se réajuste au moniteur pour conserver des rangées rapprochées. Son fond légèrement transparent laisse voir le document, tandis que les touches restent opaques et lisibles. Le document garde le focus et sa sélection. La position choisie sur chaque écran est retrouvée à la réouverture pendant la session.

Le bouton × masque le clavier en conservant le texte préparé. L’option **Clavier virtuel** est mémorisée. L’orbe mesure **36 × 36 pixels**, comme celle de Transcrinator, et suit le pointeur d’un écran à l’autre, y compris lorsque les écrans ont des échelles différentes. Son cœur s’anime en turquoise, sans anneaux autour. Elle se place au-dessus de l’orbe de Transcrinator lorsqu’elle est détectée sur cet écran. Le démarrage Windows est réglé séparément dans **Options → Au démarrage**.

La croix masque la fenêtre près de l’horloge. Le menu de l’icône permet de la rouvrir ou de quitter KeyGolas.

Le logo clavier, l’icône d’ajout, les images d’animation de l’orbe et les fonds turquoise sont inclus dans l’application. Les touches sont dessinées d’un seul tenant pour éviter les traits de raccord. Les images et leurs prompts sont documentés dans `assets/ICONES.md`, `assets/keyboard/README.md` et `assets/backgrounds/README.md`.

Les réglages sont enregistrés automatiquement dans `%APPDATA%/Fortinatus/settings.json`. Les remises à zéro et le chargement d’une sauvegarde créent une copie dans le sous-dossier `sauvegardes`. **Options → Charger une sauvegarde** permet de récupérer les touches enregistrées. L’ouverture masquée et le démarrage Windows conservent leurs réglages actuels.

Pour conserver le fonctionnement habituel d’une touche malgré l’inversion des chiffres et caractères ou les aides de frappe, choisir l’action **Fonction normale** dans sa fenêtre de modification.

## Développement

Python 3.11 ou plus récent et PySide6-Essentials. Installer avec `python -m pip install -e ".[dev]"`, puis lancer `python run_claviernator.py`.

```powershell
python -m pytest -q
python scripts/ui_snapshot.py
python scripts/keyboard_snapshot.py
python scripts/virtual_keyboard_regression.py --hooks
python scripts/windows_integration.py
python -m PyInstaller --noconfirm KeyGolas.spec
python scripts/frozen_keyboard_regression.py
python scripts/hover_scroll_regression.py
python scripts/ui_release_regression.py
python scripts/click_regression.py --frozen dist/KeyGolas-1.3.10/KeyGolas.exe
python scripts/single_instance_regression.py --frozen dist/KeyGolas-1.3.10/KeyGolas.exe
python scripts/package_release.py
```

Les essais natifs utilisent leurs propres réglages et leurs propres fenêtres. `--no-hooks` ouvre l’interface sans intercepter le clavier ; `--config-dir CHEMIN` isole les réglages ; `--smoke-test` vérifie le lancement puis se ferme, avec les adaptations en pause.

Les écrans sécurisés Windows, Ctrl + Alt + Suppr et certaines touches Fn ne sont pas remappables. Les applications administrateur peuvent bloquer les entrées venant d’un programme sans les mêmes droits. Les tests et leurs limites sont décrits dans `docs/VALIDATION.md` ; les licences sont dans `docs/licenses`.


### Ctrl et clic souris

Si Ctrl gauche ou droit est affecté à un clic de souris, un appui court isolé clique au relâchement. Un appui isolé maintenu 250 ms presse le bouton et permet de glisser-déposer jusqu’au relâchement. Ctrl+C, Ctrl+V, Ctrl+Z et les autres combinaisons restent natives : si la combinaison commence dans ce délai, aucun clic ne se produit ; au-delà, le bouton déjà pressé est relâché avant le raccourci. Le démarrage de la version Microsoft Store utilise la tâche Windows native, désactivée tant que vous ne l’activez pas.

### Avec Voxcalibur

Lorsque Voxcalibur est en cours d’exécution, KeyGolas réserve temporairement Maj gauche à la dictée et laisse ses insertions de texte passer. Les affectations du profil sont conservées et reprennent lorsque Voxcalibur est arrêté. Les combinaisons physiques restent visibles au moteur de dictée pour éviter un déclenchement parasite lorsqu’une autre touche est remappée.

### Une lettre ou un chiffre par appui prolongé

Cette aide de frappe bloque uniquement les répétitions des lettres A–Z et des chiffres de la rangée numérique ou du pavé numérique. Les flèches, Retour arrière, Suppr, Espace, Tabulation et les autres commandes conservent leur répétition habituelle, y compris les défilements remappés.

### Écrire une adresse mail

L'onglet **Mail** du clavier virtuel contient quinze terminaisons de messagerie accessibles en un clic.
Il respecte les modes brouillon et saisie directe. Dans **Options → Domaines mail personnalisés**,
vous pouvez ajouter jusqu'à cinq domaines locaux qui ne sont pas inclus dans le logiciel ni transmis.
Le retour arrière du clavier virtuel est également répétable pendant un appui maintenu.

![Onglet Mail de KeyGolas 1.3.17](docs/captures/keygolas-1.3.17-mail.webp)

## Mises à jour

Dans **Options**, choisissez **Vérifier les mises à jour…**. La vérification automatique, désactivable au même endroit, consulte les versions stables sur GitHub au démarrage au plus une fois par jour après une vérification réussie. Chaque téléchargement nécessite votre accord et son empreinte SHA-256 est contrôlée avant utilisation.

- **Installateur Windows** — KeyGolas lance l’installateur vérifié dans le dossier actuel après avoir libéré les touches et fermé l’application.
- **Édition portable** — KeyGolas prépare la nouvelle version dans un dossier voisin et peut l’ouvrir immédiatement. L’ancien dossier reste accessible. Si nécessaire, repointez manuellement vos raccourcis externes vers le nouveau dossier.
- **Microsoft Store** — la commande ouvre les mises à jour du Store.

Vos profils restent dans leur dossier de réglages habituel.

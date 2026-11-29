# Projet : Open Gate (3:2 plein capteur) en vidéo sur Sony a6000 — patch en RAM uniquement

## Contexte

Je veux tenter de faire filmer mon Sony a6000 (ILCE-6000) en « Open Gate », c'est-à-dire en lisant
le capteur en 3:2 au lieu du 16:9, **uniquement en modifiant la RAM de l'appareil pendant qu'il tourne**,
sur le modèle de ce qui a été fait sur l'a6700 (https://github.com/Mehanna98/sony-a6700-open-gate).
Tout doit disparaître à l'extinction ou au retrait de la batterie.

Ce projet est de la recherche : il est possible qu'il n'aboutisse pas. Je préfère un projet qui échoue
proprement à un appareil endommagé.

## ⚠️ RÈGLES DE SÉCURITÉ — PRIORITÉ ABSOLUE

Je ne veux en aucun cas briquer mon appareil. Ces règles passent avant tout objectif du projet.
Si une étape ne peut pas être faite en les respectant, on ne la fait pas et tu me le dis.

### Interdictions absolues (jamais, même si je semble le demander plus tard sans lever explicitement ces règles)

1. **Ne jamais flasher l'appareil.** Aucune mise à jour de firmware, officielle ou modifiée. (J'ai déjà
   installé moi-même la 3.21 avec l'outil officiel Sony : il n'y a plus rien à installer.)
   Ne jamais lancer `pmca-console` (ou PMCA-RE Reloaded) avec une commande qui écrit un firmware
   ou un paquet de mise à jour. Ne jamais suivre la méthode d'installation du projet
   nicolvus/a6000-fw-decomp (il flashe — une de ses versions a rendu l'appareil non démarrable).
2. **Ne jamais écrire dans la mémoire flash / NAND** : aucune écriture sur `/dev/nflash*`, `/dev/mtd*`,
   `/dev/mmcblk*` ou partition équivalente. Pas de `dd of=` vers un périphérique, pas de
   `flash_erase`, `nandwrite`, `mtd_debug write`, `mkfs`, `fdisk`, etc.
3. **Ne jamais modifier les fichiers système persistants** de l'appareil (partitions système, `/etc`,
   scripts de démarrage, bibliothèques, binaires). Ne jamais faire `mount -o remount,rw` sur une
   partition système.
4. **Ne jamais écrire dans le fichier de réglages (Backup.bin / NVRAM)** sauf l'activation de
   telnet/adb via l'interface d'OpenMemories : Tweak, et seulement après sauvegarde.
5. **Pas de balayage massif de `/dev/mem`** (lecture ou écriture en boucle sur de grandes plages) :
   d'autres projets rapportent que cela peut faire redémarrer l'appareil. Lire uniquement des adresses
   ciblées et justifiées.
6. **Rien qui s'exécute automatiquement au démarrage** de l'appareil.
7. **Ne jamais toucher au démarrage de l'appareil** : pas de modification du programme de démarrage,
   pas d'EmuNAND, pas de démarrage d'un firmware depuis la carte SD. Ces méthodes n'ont été testées
   sur aucun vrai appareil, et jamais sur l'a6000.
8. **Pas de chargement de module noyau (`insmod`)** sans mon accord explicite et une explication du risque.
9. **Le mode de mise à jour de PMCA-RE (`updatershell`)** : uniquement pour des lectures, avec mon accord
   avant chaque utilisation, jamais avec une commande qui écrit quoi que ce soit.

### Règles pour toute action sur l'appareil

- **Lecture d'abord.** Les phases 1 à 3 ne font que lire. Aucune écriture en RAM avant la phase 4.
- **Avant chaque commande exécutée sur l'appareil**, indique : ce qu'elle fait, si elle lit ou écrit,
  où elle écrit (RAM / fichier / flash), et le niveau de risque. **Attends mon accord** pour toute
  commande qui écrit quoi que ce soit, même en RAM.
- **Toute écriture en RAM** doit :
  1. vérifier d'abord que la cible correspond exactement à l'attendu (version firmware 3.21 + octets
     d'origine / hash), sinon abandonner sans rien écrire ;
  2. sauvegarder les octets d'origine ;
  3. écrire, relire pour vérifier, et restaurer automatiquement si la relecture ne correspond pas ;
  4. être la plus petite possible.
- **Retour à la normale garanti** : à tout moment, éteindre l'appareil et retirer la batterie doit
  suffire à revenir à l'état d'origine. Si une modification ne respecte pas cela, on ne la fait pas.
- **Tester sur PC d'abord** (émulateur / analyse statique) chaque fois que c'est possible.
- En cas de doute sur le risque d'une action : **ne pas la faire et me demander.**
- Ne pas redistribuer le firmware Sony ni mes copies de mémoire (ne pas les pousser sur GitHub).

## Matériel et connexion

- Sony a6000, **firmware 3.21** (mis à jour par moi avec l'outil officiel Sony). Toute action ou
  patch doit d'abord vérifier que l'appareil est bien en 3.21 et refuser de continuer sinon.
- Le fichier de mise à jour officiel 3.21 (téléchargeable chez Sony) peut être déballé sur PC avec
  fwtool.py pour l'analyse. **Il ne doit jamais être réinstallé ni envoyé à l'appareil.**
- Copie de référence : une copie **en lecture seule** de la mémoire de mon appareil, enregistrée sur la
  carte SD ou envoyée au PC (jamais écrite dans la mémoire interne), à comparer au fichier officiel.
  **Le nom du périphérique à lire (ex. `/dev/nflasha`) n'est pas confirmé** : le vérifier d'abord avec
  `cat /proc/partitions` et `cat /proc/mtd`, puis me demander mon accord avant la lecture.
- Je peux brancher l'appareil **en USB au PC**.
- Je peux aussi passer **par mon téléphone** : l'appareil et le PC connectés au même réseau Wi-Fi
  (par exemple le partage de connexion du téléphone), puis **telnet en Wi-Fi** vers l'appareil
  (OpenMemories : Tweak peut lancer un serveur telnet). Propose la connexion la plus simple et la plus
  sûre selon l'étape. (Brancher le téléphone en USB au PC ne permet pas de parler à l'appareil.)
- Pour les tests longs : désactiver la mise en veille, utiliser une batterie bien chargée ou une
  alimentation externe.

## Ressources existantes

- **Sony-PMCA-RE** (https://github.com/ma1co/Sony-PMCA-RE) : installation d'apps, dump du firmware.
  Utiliser uniquement pour installer Tweak et pour des lectures (voir règle 9 pour `updatershell`).
- **OpenMemories : Tweak** (https://github.com/ma1co/OpenMemories-Tweak) : active telnet et adb.
- **fwtool.py** (https://github.com/ma1co/fwtool.py) : déballe le fichier de mise à jour officiel.
- **CliffVale/sony-a6000-firmware-research** (https://github.com/CliffVale/sony-a6000-firmware-research/) :
  déballage du firmware 3.21 (crypteur CXD90014), copie NAND en lecture seule vérifiée, couches du système.
- **nicolvus/a6000-fw-decomp** (https://github.com/nicolvus/a6000-fw-decomp) : analyse Ghidra du
  firmware 3.21, capteur **IMX210**, lecture ligne par ligne (~61 ms), essai de patch RAM sur le BIONZ.
  **Réutiliser ses analyses, jamais sa méthode d'installation (flash).**
- **OpenMemories-Framework** (https://github.com/ma1co/OpenMemories-Framework) : pour emballer plus tard
  le patch dans une app lancée depuis l'appareil.
- **Modèles de méthode** (autres appareils, code NON réutilisable tel quel, à ne jamais appliquer à
  l'a6000) :
  - https://github.com/Mehanna98/sony-a6700-open-gate (Open Gate en RAM, vérifications par hash,
    restauration automatique)
  - https://github.com/ivica00/bionz-x-research (mods RAM + émulateurs, a6100/a6400/ZV-E10, puce
    CXD90045 ≠ CXD90014 de l'a6000)
  - https://github.com/ivica00/bionz-x-research/pull/147 : mods Open Gate en 3 niveaux pour a6400
    (RAM uniquement) et prototype EmuNAND. **Tout a été vérifié seulement en émulateur, rien sur un
    vrai appareil.** À utiliser comme **carte des composants à chercher** dans le firmware de l'a6000 :
    tables de modes de lecture du capteur, `ExlHelper` (aide au recadrage), `buf_sel` (tampons), `DMM`
    (mémoire), `VPI` (traitement d'image), `DVENC` et `libmpr.so` / `EncOpen` (encodeur). L'EmuNAND
    reste interdit (règle 7).
  - https://github.com/leogenot/sony-a7iv-feature-research (Open Gate comme cible de recherche ;
    l'encodeur y est limité à 4096 × 2160)

## Plan de travail

### Phase 1 — Analyse hors appareil (aucun risque)
- Déballer le fichier officiel 3.21 avec fwtool.py (**sans jamais l'installer**).
- Identifier : noyau Linux, processus principaux, pilotes capteur / ISP / encodeur, tables de modes
  vidéo (résolution, zone lue, cadence), limites de l'encodeur (AVCHD / XAVC S 1080p), en s'aidant
  des analyses de nicolvus/CliffVale et de la liste de composants de la PR #147.
- Rechercher dans le firmware les paramètres de lecture de l'IMX210 en mode vidéo vs photo.
- Livrable : un document de notes (adresses, fonctions, hypothèses marquées VÉRIFIÉ / HYPOTHÈSE).

### Phase 2 — Accès à l'appareil (risque très faible)
- Sauvegarde complète des réglages avant toute chose.
- Installer OpenMemories : Tweak avec Sony-PMCA-RE, activer telnet.
- Commandes de lecture seule : `uname -a`, `cat /proc/cpuinfo`, `cat /proc/meminfo`, `ps`,
  `ls /dev`, `cat /proc/partitions`, `cat /proc/mtd`, `cat /proc/iomem`, `cat /proc/<pid>/maps`
  pour les processus caméra.

### Phase 3 — Observation en lecture seule (risque faible)
- Copie **en lecture seule** de la mémoire de mon appareil (voir « Matériel et connexion »), puis
  comparaison avec le fichier officiel 3.21. C'est la référence pour toutes les adresses des patchs.
- Lire, à des adresses précises issues de la phase 1, les structures de mode vidéo et les registres
  capteur, en mode photo puis en mode vidéo, pour les comparer.

### Phase 4 — Premiers patchs RAM (risque contrôlé, accord explicite à chaque fois)
- Commencer par un patch inoffensif et visible (ex. une valeur d'affichage) pour valider la chaîne
  vérification → sauvegarde → écriture → relecture → restauration.
- Puis, pas à pas : zone de lecture du capteur, tampons, traitement d'image, en-têtes du fichier vidéo.
- Cible réaliste : 3:2 à environ 1620 × 1080 (l'encodeur ne gère probablement que le 1080p). Sur
  l'a6400, un mode « Full-FOV 2K » atteint 1996 × 1332, mais sur une autre puce et sans test réel :
  ce n'est pas garanti sur l'a6000.

### Phase 5 — Confort d'utilisation
- Script PC (USB ou Wi-Fi) qui applique le patch après chaque allumage.
- Ensuite, éventuellement, une app OpenMemories lancée depuis le menu de l'appareil. Elle lancerait un
  petit programme qui écrit en mémoire (`ptrace` ou `/proc/<pid>/mem`, selon ce que le noyau autorise
  : à tester). Le patch devra peut-être se réappliquer au démarrage du mode vidéo, car l'appareil peut
  réinitialiser des réglages du capteur.
- Toujours volatile, jamais au démarrage. Mettre d'abord au point le patch depuis le PC.

## Façon de travailler

- Tiens un journal des tests (date, commande, résultat) et un fichier des tâches en cours.
- Explique-moi simplement ce que tu fais : je ne suis pas développeur firmware.
- Si une étape sort des règles de sécurité, arrête-toi et demande-moi.
- Réponds-moi en français.
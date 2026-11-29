# Notes phase 1 — Open Gate a6000 (firmware 3.21)

Étiquettes : **VÉRIFIÉ** = vu par moi dans les octets officiels 3.21 ou exécuté en émulateur. **RAPPORTÉ** = affirmé par un
autre projet, pas revérifié. **HYPOTHÈSE** = déduction à confirmer. Rien n'a été fait sur l'appareil.

## 1. Fichiers de référence (VÉRIFIÉ, SHA-256)
| Fichier | SHA-256 |
|---|---|
| Update_ILCE6000V321.dmg (Sony) | 844349ff7edddc294c0fddd90a454848eeda8987b6bf043c9757982b3a42ba3e |
| FirmwareData_ILCE6000V321.dat | 29aef21ab9b5c2e98388974ac9749c2cbfb1815273b444e62f2e41398aa8892f |
| av-cam.bin | b60c845ccb90c0ff86b7f62f1f3f2ecda714aa20c37805959ebee2b429e56bb9 |

`av-cam.bin` = programme caméra (capteur, ISP, encodeur). Adresse virtuelle = 0x43541000 + position dans le fichier.

## 2. Où vit ce programme : conséquence pour la méthode
- **RAPPORTÉ** : av-cam tourne dans « LIRO », à côté de Linux. Adresse physique = virtuelle + 0x40000000.
- Donc `ptrace` et `/proc/<pid>/mem` (prévus en phase 5) **ne l'atteindront sans doute pas** ; il faut des écritures ciblées
  par `/dev/mem`. nicolvus a déjà modifié du code av-cam ainsi (RAM, réversible). À revalider en phase 3.

## 3. Le capteur : la fenêtre de lecture verticale est identifiée (VÉRIFIÉ, résultat nouveau)
Registres `0x011/0x012` (départ) et `0x013/0x014` (nombre de lignes), matrice `0x43fe9b74` (59 lignes × 20 o) :

| Mode | Division verticale | Départ | Lignes | Table Camcore marge+hauteur+marge |
|---|---|---|---|---|
| vidéo 05/10/07/18/1a/19 | 3 | 332 | 1140 | 8+1124+8 = **1140** |
| 0x0f | 1 | 1684 | 708 | 12+684+12 = **708** |
| 0x03 (vue photo) | 5 | fenêtre inactive | – | 2+800+2 = 804 (×5 = 4020) |
| 0x0b/0x2f photo | 1 | fenêtre inactive | – | 12+4000+12 = 4024 |

L'égalité lignes = marge+hauteur+marge tombe juste pour les **deux** fenêtres existantes. Sens « fenêtre » : solidement étayé,
à confirmer sur l'appareil (pas de documentation publique de l'IMX210).
- Le bit 0 du registre 0x001 vaut 1 uniquement dans les modes fenêtrés (VÉRIFIÉ ; sens « fenêtre active » : HYPOTHÈSE).
- La matrice est relue à chaque changement de mode (chargeur `0x436d6570`, vtable +0xa0 ; VÉRIFIÉ en émulateur : en changeant
  4 octets, le mode 0x19 charge départ 32, lignes 1340 ; les autres modes sont inchangés).
- **La vidéo lit bien un recadrage 16:9** (3420 lignes sur 4024) : ce n'est pas le seul traitement d'image.

### Fenêtre candidate (HYPOTHÈSE, calculée)
Départ **32**, lignes **1340** (= 4020 lignes capteur), image utile **1996 × 1324**, même centre (2042), même alignement que
l'original (332−32 = 300, multiple de 12). Octets : 0x11 = 20, 0x12 = 00, 0x13 = 3c, 0x14 = 05.

### Cadence : quels modes peuvent la contenir
Besoin ≈ 1340 + 28 lignes noires = 1368 lignes par image (hypothèse tirée de la table §4, 1168 = 1140 + 28).
| Mode | Lignes par image | Verdict |
|---|---|---|
| 0x19 (24p NTSC) | 1625 | **tient** sans changer le rythme |
| 0x18 / 0x1a en **PAL** (25p/50p) | 1500 | **tient** sans changer le rythme |
| 0x10 / 0x05 en PAL | 1350 | trop juste |
| NTSC 30p/60p | 1300 | ne tient pas |
| 0x07 | 1287 | ne tient pas |

Choix 0x1a/0x10 et 0x19/0x07 : octet `ctx+0xb1` (0 → 0x1a/0x19). Sens de cet octet inconnu : à lire en phase 3.

## 4. Deuxième table de géométrie (VÉRIFIÉ, manquée par nicolvus G113)
Sélecteur `0x436cccd4` → bloc de 0x490 octets par mode ; les six modes vidéo partagent `0x43bb8854` :
2016×1168 (avec noir), 2000×1140, 1996×1124, puis des dizaines de champs dérivés (1139, 1143, 1167, 281 = 1124/4, 285 = 1140/4…).
La régularité entre modes permet de calculer une version 1324 ; quelques coefficients (+0x254…+0x26e, +0x2d2…) restent à comprendre.
Ce bloc est utilisé par `0x436c229c`, `0x436c4e26`, `0x43acc11c/13a/14a`.

## 5. Table Camcore (VÉRIFIÉ, et piège)
`0x43bc16dc` (72 o par mode, hauteur à +0x3c) est recopiée dans `0x43e7f9dc` (100 o par mode, hauteur à +0x4c). Ensuite
GetModeInfo `0x436d96b8` relit la copie ; le recalcul n'a lieu que pour un mode figurant dans une petite table de forçage.
**HYPOTHÈSE** : après démarrage il faut modifier la copie (`0x43e7f9dc + 100×index + 0x4c`), pas l'original.

## 6. Correctif G113 de nicolvus : à ne pas reprendre tel quel
Il change seulement la hauteur Camcore (1124→1333). D'après §3-§4, le capteur continuerait d'envoyer 1140 lignes alors que le
récepteur en attendrait plus (blocage ou image corrompue probables), et la copie en RAM ne serait pas touchée.
Son réglage 60p (1333 lignes par image) ne laisse pas la place des lignes noires.

## 7. Sortie : encodeur et recadrage
- **RAPPORTÉ** : encodeur limité à 640×480, 800×480, 1280×720, 1440×1080(i), 1920×1080 ; 1920 impose 1080. 3:2 natif possible seulement
  en 1440×960, avec modification de code (`0x4361255c`, `0x43a7bfba`, `0x43612364` : octets d'origine VÉRIFIÉS).
- Piste plus douce : garder 1920×1080 avec l'image 3:2 comprimée, puis la redresser au montage (aucun changement d'encodeur).
- `ExlHelper` (réception d'image) **connaît 3:2** : `imager_aspect` = **2** → 3/2 (VÉRIFIÉ par décompilation ; la première version de ces notes disait à tort 1, qui est 4:3).
- Recadrage capteur → vidéo : **résolu**, voir §11.

## 8. Idée d'essai la plus simple pour prouver le champ 3:2
Faire utiliser à la vidéo le mode **0x03** (2000×800, toute la hauteur, 50/60 Hz), déjà entièrement réglé par Sony pour la vue photo.
Cela tient en un octet : `0x4380ec96` `1a 20`→`03 20` (25/50/30/60p) ou `0x4380ebe2` `19 23`→`03 23` (24p). Octets d'origine VÉRIFIÉS.
Moins net verticalement (800 lignes), mais ne demande aucune géométrie inventée. À combiner avec le changement d'aspect (§11).
En PAL 25p, seul le premier octet compte (ou `0x4380f3a2` `10 20`→`03 20` si le mode 0x10 est choisi). Non essayé.

## 9. Sécurité : points relevés
- **Image de démarrage (WBI, nflasha5)** : la RAM n'est recopiée en flash que lors d'un arrêt « warm » que nicolvus a dû forcer
  avec une sonde matérielle (RAPPORTÉ). La copie NAND de CliffVale donne nflasha5 identique à l'officiel (RAPPORTÉ). L'arrêt normal
  n'enregistre donc sans doute pas nos patchs (**HYPOTHÈSE**, à confirmer par comparaison en phase 3 avant tout patch).
  Ne **jamais** écrire dans `/sys/power/state`.
- L'arrêt par l'interrupteur peut laisser la RAM alimentée : le retour à l'origine se fait en **retirant la batterie**.
- **RAPPORTÉ** : lire au-delà de 0xF0020000 et tracer (`ptrace`) les processus système fait redémarrer l'appareil → proscrits.
- `/dev/mem` n'est pas filtré : une adresse fausse peut toucher un registre matériel. Adresses autorisées = celles d'av-cam seulement.
- La lecture façon nicolvus crée un fichier temporaire (`/android/dev`, en RAM) : préférer une variante sans fichier.
- Préférer telnet à adb.

## 10. Reproduire
`tools/dump_modes.py`, `tools/check_window.py`, `tools/geo.py`, `tools/emu_window.py`, `tools/xref.py` (avec `.venv`).

## 11. Recadrage vidéo (2026-11-28, PAL / XAVC S 25p)
Outils : Ghidra 12.2 (`tools/dec.sh`), émulateur Unicorn (`tools/emu_dist.py`, `tools/emu_aspect.py`).

Chaîne (VÉRIFIÉ par décompilation sauf mention) :
1. `0x438106ec` prend la zone utile du mode capteur (1996×1124 en vidéo). Que ces dix valeurs sortent bien de la table §4 est une **HYPOTHÈSE forte** (même forme).
2. `0x4354a678` prépare le calcul ; il choisit le **rapport de sortie** selon un code d'aspect (`0x4354ab06` : 0 = 16:9, 1 = 4:3, 2 = 3:2…).
3. `0x437d1e6c` → `0x43556b90` : plus grand rectangle de ce rapport dans la zone lue, divisé par le zoom.
4. `0x437992f8` : redimensionne ce rectangle vers la sortie avec une échelle **indépendante en H et en V**.
5. Sortie : table en RAM remplie une seule fois au démarrage (`0x4378836c` ; vidéo 1080 : `0x43e94f80`… et `0x43e95010`…).

### Le rectangle, calculé par le vrai code de Sony en émulateur
(zoom 1×, correction d'objectif neutralisée, sortie 1920×1080)
| Zone lue | Aspect de sortie | Rectangle source |
|---|---|---|
| 1996×1124 (origine) | 16:9 | 1996×1122 (exactement le 16:9 attendu : contrôle OK) |
| 1996×1324 | 16:9 | 1996×1122 → **recoupé, aucun gain** |
| 1996×1324 | **3:2** | **1986×1324 → toute la hauteur** |
| 2000×800 (mode 0x03) | 16:9 | 2000×675 → recoupé (voir §12.2 : 1727×675) |
| 2000×800 (mode 0x03) | **3:2** | **1999×800 → toute la hauteur** (corrigé §12.2 : **1727×800**) |

Conclusion : lire plus de lignes **ne suffit pas**, il faut aussi demander un aspect de sortie 3:2. L'image est alors **comprimée** dans 1920×1080
(échelles ≈ 0,967 H / 0,816 V) ; au montage, l'étirer verticalement en 1920×1280 ou la réduire en 1620×1080. L'encodeur n'est pas touché.

### Changement minimal de l'aspect : 1 octet (VÉRIFIÉ en émulateur)
`0x4354ab0a` : `21` → `1b`. L'aspect 16:9 emprunte la branche 3:2 (3, 2) ; les cinq autres aspects sont inchangés. C'est une table lue comme
donnée, donc sans souci de cache d'instructions (HYPOTHÈSE). Effet attendu aussi sur la visée (image comprimée à l'écran), et sur la photo en 16:9.

### Candidat d'essai (à étudier encore, RIEN N'EST APPLIQUÉ)
- **Essai A** (2 octets, en tout) : mode 0x03 + aspect 3:2. Aucune géométrie inventée ; tampons plus petits qu'en vidéo d'origine.
- **Essai B** : fenêtre 1996×1324 + bloc §4 + copie Camcore + aspect 3:2. Bien plus net, mais bloqué par le point ci-dessous.

### Points non résolus
- **Tampons mémoire (bloquant pour B)** : 2000×1340 dépasse de 17 % le tampon d'entrée vidéo. Si l'image brute transite par la mémoire, elle pourrait écraser
  une zone voisine, y compris des données que la caméra enregistre ensuite en flash (réglages). Donc **pas d'essai B** avant d'avoir lu la taille des unités DMM (`dmm.ko`).
- Modules qui supposent un mode « vidéo » (autofocus, exposition, détection) face au mode 0x03 : non vérifié.
- `ctx+0xb1` (0x1a ou 0x10 en 25p) : non résolu, à lire sur l'appareil.
- La cadence 25p au-dessus du mode 0x03 (720×1500, 50 Hz, identique à 0x1a) : plausible, non vérifiée.

## 12. Tampons mémoire, mode 0x03, arrêt (2026-11-28, suite)

### 12.1 Tampons (essai B)
- En enregistrement et en visée vidéo (`0x43549e48`, `0x4380f754`), la source du redimensionneur est de **type 2** et le calcul de tampon
  d'entrée est sauté (VÉRIFIÉ). Interprétation « flux direct, image non stockée » : **HYPOTHÈSE forte**.
- La sortie garde la taille de son tampon, contrôlée avant lancement (`0x437997a2` : « memory size error », VÉRIFIÉ) ; A et B ne la changent pas.
- Les écritures mémoire que j'ai suivies dans CAMCORE (image de détection, statistiques, image PFR) passent par `0x43acf1d2`, qui compare la taille
  à celle du tampon et **refuse** si elle dépasse (« AIF out > memsize », VÉRIFIÉ). Ce n'est donc pas un débordement silencieux.
- **Non couvert** : les modules qui écrivent sans passer par ce contrôle (statistiques IDT, autofocus). La liste n'est pas faite.
- **Essai B : reste bloqué**, mais le risque identifié est plus faible que je ne le craignais.

### 12.2 Essai A : correction et état
- En mode 0x03 le flux interne fait **1728×800** (et non 2000×800). Recalcul en émulateur : aspect 3:2 → rectangle **1727×800**, toute la hauteur.
  En 16:9 → 1727×675. L'image enregistrée sera donc agrandie de 1727×800 à 1920×1080.
- Le pilote capteur gère 0x03 dans les tables vues (`0x436d79ca`, `0x436cccd4`). Les listes « 0x1a, 5, 0x13… » de l'AF/AE (ex. `0x43869cd4`)
  semblent être des **modes de prise de vue**, pas des modes capteur (HYPOTHÈSE). Aucun module AF/AE ne se sert du numéro 0x03 parmi ceux lus.
- Le mode 9 est le seul numéro de mode testé dans le traitement d'image par image (`+0x1fc`, VÉRIFIÉ).
- **Non vérifié** : que le sélecteur vidéo prenne bien la branche `0x4380ec96` en 25p, et la cadence en 25p.

### 12.3 Arrêt et image de démarrage (lecture de `im.elf` 3.21)
- VÉRIFIÉ : `0x9fb4` écrit `warm` ou `mem` dans `/sys/power/state`. `0xa258` choisit : facteur d'arrêt = `0x27` → `warm` ; sinon `warm` possible
  seulement si le réglage Backup **`0x510023` = 1** (lu au démarrage, `0x9c6e`) et sous condition de compteur ; sinon **`mem`**.
- RAPPORTÉ (nicolvus) : l'interrupteur donne le facteur 7, donc `mem` ; `warm` est ce qui recopie la RAM dans nflasha5. Je n'ai pas suivi le
  noyau moi-même.
- Conséquence : si `0x510023` ≠ 1, un arrêt normal ne recopie pas la RAM en flash. Mais avec `mem` la RAM reste sans doute alimentée
  (HYPOTHÈSE) : un patch peut **survivre à l'interrupteur** ; retirer la batterie l'efface.
- **Garde-fou obligatoire avant tout essai** (lecture seule) : lire `0x510023` ; si la valeur est 1, ou illisible, on ne patche pas.
- **Lu le 2026-11-28 dans la copie de Backup.bin : `0x510023` = 02.** D'après `0xa272` (`cmp #1`), le chemin `warm` par réglage n'est pas pris.
  Limite : c'est la valeur enregistrée en flash au moment de la copie.
- `DmmConfig.bin` (/setting) contient les types 0x294, 0x295, 0x297 et 0x80170417 absents de dmm.ko : configuration mémoire de l'appareil, à décoder.
- Région lue dans Backup.bin : CX77500_J1, alors que l'appareil est réglé en PAL : à garder en tête pour la table de cadence PAL/NTSC.

## 13. Lectures sur l'appareil (phase 2, 2026-11-28)
- Noyau `3.0.27_nl-rt106` du 24/01/2019, CXD90014. `/dev/mem` existe (root:9, rw-r-----). Pas de `/proc/mtd`. Flash = `nflasha` (252:0), 483 Mo.
- `kemco.txt` (ligne de démarrage du noyau, copie datée 2011) :
  - `memrsv=0x13B1000@0x82D90000` réserve 0x82D90000-0x84141000, qui contient exactement la plage calculée d'av-cam
    (0x83541000-0x84026DA4). Cela appuie fortement « physique = virtuelle + 0x40000000 ». Confirmation finale : lire quelques octets.
  - Zones `wbimem` (RAM explicitement mise dans l'image WBI) : **aucune ne recouvre av-cam** ni les deux octets de l'essai A
    (0x8354ab0a, 0x8380ec96). Même un arrêt `warm` ne devrait donc pas enregistrer ces patchs. Limite : je n'ai pas vérifié que cette ligne est
    celle en service (`/proc/cmdline`), ni le comportement du noyau pour les zones réservées hors `wbimem`.
- Tampons de sortie (DmmConfig.bin) : 0x294 = 0xfd400, 0x295 = 0x1fa400, 0x297 = 0x2b0800, 0x127 = 0x3f4800 (= 1920×1080×2).
  Tampon PFR (0x80170417, extent 0x55) : taille non trouvée dans DmmConfig.bin.
- Mémoire libre très basse (464 Ko, 92 Mo de cache récupérable) : éviter les commandes lourdes.
- Lu en RAM : ctx = 0x43e99208, ctx[2] = **0x43e9baec** (structure d'état). Donc : mode en cours = 0x43e9bb30 (+0x44), aspect = 0x43e9bb14 (+0x28),
  format = 0x43e9bcc0 (+0x1d4) ; ctx[0xb] = 0x43e99234 (pointeur vers la structure portant l'octet +0xb1).
- Visée photo : mode capteur demandé **0x01**.
- État PHOTO (lu) : mode en cours 0x01, **aspect = 2**, ce qui concorde avec le code « 2 = 3:2 » trouvé en statique (§11). ctx[0xb] = 0x43e9d288 :
  l'octet +0xb1 est donc en 0x43e9d339 (physique 0x83e9d339), valable tant que ce pointeur vaut 0x43e9d288.
- État VIDÉO sans filmer (lu) : mode 0x19, aspect 0, format 3, b1 = 0. Le mode 0x19 est le mode 48 Hz (693×1625), celui de la branche « format 3 » (24p) du
  sélecteur ; ce n'est **pas** le 0x1a (50 Hz) que je supposais pour le PAL 25p. À expliquer : 24p réglé sur l'appareil, ou classe 3 = autre chose
  en PAL. Confirmé : b1 = 0 choisit bien la famille 0x19/0x1a, aspect 0 = 16:9.
- Conséquences : (a) la fenêtre 1996×1324 tient dans 0x19 (1625 lignes) ; (b) pour l'essai A, l'octet serait `0x4380ebe2` et non `0x4380ec96`,
  **mais** 0x03 tourne à 50/60 Hz et pas à 48 Hz : cadence incompatible avec 24p. Essai A à revoir selon le réglage réel.

## 14. Réglage réel : NTSC, XAVC S, 24p 50M (corrige l'hypothèse « PAL 25p » des §11-§13)
- L'écart du §13 est expliqué : format 3 = 24p, mode 0x19 (48 Hz), b1 = 0, aspect 0. L'analyse du sélecteur est confirmée sur l'appareil pour 24p.
- **Essai B (1996×1324)** : le mode 0x19 (1625 lignes) est celui où la fenêtre tient sans changer la cadence. Bon choix pour 24p. Toujours bloqué
  (modules qui écrivent sans contrôle de taille non listés).
- **Essai A (mode 0x03)** : en 24p, à écarter (0x03 = 60 Hz en NTSC, 0x19 = 48 Hz). Il convient aux réglages **NTSC 30p ou 60p**, où 0x1a et 0x03 ont
  exactement la même cadence (693×1300). Octet : `0x4380ec96` `1a 20`→`03 20`. HYPOTHÈSE : 30p emprunte le format 2 ; à lire avant tout.
- Les conclusions « PAL » des §3 et §8 (0x1a en 1500 lignes) ne concernent pas cet appareil dans son réglage actuel.
- Ne pas basculer PAL/NTSC pour ces essais : cela peut demander de reformater la carte, et ce n'est pas nécessaire.
- État FILM 24p (lu) : mode 0x19, format 3, aspect 0, b1 0, comme en visée vidéo : **pas de changement de mode capteur à l'enregistrement** (en 24p,
  une lecture). Différences : ctx[2]+0x2c = 2→1, +0x30 = 0x14b→0x176 (sens inconnu).

## 15. A1 bis (2026-11-29) : le patch d'aspect agit sur l'appareil
- L'écriture par `/dev/mem` (table lue comme donnée) prend effet sans toucher au cache : rectangle calculé 1996×1122 (x=0) → **1686×1124 (x=155)** →
  1996×1122 après restauration, exactement les valeurs de l'émulateur (§11). VÉRIFIÉ sur l'appareil, en visée vidéo NTSC 30p.
- Donc confirmés sur l'appareil : le champ d'aspect, la formule du rectangle, la chaîne écriture-relecture-restauration, et l'émulateur comme prédicteur.
- Non vérifié : l'image enregistrée dans un clip, et A2 (instruction, cache, changement de mode capteur).

## 16. A2 sans modifier d'instruction (2026-11-29, VÉRIFIÉ en émulateur)
- SetMode (`0x436d6bb8`), GetModeInfo, SetRead cherchent le mode dans la liste `0x43fea070` (recherche `0x43ad9438`, relue à chaque appel) : le 1er index
  trouvé choisit registres et tables. Mettre `0x1a` à l'index 6 (donnée `0x43fea088` : 03→1a) fait prendre à 0x1a tout ce qui est propre à 0x03.
- La géométrie suit : sa clé est `Camcore[0]`, l'identifiant rangé à l'index (0x03 pour l'index 6). 0x03 et 0x1a ont la même cadence (693×1300).
- Le reste du code garde le numéro 0x1a : correction de seuil (`0x436d79ca`) et retouche vidéo de 11 registres (`0x436d8248`) restent ceux de la vidéo.
  Leur effet sur une lecture 0x03 est inconnu (qualité d'image au minimum).
- La liste est relue pendant la vidéo (SetRead/SetExposure) : il faut **écrire et restaurer en visée photo (mode 0x01)**.
- Pendant l'essai, 0x03 devient introuvable ; la visée photo utilise 0x01 sur cet appareil (lu).
- Attendu : flux 1728×800, rectangle 1727×675 (aspect 16:9) ; avec A1 en plus : 1727×800. À mesurer.

## 17. A2 sur l'appareil (2026-11-29 00:42) : le LOGICIEL passe en 0x03, l'image est MAUVAISE
- **CORRECTION** : les valeurs lues (flux, rectangle) sont calculées par le logiciel ; elles ne prouvent pas ce que le capteur envoie. OWNER a vu : bande violette
  sur ≈ 1/3 en bas, haut de l'image étiré, surexposition malgré l'ISO auto, retour à la normale ensuite (photo et film OK).
- VÉRIFIÉ par lecture : avec l'octet de liste changé, la visée vidéo (mode 0x1a) utilise un flux **1728×800** et le rectangle **1727×675 (y=62)**. C'est la
  valeur de l'émulateur pour l'aspect natif 3:2 (recadrage centré : 800−675 = 125 ≈ 2×62).
- (Affirmation retirée : « reçoit bien les 800 lignes ».) Le recadrage 16:9 en retire 125. Avec A1 (aspect 3:2), l'émulateur donne 1727×800 (y=0).
- Restauration vérifiée après la fin des gardes. Non vérifié : l'image elle-même, un clip enregistré, l'autofocus/exposition (objectif sans contacts).

## 18. Pourquoi A2 donne une mauvaise image (cause NON établie)
- Pas côté registres capteur : rien ne dépend du numéro 0x1a (table `0x43de5da8` = 0 partout, retouche vidéo identique).
- Incohérence certaine : `DFECore::getDrvParam` (`0x4381b4b0` → table `0x43bc5ad8`) donne 1140 lignes pour 0x1a, 806 pour 0x03, 574 pour 0x01. Appelé avec le numéro
  demandé (0x1a) dans `0x437957ec` (données pour l'exposition). Le réglage du DFE lui-même (`0x43795dec`) utilise `Camcore[0]` (= 3) : cohérent avec 0x03.
- Hypothèses, non départagées : (a) DFE ou fenêtre de flux réglés pour 1140 lignes (bande ≈ 29 %) ; (b) capteur resté en 0x01 (574 lignes, bande ≈ 24 %).
  Surexposition : peut être une conséquence (mesure d'une zone noire).
- Décision : ne plus utiliser A2 (un numéro 0x1a avec des données 0x03). Chercher un chemin où **tout** le logiciel voit 0x03.
## 19. Pistes pour faire utiliser 0x03 partout (à étudier, rien d'appliqué)
- C1 (test préalable, photo) : `0x4380de60` choisit 0x01 ou 0x03 pour la visée photo selon un octet de données (`0x43e95985`, `0x43f76ac8`). Forcer 0x03 en
  visée photo vérifierait le mode sur le vrai capteur par le chemin **prévu par Sony**.
- C2 (vidéo) : rendre inopérant le stockage du mode en 30p (littéral de `0x4380ec9c`, donnée) pour que le mode précédent reste : à étudier.

## 20. Forçages prévus par Sony (VÉRIFIÉ par décompilation)
- `0x437937c2` : si l'octet `0x43e95a03` ≠ 0, le mode demandé (`0x43e994d0`) prend cette valeur, **après** le sélecteur : toute la chaîne voit le même numéro
  (C2, vidéo). Attention : s'applique aussi à la prise de vue photo (séquences 8-0x13) : **ne pas déclencher** tant qu'il est actif.
- `0x4380de90` : si l'octet `0x43e95985` = 1 et que le capteur supporte 0x03, la visée photo prend 0x03 (C1), sinon 0x01.
- Les deux valent 0 dans le fichier ; valeur en RAM à lire avant tout. Voisins (même demi-mot) : 0x43e95984 et 0x43e95a02 : lus avant l'écriture et réécrits à
  l'identique. Écritures de ces voisins par le programme : aucune trouvée (recherche partielle).
- C2 paraît remplacer A2 sans « mentir » sur le numéro. Pas encore autorisé ni essayé.

## 21. C1 sur l'appareil (2026-11-29 01:01)
- En visée photo, l'octet 0x43e95985 = 1 fait passer le logiciel de 0x01 à **0x03** (flux 1728×800, rectangle 1727×800), à chaud, et retour sans souci.
- Image : OWNER n'a vu **aucun changement** (ni bande, ni étirement). Compatible avec un 0x03 correct sur ce capteur ; ce n'est pas une preuve du nombre de lignes lues.
- Cela soutient l'hypothèse que le défaut d'A2 venait du numéro 0x1a gardé avec des données 0x03 (§18), sans l'établir.

## 22. C2 sur l'appareil (2026-11-29 01:13)
- En visée vidéo 30p, forcer 0x43e95a03 = 3 donne mode 0x03, flux 1728×800, rectangle 1727×675 (y=62) ; image sans défaut vu par OWNER ; retour à 0x1a propre.
- Indice en plus qu'un simple calcul : avec une image 1728×800 attendue, un capteur resté en 1140 lignes aurait dû déformer ou bander l'image (cf. A2) ; rien
  de tel n'a été vu. Ce n'est pas une mesure du capteur, mais l'incohérence d'A2 a disparu. Le numéro gardé (A2) était donc le problème probable.
- Suite : C2 + A1 (aspect 3:2). Prédit : rectangle 1727×800 (y=0). Champ vertical attendu : + 18,5 % par rapport au 16:9 (800/675), image comprimée.

## 23. C2 + A1 (2026-11-29 01:25) : 3:2 pleine hauteur observé à l'écran
- Lu : mode 0x03, rectangle 1727×800 (y=0) en visée vidéo NTSC 30p ; OWNER a vu l'image comprimée et **plus de scène en haut et en bas**, sans défaut.
- Ce qui est observé : l'Open Gate dans la **visée**. Non vérifié : un clip enregistré (résolution, aspect, netteté, stabilité), l'autofocus (objectif sans
  contacts), la durée, la batterie, 60p.

## 24. Premier clip Open Gate 3:2 (2026-11-29 01:41)
- Clip C0079.MP4 enregistré par l'appareil pendant C2 + A1 : XAVC S 1920×1080 29,97p, 270 images, 48,5 Mb/s, décodé sans erreur. L'image contient le champ 3:2
  comprimé dans 16:9 ; à remettre en **1620×1080** ou **1920×1280**. Une image extraite en 1620×1080 a des proportions plausibles (boîte presque carrée).
- Observé par OWNER : plus de scène en haut et en bas. **Non mesuré** : le gain exact de champ (pas de clip 16:9 de référence, même cadrage) ; netteté réelle.
- Désanamorphose : `ffmpeg -i C0079.MP4 -vf scale=1620:1080 -c:v libx264 -crf 16 -c:a copy sortie.mov` (la vidéo source n'est pas modifiée).
- Défaut de l'outil : l'indicateur « filme » (+0x2c) n'a rien détecté ; ici la restauration est tombée après la fin du clip, par chance.

## 25. Indicateur d'enregistrement (à étalonner)
- Faux candidat : ctx[2]+0x2c (2→1 en 24p en filmant, jamais 1 pendant le film 30p du 29/11) : probablement un nombre d'images lié à l'exposition (HYPOTHÈSE, vu dans `0x4380e0cc`, `0x43792a0c`).
- Candidats : (a) champ de séquence `ctx[2]+0x264` (0x43e9bd50, bits 15-19 ; valeurs `REQ_MOVIE`, `REQ_MOVIE_REC`… dans la table 0x43ca13b4, correspondance
  valeur/nom non établie) ; (b) secteurs écrits sur la carte (`/proc/diskstats`, mmca10), indépendant de tout ce qui précède. Aucun des deux n'est encore lu.

## 26. Essai B : étude statique (2026-11-29, PC seulement)
Mode 0x19 (24p), identité du mode inchangée partout (contrairement à A2) : on modifie ses propres données.
| Élément | Donnée | Changement |
|---|---|---|
| Fenêtre capteur | matrice, index 11, regs 0x11-0x14 (4 octets séparés) | 4c 01 74 04 → 20 00 3c 05 (départ 32, 1340 lignes) |
| Copie Camcore | 0x43e7fe74 (u32) | 1124 → 1324 (à relire sur l'appareil) |
| Géométrie | nouveau bloc en RAM libre + littéral 0x436ccd8c (4 octets, 0x19 seulement) | 109 champs (docs/essaiB/champs_geometrie.txt) |
| DFE | ligne **PARTAGÉE** (voir §27), PAS propre à 0x19 | 1140 → 1340 (2 champs) |
| LC | élément 11 de la table, base 0x43f61750 ; champ exact (+4 ?) non vérifié | à recalculer × 1324/1124 (la formule contient la hauteur) |
| Sortie | A1 (aspect 3:2) | déjà validé |
- Règles du bloc (584 champs u16) : la première passe en explique 551 ; `build_b.py` en change 109. 15 champs restent à la valeur vidéo, sans règle
  (0x06, 0x0e, 0x102, 0x154, 0x1a4-0x1cc, 0x264, 0x26c, 0x2d4, 0x42e, 0x472, 0x476). Leur rôle est INCONNU ; on ne peut pas affirmer qu'une erreur
  serait sans conséquence mémoire. Règles revérifiées en §27.
- Cadence : 1368 lignes utiles + marges < 1625. Débit 1996×1324 à 48 Hz = 127 Mpx/s < 135 (60p d'origine).
- Contrôles de taille : **voir §27 (la version précédente de cette ligne était fausse : les contrôles IDT ne bloquent pas).**
- Point ouvert : tampon PFR (504×331 = 166 824 octets en B). Si PFR est actif en vidéo et que son tampon fait moins, Sony refuse l'écriture et l'image est
  sautée : à vérifier par lecture (bit 0x10 de l'octet 0x83e9bd55, et taille réelle de l'unité 0x80170417).
- Zone libre candidate pour le bloc : 0x43fb8500 (zéros dans le fichier) : **à confirmer** qu'elle reste à zéro et inutilisée sur l'appareil.

## 27. Essai B : contre-vérification de §26 (corrections)
- **IDT ne protège pas** : `0x439f73cc` (VATR), `0x439f5c30` (FRM) et `0x439f6104` (DET/HIST/CAE) signalent l'erreur puis CONTINUENT. Pour VATR, lu dans le
  désassemblage (0x439f7450 et 0x439f76c6) : après le message, le code programme quand même le module. « 1324 ≤ 4096 » ne dit donc rien de la taille du
  tampon : aucune comparaison avec un tampon alloué n'a été trouvée ici. **Le blocage de l'essai B reste entier.**
- **DFE partagée** : l'objet 0x43fe938c (+8 → 0x43bb91fc) sert aux modes 5, 7, 0x10, 0x18, 0x19, 0x1a. Modifier la ligne changerait aussi 30p/60p
  (famille du défaut A2). La fonction de choix 0x436d0234 groupe ces modes : changer le pointeur +8 aurait le même effet. Pas encore de solution propre à 0x19.
- Littéral 0x436ccd8c : touche bien **seulement** 0x19 (émulé pour tous les modes 0 à 0x5f).
- Règles exactes sur les 6 blocs : 0x3a8, 0x3b0, 0x1f0, 0x1e8, 0x2d6, 0x254, 0x258 ; 0x310 suppose +4 pour la vidéo et +2 ailleurs (ajusté sur un seul
  bloc vidéo, donc peu probant). 0x3b8, 0x42a et 0x46e : fausses pour le bloc 0x0a seulement. 0xd6 = H/4 en vidéo mais H/2 ou autre ailleurs.
- Zone 0x43fb8500 : aucun pointeur ni référence PC-relative trouvé vers 0x43fb8500-0x43fb8990 ; trou de zéros 0x43faf290-0x43fb8ee0. Cela ne prouve pas
  qu'elle est inutilisée (accès base + décalage, bss) : à lire sur l'appareil, plusieurs fois, avant d'y écrire.

## 28. Essai B, point 1 : transferts mémoire (DMA) et tailles de tampons (PC seulement)
Les 27 appels directs à la fonction PBL `0x4390af54` (programmation DMA) sont répartis dans 16 fonctions. Tailles d'unités lues dans la copie de `DmmConfig.bin`
(`tools/dmmcfg.py` ; l'allocation réelle en marche n'a pas été relue).
| Transfert | Longueur | Tampon | 1324 lignes |
|---|---|---|---|
| AIF Camcore (0x436c50dc) | hauteur × pas | comparé à la taille (0x436c4fde), refus si trop grand | déjà vu §12.1 |
| VATR, canal 0x14 | **fixe** : 0xa80 (2688) ou 0x8c0 (0x43a33184/0x43a3318a) | unité 0x2b2 = 2688 o (exactement le maximum) | ne dépend pas de la hauteur |
| Détection IDT « miniRAW », canal 0x12 | l × h × 2, image réduite (334×222, 400×222…) | unité 0x80020500 = 0x5e000 o, coupée en deux : 192 512 o (0x439f9630) | émulé : max 177 600 o en 1324, **179 200 o en 1124** |
| IDT canal 0x11 (RAW) | l × h (+0x16/+0x18) | adresse +0x10, taille NON vérifiée | **NON RÉSOLU** : seulement si param+0x74 == 4 |
| IDT canal 0x13 | dims 0x43f86dd6 × 2 ; mode spécial (drapeau 0x43fa7d50) | non vérifié | non vérifié |
| Canaux 0x15/0x16 (RCWrapper, SDF, fc_drv) | multiples de 0x500 = largeur 1280 | image de travail, semble en aval du redimensionnement | probable non concerné (INTERPRÉTATION) |
| SPC (0x439534ac…53684), VFX (0x43959848), 0x4396f3cc, 0x43971f3a, 0x4397f1f4/f276 (canaux 0x33-0x3a) | dimensions fournies par l'appelant | non vérifié | **NON CLASSÉ** (source = image réduite ou RAW ?) |
- Détection : variante 0x43a33ab4 (drapeau 0x43f923b4 = 0 dans le fichier) compare à la limite 0x43f61170, réduit jusqu'à 6 fois, puis **passe quand même**. Émulé
  pour largeur 1996 seulement, 48 combinaisons de paramètres × 2 hauteurs, pour 2 variantes, sans anomalie. Au moins un cas grossit (aspect 2 : 150 400 → 177 600), sous la limite.
- PFR : unité 0x80170417 = 0x41e68 = 269 928 o. 504×331 = 166 824 échantillons : tient en 8 bits et en 12 bits serrés (250 236 o), pas en 16 bits (333 648 o ;
  mais 504×281×2 = 283 248 ne tiendrait déjà pas aujourd'hui). Profondeur inconnue ; AIF refuserait de toute façon un dépassement (§12.1).
- LIMITES : n'ont été énumérés que les DMA programmés par cette fonction, côté av-cam. Les circuits qui écrivent autrement (autre processeur, blocs sans PBL,
  « Setter DMA ») ne sont pas couverts. Le blocage n'est donc **pas levé**, mais ramené à : canal 0x11, 0x13, et les transferts non classés.
- Lectures seules proposées (accord à demander) : 0x83f41c40 (+0x74 à 0x83f41c48), 0x83f41be0 (dims +0x16/+0x18 à 0x83f41bea), 0x83f41b20 (limite à 0x83f41b2c),
  0x83f61170, 0x83f923b0.

## 29. Cinq lectures en vidéo 24p, sans patch, sans filmer (2026-11-29) + classement des transferts restants
| Adresse | Lu | Sens |
|---|---|---|
| 0x83f41c48 | 0 | param+0x74 : **pas 4**, donc canal 0x11 non programmé à cet instant |
| 0x83f41bea / bec | 2000 / 1140 | +0x16/+0x18 = largeur et hauteur S du bloc (donc 1340 en B) |
| 0x83f41b2c et 0x83f61170 | 192 512 | limite de détection : **identique à la prévision** |
| 0x83f923b4 | 0 | variante bornée 0x43a33ab4, comme prévu |
Limites : une seule lecture, en attente ; pas pendant un film, ni autofocus/AE en transition. Les drapeaux 0x43fa7d50 (canal 0x13) n'ont pas été lus.
Classement d'après les chaînes des modules voisins (INTERPRÉTATION, pas une preuve) : 0x4395a000-0x43973000 (canaux 0x33-0x3a) = [VPH_API] sortie écran/panneau
(« update_yuv », « panel_out ») ; 0x4395xxxx SPC = [RC] redimensionneur (« RcCalc », « tanzaku » = bandes) ; 0x43959848 = [VFX] effets. Ces modules semblent
travailler sur des images déjà produites, en aval ; leurs entrées n'ont pas été tracées. Les circuits hors PBL restent hors périmètre.

## 30. Essai B : DFE, champs inexpliqués, canal 0x13 (2026-11-29, PC seulement)
**DFE.** Mode → index = table de DONNÉES 0x43bc5ad8 (u32 par mode) ; index 24 = modes **7 et 0x19 seulement** ; index → objet = octets `tbb` à 0x436d0242.
- Solution candidate : octet 0x436d0245 `13` → `1c` (émulé sur les modes 1 à 0x45 : seuls 7 et 0x19 changent, ils prennent l'objet 0x43fe933c du mode 0x2f), puis
  pointeurs +8 et +0xc de 0x43fe933c vers deux NOUVELLES lignes. Pendant l'essai, le mode 0x2f (exotique) verrait aussi ces pointeurs. 30p/60p non touchés.
- Deux données dépendent de la hauteur, pas une : ligne +8 (1140 deux fois) et **bloc +0xc** (0x43bb91cc : 1193 = 1140 + 53 ; même écart 53 pour 0x03 ; 20 pour 0x12 et
  251 pour 0x01, donc règle valable seulement pour 0x03 et la vidéo). B : 1340 et 1393 (HYPOTHÈSE pour 1393 ; borné par le code à « total de lignes − 18 »).
- Les listes de registres DFE par index (0x436d3fdc) : **FAUX, voir §35 : elles contiennent 12 valeurs liées à la hauteur** (mon filtre ne cherchait que des valeurs exactes) ; elles sont
  communes aux 6 modes vidéo. Sur 0x1e une liste en contient (sans objet pour B).
- L'octet de tbb est lu comme donnée, comme A1 (0x4354ab0a), qui a pris effet ; l'effet sur cet octet-ci n'est pas prouvé.
**15 champs.** 0x06, 0x154, 0x1a4, 0x1ac, 0x1b4, 0x1bc, 0x1cc = N − S et 0x0e = N − S + marge (vérifié sur les 6 blocs) : **inchangés** en B (28 et 36). 0x102 : sans effet sur
la conversion (perturbation testée) ; sens non établi, laissé à 28. 0x42e, 0x472, 0x476 : mêmes valeurs pour 0x1a et 0x03 (800 lignes) et autres valeurs communes aux autres
blocs : indépendants de la hauteur (INTERPRÉTATION : type de lecture). 0x26c = floor(C / H) avec C commun à une largeur (4 modes, intervalle cohérent [4721432, 4721600)) ; vidéo :
un seul bloc, C dans [4598284, 4599408) ; **La valeur 3473 pour B était FAUSSE, voir §31 (4116).** **Restent inconnus : 0x264/0x266 (u32) et 0x2d4** (proches de champs de
grille ; sortie +0x160, +0x1d0 ; ces sorties n'ont pas été suivies jusqu'aux registres). build_b.py n'est pas encore mis à jour (0x26c).
**Canal 0x13.** N'est programmé que si 0x43fa7d50 vaut 1, mis par 0x43a3422c (param 2) appelé par 0x439fcf9c (message « MovieDepthRate »). Les dimensions (0x43f86dd6) et le
tampon sont fournis par un demandeur (0x4373bdaa, tampon 0x64000 dans un cas) : taille contre tampon NON vérifiée ; drapeau à lire sur l'appareil.

## 31. Essai B : les champs 0x264, 0x26c et 0x2d4 viennent d'un générateur Sony (PC)
Le bloc à partir de +0x104 reprend la forme de sortie d'un générateur (0x43ad5bc2 → 0x43542cf0, 0x436c9654…) ; `tools/verif_gen.py` :
- 0x264 (u32) = floor(2 × 12,4471 × 2^24 / racine((S·k)² + W'²)), W' = 2 × [0x268], k = rapport d'image × 2/3. **Exact sur 6/6 blocs** (16:9 pour 1a et 0f, 3:2 pour 01, 12, 03, 0a).
- 0x26c = floor(4096 × largeur/hauteur × (1/rapport) × échelle H). **Exact sur 6/6.**
- 0x2d4, 0x2d2, 0x2d6, 0x2c8… = 0x436c95b4(S, largeur), émulé : **exact sur 6/6**.
- B (couverture 3:2, S = 1340, largeur 2000) : 0x264 = **173487**, 0x26c = **4116**, 0x2d4 = **351** (0x2d6 = 146, déjà trouvé). Le choix « 3:2 » est un jugement : avec 16:9
  on aurait 163538 et 3473. Argument : en 3:2 le rapport vaut 4116/4096 ≈ 1 (pixels carrés), comme en vidéo (4091/4096).
- 13 autres champs sur 15 : voir §30 (0x102, 0x42e, 0x472, 0x476 toujours laissés à la valeur vidéo).

## 32. Lectures B6 (2026-11-29, sans patch, vidéo 24p) : `cam_b6.py`
| Moment | Canal 0x13 (0x43fa7d50) | Zone 0x83fb8500 (1216 o) | Reste |
|---|---|---|---|
| 1. Attente (03:48:34) | 0 | tout à zéro | 15 lignes d'origine identiques au firmware ; Camcore hauteur 1124 ; LC 0x43f61750 = db14 8000 6d0e 2a09 1c06 030b |
| 2. Pendant un film (03:49:17) | 0 | tout à zéro | mêmes drapeaux 0x43fa7d40 |
| 3. Après photo(s) et retour vidéo (03:50:39) | 0 | tout à zéro | seul l'octet 0x43fa7d48 passe de 00 à 0c (sens inconnu) |
Le canal 0x12 est actif (0x43fa7d49 = 1) ; 0x43fa7d4d = 0 : VATR non réservé (INTERPRÉTATION).
Trois instants seulement : la zone peut encore servir à une fonction non essayée (autre mode, lecture, Wi-Fi, objectif avec contacts). Le clip et les réglages sont normaux.

## 33. Essai B : LC/EC, plan d'écriture, outil `patch_b.py` (PC seulement, 2026-11-29)
- **LC** : [0] = 5339/256 = 20,855 ms (image à 48 Hz), [2] = 3693/256 = 14,426 ms = **1124,0 lignes** sur 1625. C'est un temps, pas une taille ; le premier essai le LAISSE
  à 1124 lignes (écart possible : synchronisations, 2,6 ms environ). EC : pas de hauteur trouvée dans la fonction 0x43543dc8 (lecture partielle), laissé aussi.
- **Principe** : les données modifiées ne servent qu'au mode 0x19 (et à 7 et 0x2f pour la DFE) ; l'outil écrit en mode PHOTO (0x01), l'utilisateur passe en 24p, regarde, revient en
  photo, puis restauration. A1 (16:9) est sans effet en photo 3:2.
- **Écritures** : 1216 o en zone RAM (0x83fb8500, dont bloc 0x490, ligne DFE 40 o, second bloc 8 o) puis 9 étapes, 28 octets : objet DFE (8 o, 0x83fe9344), octet DFE
  0x436d0245, 4 octets de fenêtre (0x83fe9bbf/9bd3/9be7/9bfb), Camcore 0x83e7fe74 (4 o, donnée vivante 1124 → 1324), littéral 0x836ccd8c (4 o), A1 (2 o).
  Chaque étape relue ; restauration en ordre inverse, relue, 3 essais ; gardes à 150 et 180 s (restauration des 9 étapes, pas de la zone, alors sans effet).
- **Contrôles** : `emu_tout.py` (toutes les étapes ensemble : seul 0x19 change de bloc ; DFE : modes 7, 0x19, 0x2f ; rectangle 3:2 1986×1324) ; `test_patch_b.py` 14/14 cas sur faux appareil.
- **Risques restants** : circuits de capture programmés hors de la fonction PBL (non énumérés) ; 4 champs du bloc par interprétation ; 1393 (DFE) hypothèse ; littéral lu par
  le processeur en zone de code (cache non prouvé : si la copie périmée est lue, capteur et géométrie ne concordent plus) ; la zone a été vue libre à 3 instants seulement.

## 34. Résultat de l'essai B en visée (2026-11-29 04:02) : ÉCHEC, image figée
Faits : écritures conformes, mode 0x19 vu, flux calculé 1996×1324, rectangle 1986×1324, restauration relue d'origine ; pendant ce temps l'image était figée (OWNER), et elle
l'est restée en photo après restauration : le circuit de visée était donc bloqué, pas seulement les données. Extinction puis retrait de batterie : tout revenu.
Défauts de l'outil : aucun contrôle que l'image est vivante (mode et rectangle sont calculés par le logiciel) ; « TERMINE » affiché malgré le blocage.
Hypothèses NON départagées : (a) capteur à 1340 lignes mais géométrie/DFE d'origine ou l'inverse (cache) ; (b) durée ou format de trame refusés par le capteur ou le DFE (1393, 1340) ;
(c) AIF ou autre circuit en attente de données ; (d) champ resté à la valeur vidéo. **B ne sera pas rejoué tant qu'une cause n'est pas établie.** Décision à prendre par OWNER.

## 35. Cause probable du gel de B : registres DFE liés à la hauteur oubliés (PC, 2026-11-29)
`tools/dfe_regs.py` : dans les listes de registres DFE (0x436d3fdc), 12 demi-mots du mode vidéo suivent exactement N (lignes utiles + marges de trame, 1168 en vidéo) :
| Registre | Règle | Vidéo | B (N = 1368) | Adresse (listes) |
|---|---|---|---|---|
| 0xfc0a13e4 bas | N − 1 | 1167 | 1367 | 0x43bb966c |
| 0xfc0a1420 bas | N + 7 | 1175 | 1375 | 0x43bbcf9c |
| 0xfc0a1434, 143c bas | N + 2 | 1170 | 1370 | 0x43bbcfb4, 0x43bbcfc4 |
| 0xfc0a1454 bas | N − 1 | 1167 | 1367 | 0x43bbcff4 |
| 0xfc0a2620, 262c, 263c, 2640 bas | N + 2 | 1170 | 1370 | 0x43bbeb34, eb4c, eb5c, eb64 |
| 0xfc0a2720 bas | N + 2 | 1170 | 1370 | 0x43bbdd74 |
| 0xfc0a2748, 274c haut | N + 2 | 1170 | 1370 | 0x43bbddc4, 0x43bbddcc |
Les règles sont exactes sur 3 à 6 modes selon le registre (les modes 1a, 03, 01, 12, 0a, et 0f quand il est présent). Listes partagées par les 6 modes vidéo.
**B a laissé ces 12 registres à 1168 lignes** alors que le capteur en livrait 1368 : le circuit DFE attendait sans doute une autre fin de trame. C'est une HYPOTHÈSE très plausible, pas une preuve :
je ne peux pas faire tourner le DFE sur PC, et le gel peut avoir une autre cause (ou plusieurs). PFR (tampon 269 928 o) : probablement écarté (12 bits serrés : 250 236 o ;
en 16 bits la vidéo actuelle dépasserait déjà). Camcore : seule la hauteur (+0x3c) dépend de la hauteur. L'oubli de la vérification PFR en lecture (§26) reste une faute de méthode.
Autres valeurs liées à N ailleurs dans le firmware : PAS cherchées systématiquement.

## 36. Recherche systématique N/S/H et outil B corrigé (PC, 2026-11-29)
- `tools/scan_nsh.py` : 488 occurrences de valeurs proches de H = 1124, S = 1140, N = 1168 (données) ; la plupart sont des suites numérotées (tables de codes 0x43fe2xxx, 0x440xxxxx),
  des courbes (0x43cff000-0x43d1e000), ou appartiennent à d'autres modes (listes DFE de 0x03 et 0x0a : `dfe_own.py`). Aucune autre valeur propre au 24p trouvée que :
  fenêtre capteur, Camcore, bloc de géométrie, ligne DFE + second bloc, et les 12 registres DFE (§35). Tables SAD (0x43bd4ae0 : 1124/359 ; 0x43bd49b4 : 1143) : identiques pour
  toutes leurs lignes, rôle INCONNU, non modifiées. Constantes dans le code : aucune dans les modules de capture, et 0x4381adec (1170) est un numéro de ligne de message d’erreur, sans rapport.
  Limites : valeurs dérivées (divisées, combinées) non cherchées ; données calculées à l'exécution non cherchées.
- `patch_b.py` : 21 étapes, 76 octets (12 registres DFE ajoutés, `b_dfe12.py` vérifie les mots d'origine) + zone 1216 o. **Contrôle de vie** : statistiques 0x83f3e3a0 (64 o) relues
  4 fois à 1 s ; exigé vivant avant d'écrire ; si figé en 24p : restauration immédiate et message « retire la batterie ». Ce témoin n'est PAS encore validé sur l'appareil.
- Tests : `test_patch_b.py` 16/16 (la première passe avait un échec dû au faux appareil : index d'étape décalé, corrigé et revérifié) ; `emu_tout.py` cohérent.

## 37. Témoin de vie (lectures seules, 2026-11-29 04:25 et 04:26, sans patch)
- La zone de statistiques 0x83f3e3a0 est **à zéro** dans l'appareil (hypothèse du §36 fausse) ; le seul octet mouvant est le compteur 0x43f3e3d4 (0x83f3e3d4) :
  photo 750, 784, 818, 851 (+34, +34, +33 par lecture) ; vidéo 24p 3188, 3216, 3243, 3273 (+28, +27, +30). Cadence qui suit le débit d'images (environ 30/s puis 25/s, espacement réel des lectures un peu
  plus d'une seconde). Ce compteur est comparé par 0x439e2a50 : il compte des passages du module d'exposition, **pas** des images affichées ; son comportement pendant un gel est INCONNU.
- `patch_b.py` utilise maintenant ce compteur (4 lectures à 1 s, chacune doit avancer).

## 38. Recherches avant tout nouvel essai (PC, 2026-11-29)
- **Capteur** : parmi les 59 lignes de la matrice (pointeur en tête de ligne, données à +4), seules les 4 lignes de fenêtre suivent la hauteur.
- **DFE** (`derive.py`) : aucune autre valeur affine (moitié, quart, double, rationnel) en N, S ou H trouvée dans les listes du mode vidéo que les 12 du §35 ;
  0x436 (registres 0xfc0a12b4, 13d4) est constant dans tous les modes ; les 0x3ffe du mode vidéo sont des valeurs négatives (14 bits), sans hauteur. Limite : listes lues statiquement.
- **Attentes** : les attentes du code (« VD_Drive », « ImagerExecute », « VD_Sequence »…) ont un délai maximal, signalent puis continuent. Le logiciel ne se bloque donc pas de lui-même ;
  cohérent avec l'outil qui répondait pendant le gel, donc avec un blocage matériel. Aucun réarmement du capteur trouvé (recherche partielle).
- **Journal interne** : les messages sont envoyés à un autre processus (0x8f013a), aucun tampon lisible trouvé : l'idée de lire le journal après un gel est abandonnée.
- **Témoin de vie** : événement « CamOutV » (0x4378f2cc) → 0x43e9d768 (compteur à 0x83e9d768) ; à valider (`cam_vie2.py`, lecture seule).
- **Paliers** (`B_DS` = lignes ajoutées ; `build_b.py`) : 0 = **B-zéro** (bloc et lignes DFE identiques à l'original, 3 étapes : redirection seule, contrôlée octet par octet), 8 = **B-mini**
  (1148 lignes, départ 320, sortie 16:9 d'origine, sans A1), 200 = B complet. `test_patch_b.py` : 17/17 pour chaque palier. Le complet reproduit exactement le bloc précédent.

## 39. Témoins validés (lecture seule, 2026-11-29, sans patch, sans filmer)
| | Photo | Vidéo 24p |
|---|---|---|
| Exposition (0x83f3e3d4) | 37, 37, 36 | 29, 29, 32 |
| CamOutV (0x83e9d768) | 74, 74, 76 | 58, 58, 64 |
CamOutV va exactement deux fois plus vite, rapport photo/vidéo 1,25 environ (compatible avec 60 et 48 par seconde, lectures espacées de 1,2 s). Comportement pendant un gel INCONNU :
ces compteurs prouvent que la chaîne de contrôle tourne, pas que l'image affichée est juste. `patch_b.py` exige que les deux avancent avant d'écrire puis en 24p.

## 40. B-zéro (2026-11-29 11:48) : RÉUSSI
Zone 1216 o + 3 redirections (DFE objet, octet DFE, littéral de géométrie), valeurs d'origine. Mode 0x19, flux 1996×1124, rectangle 16:9 1996×1122, témoins vivants, restauration relue.
OWNER : image normale et vivante, tout normal ensuite. Conclusion limitée : la zone RAM et les redirections n'ont pas gêné ; cela ne démontre pas qu'elles ont été LUES par le circuit
(valeurs identiques), donc la question du cache reste ouverte.

## 41. B-mini (2026-11-29 12:04) : ÉCHEC, image gelée
Palier +8 lignes (S 1148, N 1176), 12 registres DFE, redirections, Camcore 1132, sans A1. Écritures relues conformes. Image gelée au passage en vidéo (OWNER), batterie retirée aussitôt ; connexion perdue,
pas de mesure de témoins exploitable (l'outil n'a rien affiché après « PASSE EN VIDEO » : on ne peut pas dire si le mode 0x19 a été vu ni si les compteurs ont tourné).
Comparaison : B-zéro (mêmes redirections, valeurs d'origine) était normal. Donc la redirection et la zone RAM ne suffisent pas à geler ; c'est le **changement de hauteur** (même de 8 lignes) qui
fige. Ce n'est donc PAS un simple débordement de tampon : soit la liste reste incomplète, soit le capteur/DFE refuse une fenêtre hors de ce que Sony emploie. Le gel ne départage pas.
Règle fixée avant l'essai : si B-mini gèle, on s'arrête. Les 12 registres (§35) n'étaient donc pas la seule cause du gel de B (ou pas la cause).

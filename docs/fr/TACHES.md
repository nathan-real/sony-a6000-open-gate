# Tâches
## Phase 1 (PC)
- [x] Firmware 3.21 vérifié et déballé
- [x] Modes capteur, fenêtre verticale, cadences compatibles
- [x] Recadrage capteur → vidéo (notes §11)
- [ ] Champs du bloc 0x43bb8854 à modifier (calcul + tampons mémoire)
- [ ] Effet du mode 0x03 en vidéo, étude statique
- [ ] Vérifier que la copie Camcore n'est pas recalculée (bascule PAL/NTSC)
- [ ] Sens de `ctx+0xb1` (0x1a ou 0x10)
- [x] Arrêt normal = `mem`, pas d'image WBI (notes §12.3) ; reste : lire Backup 0x510023
- [x] Tampons : contrôles de taille vérifiés, flux d'entrée sans stockage (notes §12.1) ; reste : modules hors contrôle (essai B bloqué)
- [x] Essai A : pilote capteur et AF/AE passés en revue (notes §12.2)
## Phase 2 (appareil, accord avant chaque commande)
- [x] Tweak installé, telnet et ADB activés (par OWNER)
- [x] Connexion Wi-Fi, sonde
- [x] Sauvegarde des réglages (7 fichiers)
- [x] 0x510023 lu dans la copie : 02
- [x] Lectures système
- [x] DmmConfig.bin : 0x294/0x295/0x297 décodés ; reste l'extent 0x55 (PFR)
- [x] `/proc/cmdline` lu
- [x] Phase 3 : octets des deux patchs de l'essai A conformes en RAM
- [x] Phase 3 : états photo et vidéo lus (24p : mode 0x19, format 3, aspect 0)
- [x] Phase 3 : état film (24p)
- [x] Phase 3 : état vidéo 30p : 0x1a, format 2, aspect 0
- [x] Phase 4 : outil A1 écrit et testé sur PC (16/16)
- [x] Phase 4 : répétition à blanc (RAM conforme, encodage OK, garde survit à la coupure)
- [ ] Retirer la batterie 10 s avant A1 (nettoie les shells laissés par nos connexions), puis réactiver telnet
- [x] Incident 2 (batterie) : deux tests normaux, non reproduit, cause non établie
- [x] Phase 4 : A1 écrit, relu, restauré, relu (effet à l'image non observé)
- [x] Phase 4 : A1 bis : effet mesuré en RAM, conforme à l'émulateur
- [x] Phase 4 : A2 par la liste de modes (donnée) : outil écrit et testé sur PC
- [x] Phase 4 : A2 seul : flux 1728×800 mesuré, restauré
- [x] Phase 4 : A2 : logiciel OK, image mauvaise → abandonné (notes §18)
- [x] Étude PC : C1/C2, outil patch_c.py (C2 verrouillé)
- [x] C1 sur l'appareil : 0x03 en visée photo, image sans défaut vu
- [x] C2 : outil prêt et testé sur PC (18/18)
- [x] C2 seul sur l'appareil : mode 0x03 pris et rendu (image sans défaut vu)
- [x] C2 + A1 : outil prêt et testé sur PC (12/12)
- [x] C2 + A1 sur l'appareil, sans filmer : rectangle 1727×800 mesuré, restauré (image : 3:2 pleine hauteur vu, sans défaut)
- [x] Outil « film » : écrit et testé sur PC
- [x] C2 + A1 en filmant : **premier clip 3:2** (C0079.MP4, sans erreur)
- [ ] Vrai indicateur d'enregistrement : étalonnage `rec_watch.py` (lecture seule, sans patch) — accord à demander, puis l'intégrer à patch_combo
- [ ] Clip de référence 16:9 et clip 3:2, même cadrage, pour mesurer le champ et la netteté
- [ ] Essai B (1996×1324, meilleure netteté) : toujours bloqué
## Phases 3 à 5
- [ ] Voir le brief
## Objectif rappelé par OWNER (2026-11-29)
Open Gate **avec une meilleure résolution que maintenant**, idéalement mieux que la vidéo de base. C2 + A1 (800 lignes) = étape de faisabilité, pas la cible.
- [ ] Essai B : trouver qui alloue les tampons VATR/IDT (param_2+0xb4/+0xb8, +0xc4) et leur taille ; séparer la DFE de 0x19 ; rôle des 15 champs inexpliqués
- [x] Essai B point 1 (première passe, NOTES §28) : VATR et détection bornés
- [ ] Essai B : canal 0x11 (valeur de param+0x74 en vidéo), canal 0x13, transferts SPC/VFX/0x33-0x3a, circuits hors PBL ; lecture seule proposée (5 lignes)
- [x] Essai B : lecture seule des 5 lignes (canal 0x11 inactif en attente 24p ; limite conforme)
- [ ] Essai B restant : canal 0x13, circuits hors PBL, DFE partagée, 15 champs, zone RAM
- [x] Essai B : DFE (solution candidate sur l'octet 0x436d0245, NOTES §30)
- [x] Essai B : champs 0x264/0x266, 0x26c et 0x2d4 (NOTES §31), build_b à jour
- [ ] Essai B : canal 0x13, lecture seule (zone RAM, drapeau 0x43fa7d50, octets DFE d'origine)
- [x] Essai B : lectures `cam_b6.py` en 3 instants (NOTES §32)
- [x] Essai B : LC, plan, outil `patch_b.py`, tests 14/14 (NOTES §33)
- [x] Essai B en visée fait 04:02 : ÉCHEC, image figée, appareil revenu après coupure (NOTES §34) ; risque restant : circuits hors PBL
- [x] Backup.bin recopié et comparé : valide, pas de corruption visible
- [x] Cause probable du gel : 12 registres DFE oubliés (NOTES §35), non prouvée
- [x] Recherche systématique (NOTES §36) ; `patch_b.py` corrigé, tests 16/16
- [x] Témoin de vie : compteur 0x83f3e3d4 (NOTES §37), outil mis à jour
- [x] Recherches complémentaires et paliers (NOTES §38)
- [x] Témoins validés en photo et vidéo (NOTES §39)
- [x] B-zéro fait 11:48, réussi (NOTES §40)
- [x] B-mini fait 12:04 : ÉCHEC, image gelée (NOTES §41). Voie B arrêtée sauf décision contraire de OWNER avec élément nouveau
- [x] Appareil revenu (OWNER), Backup.bin recopié et valide après B-mini
> Les lignes « Essai B » non cochées plus haut sont remplacées par NOTES §34 à §40.

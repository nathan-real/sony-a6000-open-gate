# Reprise du projet (à lire en premier après le brief `a6000-open-gate-claude-code.md`)
Dernière mise à jour : 2026-11-29, après B-mini (échec). Répondre en français, simplement (OWNER n'est pas développeur de firmware).

## Où on en est
- **C2 + A1 : FONCTIONNE** (3:2 filmé, clip `Tests videos/C0079.MP4`), vidéo **30p**, 800 lignes étirées (plus doux). Outil `tools/patch_combo.py` ; son témoin d'enregistrement (+0x2c) est FAUX.
- **But de OWNER** : Open Gate plus net que C2 + A1, idéalement mieux que la vidéo de base. Cible réaliste : **essai B** (24p, mode 0x19, capteur 1996×1324, sortie 3:2).
- **B complet, 1er essai (29/11 04:02) : ÉCHEC.** Image figée en vidéo puis en photo, malgré restauration relue. Revenu après interrupteur OFF puis batterie. `Backup.bin` recopié : valide.
- **Cause probable, non prouvée** : 12 registres DFE liés à N = 1168 oubliés (NOTES §35). Ajoutés depuis à l'outil. Recherche systématique faite, avec limites (NOTES §36, §38).
- **B-zéro (29/11 11:48) : RÉUSSI.** Redirections et zone RAM avec valeurs d'origine ; OWNER : « image normale et vivante, tout est normal maintenant ». Ne prouve rien sur la géométrie.
- **B-mini (29/11 12:04) : ÉCHEC, image gelée** au passage en vidéo, batterie retirée (NOTES §41). Donc changer la hauteur, même de 8 lignes, suffit à geler.
- **Voie B arrêtée** (règle fixée avant : B-mini gèle = stop). Reprendre seulement avec une idée nouvelle établie sur PC, et un nouvel accord. Reste : C2 + A1 (mesurer champ et netteté, usage pratique).
- Appareil revenu normal après B-mini (OWNER) ; `Backup.bin` recopié à 12:08, valide.

## Lancer un palier (accord de OWNER obligatoire, un par palier)
Palier par variable `B_DS` : 0 = B-zéro (« ECRIRE B ZERO »), 8 = B-mini (« ECRIRE B MINI »), 200 = complet (« ECRIRE B »).
Sans `--accord` : affiche le plan. Tests : `B_DS=8 .venv/Scripts/python tools/test_patch_b.py` (17 cas, 0 échec attendu) ; contrôle d'ensemble `tools/emu_tout.py`.
Lancement **en arrière-plan**, sortie dans `dumps/B-live.txt`, en surveillant « PASSE EN VIDEO » puis « REVIENS EN PHOTO » pour prévenir OWNER à temps (sa commande ne s'affiche pas en direct) :
`(B_DS=8 PYTHONUNBUFFERED=1 .venv/Scripts/python -u tools/patch_b.py CAMERA_IP --accord "ECRIRE B MINI" > dumps/B-live.txt 2>&1 &)` (effacer l'ancien fichier avant).
Déroulé : écriture en PHOTO 3:2 → OWNER passe en vidéo 24p sans filmer → 15 s de regard → retour photo → restauration relue. Gardes à 150 et 180 s. **Ne pas filmer.**
Témoins de vie : 0x83f3e3d4 (exposition) et 0x83e9d768 (CamOutV), validés en lecture seule ; leur comportement pendant un gel est inconnu : l'œil de OWNER prime.

## Règles convenues en plus du brief (toujours en vigueur)
1. Accord de OWNER avant **chaque** lecture/écriture/essai, sur la liste exacte annoncée ; un accord ne s'étend pas au suivant.
2. Adresses précises seulement ; jamais `/sys/power/state` en écriture ; pas de lecture près de 0xF0020000 ; pas de ptrace des processus système.
3. Avant toute écriture RAM : relire `0x510023` de Backup.bin (doit être ≠ 1 ; lu : 02), vérifier les octets d'origine, relire après écriture et après restauration.
4. **Image figée ou restauration non confirmée : retrait DIRECT de la batterie** (voyant d'accès éteint), sans interrupteur. Le 29/11, mon titre « éteins » a fait éteindre avant : l'écrire sans ambiguïté.
   Sinon : interrupteur OFF, voyant éteint, puis retrait. Ne pas appuyer sur déclencheur, film ou molette pendant un essai, sauf si l'essai le demande.
5. Ne pas surestimer : valeurs logicielles ≠ image réelle ; dire « probable » ou « non prouvé » ; signaler ses erreurs.
6. Ne pas publier le firmware Sony, les copies mémoire ni les réglages (Wi-Fi, numéro de série) ; `dumps/`, `firmware/`, `refs/`, `Tests videos/` restent hors Git. Aucune donnée personnelle vers l'extérieur.
7. Risque restant de B à redire avant chaque palier : circuits écrivant en RAM hors de la fonction étudiée, effet possible sur les réglages enregistrés à l'extinction.

## Appareil et accès
a6000 3.21 acheté au Japon (J1), **NTSC, XAVC S** ; réglage habituel 24p 50M ; C2 + A1 exige **30p 50M**, B exige **24p 50M**. Telnet Wi-Fi (OpenMemories Tweak, port 23), IP CAMERA_IP (peut changer). Veille 30 min.
Lectures : `dd if=/dev/mem … | chroot /android /system/bin/hd /proc/self/fd/0` (pas de binaire brut). Git Bash : `MSYS_NO_PATHCONV=1` pour les chemins `/setting`. Python : `.venv/Scripts/python`.
Les heredocs divisent les antislashs : utiliser chr(10), chr(92).

## Où trouver quoi
`docs/NOTES-phase1.md` (technique, §1 à §39 ; §26–§39 = essai B ; certaines sections corrigées par une suivante), `docs/JOURNAL.md` (tous les essais), `docs/TACHES.md`, `docs/PLAN-essaiA.md`.
Outils B : `build_b.py` (bloc de géométrie), `b_dfe12.py` (registres DFE), `patch_b.py`, `test_patch_b.py`, `emu_tout.py`, `cam_vie2.py`, `cam_b6.py`, `verif_gen.py`, `dfe_regs.py`.
À faire aussi : clip de référence 16:9 / 3:2 au même cadrage, vrai indicateur d'enregistrement (`rec_watch.py`, lecture seule, prêt).

## Partage public (préparé, pas publié)
`tools/make_public.py` fabrique `publication/` (copie anonymisée par liste autorisée + contrôle de fuites ; textes anglais dans `pub_src/`). Toujours relancer avant publication ; ne jamais publier le dossier principal (firmware, `tools/dec/`, dumps).
Après publication, conserver `publication/.git` : le script le préserve.

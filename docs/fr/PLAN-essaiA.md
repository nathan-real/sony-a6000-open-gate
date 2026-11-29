# Plan de l'essai A (NTSC 30p) — RIEN N'EST APPLIQUÉ
Tout est en RAM. Retour à l'origine : retirer la batterie 10 s (l'interrupteur ne suffit peut-être pas).

## A1 — aspect seul (premier patch : inoffensif et visible)
- 1 octet : physique 0x8354ab0a, `21` → `1b`. C'est une table lue comme donnée (pas une instruction).
- Capteur, mode et tampons inchangés. Effet attendu (calculé en émulateur) : zone source 1686×1124 au lieu de 1996×1122, donc image **recadrée sur les
  côtés et étirée en largeur**. Cela valide la chaîne écriture → effet → restauration.
## A2 — mode capteur (ANCIENNE version, par instruction : REMPLACÉE par la liste, voir §16 des notes)
- 1 octet : physique 0x8380ec96, `1a` → `03`. Instruction : effet incertain à cause du cache d'instructions. Attendu : zone 1727×800, toute la hauteur.
- Seulement en visée photo au moment de l'écriture, puis passage en vidéo pour que le mode soit relu.

## Avant chaque écriture (si un point échoue : on abandonne sans rien écrire)
1. Version 3.21 (menu) ; 16 octets autour de la cible identiques au fichier officiel.
2. 0x510023 relu dans Backup.bin : doit être différent de 1.
3. Batterie bien chargée, veille 30 min, appareil hors enregistrement.
## Pendant
4. Garde automatique lancée d'abord dans l'appareil : remet l'octet d'origine après 60 s, même si le PC ou le Wi-Fi se coupe.
5. Écriture d'un seul octet, relecture immédiate ; si différent : restauration et arrêt.
6. Observation par OWNER, puis restauration et relecture.
## Arrêt immédiat
Écran gelé, message d'erreur, bruit inhabituel : retirer la batterie.
## Risques connus
Blocage de la vidéo ou redémarrage (RAM seule). Non prouvé : absence totale de conséquence persistante. Les zones WBI ne contiennent pas ces octets.
## À faire sur PC avant A1
- Écrire l'outil de patch (adresse et valeurs fixes) et le tester sur un faux appareil : cas normal, octet inattendu, coupure réseau, relecture fausse.

## Outil A1 (écrit et testé sur PC)
- `tools/patch_a1.py` : écrit un **demi-mot** (2 octets, `21 29` → `1b 29`) car `dd` de l'appareil a déjà servi ainsi (nicolvus) et que l'adresse
  dépasse 2 Go ; seul le premier octet change. Écart avec « un seul octet » du plan : le second est réécrit à l'identique.
- Gardes à 60 s et 90 s, vérifiées vivantes avant l'écriture. Encodage des octets vérifié sur l'appareil avant l'écriture.
- Limites des tests PC : le shell est bash et non l'ash de l'appareil ; la survie des gardes à la coupure telnet et l'effet de `dd` sur `/dev/mem`
  (cache) ne sont pas vérifiables sur PC.
## Répétition à blanc proposée avant A1 (aucune écriture en mémoire)
Lire 16 octets cibles, relire 0x510023, vérifier l'encodage, lancer une garde factice (`sleep` seul), se déconnecter, se reconnecter, vérifier qu'elle vit.

## Retrait de batterie (ajout après l'incident 2)
/setting est monté en écriture : couper le courant pendant que l'appareil enregistre ses réglages est un risque en soi, avec ou sans patch.
Ordre normal : restaurer par l'outil → relire → interrupteur OFF → attendre l'extinction du voyant → retirer la batterie 10 s.
Retrait direct, appareil allumé : seulement si l'écran est gelé ou si la restauration n'est pas confirmée.

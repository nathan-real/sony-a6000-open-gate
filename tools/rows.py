import sys; sys.path.insert(0,'tools')
from fw import *
# appels bl au chargeur 43ae8648 : rien a lire dans l'image (table remplie au demarrage)
print('table 43e94f38 dans le fichier, octets non nuls :', sum(1 for x in b(0x43e94f38,0x2f4) if x))

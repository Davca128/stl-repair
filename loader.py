# loader.py
import os
import numpy as np
from stl import mesh

def nacti_stl(cesta):
    """
    Načte STL soubor z dané cesty a vrátí mesh objekt.
    
    Parametry:
        cesta (str): Cesta k STL souboru.
    
    Vrací:
        stl.mesh.Mesh: Načtený mesh objekt.
    
    Výjimky:
        FileNotFoundError: Pokud soubor neexistuje.
        ValueError: Pokud soubor nemá příponu .stl.
    """
    # Kontrola existence souboru
    if not os.path.isfile(cesta):
        raise FileNotFoundError(f"Soubor '{cesta}' neexistuje.")
    
    # Kontrola přípony (case-insensitive)
    if not cesta.lower().endswith('.stl'):
        raise ValueError(f"Soubor '{cesta}' nemá příponu .stl.")
    
    # Načtení STL souboru
    nacteny_mesh = mesh.Mesh.from_file(cesta)
    
    # Základní informace o meshi
    pocet_trojuhelniku = len(nacteny_mesh.vectors)
    # Získání unikátních vrcholů pro přibližný počet
    vrcholy = nacteny_mesh.vectors.reshape(-1, 3)
    unikatni_vrcholy = np.unique(vrcholy, axis=0)
    pocet_vrcholu = len(unikatni_vrcholy)
    
    print(f"Načten STL soubor: {cesta}")
    print(f"  Počet trojúhelníků: {pocet_trojuhelniku}")
    print(f"  Počet unikátních vrcholů: {pocet_vrcholu}")
    
    return nacteny_mesh

# Jednoduchý test, když soubor spustíš přímo
if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Použití: python loader.py cesta/k/souboru.stl")
    else:
        try:
            mesh_obj = nacti_stl(sys.argv[1])
            print("Načtení proběhlo úspěšně.")
        except Exception as e:
            print(f"Chyba: {e}")
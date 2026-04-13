# analyzer.py
import numpy as np
import trimesh

def analyzuj_mesh(mesh_stl):
    """
    Provede analýzu STL meshe a detekuje chyby.
    
    Parametry:
        mesh_stl: Objekt načtený pomocí numpy-stl (stl.mesh.Mesh).
    
    Vrací:
        dict: Slovník obsahující:
            - 'watertight' (bool): True pokud je mesh vodotěsný.
            - 'non_manifold_edges' (list): Seznam ne-manifold hran.
            - 'inverted_normals' (list): Indexy trojúhelníků se špatnou orientací.
            - 'volume' (float): Objem meshe.
            - 'surface_area' (float): Povrchová plocha.
            - 'trimesh_object' (trimesh.Trimesh): Konvertovaný objekt pro další použití.
    """
    # Převedení numpy-stl objektu na trimesh.Trimesh
    vertices = mesh_stl.vectors.reshape(-1, 3)
    # Odstranění duplicitních vrcholů pro vytvoření indexovaného meshe
    unique_verts, faces = np.unique(vertices, axis=0, return_inverse=True)
    faces = faces.reshape(-1, 3)
    
    mesh = trimesh.Trimesh(vertices=unique_verts, faces=faces, process=False)
    
    # 1. Kontrola vodotěsnosti
    watertight = mesh.is_watertight
    
    # 2. Detekce non-manifold hran
    # trimesh má metodu pro ne-manifold hrany
    non_manifold_edges = mesh.edges[trimesh.grouping.group_rows(mesh.edges_sorted, require_count=3)]
    non_manifold_edges = non_manifold_edges.tolist()
    
    # 3. Detekce špatně otočených normál
    # Zkontrolujeme konzistenci orientace ploch
    if len(mesh.faces) > 0 and not mesh.is_winding_consistent:
        # Najdeme plochy s opačnou orientací vůči okolí
        # Využijeme face_adjacency – úhel mezi normálami > 90° indikuje inverzi
        inverted = mesh.faces[mesh.face_adjacency[mesh.face_adjacency_angles > np.radians(90)]]
        inverted_normals = np.unique(inverted.flatten()).tolist()
    else:
        inverted_normals = []
    
    # 4. Výpočet objemu a povrchu
    volume = mesh.volume if watertight else 0.0  # Objem je přesný jen pro vodotěsné meshe
    surface_area = mesh.area
    
    # Shrnutí do slovníku
    vysledek = {
        'watertight': watertight,
        'non_manifold_edges': non_manifold_edges,
        'inverted_normals': inverted_normals,
        'volume': volume,
        'surface_area': surface_area,
        'trimesh_object': mesh  # Předáme dál pro repairer a optimizer
    }
    
    return vysledek

# Pro samostatné testování
if __name__ == "__main__":
    from loader import nacti_stl
    import sys
    
    if len(sys.argv) != 2:
        print("Použití: python analyzer.py cesta/k/souboru.stl")
    else:
        try:
            mesh_stl = nacti_stl(sys.argv[1])
            analyza = analyzuj_mesh(mesh_stl)
            print("\nVýsledky analýzy:")
            print(f"  Vodotěsný: {'Ano' if analyza['watertight'] else 'Ne'}")
            print(f"  Počet non-manifold hran: {len(analyza['non_manifold_edges'])}")
            print(f"  Počet invertovaných normál: {len(analyza['inverted_normals'])}")
            print(f"  Objem: {analyza['volume']:.4f}")
            print(f"  Povrch: {analyza['surface_area']:.4f}")
        except Exception as e:
            print(f"Chyba: {e}")
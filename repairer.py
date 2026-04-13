# repairer.py
import trimesh
import numpy as np
import os

def oprav_mesh(trimesh_obj, analyza):
    """
    Opraví mesh na základě výsledků analýzy.
    """
    mesh = trimesh_obj.copy()
    opravy_provedeny = []
    
    # 1. Odstranění duplicitních vrcholů a trojúhelníků
    if len(mesh.vertices) > 0:
         mesh.merge_vertices()
    _, unique_indices = np.unique(np.sort(mesh.faces, axis=1), axis=0, return_index=True)
    mesh.update_faces(unique_indices)
    opravy_provedeny.append("Odstraněny duplicitní vrcholy/trojúhelníky")
    
    # 2. Oprava špatně otočených normál
    if analyza['inverted_normals']:
        mesh.fix_normals()
        opravy_provedeny.append("Opraveny špatně otočené normály")
    
    # 3. Vyplnění děr
    if not analyza['watertight']:
        mesh.fill_holes()
        opravy_provedeny.append("Vyplněny díry")
    
    # 4. Oprava non-manifold hran
    if analyza['non_manifold_edges']:
        mesh.remove_degenerate_faces()
        mesh.remove_infinite_values()
        mesh.fix_normals()
        parts = mesh.split(only_watertight=False)
        if parts:
            mesh = parts[0]
        mesh.merge_vertices()
        opravy_provedeny.append("Opraveny non-manifold hrany")
    
    # 5. Finální vyčištění
    mesh.remove_unreferenced_vertices()
    
    print("Provedené opravy:")
    for oprava in opravy_provedeny:
        print(f"  - {oprava}")
    
    return mesh

if __name__ == "__main__":
    from loader import nacti_stl
    from analyzer import analyzuj_mesh
    import sys
    
    if len(sys.argv) != 2:
        print("Použití: python repairer.py cesta/k/souboru.stl")
    else:
        try:
            mesh_stl = nacti_stl(sys.argv[1])
            analyza = analyzuj_mesh(mesh_stl)
            print("\nPůvodní analýza:")
            print(f"  Vodotěsný: {'Ano' if analyza['watertight'] else 'Ne'}")
            print(f"  Non-manifold hran: {len(analyza['non_manifold_edges'])}")
            print(f"  Invertované normály: {len(analyza['inverted_normals'])}")
            
            print("\nProvádím opravy...")
            opraveny_mesh = oprav_mesh(analyza['trimesh_object'], analyza)
            
            print("\nStav po opravě:")
            print(f"  Vodotěsný: {'Ano' if opraveny_mesh.is_watertight else 'Ne'}")
            print(f"  Počet trojúhelníků: {len(opraveny_mesh.faces)}")
            print(f"  Objem: {opraveny_mesh.volume:.4f}")
            
            os.makedirs("output", exist_ok=True)
            output_path = "output/opraveno.stl"
            opraveny_mesh.export(output_path)
            print(f"\nOpravený mesh uložen do: {output_path}")
            
        except Exception as e:
            print(f"Chyba: {e}")
            import traceback
            traceback.print_exc()
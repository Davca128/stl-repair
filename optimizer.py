# optimizer.py
import trimesh
import os

# Konstanty pro ochranu
MIN_FACES_FOR_DECIMATION = 100      # pod touto hodnotou nedecimujeme vůbec
MIN_FACES_ABSOLUTE = 12             # absolutní minimum (pro kostku 12)
SAFE_REDUCTION_RATIO = 0.2          # ponecháme aspoň 20% původních trojúhelníků

def optimalizuj_mesh(trimesh_obj, cilove_procento=50):
    """
    Zjednoduší mesh na zadané procento původního počtu trojúhelníků.
    Obsahuje ochranu proti degradaci u malých modelů.
    """
    mesh = trimesh_obj.copy()
    puvodni_pocet = len(mesh.faces)
    
    # --- Ochrana 1: Model je příliš malý pro smysluplnou decimaci ---
    if puvodni_pocet < MIN_FACES_FOR_DECIMATION:
        print(f"  Model má pouze {puvodni_pocet} trojúhelníků (< {MIN_FACES_FOR_DECIMATION}).")
        print("  Optimalizace přeskočena, vracím původní mesh.")
        return mesh
    
    if cilove_procento >= 100:
        print("Cílové procento >= 100, optimalizace přeskočena.")
        return mesh
    
    cilovy_pocet_raw = int(puvodni_pocet * cilove_procento / 100.0)
    
    # --- Ochrana 2: Zajistíme minimální smysluplný počet ---
    cilovy_pocet = max(cilovy_pocet_raw, MIN_FACES_ABSOLUTE)
    
    # --- Ochrana 3: Nedovolíme redukci pod bezpečný poměr ---
    minim_pocet_bezpecny = int(puvodni_pocet * SAFE_REDUCTION_RATIO)
    if cilovy_pocet < minim_pocet_bezpecny:
        print(f"  Varování: Cílový počet {cilovy_pocet} je méně než {SAFE_REDUCTION_RATIO*100:.0f}% původního počtu.")
        print(f"  Upravuji cíl na bezpečnou hodnotu: {minim_pocet_bezpecny}")
        cilovy_pocet = minim_pocet_bezpecny
    
    # Ochrana 4: Pokud je cíl větší nebo roven původnímu, nedecimujeme
    if cilovy_pocet >= puvodni_pocet:
        print("  Cílový počet je stejný nebo vyšší než původní, optimalizace přeskočena.")
        return mesh
    
    print(f"Původní počet trojúhelníků: {puvodni_pocet}")
    print(f"Cílový počet trojúhelníků:   {cilovy_pocet} ({cilove_procento}% požadováno, upraveno bezpečnostními limity)")
    
    try:
        mesh = mesh.simplify_quadric_decimation(face_count=cilovy_pocet)
    except Exception as e:
        print(f"  Optimalizace selhala: {e}")
        print("  Vracím nezměněný mesh.")
        return mesh
    
    # Odstranění degenerovaných ploch
    try:
        valid_faces = mesh.nondegenerate_faces()
        mesh.update_faces(valid_faces)
    except AttributeError:
        pass
    
    mesh.remove_unreferenced_vertices()
    
    konecny_pocet = len(mesh.faces)
    redukce = (1 - konecny_pocet / puvodni_pocet) * 100
    print(f"Konečný počet trojúhelníků:  {konecny_pocet}")
    print(f"Redukce: {redukce:.1f}%")
    
    return mesh

if __name__ == "__main__":
    from loader import nacti_stl
    from analyzer import analyzuj_mesh
    from repairer import oprav_mesh
    import sys
    
    if len(sys.argv) < 2:
        print("Použití: python optimizer.py cesta/k/souboru.stl [procento]")
        print("  procento: volitelné, výchozí 50")
    else:
        cesta = sys.argv[1]
        procento = float(sys.argv[2]) if len(sys.argv) > 2 else 50.0
        
        try:
            mesh_stl = nacti_stl(cesta)
            analyza = analyzuj_mesh(mesh_stl)
            opraveny_mesh = oprav_mesh(analyza['trimesh_object'], analyza)
            
            print("\n--- Optimalizace ---")
            optimalizovany = optimalizuj_mesh(opraveny_mesh, procento)
            
            os.makedirs("output", exist_ok=True)
            nazev = os.path.splitext(os.path.basename(cesta))[0]
            output_path = f"output/{nazev}_optimized_{procento}p.stl"
            optimalizovany.export(output_path)
            print(f"\nOptimalizovaný mesh uložen do: {output_path}")
            
        except Exception as e:
            print(f"Chyba: {e}")
            import traceback
            traceback.print_exc()
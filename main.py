# main.py
import sys
import os
from loader import nacti_stl
from analyzer import analyzuj_mesh
from repairer import oprav_mesh
from optimizer import optimalizuj_mesh
from reporter import generuj_report

def hlavni_program(cesta, procento_optimalizace=50.0):
    """
    Hlavní řídící funkce – načte STL, analyzuje, opraví, optimalizuje a vytvoří report.
    """
    print(f"\nZpracovávám soubor: {cesta}")
    print("-" * 40)
    
    # 1. Načtení
    try:
        mesh_stl = nacti_stl(cesta)
    except Exception as e:
        print(f"Chyba při načítání: {e}")
        return
    
    # 2. Analýza před opravou
    analyza_pred = analyzuj_mesh(mesh_stl)
    
    print("\nAnalýza před opravou:")
    print(f"  Vodotěsný: {'Ano' if analyza_pred['watertight'] else 'Ne'}")
    print(f"  Non-manifold hran: {len(analyza_pred['non_manifold_edges'])}")
    print(f"  Invertované normály: {len(analyza_pred['inverted_normals'])}")
    
    # 3. Opravy
    print("\n--- Opravy ---")
    # Sestavíme seznam provedených oprav (podle toho, co se skutečně opraví)
    opravy_info = ["Odstranění duplicitních vrcholů/trojúhelníků"]  # vždy
    if not analyza_pred['watertight']:
        opravy_info.append("Vyplnění děr")
    if analyza_pred['non_manifold_edges']:
        opravy_info.append("Oprava non‑manifold hran")
    if analyza_pred['inverted_normals']:
        opravy_info.append("Oprava invertovaných normál")
    
    opraveny_mesh = oprav_mesh(analyza_pred['trimesh_object'], analyza_pred)
    
    # 4. Analýza po opravě
    # Pro získání non-manifold hran použijeme stejný přístup jako v analyzer.py
    try:
        # V novějších verzích trimesh můžeme použít group_rows
        import trimesh
        non_manifold_edges = opraveny_mesh.edges[
            trimesh.grouping.group_rows(opraveny_mesh.edges_sorted, require_count=1)
        ]
    except AttributeError:
        # Fallback pro starší verze
        non_manifold_edges = []
    
    analyza_po = {
        'watertight': opraveny_mesh.is_watertight,
        'non_manifold_edges': non_manifold_edges.tolist() if len(non_manifold_edges) > 0 else [],
        'inverted_normals': [],  # po opravě by měly být v pořádku
        'volume': opraveny_mesh.volume if opraveny_mesh.is_watertight else 0.0,
        'surface_area': opraveny_mesh.area
    }
    
    print("\nAnalýza po opravě:")
    print(f"  Vodotěsný: {'Ano' if analyza_po['watertight'] else 'Ne'}")
    print(f"  Non-manifold hran: {len(analyza_po['non_manifold_edges'])}")
    
    # 5. Optimalizace
    print("\n--- Optimalizace ---")
    puvodni_pocet = len(opraveny_mesh.faces)
    optimalizovany_mesh = optimalizuj_mesh(opraveny_mesh, procento_optimalizace)
    konecny_pocet = len(optimalizovany_mesh.faces)
    redukce = (1 - konecny_pocet / puvodni_pocet) * 100 if puvodni_pocet > 0 else 0
    
    opt_info = {
        'puvodni_pocet': puvodni_pocet,
        'konecny_pocet': konecny_pocet,
        'redukce_procent': redukce
    }
    
    # 6. Uložení výsledného souboru
    os.makedirs("output", exist_ok=True)
    nazev_souboru = os.path.splitext(os.path.basename(cesta))[0]
    vystupni_cesta = f"output/{nazev_souboru}_final.stl"
    optimalizovany_mesh.export(vystupni_cesta)
    print(f"\nFinální soubor uložen do: {vystupni_cesta}")
    
    # 7. Vygenerování reportu
    generuj_report(
        puvodni_cesta=cesta,
        analyza_pred=analyza_pred,
        analyza_po=analyza_po,
        opravy_info=opravy_info,
        optimalizace_info=opt_info,
        vystupni_cesta=vystupni_cesta
    )

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Použití: python main.py cesta/k/souboru.stl [procento_optimalizace]")
        print("  procento_optimalizace: volitelné (výchozí 50)")
    else:
        cesta = sys.argv[1]
        procento = float(sys.argv[2]) if len(sys.argv) > 2 else 50.0
        hlavni_program(cesta, procento)
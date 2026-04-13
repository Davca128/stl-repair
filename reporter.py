# reporter.py
import json
import os
from datetime import datetime

def generuj_report(puvodni_cesta, analyza_pred, analyza_po, opravy_info, optimalizace_info, vystupni_cesta):
    """
    Vytvoří přehledný report do terminálu a uloží ho jako JSON.
    
    Parametry:
        puvodni_cesta (str): Cesta k původnímu STL souboru.
        analyza_pred (dict): Výsledky analýzy před opravou.
        analyza_po (dict): Výsledky analýzy po opravě.
        opravy_info (list): Seznam provedených oprav (texty).
        optimalizace_info (dict): Info o optimalizaci (původní počet, konečný počet, redukce %).
        vystupni_cesta (str): Cesta, kam byl uložen finální soubor.
    
    Vrací:
        dict: Slovník s reportem (stejný jako JSON).
    """
    
    # Vytvoření reportu jako slovníku
    report = {
        "cas": datetime.now().isoformat(),
        "vstupni_soubor": puvodni_cesta,
        "vystupni_soubor": vystupni_cesta,
        "analyza_pred_opravou": {
            "watertight": analyza_pred['watertight'],
            "non_manifold_hrany": len(analyza_pred['non_manifold_edges']),
            "invertovane_normaly": len(analyza_pred['inverted_normals']),
            "objem": analyza_pred['volume'],
            "povrch": analyza_pred['surface_area']
        },
        "opravy_provedeny": opravy_info,
        "analyza_po_oprave": {
            "watertight": analyza_po['watertight'],
            "non_manifold_hrany": len(analyza_po['non_manifold_edges']),
            "invertovane_normaly": len(analyza_po['inverted_normals']),
            "objem": analyza_po['volume'],
            "povrch": analyza_po['surface_area']
        },
        "optimalizace": {
            "puvodni_pocet_trojuhelniku": optimalizace_info['puvodni_pocet'],
            "konecny_pocet_trojuhelniku": optimalizace_info['konecny_pocet'],
            "redukce_procent": optimalizace_info['redukce_procent']
        }
    }
    
    # Výpis do terminálu
    print("\n" + "="*60)
    print("                        REPORT ZPRACOVÁNÍ")
    print("="*60)
    print(f"Čas: {report['cas']}")
    print(f"Vstupní soubor: {report['vstupni_soubor']}")
    print(f"Výstupní soubor: {report['vystupni_soubor']}")
    
    print("\n--- Analýza před opravou ---")
    print(f"  Vodotěsný: {'Ano' if report['analyza_pred_opravou']['watertight'] else 'Ne'}")
    print(f"  Non‑manifold hran: {report['analyza_pred_opravou']['non_manifold_hrany']}")
    print(f"  Invertovaných normál: {report['analyza_pred_opravou']['invertovane_normaly']}")
    print(f"  Objem: {report['analyza_pred_opravou']['objem']:.4f}")
    print(f"  Povrch: {report['analyza_pred_opravou']['povrch']:.4f}")
    
    print("\n--- Provedené opravy ---")
    if opravy_info:
        for oprava in opravy_info:
            print(f"  - {oprava}")
    else:
        print("  Žádné opravy nebyly potřeba.")
    
    print("\n--- Analýza po opravě ---")
    print(f"  Vodotěsný: {'Ano' if report['analyza_po_oprave']['watertight'] else 'Ne'}")
    print(f"  Non‑manifold hran: {report['analyza_po_oprave']['non_manifold_hrany']}")
    print(f"  Invertovaných normál: {report['analyza_po_oprave']['invertovane_normaly']}")
    print(f"  Objem: {report['analyza_po_oprave']['objem']:.4f}")
    print(f"  Povrch: {report['analyza_po_oprave']['povrch']:.4f}")
    
    print("\n--- Optimalizace ---")
    print(f"  Původní počet trojúhelníků: {report['optimalizace']['puvodni_pocet_trojuhelniku']}")
    print(f"  Konečný počet trojúhelníků: {report['optimalizace']['konecny_pocet_trojuhelniku']}")
    print(f"  Redukce: {report['optimalizace']['redukce_procent']:.1f}%")
    
    print("="*60)
    
    # Uložení do JSON souboru
    json_cesta = vystupni_cesta.replace('.stl', '_report.json')
    with open(json_cesta, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=4, ensure_ascii=False)
    
    print(f"\nJSON report uložen do: {json_cesta}")
    
    return report

# Samostatné testování (pouze demonstrace)
if __name__ == "__main__":
    # Ukázková data
    demo_analyza_pred = {
        'watertight': False,
        'non_manifold_edges': [1, 2, 3],
        'inverted_normals': [5, 6],
        'volume': 0.0,
        'surface_area': 12.5
    }
    demo_analyza_po = {
        'watertight': True,
        'non_manifold_edges': [],
        'inverted_normals': [],
        'volume': 1.0,
        'surface_area': 6.0
    }
    demo_opravy = ["Odstraněny duplicitní vrcholy", "Vyplněny díry", "Opraveny normály"]
    demo_opt_info = {
        'puvodni_pocet': 12000,
        'konecny_pocet': 6000,
        'redukce_procent': 50.0
    }
    
    generuj_report(
        puvodni_cesta="test_files/kostka.stl",
        analyza_pred=demo_analyza_pred,
        analyza_po=demo_analyza_po,
        opravy_info=demo_opravy,
        optimalizace_info=demo_opt_info,
        vystupni_cesta="output/kostka_final.stl"
    )
# app.py
import os
import uuid
from flask import Flask, request, jsonify, send_file, render_template
from loader import nacti_stl
from analyzer import analyzuj_mesh
from repairer import oprav_mesh
from optimizer import optimalizuj_mesh
from reporter import generuj_report

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "output"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/oprav", methods=["POST"])
def oprav():
    if "soubor" not in request.files:
        return jsonify({"chyba": "Žádný soubor nebyl nahrán"}), 400

    soubor = request.files["soubor"]
    if not soubor.filename.lower().endswith(".stl"):
        return jsonify({"chyba": "Soubor musí mít příponu .stl"}), 400

    procento = float(request.form.get("procento", 50))

    # Uložení nahraného souboru s unikátním názvem
    unikatni_id = str(uuid.uuid4())[:8]
    vstupni_cesta = os.path.join(UPLOAD_FOLDER, f"{unikatni_id}_{soubor.filename}")
    soubor.save(vstupni_cesta)

    try:
        # Pipeline
        mesh_stl = nacti_stl(vstupni_cesta)
        analyza_pred = analyzuj_mesh(mesh_stl)
        opraveny_mesh = oprav_mesh(analyza_pred["trimesh_object"], analyza_pred)

        analyza_po = {
            "watertight": opraveny_mesh.is_watertight,
            "non_manifold_edges": [],
            "inverted_normals": [],
            "volume": opraveny_mesh.volume if opraveny_mesh.is_watertight else 0.0,
            "surface_area": opraveny_mesh.area
        }

        puvodni_pocet = len(opraveny_mesh.faces)
        optimalizovany_mesh = optimalizuj_mesh(opraveny_mesh, procento)
        konecny_pocet = len(optimalizovany_mesh.faces)
        redukce = (1 - konecny_pocet / puvodni_pocet) * 100 if puvodni_pocet > 0 else 0

        vystupni_cesta = os.path.join(OUTPUT_FOLDER, f"{unikatni_id}_final.stl")
        optimalizovany_mesh.export(vystupni_cesta)

        return jsonify({
            "soubor_id": unikatni_id,
            "analyza_pred": {
                "watertight": analyza_pred["watertight"],
                "non_manifold_edges": len(analyza_pred["non_manifold_edges"]),
                "inverted_normals": len(analyza_pred["inverted_normals"]),
                "volume": round(analyza_pred["volume"], 2),
                "surface_area": round(analyza_pred["surface_area"], 2)
            },
            "analyza_po": {
                "watertight": analyza_po["watertight"],
                "non_manifold_edges": len(analyza_po["non_manifold_edges"]),
                "inverted_normals": len(analyza_po["inverted_normals"]),
                "volume": round(analyza_po["volume"], 2),
                "surface_area": round(analyza_po["surface_area"], 2)
            },
            "optimalizace": {
                "puvodni_pocet": puvodni_pocet,
                "konecny_pocet": konecny_pocet,
                "redukce_procent": round(redukce, 1)
            }
        })

    except Exception as e:
        return jsonify({"chyba": str(e)}), 500

@app.route("/stahni/<soubor_id>")
def stahni(soubor_id):
    cesta = os.path.join(OUTPUT_FOLDER, f"{soubor_id}_final.stl")
    if not os.path.exists(cesta):
        return jsonify({"chyba": "Soubor nenalezen"}), 404
    return send_file(cesta, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)
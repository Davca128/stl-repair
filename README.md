# STL Repair

A web tool for automatic STL file repair and mesh optimization, built for 3D printing workflows.

## Live Demo

🔗 [stl-repair-3bje.onrender.com](https://stl-repair-3bje.onrender.com)

## What it does

- Detects and repairs common STL errors (non-manifold edges, inverted normals, holes)
- Optimizes mesh by reducing triangle count while preserving shape
- Returns a repaired STL file ready for slicing
- Generates a detailed JSON report of all changes made

## Tech stack

- Python 3
- Flask
- trimesh
- numpy / scipy
- Deployed on Render

## Run locally

```bash
git clone https://github.com/Davca128/stl-repair.git
cd stl-repair
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Project structure

```
stl-repair/
├── app.py          # Flask server
├── loader.py       # STL file loading
├── analyzer.py     # Geometry analysis and error detection
├── repairer.py     # Automatic mesh repair
├── optimizer.py    # Mesh decimation and optimization
├── reporter.py     # Report generation
└── templates/
    └── index.html  # Web interface
```

## Author

David Holemy — open to freelance work in 3D modeling and Python development.

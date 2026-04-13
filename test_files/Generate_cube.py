# test_files/generate_cube.py
import numpy as np
from stl import mesh

# Definice 8 vrcholů kostky
vertices = np.array([
    [0, 0, 0],
    [1, 0, 0],
    [1, 1, 0],
    [0, 1, 0],
    [0, 0, 1],
    [1, 0, 1],
    [1, 1, 1],
    [0, 1, 1]
])

# 12 trojúhelníků (2 na každou stěnu)
faces = np.array([
    [0, 3, 1], [1, 3, 2],  # spodní stěna
    [4, 5, 7], [5, 6, 7],  # horní stěna
    [0, 4, 3], [3, 4, 7],  # levá stěna
    [1, 2, 5], [2, 6, 5],  # pravá stěna
    [0, 1, 4], [1, 5, 4],  # přední stěna
    [3, 7, 2], [2, 7, 6]   # zadní stěna
])

# Vytvoření meshe
cube = mesh.Mesh(np.zeros(faces.shape[0], dtype=mesh.Mesh.dtype))
for i, f in enumerate(faces):
    cube.vectors[i] = vertices[f]

# Uložení
cube.save('kostka.stl')
print("Soubor kostka.stl byl vytvořen.")
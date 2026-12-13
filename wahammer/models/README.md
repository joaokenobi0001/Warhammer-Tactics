# Modelos 3D

Coloque aqui os arquivos `.obj` (com `.mtl` + texturas, se houver).

## Onde baixar modelos gratuitos

| Site | Licença | Observação |
|------|---------|------------|
| https://kenney.nl/assets | CC0 (domínio público) | Pacotes prontos, estilo low-poly |
| https://quaternius.com   | CC0 | Ótimo p/ Warhammer-style |
| https://poly.pizza       | CC0/CC-BY | Buscador com filtro de licença |
| https://sketchfab.com    | Varia | Verifique a licença antes de usar |

## Formato

- **`.obj`** → funciona sem instalar nada (recomendado)
- **`.glb` / `.gltf`** → requer `pip install panda3d-gltf`
- **`.blend`** → requer Blender instalado

## Como plugar

Abra `models.py` e altere a entrada correspondente em `UNIT_MODELS`:

```python
"SPACE_MARINE": {
    "file":       "space_marine.obj",  # arquivo aqui dentro
    "scale":      0.4,                 # ajuste até caber no tabuleiro
    "y_offset":   0.0,                 # 0 = origem nos pés
    "rotation_y": 180,                 # corrija se estiver de costas
    "tint":       False,               # mantém texturas do modelo
},
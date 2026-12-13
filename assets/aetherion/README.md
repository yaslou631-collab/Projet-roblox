# AETHERION — procedural stellar engine

A self-contained Blender Python generator for a detailed retro-futurist tabletop reactor/astrolabe. The scene is built entirely from native meshes and shader nodes—no external assets, add-ons, or pip packages are needed.

## Ready-to-use asset

`aetherion.glb` is the generated, self-contained model (about 4.3 MB). Import it directly into Roblox Studio, Three.js, Godot, Unity, or a glTF viewer.

## Regenerate without Blender

The portable builder uses only Python's standard library:

```bash
python3 build_glb.py [output.glb]
```

It writes a binary glTF 2.0 file, batching geometry by PBR material and retaining named subsystem nodes. It creates 8 materials, 8 optimized material meshes, 21 hierarchy nodes, and over 53,000 triangles.

## Blender procedural source

`generate_aetherion.py` is the editable Blender-native version (Blender 3.6+ with its bundled glTF exporter):

```bash
blender -b --python generate_aetherion.py -- --output aetherion.glb
```

The Blender version creates the scene from native primitives and procedural shader nodes.

## Included

- Named engine root and organized chassis, reactor, gyroscope, instrument, fastener, and energy collections.
- Concentric containment hardware, aetherium nucleus, three independently named gyroscopic rings, supports, radial armor, cooling fins, analog instruments, hatch indicators, crown engravings, and hundreds of machined accents.
- Principled metallic/roughness PBR materials with procedural noise and bump detail, plus emissive cyan/amber/ruby elements.
- Smooth-shaded curved parts, bevelled machined edges, applied transforms where required, and glTF-exported normals/materials.

The script is deterministic and configurable: edit `OUTPUT`, material definitions, or the geometry sections near the top of `generate_aetherion.py` to customize it.

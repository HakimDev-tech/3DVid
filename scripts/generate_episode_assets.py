#!/usr/bin/env python3
"""Generate original, deterministic 3DVid GLB hero assets (CC0-1.0)."""
from __future__ import annotations
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image
import trimesh

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public" / "models"
OUT.mkdir(parents=True, exist_ok=True)

def mat(name, rgb, metal=0.0, rough=.5):
    # Deterministic, tileable-frequency micro-variation for brushed metal and mineral surfaces.
    rng = np.random.default_rng(sum(ord(ch) for ch in name))
    y, x = np.mgrid[0:256, 0:256]
    fine = rng.normal(0, 5.0, (256, 256))
    lower = name.lower()
    if any(k in lower for k in ["stone", "limestone", "travertine", "basalt"]):
        pattern = 9*np.sin(y/13.0 + 1.7*np.sin(x/31.0)) + 4*np.sin(x/8.0)
    elif any(k in lower for k in ["titanium", "brass", "bronze", "gold"]):
        pattern = 8*np.sin(y/2.4) + 2*np.sin(y/0.7)
    else:
        pattern = 5*np.sin(x/3.0) * np.sin(y/4.0)
    gray = np.clip(232 + pattern + fine, 175, 255).astype(np.uint8)
    texture = Image.fromarray(np.stack([gray, gray, gray], axis=-1), mode="RGB")
    return trimesh.visual.material.PBRMaterial(name=name, baseColorFactor=[*rgb,255], metallicFactor=metal, roughnessFactor=rough, baseColorTexture=texture)
def add(s, mesh, name, material):
    # World-space planar UVs preserve a consistent subtle micro-surface texture across meshes.
    uv = np.asarray(mesh.vertices)[:, [0, 2]] * 0.8
    mesh.visual = trimesh.visual.TextureVisuals(uv=uv, material=material)
    s.add_geometry(mesh, geom_name=name, node_name=name)
def box(size, pos):
    m=trimesh.creation.box(extents=size); m.apply_translation(pos); return m
def cyl(r,h,pos,n=48,y=False):
    m=trimesh.creation.cylinder(radius=r,height=h,sections=n)
    if y: m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi/2,[1,0,0]))
    m.apply_translation(pos); return m
def ball(r,pos,sub=2):
    m=trimesh.creation.icosphere(subdivisions=sub,radius=r); m.apply_translation(pos); return m
def ring(r,t,pos,axis=(0,0,1)):
    m=trimesh.creation.torus(major_radius=r,minor_radius=t,major_sections=96,minor_sections=12)
    m.apply_transform(trimesh.geometry.align_vectors([0,0,1],list(axis))); m.apply_translation(pos); return m

def pendulum():
    s=trimesh.Scene(); bronze=mat("Aged satin bronze",[.43,.24,.10],.82,.28); brass=mat("Champagne brass",[.78,.56,.25],.88,.22); steel=mat("Brushed titanium",[.48,.55,.60],.78,.30); black=mat("Graphite enamel",[.045,.055,.065],.62,.30)
    add(s,box((8,.22,1),(0,-.2,0)),"Floating graphite plinth",black); add(s,box((8.05,.07,1.04),(0,-.33,0)),"Continuous brass reveal",brass)
    for x in [-3.65,3.65]:
        add(s,box((.42,.38,1.15),(x,.05,0)),f"Sculpted foot {x}",bronze); add(s,box((.52,.08,1.25),(x,-.17,0)),f"Foot trim {x}",brass)
        add(s,box((.22,2.55,.32),(x,1.05,0)),f"Structural upright {x}",bronze); add(s,box((.30,.08,.42),(x,2.30,0)),f"Upright crown {x}",brass)
        for y in [.25,.65,1.55,2.05]: add(s,cyl(.11,.34,(x,y,0),32),f"Turned collar {x}-{y}",brass)
    add(s,box((7.55,.42,.48),(0,2.10,0)),"Machined suspension beam",black); add(s,box((7.62,.12,.52),(0,2.35,0)),"Beam brass inlay",brass)
    for i in range(25): add(s,box((.018,.12,.012),(-3.45+i*.2875,2.10,.247)),f"Engraved index {i}",brass)
    for i in range(13):
        x=-3.35+i*.558; add(s,box((.16,.24,.30),(x,1.98,0)),f"Pivot bracket {i}",bronze); add(s,cyl(.095,.38,(x,2.10,0),32),f"Pivot pin {i}",steel); add(s,ring(.105,.025,(x,2.10,.20)),f"Pivot bezel {i}",brass)
    for side in [-1,1]:
        b=box((.10,2.4,.10),(side*3.35,1,0)); b.apply_transform(trimesh.transformations.rotation_matrix(side*math.radians(12),[0,0,1],point=[side*3.35,1,0])); add(s,b,f"Diagonal stabilizer {side}",steel)
    return s

def cipher():
    s=trimesh.Scene(); gold=mat("Champagne gold",[.78,.56,.25],.88,.22); steel=mat("Brushed titanium",[.48,.55,.60],.78,.3); black=mat("Obsidian ceramic",[.045,.055,.065],.62,.3); cyan=mat("Ionized cyan alloy",[.04,.58,.68],.65,.2); glass=mat("Optical cyan crystal",[.12,.55,.68],.35,.16); bronze=mat("Aged bronze",[.43,.24,.10],.82,.28)
    add(s,cyl(2.55,.24,(0,-1.45,0),96,True),"Obsidian motherboard chassis",black); add(s,cyl(2.42,.08,(0,-1.28,0),96,True),"Titanium perimeter rim",steel); add(s,cyl(2.22,.06,(0,-1.20,0),96,True),"Gold circuit substrate",gold)
    for i in range(48):
        a=2*math.pi*i/48; b=box((.55,.025,.025),(1.88,-1.145,0)); b.apply_transform(trimesh.transformations.rotation_matrix(-a,[0,1,0],point=[1.88,-1.145,0])); add(s,b,f"Radial data trace {i}",cyan if i%3==0 else steel)
    for i in range(24):
        a=2*math.pi*i/24; x=2.16*math.cos(a); z=2.16*math.sin(a); add(s,box((.24,.16,.18),(x,-1.05,z)),f"Quantum module {i}",glass if i%2==0 else bronze); add(s,ball(.055,(x,-.94,z)),f"Module indicator {i}",cyan)
    for k,(r,t,axis,m) in enumerate([(1.62,.065,(0,0,1),gold),(1.32,.055,(1,0,0),cyan),(1.04,.045,(0,1,0),steel)]):
        add(s,ring(r,t,(0,.15,0),axis),f"Gimballed encryption ring {k}",m)
        for j in range(40):
            a=2*math.pi*j/40; add(s,box((.06,.045,.018),(r*math.cos(a),.15,r*math.sin(a))),f"Calibration index {k}-{j}",gold)
    add(s,ball(.66,(0,.15,0),3),"Faceted quantum key crystal",glass); add(s,ring(.78,.035,(0,.15,0),(0,1,0)),"Primary containment halo",gold); add(s,ring(.88,.022,(0,.15,0),(1,0,0)),"Secondary containment halo",cyan)
    for i in range(8):
        a=2*math.pi*i/8; x=2.85*math.cos(a); z=2.85*math.sin(a); b=box((.72,.08,.13),(x,0,z)); b.apply_transform(trimesh.transformations.rotation_matrix(-a,[0,1,0],point=[x,0,z])); add(s,b,f"Signal antenna {i}",steel); add(s,ball(.13,(x,.07,z)),f"Antenna emitter {i}",cyan)
    return s

def observatory():
    s=trimesh.Scene(); trav=mat("Warm travertine",[.66,.55,.40],0,.82); lime=mat("Pale limestone",[.82,.74,.60],0,.76); basalt=mat("Basalt",[.19,.18,.16],.05,.85); brass=mat("Sun-aged brass",[.78,.56,.25],.88,.22)
    for i,(r,h,y,m) in enumerate([(4.25,.34,-1.55,basalt),(3.95,.24,-1.27,trav),(3.55,.18,-1.06,lime)]): add(s,cyl(r,h,(0,y,0),128,True),f"Concentric foundation tier {i}",m)
    for i in range(9): add(s,box((.68,.12,1.05),((i-4)*.72,-1.05,3.25)),f"Processional stair {i}",lime)
    for i in range(16):
        a=2*math.pi*i/16; x=2.72*math.cos(a); z=2.72*math.sin(a); add(s,cyl(.24,.22,(x,-.93,z),48,True),f"Column plinth {i}",basalt); add(s,cyl(.205,2.15,(x,.20,z),48,True),f"Monolithic fluted column {i}",trav)
        for j in range(8):
            q=2*math.pi*j/8; add(s,cyl(.025,1.92,(x+.19*math.cos(q),.20,z+.19*math.sin(q)),12,True),f"Column flute {i}-{j}",lime)
        add(s,cyl(.31,.18,(x,1.36,z),48,True),f"Column capital {i}",lime); add(s,box((.52,.12,.52),(x,1.50,z)),f"Column abacus {i}",trav)
    for i in range(16):
        a=2*math.pi*i/16; x=2.72*math.cos(a); z=2.72*math.sin(a); b=box((1.08,.42,.68),(x,1.82,z)); b.apply_transform(trimesh.transformations.rotation_matrix(-a,[0,1,0],point=[x,1.82,z])); add(s,b,f"Stone entablature segment {i}",lime)
    add(s,cyl(.95,.32,(0,-.82,0),96,True),"Sundial socle",basalt); add(s,cyl(.72,.18,(0,-.57,0),96,True),"Brass sundial face",brass)
    for i in range(24):
        a=2*math.pi*i/24; add(s,box((.035,.025,.12),(.58*math.cos(a),-.46,.58*math.sin(a))),f"Sundial hour marker {i}",basalt)
    ob=trimesh.creation.cone(radius=.22,height=2.2,sections=8); ob.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2,[1,0,0])); ob.apply_translation([0,.62,0]); add(s,ob,"Solstice gnomon",lime); add(s,ball(.11,(0,1.78,0)),"Gnomon finial",brass)
    for i in range(16):
        a=2*math.pi*i/16; add(s,box((.14,.65,.25),(3.72*math.cos(a),-.55,3.72*math.sin(a))),f"Perimeter calendar stone {i}",basalt)
    return s

def main():
    assets=[("pendulum_precision_rack.glb",pendulum()),("encryption_quantum_engine.glb",cipher()),("stone_solstice_observatory.glb",observatory())]
    for filename,scene in assets:
        path=OUT/filename; scene.export(path); check=trimesh.load(path,force="scene")
        if len(check.geometry)<50 or not check.bounds.any() or not (check.bounds[1]>check.bounds[0]).all(): raise RuntimeError(f"Invalid GLB: {filename}")
        for mesh in check.geometry.values():
            uv = getattr(mesh.visual, "uv", None)
            texture = getattr(getattr(mesh.visual, "material", None), "baseColorTexture", None)
            if uv is None or len(uv) != len(mesh.vertices) or texture is None:
                raise RuntimeError(f"Missing UVs or embedded base-color texture in {filename}")
        print(f"{path.relative_to(ROOT)}: {len(check.geometry)} meshes, {sum(len(m.faces) for m in check.geometry.values())} triangles, {path.stat().st_size} bytes")
        manifest_path = ROOT / "public" / "asset-manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"provider": "3DVid", "assets": []}
        manifest.setdefault("assets", [])
        manifest["assets"] = [item for item in manifest["assets"] if item.get("id") != path.stem]
        manifest["assets"].append({
            "id": path.stem,
            "source": "scripts/generate_episode_assets.py",
            "license": "CC0 1.0",
            "kind": "gltf",
            "entry": path.relative_to(ROOT).as_posix(),
            "mesh_count": len(check.geometry),
            "triangle_count": sum(len(m.faces) for m in check.geometry.values()),
        })
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
if __name__=="__main__": main()

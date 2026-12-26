"""Regenerate metre-scale ROS meshes from the original STEP assembly."""
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import trimesh
from OCP.STEPControl import STEPControl_Reader
from OCP.TopoDS import TopoDS_Iterator
from OCP.TopLoc import TopLoc_Location
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer

root = Path(__file__).resolve().parents[2]
dest = root / 'simulation/src/rover_description/meshes'
reader = STEPControl_Reader()
reader.ReadFile(str(root / '3D Model/Tracked Robot - Rover 5.STEP'))
assert reader.TransferRoots()
it = TopoDS_Iterator(reader.OneShape())
parts = []
while it.More():
    part = it.Value()
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(part, box)
    print(len(parts), *(round(v, 3) for p in (box.CornerMin(), box.CornerMax())
                         for v in (p.X(), p.Y(), p.Z())))
    parts.append(part)
    it.Next()
assert len(parts) == 11

def export(index, name, offset, local=False):
    shape = parts[index]
    if local:
        shape = shape.Located(TopLoc_Location())
    BRepMesh_IncrementalMesh(shape, 0.08, False, 0.18, True)
    with TemporaryDirectory(dir=root) as tmp:
        path = str(Path(tmp) / 'part.stl')
        writer = StlAPI_Writer()
        writer.ASCIIMode = False
        assert writer.Write(shape, path)
        mesh = trimesh.load_mesh(path, process=False)
    mesh.vertices = ((mesh.vertices - offset)[:, [0, 2, 1]]
                     * np.array([.001, -.001, .001]))
    mesh.export(dest / (name + '.stl'))
    print(name, len(mesh.faces), mesh.bounds.round(5))

export(0, 'body', [0, 29, 0])
export(3, 'wheel', [0, 0, -20.5], True)
export(5, 'track', [0, 0, 0], True)
for i, name, pivot in [(1,'right_rear',[-40,8,66.5]), (2,'right_front',[40,8,66.5]),
                       (6,'left_rear',[-38.432,1.597,-66.5]), (7,'left_front',[38.096,1.688,-66.5])]:
    export(i, name, pivot)

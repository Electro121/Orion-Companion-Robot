"""Run inside the Jazzy workspace after expanding the URDF."""
from pathlib import Path
import xml.etree.ElementTree as ET
from math import isclose
import numpy as np

root = ET.parse("model.urdf")
for mesh in root.findall(".//mesh"):
    assert Path(mesh.get("filename").replace("package://", "src/")).is_file()
for i in root.findall(".//inertial"):
    assert float(i.find("mass").get("value")) > 0
    moments = [float(i.find("inertia").get(k)) for k in ("ixx", "iyy", "izz")]
    assert min(moments) > 0 and 2*max(moments) <= sum(moments)

def vec(element, key):
    return np.fromstring(element.get(key, "0 0 0"), sep=" ")

def rot(axis, angle):
    x, y, z = axis
    k = np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3) + np.sin(angle)*k + (1-np.cos(angle))*k@k

def pose(pan, tilt):
    frames = {"base_footprint": (np.eye(3), np.zeros(3))}
    masses = []
    for j in root.findall("joint"):
        name = j.find("child").get("link")
        R, t = frames[j.find("parent").get("link")]
        o = j.find("origin")
        t = t + R @ vec(o, "xyz")
        for k in (2,1,0):
            R = R @ rot(np.eye(3)[k], vec(o,"rpy")[k])
        if j.get("type") == "revolute":
            R = R @ rot(vec(j.find("axis"), "xyz"), pan if name=="head_pan_link" else tilt)
        frames[name] = R, t
        i = root.find(f"link[@name='{name}']/inertial")
        if i is not None:
            m = float(i.find("mass").get("value"))
            masses.append((m, t if i.find("origin") is None else t+R@vec(i.find("origin"),"xyz")))
    return frames, np.average([p for m,p in masses], axis=0, weights=[m for m,p in masses])

home, com = pose(0,0)
print("Home COM (m)", com)
assert len(home)==26 and np.allclose(home["imu_link"][0],np.eye(3))
for k in ("color","depth"):
    assert np.allclose(home[f"camera_{k}_optical_frame"][0], [[0,0,1],[-1,0,0],[0,-1,0]])
for side in ("left","right"):
    for end in ("front","rear"):
        assert isclose(home[f"{side}_{end}_wheel_link"][1][2],.03)
def limits(j):
    l = root.find(f"joint[@name='head_{j}_joint']/limit")
    return np.linspace(float(l.get("lower")),float(l.get("upper")),9)
box = root.find("link[@name='camera_link']/collision/geometry/box")
corners = (np.indices((2,2,2)).reshape(3,-1).T-.5)*vec(box,"size")
for p in limits("pan"):
    for q in limits("tilt"):
        frames, _ = pose(p,q)
        R, t = frames["camera_link"]
        assert (corners@R.T+t)[:,2].min() > home["raspberry_pi_link"][1][2]+.011
        assert np.allclose(frames["imu_link"][1],home["imu_link"][1])
        assert np.allclose(frames["camera_color_optical_frame"][0][:,2],
                           [np.cos(p)*np.cos(q),np.sin(p)*np.cos(q),np.sin(q)])
print("81 camera poses clear the Pi; frame and inertia checks passed")

"""foot-planting check: drift of the planted sole contact point, per footfall."""
import numpy as np
src = open("D:/aivideo-singularity/robot/walk.py").read().split("SHOTS = {")[0]
exec(src.split("bpy.ops.wm.read_factory_settings")[0].replace("__file__", '"D:/aivideo-singularity/robot/walk.py"'))
worst_flat = worst_z = 0.0
low = 1.0
for side, phase in (("left", 0.0), ("right", 0.5)):
    runs, ref = [], None
    for f in range(-89, 120):
        g = f - 1
        u = (g / (2.0 * STEP) + phase * 1.0 if False else (g / (2.0 * STEP) + (0.0 if side == "left" else 0.5))) % 1.0
        mats, _ = pose(f)
        M = mats[side + "_ankle_roll_link"]
        heel = M[:3, :3] @ HEEL + M[:3, 3]
        toe = M[:3, :3] @ TOE + M[:3, 3]
        low = min(low, heel[2], toe[2])
        if u < STANCE - 0.001:
            pt = heel if u < 0.40 else toe
            key = "heel" if u < 0.40 else "toe"
            if ref is None or ref[0] != key:
                ref = (key, pt.copy())
            worst_flat = max(worst_flat, float(np.linalg.norm(pt[:2] - ref[1][:2])))
            worst_z = max(worst_z, abs(float(pt[2])))
        else:
            ref = None
print("SLIDE planted contact drift %.3f mm, height error %.3f mm, lowest sole point %.3f mm" % (worst_flat * 1000, worst_z * 1000, low * 1000))

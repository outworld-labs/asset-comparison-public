#!/usr/bin/env python3
"""Turn the per-object inventory rows into the README table.
usage: summarize.py [nvidia.jsonl outworld.jsonl] -> prints a Markdown table.
Without arguments, uses the included Outworld totals and NVIDIA per-object records."""
import sys, json, os, collections


def load(p):
    rows, err = [], 0
    for l in open(p):
        d = json.loads(l)
        if "error" in d: err += 1
        else: rows.append(d)
    return rows, err


def resists(j):
    return (j.get("drive_damping") or 0) > 0 or (j.get("drive_stiffness") or 0) > 0 or (j.get("friction_authored") or 0) > 0


def moving(d):
    return [j for j in d.get("joints", []) if j.get("type") != "PhysicsFixedJoint" and j.get("enabled", True)]


def stats(rows):
    s = collections.OrderedDict()
    J = [d for d in rows if d.get("n_revolute_prismatic", 0) > 0]
    s["objects"] = len(rows)
    s["jointed"] = len(J)
    s["jointed_with_root"] = sum(1 for d in J if d.get("articulation_roots", 0) > 0)
    s["jointed_every_joint_resists"] = sum(1 for d in J if moving(d) and all(resists(j) for j in moving(d)))
    L = [d for d in J if any(j.get("limited") for j in moving(d))]
    s["jointed_with_limited_joint"] = len(L)
    s["limited_every_limited_joint_resists"] = sum(1 for d in L if all(resists(j) for j in moving(d) if j.get("limited")))
    s["jointed_no_gap"] = sum(1 for d in J if d.get("articulation_roots", 0) > 0 and moving(d) and all(resists(j) for j in moving(d)))
    mj = [j for d in rows for j in moving(d)]
    s["moving_joints"] = len(mj)
    s["moving_joints_with_drive"] = sum(1 for j in mj if j.get("drive_api"))
    s["moving_joints_that_resist"] = sum(1 for j in mj if resists(j))
    s["bodies"] = sum(d.get("n_bodies", 0) for d in rows)
    s["bodies_with_mass"] = sum(d.get("bodies_with_mass", 0) for d in rows)
    s["bodies_without_collider"] = sum(d.get("bodies_without_collider", 0) for d in rows)
    s["objects_with_deformable_schema"] = sum(1 for d in rows if d.get("deformable_prims", 0) > 0)
    return s


def frac(a, b):
    return "%s of %s (%.1f%%)" % (format(a, ","), format(b, ","), 100.0 * a / b) if b else "0 of 0"


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if len(sys.argv) == 1:
        with open(os.path.join(root, "results", "summary.json")) as f:
            saved = json.load(f)
        nv, errors = load(os.path.join(root, "results", "nvidia_per_object.jsonl"))
        a, b = saved["ours"], stats(nv)
        if b != saved["nvidia"] or errors != saved["nvidia_read_errors"]:
            raise SystemExit("NVIDIA per-object records do not match summary.json")
    elif len(sys.argv) == 3:
        nv, nv_err = load(sys.argv[1])
        ours, ours_err = load(sys.argv[2])
        if nv_err or ours_err:
            raise SystemExit(f"Inventory errors: NVIDIA {nv_err}, Outworld {ours_err}")
        a, b = stats(ours), stats(nv)
    else:
        raise SystemExit("Usage: summarize.py [nvidia.jsonl outworld.jsonl]")
    T = [
        ("Objects read", format(a["objects"], ","), format(b["objects"], ",")),
        ("Objects with a revolute or prismatic joint", frac(a["jointed"], a["objects"]), frac(b["jointed"], b["objects"])),
        ("Jointed objects that declare an articulation root", frac(a["jointed_with_root"], a["jointed"]), frac(b["jointed_with_root"], b["jointed"])),
        ("Jointed objects where every moving joint has damping, friction or stiffness", frac(a["jointed_every_joint_resists"], a["jointed"]), frac(b["jointed_every_joint_resists"], b["jointed"])),
        ("Jointed objects with resistance on every limited joint", frac(a["limited_every_limited_joint_resists"], a["jointed_with_limited_joint"]), frac(b["limited_every_limited_joint_resists"], b["jointed_with_limited_joint"])),
        ("**Jointed objects with a root and resistance on every moving joint**", "**" + frac(a["jointed_no_gap"], a["jointed"]) + "**", "**" + frac(b["jointed_no_gap"], b["jointed"]) + "**"),
        ("Moving joints with a drive", frac(a["moving_joints_with_drive"], a["moving_joints"]), frac(b["moving_joints_with_drive"], b["moving_joints"])),
        ("Rigid bodies with an explicit mass", f'{a["bodies_with_mass"]:,} of {a["bodies"]:,}', f'{b["bodies_with_mass"]:,} of {b["bodies"]:,}'),
        ("Rigid bodies with no collider", str(a["bodies_without_collider"]), str(b["bodies_without_collider"])),
        ("Objects with a deformable-body schema (cloth, soft bodies)", frac(a["objects_with_deformable_schema"], a["objects"]), frac(b["objects_with_deformable_schema"], b["objects"])),
    ]
    print("| Measure | Outworld Open Assets | NVIDIA SimReady Assets |\n|---|---|---|")
    for r in T: print("| %s | %s | %s |" % r)


if __name__ == "__main__":
    main()

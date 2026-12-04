# Asset comparison

Physics configuration of 5,050 Outworld Open Assets and 2,677 NVIDIA SimReady assets, inspected using the same USD inventory script.

## Results

**Only 6% of NVIDIA’s jointed assets pass our out-of-the-box configuration checks for robot learning.**

An asset passes when it declares an articulation root and positive damping, stiffness, or friction on every enabled moving joint. **41 of 681 jointed assets pass both checks**, calculated from the included per-object records.

| Measure | Outworld Open Assets | NVIDIA SimReady Assets |
|---|---|---|
| Objects read | 5,050 | 2,677 |
| Objects with a revolute or prismatic joint | 2,814 of 5,050 (55.7%) | 681 of 2,677 (25.4%) |
| Jointed objects that declare an articulation root | 2,814 of 2,814 (100.0%) | 115 of 681 (16.9%) |
| Jointed objects where every moving joint has damping, friction or stiffness | 2,814 of 2,814 (100.0%) | 172 of 681 (25.3%) |
| Jointed objects with resistance on every limited joint | 2,711 of 2,711 (100.0%) | 203 of 559 (36.3%) |
| **Jointed objects with a root and resistance on every moving joint** | **2,814 of 2,814 (100.0%)** | **41 of 681 (6.0%)** |
| Moving joints with a drive | 22,704 of 22,704 (100.0%) | 2,159 of 6,958 (31.0%) |
| Rigid bodies with an explicit mass | 28,331 of 28,331 | 10,977 of 10,982 |
| Rigid bodies with no collider | 0 | 3 |
| Objects with a deformable-body schema (cloth, soft bodies) | 196 of 5,050 (3.9%) | 0 of 2,677 (0.0%) |

## Method

The script opens each object's root USD with default variants and payloads loaded, traverses the composed stage, including instance proxies, and counts authored physics properties.

- **Jointed object:** an object containing a revolute or prismatic joint.
- **Moving joint:** an enabled, non-fixed joint.
- **Joint resistance:** positive drive damping, drive stiffness, or authored joint friction.
- **Limited joint:** a joint with finite lower and upper limits.
- **Mass:** a positive authored mass on a rigid body or a collider beneath it.

NVIDIA: [`nvidia/simready-assets`](https://huggingface.co/datasets/nvidia/simready-assets), revision `7879e0e50423290300ac20ecd6e727325f680b60`, using usd-core 26.11. Source assets are licensed CC BY 4.0 and downloaded separately.

Outworld: 5,050 asset packages, using usd-core 26.8.

`results/summary.json` contains totals for both libraries. `results/nvidia_per_object.jsonl` contains NVIDIA's per-object records.

## Run

Regenerate the table from the included results (Python 3, no dependencies):

```bash
python3 scripts/summarize.py
```

Inspect asset files:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -I scripts/inventory.py nv asset_id /path/to/asset.usd > nvidia.jsonl
```

For multiple objects, create a tab-separated manifest with one row per object: library, object ID, and absolute path to its root USD or package ZIP.

```bash
printf 'nv\tasset_id\t/path/to/asset.usd\n' > assets.tsv
python scripts/drive.py assets.tsv 0 1 4 nvidia.jsonl
```

The runner arguments are the manifest, shard index, shard count, worker count, and output file. `0 1 4` processes the complete manifest with four workers.

To compare two new inventories:

```bash
python3 scripts/summarize.py nvidia.jsonl outworld.jsonl
```

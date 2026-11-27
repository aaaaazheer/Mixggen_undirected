import random
import subprocess
from pathlib import Path
from itertools import product


PROJECT_DIR = Path(__file__).resolve().parent
MIXGGEN_PATH = PROJECT_DIR / "Mixggen"
DATA_DIR = PROJECT_DIR / "data"

fat = [0.1, 0.3, 0.5, 0.7, 0.9]
density = [0.5, 0.6, 0.7, 0.9]
regularity = [0.5, 0.7, 0.9]

# ccr is interpreted as size = expect_size / ccr.
ccr = [0.3, 0.4, 0.5]

# Set this list to the target ratios over all same-level candidate undirected edges.
undirected_ratio = [0.2, 0.3, 0.4]

mindata = 5242880
maxdata = 52428800

# 需要生成的任务规模
NODE_COUNTS = [10, 20, 30, 40, 50, 60]

# 每个 node_count 文件夹下生成 25 种参数组合
COMBO_COUNT = 25

# 每个参数组合文件夹下生成 100 个 .gv 文件
GRAPH_COUNT_PER_COMBO = 100

GRAPH_PREFIX = "graph"


def build_param_combos(count=COMBO_COUNT):
    """
    从 fat, density, regularity, undirected_ratio 的全部组合中，
    等间隔选择 count 种组合。

    全部组合数为：
    5 * 4 * 3 * 3 = 180

    这里选择 25 种，规律是等间隔抽样。
    """
    all_combos = list(product(fat, density, regularity, undirected_ratio))

    if count >= len(all_combos):
        return all_combos[:count]

    step = (len(all_combos) - 1) / (count - 1)
    indices = [round(k * step) for k in range(count)]

    combos = []
    seen = set()

    for idx in indices:
        combo = all_combos[idx]
        if combo not in seen:
            combos.append(combo)
            seen.add(combo)

    # 防止四舍五入导致重复，保险补足
    i = 0
    while len(combos) < count and i < len(all_combos):
        combo = all_combos[i]
        if combo not in seen:
            combos.append(combo)
            seen.add(combo)
        i += 1

    return combos


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    param_combos = build_param_combos(COMBO_COUNT)

    for node_count in NODE_COUNTS:
        node_dir = DATA_DIR / f"node_{node_count}"
        node_dir.mkdir(parents=True, exist_ok=True)

        for combo_idx, (
            fat_val,
            density_val,
            regularity_val,
            undirected_ratio_val,
        ) in enumerate(param_combos):
            combo_dir_name = (
                f"combo_{combo_idx:02d}"
                f"_fat{fat_val}"
                f"_den{density_val}"
                f"_reg{regularity_val}"
                f"_ur{undirected_ratio_val}"
            )
            combo_dir = node_dir / combo_dir_name
            combo_dir.mkdir(parents=True, exist_ok=True)

            for graph_idx in range(GRAPH_COUNT_PER_COMBO):
                output_name = f"{GRAPH_PREFIX}_{graph_idx:03d}.gv"
                output_path = combo_dir / output_name

                command = [
                    str(MIXGGEN_PATH),
                    "--dot",
                    "-n",
                    str(node_count),
                    "--ccr",
                    str(random.choice(ccr)),
                    "--fat",
                    str(fat_val),
                    "--regular",
                    str(regularity_val),
                    "--density",
                    str(density_val),
                    "--undirected-ratio",
                    str(undirected_ratio_val),
                    "--mindata",
                    str(mindata),
                    "--maxdata",
                    str(maxdata),
                    "-o",
                    str(output_path),
                ]

                print(" ".join(command))
                subprocess.run(command, cwd=PROJECT_DIR, check=True)


if __name__ == "__main__":
    main()

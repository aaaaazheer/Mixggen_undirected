# Mixggen

Mixggen is a synthetic mixed task-graph generator derived from Daggen. It preserves Daggen's layered directed acyclic graph (DAG) generation process and extends it with configurable undirected relations between tasks in the same level.

The generator is intended for scheduling, workflow, task-graph, and simulation studies that need workloads containing both precedence dependencies and same-level relationships. Daggen has been used to simulate task graphs from multiple real applications; Mixggen extends that established generator for mixed-graph experiments. The source code and generation scripts are intended to be released as open-source research software.

## What it generates

Each output graph is written in Graphviz DOT format (`.gv`) and contains:

- Directed edges representing the original layered DAG dependencies.
- Additional undirected edges restricted to pairs of tasks in the same level.
- A node `expect_size` sampled in the configured data-size range.
- A node `size` computed from `expect_size` and `ccr`.
- Edge metadata that distinguishes directed and undirected relations.

For a level containing `n_l` tasks, the theoretical maximum number of same-level undirected candidates is:

```text
M = sum_l n_l * (n_l - 1) / 2
```

The parameter `undirected-ratio = r` means that approximately `round(r * M)` candidate edges are added. It is not the ratio between undirected and directed edges.

## Files

| File | Purpose |
| --- | --- |
| `Mixggen.c` | Task levels, DAG dependencies, task sizes, and mixed-edge generation. |
| `Mixggen_commons.c` | Command-line parsing, random utilities, and DOT output. |
| `Mixggen_commons.h` | Shared structures and declarations. |
| `gener_mixed.py` | Batch generation across graph sizes and parameter combinations. |


## Requirements

- GCC
- Python 3
- Graphviz, optional but recommended for visualization

Ubuntu/Debian installation:

```bash
sudo apt update
sudo apt install -y build-essential python3 graphviz
```

## Build

From this directory, compile the generator with:

```bash
gcc -o Mixggen daggen.c daggen_commons.c -lm
```

The Python script expects the executable to be named `Mixggen` in the same directory. On Linux, make it executable if necessary:

```bash
chmod +x Mixggen
```

## Generate one graph

```bash
./Mixggen --dot -n 20 \
  --ccr 0.4 \
  --fat 0.5 \
  --regular 0.7 \
  --density 0.7 \
  --undirected-ratio 0.3 \
  --mindata 5242880 \
  --maxdata 52428800 \
  -o example.gv
```

Parameter meanings:

| Parameter | Meaning |
| --- | --- |
| `-n` | Number of task nodes. |
| `--fat` | Controls the maximum width and parallelism of the DAG. |
| `--density` | Controls the number of inter-level dependencies. |
| `--regular` | Controls the regularity of task distribution among levels. |
| `--ccr` | Computation-to-communication ratio used as `size = expect_size / ccr`. |
| `--mindata` | Minimum `expect_size`, in bytes. |
| `--maxdata` | Maximum `expect_size`, in bytes. |
| `--undirected-ratio` | Fraction of all theoretical same-level candidate edges to add. |
| `--dot` | Outputs Graphviz DOT format. |
| `-o` | Output file path. |

With the default experiment range, `5242880` and `52428800` correspond to 5 MiB and 50 MiB, respectively.

Directed edges retain the source-task communication size. Added undirected edges have size zero and are emitted with `dir=none` so that Graphviz displays them without arrowheads.

## Batch generation

Run:

```bash
python3 gener_mixed.py
```

The current script generates graphs for node counts `10, 20, 30, 40, 50, 60`. It selects 25 parameter combinations from the parameter lists at the top of `gener_mixed.py`. The script creates 100 graphs for each parameter combination and node-count directory under `data/`, producing up to 150,000 `.gv` files. Generated data should normally be excluded from Git and stored through a dataset or release artifact instead.

## Visualization

```bash
dot -Tpng example.gv -o example.png
dot -Tsvg example.gv -o example.svg
```

## Reproducibility

For published experiments, record parameter values, graph index, random seeds, the graph manifest, train/validation/test split, and number of independent runs. The current C program initializes its random generator from the process ID and current time; for exact reproduction, replace this with an explicit seed interface and record one seed per graph or run.

## Relation to Daggen

Mixggen is a research extension of Daggen. The original Daggen layered DAG mechanism is retained, while same-level undirected relations are added for mixed-graph workloads. The generated graphs are synthetic controlled workloads and should not be described as exact traces of real applications. Validation against additional real workflow traces is a useful direction for future work.

## License

This project is based on Daggen. Preserve the original Daggen license and attribution when redistributing the source. Add the applicable license file to this repository before public release.

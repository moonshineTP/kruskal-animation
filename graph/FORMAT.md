# Graph Instance Format Specification

This document describes the format for graph instance files (`.inp`) and their corresponding solution files (`.out`).

## Input Format (`.inp`)

The input file describes an undirected weighted graph with 2D coordinates for visualization.
The file consists of three sections separated by a line containing a single asterisk `*`.

### 1. Header Section
The first line contains two integers:
```
N M
```
- `N`: Number of vertices (vertices are indexed 1 to N).
- `M`: Number of edges.

### 2. Vertex Section
This section follows the first `*` separator.
It contains `N` lines, each describing a vertex:
```
ID X Y
```
- `ID`: Vertex identifier (1-based integer).
- `X`: X-coordinate for visualization (integer).
- `Y`: Y-coordinate for visualization (integer).

### 3. Edge Section
This section follows the second `*` separator.
It contains `M` lines, each describing an edge:
```
U V W
```
- `U`: Source vertex ID.
- `V`: Target vertex ID.
- `W`: Edge weight (integer).

### Example (`inst2.inp`)
```
8 10
*
1 0 0
2 0 3
...
*
1 2 3
1 4 6
...
```

## Output Format (`.out`)

The output file contains a single integer representing the total weight of the Minimum Spanning Tree (MST).

### Example (`inst2.out`)
```
32
```

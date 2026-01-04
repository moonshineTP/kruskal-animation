Kruskal Algorithm Animation Project
Implementation Instruction Specification

==================================================

1. Goal

Build an interactive animation system for Kruskal’s Minimum Spanning Tree algorithm
intended for teaching and algorithmic exploration.

The system must visualize:
- Graph structure and edge selection
- Disjoint Set Union state evolution
- Strategy differences in union find
- Time controlled, step based execution

The behavior must be deterministic and reproducible.

==================================================

2. Core Definitions

n = number of vertices
m = number of edges

Kruskal’s algorithm is decomposed into exactly (n - 1) iterations.
Each iteration corresponds to accepting one edge into the MST.
Rejected edges may be processed internally but are not counted as iterations.

Iteration index i satisfies:
0 <= i <= n - 1

==================================================

3. Execution Model

The system runs in discrete sessions.

Each session contains:
- Selected graph
- Selected DSU strategy
- Timing configuration
- Current iteration index
- Current MST state

Session lifecycle:
1. Initialize session
2. Run algorithm loop
3. Pause, resume, step, or reset
4. Terminate session

Only one session may be active at a time.

==================================================

4. Timing and Animation Control

Each iteration runs for a fixed duration T seconds.

T must be configurable:
0.1 <= T <= 10.0

Animation behavior:
- Edge highlight changes smoothly during iteration
- DSU visualization updates after iteration completion
- Time scaling must not affect logical correctness

==================================================

5. User Controls

Top fixed option panel must include:

- Start new session
- Stop and reset session
- Pause and continue execution
- Step forward by one iteration
- Step backward by one iteration
- Graph selection dropdown
- DSU strategy selection dropdown
- Iteration duration slider

Edge cases:
- If i == 0, step backward does nothing
- If i == n - 1, step forward does nothing

==================================================

6. Graph Component

Graphs are static in layout and dynamic in color.

Requirements:
- Graph must be connected
- Graph should be planar where possible
- Graph layout must be precomputed
- No force directed layout during runtime

Graph visualization:
- Vertices fixed in position
- Edges change color based on state:
  * unprocessed
  * under consideration
  * accepted
  * rejected

Sample graphs of varying sizes is provided in /graph

==================================================

7. Disjoint Set Union Component

DSU is initialized as n singleton trees.

Two independent dimensions of strategy:

Find strategy:
- With path compression
- Without path compression

Union strategy:
- Union by root index
- Union by size (small to large)

Total combinations: 4

Strategy may be switched at any iteration.

==================================================

8. DSU Visualization

DSU must be visualized in two forms simultaneously:

1. Forest view
   - Each tree drawn separately
   - Root at top
   - Children arranged on a triangular lattice by depth
   - Layout recomputed after each union

2. Array view
   - Parent array displayed linearly
   - Size or rank array shown if applicable

Graph view and DSU view must be in separate regions.

==================================================

9. Strategy Switching Constraints

When switching strategy mid session:
- Existing parent pointers must remain valid
- No visual teleportation of nodes
- Tree layout must be recomputed from parent pointers only
- No implicit rebalancing allowed

==================================================

10. Component Layout

Screen is divided into:
- Top fixed option panel
- Left or center graph visualization
- Right or bottom DSU visualization

Parent container must be scalable.
All child components must scale proportionally.

==================================================

11. Technology Constraints

- Language: Python 3.8+
- Graph handling: networkx
- Rendering and interaction: pygame

No external UI framework allowed.

==================================================

12. Implementation Notes

- Implement all components in /component, with tests spanning all cases in /test.
- All graph instances in provided in /graph with the .inp files stating the graph,
.out files stating the resulting total MST weights. Detail of the format is written
in /graph/FORMAT.md
- Separate algorithm state from rendering state
- All iterations must be replayable
- State history must be stored for backward stepping
- Rendering must never mutate algorithm state

==================================================

13. Deliverables

- Fully functional interactive animation
- Sample planar graphs
- Clear separation of components
- Deterministic behavior under identical settings

==================================================

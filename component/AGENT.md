Kruskal Algorithm Animation Application
Implementation specification for component modules
Agent Instruction and Responsibility Specification

==================================================

Purpose

This file defines the core logic, responsibilities, and interaction rules
between components of the Kruskal Animation App.

Design principles, coding conventions, and architectural philosophy
are defined in INSTRUCT.md and must not be repeated here.

==================================================

Component Overview

The application is composed of the following main modules:

- algo.py
- classes.py
- session.py
- board.py
- panel.py

Each module has a clearly bounded responsibility and must interact
with others only through the interfaces described below.

==================================================

algo.py

Responsibility:
- Encapsulate all Kruskal algorithm logic
- Encapsulate DSU behavior and strategy handling
- Provide a clean, step based API for session.py

Contained class:
- KruskalRunner
- FindStrategy (abstract)
- UnionStrategy (abstract)
- FindWithTraversal (concrete, default)
- FindWithPathCompression (concrete)
- UnionByRootIndex (concrete, default)
- UnionBySmallToLargeBySize (concrete)
- UnionBySmallToLargeByDepth (concrete)

Core logic:
- Preprocess and store edges sorted by weight
- Maintain internal pointer over sorted edges
- Advance algorithm until a valid edge is accepted
- Guarantee exactly (n - 1) accepted iterations per run

Algorithm behavior:
- Discrete steps until acceptance/rejection decision
- Segregate accepted and rejected edges
- Each step corresponds to accepting one edge into the MST
- Edges state of accepted/rejected is stored and exposable via methods
- Rejected edges are processed internally but do not count as iterations
- The implementation must be deterministic and reproducible
- No rendering, timing, or UI logic

DSU strategy handling:
- Support find with or without path compression
- Support union by root index or by small to large merge by size/depth
- Allow strategy switching at runtime without rebalancing existing structure
- All strategy changes apply only to subsequent operations

State exposure:
- Current accepted edges
- Current rejected edge (if any)
- Current DSU parent and auxiliary arrays
- Current iteration index

Public interface expectations:
- Initialize with Graph and DSU configuration
- step_forward() advances by one accepted iteration
- expose_state() returns a snapshot safe for rendering
- reset() restores initial algorithm state

algo.py must not depend on pygame, board, or panel.

==================================================

classes.py

Responsibility:
- Define core data structures shared across the app

Contained classes:
- Vertex
- Edge
- Graph
- Dsu
- DsuArray
- DsuForest

Rules:
- Pure data and algorithmic structures only
- No rendering, timing, or UI logic
- Graph structure must be immutable during a session
- DSU classes must expose parent, size, and structure explicitly

Graph:
- The main structure representing the input graph
- Must provide access to vertices and edges
- Parse from .inp files
- Immutable, all modifications require method call and .copy() for new instances

Dsu:
- Must support union and find operations
- Must support multiple strategies as defined in algo.py
- Contain DsuArray and DsuForest
- Have methods for union and find according to selected strategies
- Must provide methods to extract its DsuArray and DsuForest views for further application

DsuArray:
- Internal data structure of Dsu representing DSU as arrays
- Used for executing union/find operations efficiently
- Must provide methods to extract parent and size arrays for rendering

DsuForest:
- Internal data structure of Dsu representing DSU as a forest of trees
- Used for visualizing DSU structure
- Must provide methods to extract tree structures for rendering

Vertex and Edge:
- Simple data classes representing graph vertices and edges
- Must provide necessary attributes for identification, weight, coordinates, should not
bother with rendering details, only data and state.

==================================================

session.py

Responsibility:
- Orchestrate algorithm execution, state history and visualization snapshots
- Receive user commands from board.py and panel.py by appropriate APIs.

Contained class:
- KruskalSession
- KruskalSnapshot

Core logic:
- Own the active algo.KruskalRunner instance
- Maintain iteration index i
- Control play, pause, resume, step forward, step backward
- Store full state snapshots for rollback
- Encapsulate timing, animation control, session lifecycle and configuration.
- Provide clear APIs for higher level modules (board.py and panel.py) to control execution:
    - start_session(graph, dsu_strategies, timing_config)
    - stop_session()
    - pause_session()
    - resume_session()
    - step_forward()
    - step_backward()
    - get_current_snapshot()
- Manage timing configuration:
    - Fixed duration T per iteration
    - Configurable within [0.1, 10.0] seconds
- Handle session lifecycle:
    1. Initialize session
    2. Run algorithm loop
    3. Pause, resume, step, or reset
    4. Terminate session
- Apply strategy switches and graph changes
- Only save visualization states (e.g. triggered/selected or not), not rendering logic.

Rules:
- Sessions proceeded by only advances or rewinds methods
- No direct rendering or UI logic
- Snapshots must be immutable and safe for (concurrent) reading
- Interact with graph representation only through algo.py
- All user commands flow through session.py
- State history must be sufficient to reconstruct visuals exactly

==================================================

board.py

Responsibility:
- Visualize graph and DSU state

Contained class:
- KruskalBoard
- Animator
- StaticVisualizer
- DynamicVisualizer
- GraphRepresenter
- DsuArrayRepresenter
- DsuForestRepresenter

Core logic:
- Render fixed graph layout if no graph change
- All animation is encapsulated in Animator
- Animator contains StaticVisualizer and DynamicVisualizer
- StaticVisualizer handles non-animated rendering, require single snapshot
- DynamicVisualizer handles animated transitions, require two snapshots with step forward/backward direction
- GraphRepresenter handles graph rendering details, used by both visualizers
- DsuArrayRepresenter handles DSU array rendering details, used by both visualizers
- DsuForestRepresenter handles DSU forest rendering details, used by both visualizers
- Animate edge state transitions, based on snapshot data and encapsulating representer.
- Render DSU in forest and array form, based on snapshot data and encapsulating representer.
- Handle hover effects and callbacks

Rules:
- No algorithm control, only control session.py for state changes
- Render based only by provided options state and snapshots
- No direct interaction with algo.py or classes.py
- Communicates with session.py for state changes and proper rendering works.
- Route the hover events to the representers for handling.

==================================================

panel.py

Responsibility:
- Define user interface controls

Core logic:
- Provide buttons and sliders for user input control, including:
    - Start new session
    - Stop and reset session
    - Pause and continue execution
    - Step forward by one iteration
    - Step backward by one iteration
    - Select graph instance
    - Select DSU strategies
    - Adjust timing configuration
    - Display current iteration and MST weight
    - Display final statistics after session ends
- Handle user input events
- Translate UI events into board commands.

Rules:
- No algorithm or rendering logic
- Communicate only with board.py for orchestration.

==================================================

Interaction Summary

- panel.py sends commands to session.py
- session.py controls algo.py execution
- algo.py operates on classes.py structures
- session.py supplies read only snapshots to board.py
- board.py renders the current state

==================================================

Scope

This document defines module responsibilities and boundaries only.
Implementation details and coding style are specified elsewhere.
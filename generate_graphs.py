import os
import random
import networkx as nx

def generate_grid_graph(rows, cols, diagonals_mode='random', hole=None):
    """
    Generates a grid graph.
    diagonals_mode: 
        'none': No diagonals
        'random': Randomly pick None, TL-BR, or TR-BL for each cell (Planar embedding)
        'cross': Both diagonals (Non-planar embedding usually)
    hole: tuple (r, c) to exclude a node.
    """
    G = nx.Graph()
    
    nodes = {}
    cnt = 1
    
    # Create nodes
    for r in range(rows):
        for c in range(cols):
            if hole and r == hole[0] and c == hole[1]:
                continue
            
            # Coordinates (spacing 50)
            x = 50 + c * 50
            y = 50 + r * 50
            nodes[(r, c)] = cnt
            G.add_node(cnt, x=x, y=y)
            cnt += 1
            
    # Add edges
    # 1. Horizontal and Vertical
    for r in range(rows):
        for c in range(cols):
            if (r, c) not in nodes:
                continue
            
            u = nodes[(r, c)]
            
            # Horizontal (Right)
            if (r, c+1) in nodes:
                v = nodes[(r, c+1)]
                w = random.randint(1, 20)
                G.add_edge(u, v, weight=w)
                
            # Vertical (Down)
            if (r+1, c) in nodes:
                v = nodes[(r+1, c)]
                w = random.randint(1, 20)
                G.add_edge(u, v, weight=w)

    # 2. Diagonals (Cell based iteration)
    for r in range(rows - 1):
        for c in range(cols - 1):
            # Identify corners of the cell
            # TL: (r, c)
            # TR: (r, c+1)
            # BL: (r+1, c)
            # BR: (r+1, c+1)
            
            corners = [(r, c), (r, c+1), (r+1, c), (r+1, c+1)]
            if any(k not in nodes for k in corners):
                continue # Skip if any corner is missing (e.g. hole)
                
            u_tl = nodes[(r, c)]
            u_tr = nodes[(r, c+1)]
            u_bl = nodes[(r+1, c)]
            u_br = nodes[(r+1, c+1)]
            
            # Decide diagonal
            # 0: None
            # 1: TL-BR
            # 2: TR-BL
            
            choice = 0
            if diagonals_mode == 'random':
                choice = random.choice([0, 1, 2, 1, 2]) # Bias towards having a diagonal
            elif diagonals_mode == 'all':
                # For 2x2 single cell, 'all' means both (K4)
                # For larger grids, 'all' might mean specific pattern or just both (crossing)
                # User wants planar-ish tracking. 
                # Let's stick to random planar diagonals for general cases.
                choice = random.choice([1, 2])
            
            if choice == 1:
                w = random.randint(1, 20)
                G.add_edge(u_tl, u_br, weight=w)
            elif choice == 2:
                w = random.randint(1, 20)
                G.add_edge(u_tr, u_bl, weight=w)
            elif choice == 3: # Both (only if explicitly requested, not used in 'random')
                w1 = random.randint(1, 20)
                G.add_edge(u_tl, u_br, weight=w1)
                w2 = random.randint(1, 20)
                G.add_edge(u_tr, u_bl, weight=w2)

    return G

def write_graph(G, filename):
    # Calculate MST
    mst = nx.minimum_spanning_tree(G, weight='weight')
    mst_weight = int(mst.size(weight='weight'))
    
    # Write .inp
    with open(filename + '.inp', 'w') as f:
        f.write(f"{G.number_of_nodes()} {G.number_of_edges()}\n")
        f.write("*\n")
        
        # Nodes
        # Sort by ID
        sorted_nodes = sorted(G.nodes(data=True))
        for n_id, data in sorted_nodes:
            f.write(f"{n_id} {data['x']} {data['y']}\n")
            
        f.write("*\n")
        
        # Edges
        for u, v, data in G.edges(data=True):
            f.write(f"{u} {v} {data['weight']}\n")
            
    # Write .out
    with open(filename + '.out', 'w') as f:
        f.write(f"{mst_weight}\n")
        
    print(f"Generated {filename}.inp (N={G.number_of_nodes()}, M={G.number_of_edges()}, MST={mst_weight})")
    try:
        is_planar, _ = nx.check_planarity(G)
        print(f"  Planar: {is_planar}")
    except:
        print("  Planarity check failed")

def main():
    base_dir = os.path.join(os.path.dirname(__file__), 'graph')
    if not os.path.exists(base_dir):
        os.makedirs(base_dir)
        
    random.seed(123) # New seed
    
    # inst1: 2x2, 4 nodes. 
    # User said "add more edge ... to the small, square 4 nodes".
    # A 2x2 grid has 4 edges. Max edges for 4 nodes is 6 (K4).
    # Let's give it 5 edges (1 diagonal) or 6.
    # With 'random' mode it picks 1 diagonal.
    G1 = generate_grid_graph(2, 2, 'all') # 'all' here picks 1 or 2. Let's force 1 diagonal to be clean.
    # Actually let's just use 'random' which picks 1 diagonal per cell.
    # For 2x2 there is only 1 cell.
    G1 = generate_grid_graph(2, 2, 'all') 
    write_graph(G1, os.path.join(base_dir, 'inst1'))
    
    # inst2: 3x3 with hole at (1,1) -> 8 nodes (Ring)
    G2 = generate_grid_graph(3, 3, 'random', hole=(1,1))
    write_graph(G2, os.path.join(base_dir, 'inst2'))
    
    # inst3: 3x3
    G3 = generate_grid_graph(3, 3, 'random')
    write_graph(G3, os.path.join(base_dir, 'inst3'))
    
    # inst4: 4x4
    G4 = generate_grid_graph(4, 4, 'random')
    write_graph(G4, os.path.join(base_dir, 'inst4'))
    
    # inst5: 5x5
    G5 = generate_grid_graph(5, 5, 'random')
    write_graph(G5, os.path.join(base_dir, 'inst5'))
    
    # inst6: 6x3
    G6 = generate_grid_graph(6, 3, 'random')
    write_graph(G6, os.path.join(base_dir, 'inst6'))
    
    # inst7: 3x6
    G7 = generate_grid_graph(3, 6, 'random')
    write_graph(G7, os.path.join(base_dir, 'inst7'))
    
    # inst8: 8x8
    G8 = generate_grid_graph(8, 8, 'random')
    write_graph(G8, os.path.join(base_dir, 'inst8'))
    
    # inst9: 4x5 (was 10x2)
    G9 = generate_grid_graph(4, 5, 'random')
    write_graph(G9, os.path.join(base_dir, 'inst9'))
    
    # inst10: 5x4 (was 2x10)
    G10 = generate_grid_graph(5, 4, 'random')
    write_graph(G10, os.path.join(base_dir, 'inst10'))

if __name__ == "__main__":
    main()

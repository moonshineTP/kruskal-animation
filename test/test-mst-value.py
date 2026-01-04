import sys
import os
import glob
import networkx as nx

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from component.classes import Graph

def calculate_reference_mst(inp_path):
    try:
        g = Graph.from_file(inp_path)
    except Exception as e:
        print(f"Error reading {inp_path}: {e}")
        return None

    nx_graph = nx.Graph()
    nx_graph.add_nodes_from(g.vertices.keys())
    for e in g.edges:
        nx_graph.add_edge(e.u, e.v, weight=e.weight)
    
    if not nx.is_connected(nx_graph):
        # If graph is not connected, MST is sum of MSTs of components (MSF)
        # networkx minimum_spanning_tree works on disconnected graphs (returns forest)
        pass
        
    mst = nx.minimum_spanning_tree(nx_graph)
    return int(mst.size(weight='weight'))

def test_mst_values():
    graph_dir = os.path.join(os.path.dirname(__file__), '../graph')
    inp_files = glob.glob(os.path.join(graph_dir, '*.inp'))
    
    if not inp_files:
        print("No .inp files found.")
        sys.exit(1)

    all_passed = True
    print(f"Testing MST values for {len(inp_files)} instances...")

    for inp_path in sorted(inp_files):
        base_name = os.path.basename(inp_path)
        out_path = os.path.splitext(inp_path)[0] + '.out'
        
        if not os.path.exists(out_path):
            print(f"FAIL: {base_name} - Missing .out file")
            all_passed = False
            continue
            
        try:
            with open(out_path, 'r') as f:
                expected_weight = int(f.read().strip())
        except ValueError:
            print(f"FAIL: {base_name} - Invalid .out file content")
            all_passed = False
            continue

        calculated_weight = calculate_reference_mst(inp_path)
        
        if calculated_weight == expected_weight:
            print(f"PASS: {base_name} (MST = {expected_weight})")
        else:
            print(f"FAIL: {base_name} - Expected {expected_weight}, Got {calculated_weight}")
            all_passed = False

    if all_passed:
        print("\nAll MST value tests passed.")
        sys.exit(0)
    else:
        print("\nSome MST value tests failed.")
        sys.exit(1)

if __name__ == "__main__":
    test_mst_values()

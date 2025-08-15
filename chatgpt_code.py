import pandas as pd
import json
import networkx as nx
import matplotlib
# Use a non-interactive backend to prevent issues in certain environments
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import base64
import io
import collections

# --- Start of Fix ---

# Handle potential FileNotFoundError and create a graph.
# If the file doesn't exist, an empty graph will be created.
try:
    df = pd.read_csv('ProvidedCSV.csv')
    G = nx.from_pandas_edgelist(df, 'source', 'target')
except FileNotFoundError:
    # If file not found, create an empty DataFrame and an empty graph
    df = pd.DataFrame(columns=['source', 'target'])
    G = nx.Graph()

# Initialize variables with default values for an empty graph
edge_count = 0
highest_degree_node = None
average_degree = 0.0
density = 0.0
network_graph_base64 = ""
degree_histogram_base64 = ""

# Perform calculations only if the graph has nodes to avoid errors
if G.number_of_nodes() > 0:
    # 1. How many edges are in the network?
    edge_count = G.number_of_edges()

    # 2. Which node has the highest degree?
    degrees = dict(G.degree())
    highest_degree_node = max(degrees, key=degrees.get)
    
    # 3. What is the average degree of the network?
    average_degree = sum(degrees.values()) / G.number_of_nodes()

    # 4. What is the network density?
    density = nx.density(G)

    # 6. Draw the network with nodes labelled and edges shown. Encode as base64 PNG.
    plt.figure(figsize=(8, 6), dpi=80)
    pos = nx.spring_layout(G, seed=42)
    nx.draw(G, pos, with_labels=True, node_color='skyblue', node_size=500, font_size=10, edge_color='gray')
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    plt.close()
    buf.seek(0)
    network_graph_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')

    # 7. Plot the degree distribution as a bar chart with green bars. Encode as base64 PNG.
    degree_sequence = sorted([d for n, d in G.degree()], reverse=True)
    degree_counts = collections.Counter(degree_sequence)
    deg, cnt = zip(*degree_counts.items())

    plt.figure(figsize=(8, 6), dpi=80)
    plt.bar(deg, cnt, color='green')
    plt.title("Degree Distribution")
    plt.xlabel("Degree")
    plt.ylabel("Number of Nodes")
    plt.xticks(range(min(deg), max(deg) + 1))
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    plt.close()
    buf.seek(0)
    degree_histogram_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')

# --- End of Fix ---

# 5. What is the length of the shortest path between Alice and Eve?
# This is calculated outside the main 'if' block as it has its own error handling
# that works for empty or disconnected graphs.
try:
    shortest_path_alice_eve = nx.shortest_path_length(G, source='Alice', target='Eve')
except (nx.NetworkXNoPath, nx.NodeNotFound):
    shortest_path_alice_eve = -1 # Path or nodes don't exist

# Prepare the final JSON object
result = {
    "edge_count": edge_count,
    "highest_degree_node": highest_degree_node,
    "average_degree": average_degree,
    "density": density,
    "shortest_path_alice_eve": shortest_path_alice_eve,
    "network_graph": network_graph_base64,
    "degree_histogram": degree_histogram_base64
}

# Print the JSON object
print(json.dumps(result, indent=2))
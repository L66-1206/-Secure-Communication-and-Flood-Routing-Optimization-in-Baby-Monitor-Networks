# ===============================================================
# Flood Routing Simulation - CCN Coursework Assignment (24-25)
# Author: Haotian Liu (Student ID: 2880788)
# 
# This Python script simulates flood routing in a randomly 
# generated network of 25 nodes using NetworkX. Each node has 
# a FIFO buffer, and each packet carries a TTL counter to limit 
# its propagation. The simulation tracks queue lengths and 
# duplicate packets over time.
#
# How to Run:
# 1. Ensure Python 3+ is installed.
# 2. Install required packages:
#    pip install networkx matplotlib numpy seaborn
# 3. Run the script:
#    python flood_routing_simulation.py
#
# Output:
# - Queue heatmap over time
# - Cumulative duplicate packet graph
# - Node Topology diagram (With average congestion)
# - The terminal output provides detailed processes and data
# ===============================================================



# ===============================================================
# Optional Enhancements (For Evaluation and Comparison):                                                                     
#
# This script includes two commented enhancement schemes.                                                  ┌─────────────────┐
# You can manually enable them by:                                                                         │              ^   ^               │
#                                                                                                          │            ( o   o )             │
# ➤ Enhancement 1 – TTL-based Priority + Path Memory (No Loops):                                         │              \___/               │
#    - Go to the section labeled "Optional Enhancements 1"                                                 │           Happy Coding           │
#    - Comment out the default code block                                                                  │    For The Last Assignment! :)   │
#    - Uncomment the corresponding enhancement code block                                                  └─────────────────┘
#
# ➤ Enhancement 2 – Duplicate Suppression:
#    - Go to the section labeled "Optional Enhancements 2"
#    - Comment out the default code block
#    - Uncomment the corresponding enhancement code block
#
# Tip: Enabling only one enhancement at a time makes it easier to compare their effects. :)
# ===============================================================


import networkx as nx
import matplotlib.pyplot as plt
from collections import deque
import random
from mpl_toolkits.mplot3d import Axes3D
import numpy as np
import seaborn as sns
import heapq  # Required for TTL-priority queue



# Simulation Parameters
n_nodes = 25
p_connect = 0.25
max_steps = 50
initial_source = 0
initial_ttl = 10

# Packet Class Definition
class Packet:
    def __init__(self, source, current_node, ttl):
        self.source = source
        self.ttl = ttl
        self.current_node = current_node
        self.id = random.randint(0, 1_000_000)

# Network Initialization
G = nx.erdos_renyi_graph(n=n_nodes, p=p_connect)

# Randomly relabel node IDs
mapping = dict(zip(G.nodes, random.sample(list(G.nodes), len(G.nodes))))
G = nx.relabel_nodes(G, mapping)
G.remove_edges_from(nx.selfloop_edges(G))  # Remove self-loops

print("\n--- Network Links (Edges) ---")
for edge in sorted(G.edges()):
    print(f"{edge[0]} <--> {edge[1]}")

node_buffers = {i: deque() for i in G.nodes}
queue_history = {i: [] for i in G.nodes}
received_by_node = {i: set() for i in G.nodes}
duplicate_count = 0
duplicate_by_node = {i: 0 for i in G.nodes}  # The count of repeated packets for each node
ttl_drop_count = 0

# Initialization
initial_packet = Packet(source=initial_source, current_node=initial_source, ttl=initial_ttl)
node_buffers[initial_source].append(initial_packet)
received_by_node[initial_source].add(initial_packet.id)

# Simulation Loop
duplicate_over_time = []

for t in range(max_steps):
    print(f"\n=== Time Step {t} ===")
    new_arrivals = {i: [] for i in G.nodes}
    link_used = set()

    for node in G.nodes:
        queue_history[node].append(len(node_buffers[node]))
        if not node_buffers[node]:
            print(f"Node {node}: idle")
            continue

        print(f"Node {node}: processing buffer (len={len(node_buffers[node])})")
        max_process_per_step = 1  # Each node can process at most one packet per round
        for _ in range(min(len(node_buffers[node]), max_process_per_step)):

            pkt = node_buffers[node].popleft()
            if pkt.ttl <= 0:
                ttl_drop_count += 1  # Statistical discarding
                print(f"  Packet {pkt.id} dropped due to TTL=0")
                continue

            sent = False  # Check if there are any neighbors who have successfully sent out

            for neighbor in G.neighbors(node):
                link = tuple(sorted((node, neighbor)))  # Ensure the consistency of the edges in the undirected graph

                if link in link_used:
                    print(f"× Link {link} already used for Packet {pkt.id}")
                    continue

                new_pkt = Packet(pkt.source, neighbor, pkt.ttl - 1)
                new_pkt.id = pkt.id  # preserve original packet ID
                link_used.add(link)
                new_arrivals[neighbor].append(new_pkt)

                print(f"√ Packet {pkt.id} (TTL={pkt.ttl}) forwarded to Node {neighbor}")
                sent = True

            if not sent:
                if pkt.ttl <= 1:
                    print(f"× Packet {pkt.id} dropped due to TTL=0")


    # Queue resolution with random shuffling
    for node in sorted(G.nodes):
        if new_arrivals[node]:
            random.shuffle(new_arrivals[node])
            for pkt in new_arrivals[node]:
                if pkt.id in received_by_node[node]:
                    duplicate_count += 1
                    duplicate_by_node[node] += 1  # Record the duplicate packets received by each node
                else:
                    received_by_node[node].add(pkt.id)
                node_buffers[node].append(pkt)

    duplicate_over_time.append(duplicate_count)










# ===============================================================
# ===============================================================
# Optional Enhancements 1:
# 1.  TTL-based queue priority (heapq)
# 2.  Avoid forwarding to already visited nodes (loop prevention)
# ===============================================================
# ===============================================================

# n_nodes = 25
# p_connect = 0.25
# max_steps = 50
# initial_source = 0
# initial_ttl = 10

# class Packet:
#     def __init__(self, source, current_node, ttl, path=None):
#         self.source = source
#         self.ttl = ttl
#         self.current_node = current_node
#         self.id = random.randint(0, 1_000_000)
#         self.path = path or [current_node] # Add the path

#     def __lt__(self, other): # Allow heapq to compare packets
#         return self.ttl < other.ttl

# G = nx.erdos_renyi_graph(n=n_nodes, p=p_connect)

# mapping = dict(zip(G.nodes, random.sample(list(G.nodes), len(G.nodes))))
# G = nx.relabel_nodes(G, mapping)

# G.remove_edges_from(nx.selfloop_edges(G))
# print("\n--- Network Links (Edges) ---")
# for edge in sorted(G.edges()):
#     print(f"{edge[0]} <--> {edge[1]}")

# node_buffers = {i: [] for i in G.nodes}
# queue_history = {i: [] for i in G.nodes}
# received_by_node = {i: set() for i in G.nodes}
# duplicate_count = 0
# duplicate_by_node = {i: 0 for i in G.nodes}
# ttl_drop_count = 0

# initial_packet = Packet(source=initial_source, current_node=initial_source, ttl=initial_ttl)
# node_buffers[initial_source].append(initial_packet)
# received_by_node[initial_source].add(initial_packet.id)

# duplicate_over_time = []

# for t in range(max_steps):
#     print(f"\n=== Time Step {t} ===")
#     new_arrivals = {i: [] for i in G.nodes}
#     link_used = set()

#     for node in G.nodes:
#         queue_history[node].append(len(node_buffers[node]))
#         if not node_buffers[node]:
#             print(f"Node {node}: idle")
#             continue

#         print(f"Node {node}: processing buffer (len={len(node_buffers[node])})")
#         max_process_per_step = 1
#         for _ in range(min(len(node_buffers[node]), max_process_per_step)):

#             pkt = heapq.heappop(node_buffers[node])
#             if pkt.ttl <= 0:
#                 ttl_drop_count += 1
#                 print(f"  Packet {pkt.id} dropped due to TTL=0")
#                 continue

#             sent = False

#             for neighbor in G.neighbors(node):
#                 link = tuple(sorted((node, neighbor)))

#                 if link in link_used:
#                     print(f"× Link {link} already used for Packet {pkt.id}")
#                     continue

#                 if neighbor in pkt.path:
#                     print(f"× Packet {pkt.id} not forwarded to Node {neighbor} (already visited)") # Add a new log
#                     continue

#                 # Copy the path and add a new node
#                 new_path = pkt.path + [neighbor]
#                 new_pkt = Packet(pkt.source, neighbor, pkt.ttl - 1, path=new_path)
#                 new_pkt.id = pkt.id  # preserve original packet ID

#                 link_used.add(link)
#                 new_arrivals[neighbor].append(new_pkt)

#                 print(f"√ Packet {pkt.id} (TTL={pkt.ttl}) forwarded to Node {neighbor}")
#                 sent = True

#             if not sent:
#                 if pkt.ttl <= 1:
#                     print(f"× Packet {pkt.id} dropped due to TTL=0")

#     for node in sorted(G.nodes):
#         if new_arrivals[node]:
#             random.shuffle(new_arrivals[node])
#             for pkt in new_arrivals[node]:
#                 if pkt.id in received_by_node[node]:
#                     duplicate_count += 1
#                     duplicate_by_node[node] += 1
#                 else:
#                     received_by_node[node].add(pkt.id)
#                 heapq.heappush(node_buffers[node], pkt) # TTL-priority version

#     duplicate_over_time.append(duplicate_count)










# ===============================================================
# ===============================================================
# Optional Enhancements 2
# 1.  Duplicate suppression at forwarding stage
# 2.  Receiver-side duplicate filtering
# ===============================================================
# ===============================================================

# n_nodes = 25
# p_connect = 0.25
# max_steps = 50
# initial_source = 0
# initial_ttl = 10

# class Packet:
#     def __init__(self, source, current_node, ttl):
#         self.source = source
#         self.ttl = ttl
#         self.current_node = current_node
#         self.id = random.randint(0, 1_000_000)

# G = nx.erdos_renyi_graph(n=n_nodes, p=p_connect)

# mapping = dict(zip(G.nodes, random.sample(list(G.nodes), len(G.nodes))))
# G = nx.relabel_nodes(G, mapping)

# G.remove_edges_from(nx.selfloop_edges(G))
# print("\n--- Network Links (Edges) ---")
# for edge in sorted(G.edges()):
#     print(f"{edge[0]} <--> {edge[1]}")

# node_buffers = {i: deque() for i in G.nodes}
# queue_history = {i: [] for i in G.nodes}
# received_by_node = {i: set() for i in G.nodes}
# duplicate_count = 0
# duplicate_by_node = {i: 0 for i in G.nodes}
# ttl_drop_count = 0

# initial_packet = Packet(source=initial_source, current_node=initial_source, ttl=initial_ttl)
# node_buffers[initial_source].append(initial_packet)
# received_by_node[initial_source].add(initial_packet.id)

# duplicate_over_time = []

# for t in range(max_steps):
#     print(f"\n=== Time Step {t} ===")
#     new_arrivals = {i: [] for i in G.nodes}
#     link_used = set()

#     for node in G.nodes:
#         queue_history[node].append(len(node_buffers[node]))
#         if not node_buffers[node]:
#             print(f"Node {node}: idle")
#             continue

#         print(f"Node {node}: processing buffer (len={len(node_buffers[node])})")
#         max_process_per_step = 1
#         for _ in range(min(len(node_buffers[node]), max_process_per_step)):

#             pkt = node_buffers[node].popleft()
#             if pkt.ttl <= 0:
#                 ttl_drop_count += 1
#                 print(f"  Packet {pkt.id} dropped due to TTL=0")
#                 continue

#             sent = False

#             for neighbor in G.neighbors(node):
#                 link = tuple(sorted((node, neighbor)))

#                 if link in link_used:
#                     print(f"× Link {link} already used for Packet {pkt.id}")
#                     continue
#                 # Add the copy receiving suppression log
#                 if pkt.id in received_by_node[neighbor]:
#                     print(f"× Packet {pkt.id} not forwarded to Node {neighbor} (already received)")
#                     continue


#                 new_pkt = Packet(pkt.source, neighbor, pkt.ttl - 1)
#                 new_pkt.id = pkt.id
#                 link_used.add(link)
#                 new_arrivals[neighbor].append(new_pkt)

#                 print(f"√ Packet {pkt.id} (TTL={pkt.ttl}) forwarded to Node {neighbor}")
#                 sent = True

#             if not sent:
#                 if pkt.ttl <= 1:
#                     print(f"× Packet {pkt.id} dropped due to TTL=0")

#     for node in sorted(G.nodes):
#         if new_arrivals[node]:
#             random.shuffle(new_arrivals[node])
#             for pkt in new_arrivals[node]:
#                 if pkt.id in received_by_node[node]:
#                     duplicate_count += 1
#                     duplicate_by_node[node] += 1
#                 else:
#                     received_by_node[node].add(pkt.id)
#                 node_buffers[node].append(pkt)

#     duplicate_over_time.append(duplicate_count)


# Visualization
queue_matrix = np.array([queue_history[node] for node in sorted(G.nodes)])

plt.figure(figsize=(12, 6))

# Draw a heat map
ax = sns.heatmap(queue_matrix, cmap='YlOrRd', cbar=True, linewidths=0.5, linecolor='lightgray')

plt.xlabel('Time')
plt.ylabel('Node')
plt.title('Queue Length Heatmap')

# Set the main scale of the X-axis: 0, 5, 10,... max_steps (including the finish line)
step_ticks = list(range(0, max_steps + 1, 5))
ax.set_xticks(step_ticks)
ax.set_xticklabels(step_ticks)

# Set the Y-axis scale (node number)
node_labels = sorted(G.nodes)
ax.set_yticks(np.arange(len(node_labels)) + 0.5)
ax.set_yticklabels(node_labels, rotation=0)

for x in step_ticks:
    ax.axvline(x=x, color='gray', linestyle='--', linewidth=0.5)

for y in range(len(G.nodes)):
    ax.axhline(y=y, color='gray', linestyle='--', linewidth=0.5)

plt.tight_layout()
plt.show()

# Duplicate packets over time
plt.figure(figsize=(10, 4))
plt.plot(range(max_steps), duplicate_over_time, marker='o', color='crimson')
plt.xlabel("Time step")
plt.ylabel("Cumulative duplicate packets")
plt.title("Duplicate Packet Count Over Time")
plt.grid(True)
plt.tight_layout()
plt.show()

# Network congestion visualization
plt.figure(figsize=(10, 7))
pos = nx.spring_layout(G, seed=42)

# Calculate the average queuing length of each node
avg_queue = {node: np.mean(queue_history[node]) for node in G.nodes}
values = list(avg_queue.values())

# Draw the network diagram
nodes = nx.draw_networkx_nodes(
    G, pos,
    node_size=600,
    node_color=values,
    cmap=plt.cm.YlOrRd,
    alpha=0.9
)
nx.draw_networkx_edges(G, pos, alpha=0.4, width=1.2)
nx.draw_networkx_labels(G, pos, font_size=10, font_color='black')

plt.title("Network Congestion Levels")
plt.colorbar(nodes, label="Average Queue Length")
plt.axis('off')
plt.tight_layout()
plt.show()

# Summary Output
print("\n--- Packet Receipt Summary ---")
for node in sorted(G.nodes):
    received = len(received_by_node[node])
    duplicates = duplicate_by_node[node]
    if received:
        print(f"Node {node}: √ received {received} packet(s), ∞ {duplicates} duplicate(s)")
    else:
        print(f"Node {node}: × did NOT receive any packets")
print(f"\nTotal duplicate packets: {duplicate_count}")
print(f"Total packets dropped due to TTL=0: {ttl_drop_count}")



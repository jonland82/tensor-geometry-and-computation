"""Exact integral time-expanded max-flow schedules for independent packets."""
import numpy as np
import matplotlib.pyplot as plt
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow
from common import save, write_json

NETWORKS = {
    "Direct link": (2, [(0,1)], 1),
    "Three-hop chain": (4, [(0,1),(1,2),(2,3)], 3),
    "Merge bottleneck": (5, [(0,1),(0,2),(1,3),(2,3),(3,4)], 3),
    "Two parallel routes": (4, [(0,1),(0,2),(1,3),(2,3)], 2),
}

def capacity(nodes, edges, horizon, packets):
    rows, cols, vals = [], [], []
    for t in range(horizon):
        for u in range(nodes):
            rows.append(t*nodes+u); cols.append((t+1)*nodes+u); vals.append(packets)
        for u,v in edges:
            rows.append(t*nodes+u); cols.append((t+1)*nodes+v); vals.append(1)
    graph = csr_matrix((np.array(vals,dtype=np.int64), (rows,cols)),
                       shape=((horizon+1)*nodes,)*2)
    return int(maximum_flow(graph, 0, horizon*nodes+nodes-1).flow_value)

def run():
    results = []
    fig, axes = plt.subplots(1,2,figsize=(12,4.8))
    for name,(nodes,edges,distance) in NETWORKS.items():
        graph = np.zeros((nodes,nodes),dtype=np.int64)
        for u,v in edges: graph[u,v] = 1
        cut = int(maximum_flow(csr_matrix(graph),0,nodes-1).flow_value)
        times, bounds = [], []
        for n in range(1,25):
            lower = max(distance, (n+cut-1)//cut)
            t = lower
            while capacity(nodes,edges,t,n) < n: t += 1
            assert capacity(nodes,edges,t,n) >= n
            if t > 1: assert capacity(nodes,edges,t-1,n) < n
            assert t == distance + (n+cut-1)//cut - 1
            times.append(t); bounds.append(lower)
            results.append(dict(network=name,packets=n,min_rounds=t,
                causal_cut_lower_bound=lower,shortest_path=distance,cut_capacity=cut))
        style = "--" if name == "Merge bottleneck" else "-"
        line, = axes[0].plot(range(1,25),times,style,label=name)
        axes[1].plot(range(1,25),np.array(times)-bounds,style,label=name,color=line.get_color())
    axes[0].set(title="Exact copying time from time-expanded max flow",
        xlabel="Number of independent bits",ylabel="Minimum rounds")
    axes[1].set(title="Delay beyond causal and cut-capacity bounds",
        xlabel="Number of independent bits",ylabel="Optimum minus lower bound (rounds)")
    axes[0].legend(fontsize=9); axes[1].set_yticks([0,1,2])
    save(fig,"03_network_optimal_schedules")
    n = np.arange(1,25)
    fig,ax = plt.subplots(figsize=(7.5,4.5))
    for m in (1,2,4):
        copy = (n+m-1)//m
        ax.step(n,copy,where="mid",label=f"Copy, {m} {'slot' if m == 1 else 'slots'} in flight")
    ax.plot(n,np.ones_like(n),"k--",label="Parity, any slot count")
    ax.set(xlabel="Input bits at the sender",ylabel="Time / one-way travel time",
           title="Direct-link calibration: parity stays flat; copying needs batches")
    ax.legend(fontsize=9)
    save(fig,"04_parity_vs_copy")
    write_json("network_schedules",results)
    print("Network schedules: 96 optima certified by flow at T and T-1.")

if __name__ == "__main__": run()

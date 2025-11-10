# meeting_rooms/graph_utils.py
import heapq
from typing import Dict, List, Tuple

Graph = Dict[str, List[Tuple[str, float]]]

def dijkstra(graph: Graph, start: str) -> Dict[str, float]:
    """Return dict of shortest distances from start to all reachable nodes."""
    dist = {node: float("inf") for node in graph}
    if start not in graph:
        return dist
    dist[start] = 0
    pq = [(0, start)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in graph.get(u, []):
            nd = d + w
            if nd < dist.get(v, float("inf")):
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist

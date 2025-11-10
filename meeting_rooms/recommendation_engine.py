# meeting_rooms/recommendation_engine.py
from flask import request, jsonify
from meeting_rooms.graph_utils import dijkstra
from typing import List, Dict

def recommend_room_with_distance(graph: Dict[str, list], rooms: List[dict], participants: List[dict], last_preferred: str = None):
    """
    graph: adjacency list with weights
    rooms: list of {name, capacity, available}
    participants: list of {name, location}
    returns chosen room dict or None
    """
    # filter rooms
    needed = len(participants)
    available_rooms = [r for r in rooms if r.get("available") and r.get("capacity", 0) >= needed]
    if not available_rooms:
        return None

    # Precompute all participants shortest paths (could be cached)
    participant_dist_maps = []
    for p in participants:
        start = p.get("location")
        dist_map = dijkstra(graph, start)
        participant_dist_maps.append(dist_map)

    # compute total distances for each room
    totals = {}
    for r in available_rooms:
        node = r["name"]
        s = 0
        unreachable = False
        for dmap in participant_dist_maps:
            d = dmap.get(node, float("inf"))
            if d == float("inf"):
                unreachable = True
                break
            s += d
        if unreachable:
            totals[node] = float("inf")
        else:
            totals[node] = s

    # choose minimal sum distance
    sorted_rooms = sorted(available_rooms, key=lambda x: (totals.get(x["name"], float("inf")), 0 if x["name"]==last_preferred else 1))
    chosen = sorted_rooms[0] if sorted_rooms and totals.get(sorted_rooms[0]["name"], float("inf")) < float("inf") else None
    return chosen

def recommend_room_route():
    payload = request.json or {}
    graph = payload.get("graph")
    rooms = payload.get("rooms", [])
    participants = payload.get("participants", [])
    last_pref = payload.get("last_preferred")
    if not graph or not rooms or not participants:
        return jsonify({"error": "graph, rooms, participants required"}), 400
    chosen = recommend_room_with_distance(graph, rooms, participants, last_pref)
    return jsonify({"recommended": chosen})

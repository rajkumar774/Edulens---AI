"""
EduLens AI — Prerequisite Graph Builder
Builds adjacency list of concept dependencies for predictive gap sealing
"""

from typing import List, Dict, Any


def build_prerequisite_graph(concept_scores: List[Dict[str, Any]], prerequisites: Dict[str, str] = None) -> Dict[str, Any]:
    """
    Build an adjacency list of concept dependencies.
    When concept C has a gap, check if its prerequisite P also has a gap — then P is the ROOT issue.

    Returns:
        {
            "nodes": [{"id": "Optics", "score": 45, "classification": "needs_work", ...}],
            "edges": [{"from": "Wave Properties", "to": "Optics"}],
            "root_causes": ["Wave Properties"],
            "adjacency_list": {"Optics": ["Wave Properties"], ...}
        }
    """
    # Build nodes
    nodes = []
    score_map = {}
    classification_map = {}

    for cs in concept_scores:
        concept = cs.get("concept", cs["topic"])
        nodes.append({
            "id": concept,
            "topic": cs["topic"],
            "score": cs.get("weighted_score", cs.get("score", 0)),
            "classification": cs.get("classification", "stable"),
            "frequency": cs.get("frequency", 1),
        })
        score_map[concept] = cs.get("weighted_score", cs.get("score", 0))
        classification_map[concept] = cs.get("classification", "stable")

    # Build edges from prerequisites
    edges = []
    adjacency_list = {}

    if prerequisites:
        for concept, prereq in prerequisites.items():
            edges.append({"from": prereq, "to": concept})
            if concept not in adjacency_list:
                adjacency_list[concept] = []
            adjacency_list[concept].append(prereq)

    # Identify root causes
    root_causes = find_root_causes(adjacency_list, classification_map)

    return {
        "nodes": nodes,
        "edges": edges,
        "root_causes": root_causes,
        "adjacency_list": adjacency_list,
    }


def find_root_causes(
    adjacency_list: Dict[str, List[str]],
    classification_map: Dict[str, str]
) -> List[str]:
    """
    Find root cause concepts:
    A concept is a root cause if:
    1. It has a gap (critical or needs_work)
    2. It is a prerequisite for other concepts that also have gaps
    3. It has no prerequisites with gaps itself (it's the deepest gap)
    """
    gap_concepts = {c for c, cls in classification_map.items() if cls in ("critical", "needs_work")}

    root_causes = []
    for concept in gap_concepts:
        # Check if this concept's prerequisites also have gaps
        prereqs = adjacency_list.get(concept, [])
        prereq_gaps = [p for p in prereqs if p in gap_concepts]

        if not prereq_gaps:
            # This concept has no prerequisite gaps — it might be a root cause
            # Check if other gap concepts depend on this one
            is_dependency = False
            for other_concept, other_prereqs in adjacency_list.items():
                if concept in other_prereqs and other_concept in gap_concepts:
                    is_dependency = True
                    break

            if is_dependency:
                root_causes.append(concept)

    # If no root causes found through dependencies, return the weakest concepts
    if not root_causes and gap_concepts:
        root_causes = list(gap_concepts)[:3]

    return root_causes

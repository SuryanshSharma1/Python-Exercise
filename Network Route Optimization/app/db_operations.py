import json
import networkx as nx

from app import db
from app.models import (
    Node,
    Edge,
    RouteHistory
)
from datetime import datetime

def create_node(name):

    existing = Node.query.filter_by(
        name=name
    ).first()

    if existing:
        return None, "Duplicate node"

    node = Node(name=name)

    db.session.add(node)
    db.session.commit()

    return node, None


def get_all_nodes():

    return Node.query.all()


def create_edge(
        source_name,
        destination_name,
        latency):

    source = Node.query.filter_by(
        name=source_name
    ).first()

    destination = Node.query.filter_by(
        name=destination_name
    ).first()

    if not source or not destination:
        return None, "Nodes not found"

    duplicate = Edge.query.filter_by(
        source_id=source.id,
        destination_id=destination.id
    ).first()

    if duplicate:
        return None, "Duplicate edge"

    edge = Edge(
        source_id=source.id,
        destination_id=destination.id,
        latency=latency
    )

    db.session.add(edge)
    db.session.commit()

    return edge, None


def get_all_edges():

    return Edge.query.all()


def build_graph():

    graph = nx.DiGraph()

    nodes = Node.query.all()

    for node in nodes:
        graph.add_node(node.name)

    edges = Edge.query.all()

    for edge in edges:

        graph.add_edge(
            edge.source.name,
            edge.destination.name,
            weight=edge.latency
        )

    return graph


def shortest_route(
        source,
        destination):

    graph = build_graph()

    try:

        path = nx.shortest_path(
            graph,
            source,
            destination,
            weight="weight"
        )

        latency = nx.shortest_path_length(
            graph,
            source,
            destination,
            weight="weight"
        )

        history = RouteHistory(
            source=source,
            destination=destination,
            total_latency=latency,
            path=json.dumps(path)
        )

        db.session.add(history)
        db.session.commit()

        return {
            "total_latency": latency,
            "path": path
        }, None

    except nx.NetworkXNoPath:

        return None, \
            f"No path exists between {source} and {destination}"

    except nx.NodeNotFound:

        return None, "Invalid or non-existent nodes"


def get_history(
        source=None,
        destination=None,
        limit=None,
        date_from=None,
        date_to=None):

    query = RouteHistory.query

    if source:
        query = query.filter_by(
            source=source
        )

    if destination:
        query = query.filter_by(
            destination=destination
        )

    if date_from:

        query = query.filter(
            RouteHistory.created_at >=
            datetime.utcfromtimestamp(
                date_from
            )
        )

    if date_to:

        query = query.filter(
            RouteHistory.created_at <=
            datetime.utcfromtimestamp(
                date_to
            )
        )

    query = query.order_by(
        RouteHistory.created_at.desc()
    )

    if limit:
        query = query.limit(limit)

    return query.all()

def delete_node(node_id):

    node = Node.query.get(node_id)

    if not node:
        return False

    Edge.query.filter(
        (Edge.source_id == node_id) |
        (Edge.destination_id == node_id)
    ).delete()

    db.session.delete(node)
    db.session.commit()

    return True


def delete_edge(edge_id):

    edge = Edge.query.get(edge_id)

    if not edge:
        return False

    db.session.delete(edge)
    db.session.commit()

    return True
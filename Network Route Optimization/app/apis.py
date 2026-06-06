import json

from flask import (
    Blueprint,
    request,
    jsonify
)

from app.db_operations import (
    create_node,
    get_all_nodes,
    create_edge,
    get_all_edges,
    shortest_route,
    get_history,
    delete_node,
    delete_edge
)

api_bp = Blueprint(
    "api",
    __name__
)

@api_bp.route(
    "/nodes",
    methods=["POST"]
)
def add_node():

    data = request.get_json()

    name = data.get("name")

    if not name:
        return jsonify({
            "error": "Name missing"
        }), 400

    node, error = create_node(name)

    if error:
        return jsonify({
            "error": error
        }), 400

    return jsonify({
        "id": node.id,
        "name": node.name
    }), 201

@api_bp.route(
    "/nodes",
    methods=["GET"]
)
def nodes():

    result = []

    for node in get_all_nodes():

        result.append({
            "id": node.id,
            "name": node.name
        })

    return jsonify(result)

@api_bp.route(
    "/edges",
    methods=["POST"]
)
def add_edge():

    data = request.get_json()

    source = data.get("source")
    destination = data.get("destination")
    latency = data.get("latency")

    if not source or not destination:
        return jsonify({
            "error":
            "Source/destination missing"
        }), 400

    if latency <= 0:
        return jsonify({
            "error":
            "Latency must be > 0"
        }), 400

    edge, error = create_edge(
        source,
        destination,
        latency
    )

    if error:
        return jsonify({
            "error": error
        }), 400

    return jsonify({
        "id": edge.id,
        "source": source,
        "destination": destination,
        "latency": latency
    }), 201

@api_bp.route(
    "/edges",
    methods=["GET"]
)
def edges():

    result = []

    for edge in get_all_edges():

        result.append({
            "id": edge.id,
            "source": edge.source.name,
            "destination": edge.destination.name,
            "latency": edge.latency
        })

    return jsonify(result)


@api_bp.route(
    "/routes/shortest",
    methods=["POST"]
)
def shortest():

    data = request.get_json()

    source = data.get("source")
    destination = data.get("destination")

    result, error = shortest_route(
        source,
        destination
    )

    if error:

        status = (
            404
            if "No path" in error
            else 400
        )

        return jsonify({
            "error": error
        }), status

    return jsonify(result)


@api_bp.route(
    "/routes/history",
    methods=["GET"]
)
def history():

    source = request.args.get(
        "source"
    )

    destination = request.args.get(
        "destination"
    )

    limit = request.args.get(
        "limit",
        type=int
    )

    date_from = request.args.get(
        "date_from",
        type=int
    )

    date_to = request.args.get(
        "date_to",
        type=int
    )

    records = get_history(
        source,
        destination,
        limit,
        date_from,
        date_to
    )

    result = []

    for record in records:

        result.append({
            "id": record.id,
            "source": record.source,
            "destination": record.destination,
            "total_latency":
                record.total_latency,
            "path":
                json.loads(record.path),
            "created_at":record.created_at.strftime(
            "%Y-%m-%dT%H:%M:%SZ"
            )
        })

    return jsonify(result)

@api_bp.route(
    "/nodes/<int:node_id>",
    methods=["DELETE"]
)
def remove_node(node_id):

    deleted = delete_node(node_id)

    if not deleted:
        return jsonify({
            "error": "Node not found"
        }), 404

    return jsonify({
        "message": "Node deleted successfully"
    }), 200


@api_bp.route(
    "/edges/<int:edge_id>",
    methods=["DELETE"]
)
def remove_edge(edge_id):

    deleted = delete_edge(edge_id)

    if not deleted:
        return jsonify({
            "error": "Edge not found"
        }), 404

    return jsonify({
        "message": "Edge deleted successfully"
    }), 200
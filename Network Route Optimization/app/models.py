from datetime import datetime
from app import db


class Node(db.Model):

    __tablename__ = "nodes"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )


class Edge(db.Model):

    __tablename__ = "edges"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    source_id = db.Column(
        db.Integer,
        db.ForeignKey("nodes.id"),
        nullable=False
    )

    destination_id = db.Column(
        db.Integer,
        db.ForeignKey("nodes.id"),
        nullable=False
    )

    latency = db.Column(
        db.Float,
        nullable=False
    )

    source = db.relationship(
        "Node",
        foreign_keys=[source_id]
    )

    destination = db.relationship(
        "Node",
        foreign_keys=[destination_id]
    )


class RouteHistory(db.Model):

    __tablename__ = "route_history"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    source = db.Column(db.String(100))

    destination = db.Column(db.String(100))

    total_latency = db.Column(db.Float)

    path = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
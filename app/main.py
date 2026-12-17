from flask import Flask, jsonify, request
from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import get_engine
from .models import Customer, Order

app = Flask(__name__)
engine = get_engine()


@app.post("/customers")
def create_customer():
    with Session(engine) as session:
        customer = Customer(name=request.json["name"])
        session.add(customer)
        session.commit()
        return jsonify(id=customer.id, name=customer.name), 201


@app.get("/customers")
def list_customers():
    with Session(engine) as session:
        rows = session.scalars(select(Customer)).all()
        return jsonify([{"id": c.id, "name": c.name} for c in rows])


@app.post("/orders")
def create_order():
    with Session(engine) as session:
        order = Order(
            customer_id=request.json["customer_id"],
            total_cents=request.json["total_cents"],
        )
        session.add(order)
        session.commit()
        return jsonify(id=order.id), 201


@app.get("/orders")
def list_orders():
    with Session(engine) as session:
        rows = session.scalars(select(Order)).all()
        return jsonify(
            [{"id": o.id, "customer_id": o.customer_id, "total_cents": o.total_cents} for o in rows]
        )

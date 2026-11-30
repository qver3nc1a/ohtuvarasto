import math

from flask import Flask, abort, redirect, render_template, request, url_for

from .varasto import Varasto


def create_app():
    app = Flask(__name__)
    app.config["WAREHOUSES"] = []

    @app.get("/")
    def index():
        return render_template("index.html", warehouses=app.config["WAREHOUSES"])

    @app.post("/warehouses")
    def create_warehouse():
        name = request.form.get("name", "").strip()
        capacity = _amount(request.form.get("capacity"))
        if not name or capacity is None:
            return render_template(
                "index.html",
                warehouses=app.config["WAREHOUSES"],
                error="Enter a warehouse name and a valid, non-negative capacity.",
            ), 400

        app.config["WAREHOUSES"].append(
            {"name": name, "storage": Varasto(capacity)}
        )
        return redirect(url_for("index"))

    @app.post("/warehouses/<int:warehouse_id>/<action>")
    def update_stock(warehouse_id, action):
        warehouses = app.config["WAREHOUSES"]
        if warehouse_id >= len(warehouses) or action not in ("add", "remove"):
            abort(404)

        amount = _amount(request.form.get("amount"))
        if amount is None:
            return render_template(
                "index.html",
                warehouses=warehouses,
                error="Enter a valid, non-negative amount.",
            ), 400

        storage = warehouses[warehouse_id]["storage"]
        if action == "add":
            storage.lisaa_varastoon(amount)
        else:
            storage.ota_varastosta(amount)
        return redirect(url_for("index"))

    return app


def _amount(value):
    try:
        amount = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(amount) or amount < 0:
        return None
    return amount


app = create_app()


if __name__ == "__main__":
    app.run()

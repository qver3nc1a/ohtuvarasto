import math

from flask import (
    Blueprint,
    Flask,
    abort,
    current_app,
    redirect,
    render_template,
    request,
    url_for,
)

from varasto import Varasto

warehouse_ui = Blueprint("warehouse", __name__)


@warehouse_ui.get("/")
def index():
    return render_template(
        "index.html", warehouses=current_app.config["WAREHOUSES"]
    )


@warehouse_ui.post("/warehouses")
def create_warehouse():
    name = request.form.get("name", "").strip()
    capacity = _amount(request.form.get("capacity"))
    if not name or capacity is None:
        return _render_error(
            "Enter a warehouse name and a valid, non-negative capacity."
        )

    current_app.config["WAREHOUSES"].append(
        {"name": name, "storage": Varasto(capacity)}
    )
    return redirect(url_for("warehouse.index"))


@warehouse_ui.post("/warehouses/<int:warehouse_id>/<action>")
def update_stock(warehouse_id, action):
    if action not in ("add", "remove"):
        abort(404)

    amount = _amount(request.form.get("amount"))
    if amount is None:
        return _render_error("Enter a valid, non-negative amount.")

    storage = _warehouse_storage(warehouse_id)
    method = "lisaa_varastoon" if action == "add" else "ota_varastosta"
    getattr(storage, method)(amount)
    return redirect(url_for("warehouse.index"))


def create_app():
    application = Flask(__name__)
    application.config["WAREHOUSES"] = []
    application.register_blueprint(warehouse_ui)
    return application


def _render_error(message):
    return render_template(
        "index.html",
        warehouses=current_app.config["WAREHOUSES"],
        error=message,
    ), 400


def _warehouse_storage(warehouse_id):
    warehouses = current_app.config["WAREHOUSES"]
    if warehouse_id >= len(warehouses):
        abort(404)
    return warehouses[warehouse_id]["storage"]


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

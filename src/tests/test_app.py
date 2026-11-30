from src.app import create_app


def test_create_and_list_warehouse():
    client = create_app().test_client()

    response = client.post(
        "/warehouses",
        data={"name": "Pantry", "capacity": "20"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Pantry" in response.data
    assert b"20.0" in response.data


def test_add_and_remove_stock():
    client = create_app().test_client()
    client.post("/warehouses", data={"name": "Pantry", "capacity": "10"})

    response = client.post(
        "/warehouses/0/add",
        data={"amount": "8"},
        follow_redirects=True,
    )
    assert b"8.0" in response.data
    assert b"2.0 space left" in response.data

    response = client.post(
        "/warehouses/0/remove",
        data={"amount": "3"},
        follow_redirects=True,
    )
    assert b"5.0" in response.data
    assert b"5.0 space left" in response.data


def test_invalid_warehouse_and_stock_values_are_rejected():
    client = create_app().test_client()

    response = client.post(
        "/warehouses",
        data={"name": "  ", "capacity": "-1"},
    )
    assert response.status_code == 400

    client.post("/warehouses", data={"name": "Pantry", "capacity": "10"})
    response = client.post("/warehouses/0/add", data={"amount": "nan"})
    assert response.status_code == 400
    assert b"valid, non-negative amount" in response.data


def test_unknown_warehouse_returns_not_found():
    response = create_app().test_client().post(
        "/warehouses/0/add", data={"amount": "1"}
    )
    assert response.status_code == 404

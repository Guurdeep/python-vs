"""Who is logged in right now."""
current = {"username": None, "role": None, "name": None}


def login(user):
    current.update(user)


def logout():
    current.update({"username": None, "role": None, "name": None})


def username():
    return current["username"] or "system"


def is_admin():
    return current["role"] == "admin"

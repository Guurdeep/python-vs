import pytest

import auth


def test_hash_is_salted_and_verifies():
    a, b = auth.hash_password("Secret123"), auth.hash_password("Secret123")
    assert a != b
    assert auth.verify_password("Secret123", a)
    assert not auth.verify_password("secret123", a)
    assert not auth.verify_password("x", "garbage")


def test_password_and_username_rules():
    assert auth.password_problem("short1")
    assert auth.password_problem("12345678")
    assert auth.password_problem("abcdefgh")
    assert auth.password_problem("abcd1234") is None
    assert auth.username_problem("a b")
    assert auth.username_problem("teacher.one") is None


def test_create_and_authenticate(clean):
    assert auth.user_count() == 0
    auth.create_user("admin1", "Passw0rd1", "admin", "Ada")
    assert auth.user_count() == 1
    user = auth.authenticate("admin1", "Passw0rd1")
    assert user == {"username": "admin1", "role": "admin", "name": "Ada"}
    assert auth.authenticate("admin1", "wrong-pass1") is None
    assert auth.authenticate("nobody", "Passw0rd1") is None


def test_duplicate_username_rejected(clean):
    auth.create_user("teach1", "Passw0rd1", "teacher")
    with pytest.raises(auth.AuthError):
        auth.create_user("teach1", "Passw0rd2", "teacher")


def test_lockout_after_repeated_failures(clean):
    auth._failures.clear()
    auth.create_user("teach2", "Passw0rd1", "teacher")
    for _ in range(auth.MAX_FAILURES):
        assert auth.authenticate("teach2", "bad-password1") is None
    with pytest.raises(auth.AuthError):
        auth.authenticate("teach2", "Passw0rd1")        # even the right password is refused while locked
    auth._failures.clear()


def test_disabled_user_cannot_sign_in_and_last_admin_is_protected(clean):
    auth._failures.clear()
    auth.create_user("boss", "Passw0rd1", "admin")
    auth.create_user("teach3", "Passw0rd1", "teacher")
    auth.set_active("teach3", False)
    assert auth.authenticate("teach3", "Passw0rd1") is None
    with pytest.raises(auth.AuthError):
        auth.set_active("boss", False)


def test_change_password(clean):
    auth._failures.clear()
    auth.create_user("teach4", "Passw0rd1", "teacher")
    with pytest.raises(auth.AuthError):
        auth.change_password("teach4", "wrong-old1", "NewPassw0rd")
    auth.change_password("teach4", "Passw0rd1", "NewPassw0rd")
    assert auth.authenticate("teach4", "NewPassw0rd")
    assert auth.authenticate("teach4", "Passw0rd1") is None

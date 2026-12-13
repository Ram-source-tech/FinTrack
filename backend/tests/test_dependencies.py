import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
from fastapi import HTTPException
from app.core.dependencies import get_current_user
from app.api.routes import login, register
from app.models.entities import Account, User
from app.schemas.auth import LoginInput, RegisterInput


class AnonymousWorkspaceTests(unittest.TestCase):
    def test_anonymous_mode_creates_a_workspace_without_credentials(self):
        db = Mock()
        db.scalar.return_value = None
        with patch("app.core.dependencies.settings",
                   SimpleNamespace(auth_mode="anonymous", anonymous_user_email="shared@fintrack.example.com")):
            user = get_current_user(None, db)

        self.assertEqual(user.email, "shared@fintrack.example.com")
        self.assertEqual(db.add.call_count, 2)
        self.assertIsInstance(db.add.call_args_list[0].args[0], User)
        self.assertIsInstance(db.add.call_args_list[1].args[0], Account)
        db.commit.assert_called_once()

    def test_anonymous_mode_reuses_the_existing_workspace_user(self):
        db = Mock()
        existing = User(id=42, full_name="FinTrack Shared Workspace",
                        email="shared@fintrack.example.com", password_hash="unused",
                        currency="INR", is_active=True)
        db.scalar.return_value = existing

        with patch("app.core.dependencies.settings",
                   SimpleNamespace(auth_mode="anonymous", anonymous_user_email="shared@fintrack.example.com")):
            user = get_current_user(None, db)

        self.assertIs(user, existing)
        db.add.assert_not_called()
        db.commit.assert_not_called()

    def test_required_auth_mode_still_rejects_missing_credentials(self):
        db = Mock()
        with patch("app.core.dependencies.settings",
                   SimpleNamespace(auth_mode="required", anonymous_user_email="shared@fintrack.example.com")):
            with self.assertRaises(HTTPException) as error:
                get_current_user(None, db)

        self.assertEqual(error.exception.status_code, 401)

    def test_auth_routes_are_disabled_in_anonymous_mode(self):
        db = Mock()
        settings = SimpleNamespace(auth_mode="anonymous")
        with patch("app.api.routes.settings", settings):
            with self.assertRaises(HTTPException) as registration_error:
                register(RegisterInput(full_name="Demo User", email="demo@example.com",
                                       password="Demo-password-123"), db)
            with self.assertRaises(HTTPException) as login_error:
                login(LoginInput(email="demo@example.com", password="Demo-password-123"), db)

        self.assertEqual(registration_error.exception.status_code, 404)
        self.assertEqual(login_error.exception.status_code, 404)


if __name__ == "__main__":
    unittest.main()

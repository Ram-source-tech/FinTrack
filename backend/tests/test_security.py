import unittest
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password


class SecurityTests(unittest.TestCase):
    def test_password_hash_uses_salt_and_verifies(self):
        first = hash_password("FinTrack-Strong-123")
        second = hash_password("FinTrack-Strong-123")
        self.assertNotEqual(first, second)
        self.assertTrue(verify_password("FinTrack-Strong-123", first))
        self.assertFalse(verify_password("wrong-password", first))

    def test_short_password_is_rejected(self):
        with self.assertRaises(ValueError):
            hash_password("short")

    def test_jwt_round_trip_and_tampering(self):
        token = create_access_token("123")
        self.assertEqual(decode_access_token(token), "123")
        self.assertIsNone(decode_access_token(token + "x"))
        self.assertIsNone(decode_access_token("not.a.jwt"))


if __name__ == "__main__":
    unittest.main()

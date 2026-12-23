import time
import unittest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


class TestFastAPIApp(unittest.TestCase):
    def test_home(self):
        response = client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("message", response.json())

    def test_users_crud(self):
        created = client.post(
            "/users/", json={"name": "Test Intern", "role": "QA"}
        )
        self.assertEqual(created.status_code, 200)
        user_id = created.json()["user"]["id"]

        listed = client.get("/users/")
        self.assertEqual(listed.status_code, 200)

        updated = client.put(
            f"/users/{user_id}",
            json={"name": "Updated Intern", "role": "Backend"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["user"]["name"], "Updated Intern")

        deleted = client.delete(f"/users/{user_id}")
        self.assertEqual(deleted.status_code, 200)

    def test_auth_register_and_login(self):
        email = f"intern_{int(time.time())}@example.com"
        password = "strongpassword123"

        reg = client.post(
            "/auth/register", json={"email": email, "password": password}
        )
        self.assertEqual(reg.status_code, 200)

        bad_login = client.post(
            "/auth/login", json={"email": email, "password": "wrong"}
        )
        self.assertEqual(bad_login.status_code, 401)

        ok_login = client.post(
            "/auth/login", json={"email": email, "password": password}
        )
        self.assertEqual(ok_login.status_code, 200)
        self.assertIn("access_token", ok_login.json())


if __name__ == "__main__":
    unittest.main()

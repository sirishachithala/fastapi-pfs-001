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

    def test_tasks_crud(self):
        unauth = client.post(
            "/tasks/",
            json={"title": "No token", "owner_id": 1, "completed": False},
        )
        self.assertEqual(unauth.status_code, 401)

        email = f"taskuser_{int(time.time())}@example.com"
        password = "strongpassword123"
        client.post("/auth/register", json={"email": email, "password": password})
        token = client.post(
            "/auth/login", json={"email": email, "password": password}
        ).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        blank = client.post(
            "/tasks/",
            json={"title": "   ", "owner_id": 1, "completed": False},
            headers=headers,
        )
        self.assertEqual(blank.status_code, 422)

        missing_owner = client.post(
            "/tasks/",
            json={"title": "Orphan task", "owner_id": 999999, "completed": False},
            headers=headers,
        )
        self.assertEqual(missing_owner.status_code, 404)

        user = client.post(
            "/users/", json={"name": "Task Owner", "role": "Backend"}
        )
        self.assertEqual(user.status_code, 200)
        owner_id = user.json()["user"]["id"]

        created = client.post(
            "/tasks/",
            json={"title": "Build API", "owner_id": owner_id, "completed": False},
            headers=headers,
        )
        self.assertEqual(created.status_code, 200)
        task_id = created.json()["task"]["id"]

        filtered = client.get(f"/tasks/?owner_id={owner_id}")
        self.assertEqual(filtered.status_code, 200)
        self.assertGreaterEqual(filtered.json()["total"], 1)

        updated = client.put(
            f"/tasks/{task_id}",
            json={"title": "Build API v2", "owner_id": owner_id, "completed": True},
            headers=headers,
        )
        self.assertEqual(updated.status_code, 200)
        self.assertTrue(updated.json()["task"]["completed"])

        deleted_task = client.delete(f"/tasks/{task_id}", headers=headers)
        self.assertEqual(deleted_task.status_code, 200)

        deleted_user = client.delete(f"/users/{owner_id}")
        self.assertEqual(deleted_user.status_code, 200)

    def test_tasks_search_and_pagination(self):
        email = f"search_{int(time.time())}@example.com"
        password = "strongpassword123"
        client.post("/auth/register", json={"email": email, "password": password})
        token = client.post(
            "/auth/login", json={"email": email, "password": password}
        ).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        owner_id = client.post(
            "/users/", json={"name": "Search Owner", "role": "Backend"}
        ).json()["user"]["id"]

        t1 = client.post(
            "/tasks/",
            json={"title": "Deploy FastAPI service", "owner_id": owner_id, "completed": True},
            headers=headers,
        ).json()["task"]["id"]
        t2 = client.post(
            "/tasks/",
            json={"title": "Write FastAPI tests", "owner_id": owner_id, "completed": False},
            headers=headers,
        ).json()["task"]["id"]

        searched = client.get(
            f"/tasks/?owner_id={owner_id}&q=fastapi&completed=true&limit=1&offset=0"
        )
        self.assertEqual(searched.status_code, 200)
        body = searched.json()
        self.assertEqual(body["total"], 1)
        self.assertEqual(body["limit"], 1)
        self.assertEqual(body["offset"], 0)
        self.assertEqual(len(body["tasks"]), 1)

        client.delete(f"/tasks/{t1}", headers=headers)
        client.delete(f"/tasks/{t2}", headers=headers)
        client.delete(f"/users/{owner_id}")

    def test_delete_user_cascades_tasks(self):
        email = f"cascade_{int(time.time())}@example.com"
        password = "strongpassword123"
        client.post("/auth/register", json={"email": email, "password": password})
        token = client.post(
            "/auth/login", json={"email": email, "password": password}
        ).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        owner_id = client.post(
            "/users/", json={"name": "Cascade Owner", "role": "Backend"}
        ).json()["user"]["id"]

        created = client.post(
            "/tasks/",
            json={"title": "Owned task", "owner_id": owner_id, "completed": False},
            headers=headers,
        )
        self.assertEqual(created.status_code, 200)

        deleted = client.delete(f"/users/{owner_id}")
        self.assertEqual(deleted.status_code, 200)
        self.assertEqual(deleted.json()["deleted_tasks"], 1)

        remaining = client.get(f"/tasks/?owner_id={owner_id}")
        self.assertEqual(remaining.status_code, 200)
        self.assertEqual(remaining.json()["total"], 0)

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
import unittest

from backend.app import create_app


class TaskApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = create_app().test_client()

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_task_lifecycle(self):
        response = self.client.post("/api/tasks", json={"title": "CI smoke test"})
        self.assertEqual(response.status_code, 201)
        task_id = response.get_json()["id"]

        try:
            listed = self.client.get("/api/tasks")
            self.assertEqual(listed.status_code, 200)
            self.assertTrue(any(item["id"] == task_id for item in listed.get_json()))

            updated = self.client.put(
                f"/api/tasks/{task_id}",
                json={"title": "Edited by CI", "completed": False},
            )
            self.assertEqual(updated.status_code, 200)
            self.assertEqual(updated.get_json()["title"], "Edited by CI")

            completed = self.client.patch(
                f"/api/tasks/{task_id}/complete",
                json={"completed": True},
            )
            self.assertEqual(completed.status_code, 200)
            self.assertTrue(completed.get_json()["completed"])

            deleted = self.client.delete(f"/api/tasks/{task_id}")
            self.assertEqual(deleted.status_code, 204)
        finally:
            self.client.delete(f"/api/tasks/{task_id}")

    def test_empty_title_is_rejected(self):
        response = self.client.post("/api/tasks", json={"title": "   "})
        self.assertEqual(response.status_code, 400)


from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from tasks.models import Task


User = get_user_model()


class TaskAPITest(APITestCase):

    def setUp(self):
        # =========================
        # CREATE USERS
        # =========================

        self.user = User.objects.create_user(
            email="test@example.com",
            password="test123456"
        )

        self.other_user = User.objects.create_user(
            email="other@example.com",
            password="test123456"
        )

        # =========================
        # API URLS
        # =========================

        self.list_url = reverse("api-tasks")

        # =========================
        # AUTHENTICATION
        # =========================

        self.client.force_authenticate(user=self.user)

        # =========================
        # CREATE SAMPLE TASKS
        # =========================

        self.task1 = Task.objects.create(
            user=self.user,
            title="Django practice",
            description="Learning Django REST Framework",
            status="pending",
            priority="high"
        )

        self.task2 = Task.objects.create(
            user=self.user,
            title="React practice",
            description="Learning React",
            status="completed",
            priority="medium"
        )

        self.other_task = Task.objects.create(
            user=self.other_user,
            title="Other user task",
            description="Private task",
            status="pending",
            priority="low"
        )

    # =========================
    # CREATE TASK
    # =========================

    def test_create_task(self):
        data = {
            "title": "New Django task",
            "description": "Testing POST request",
            "status": "pending",
            "priority": "medium"
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertEqual(
            Task.objects.filter(user=self.user).count(),
            3
        )

        task = Task.objects.get(title="New Django task")

        self.assertEqual(task.user, self.user)

    # =========================
    # LIST TASKS
    # =========================

    def test_list_user_tasks(self):
        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        task_ids = [
            item["id"]
            for item in response.data["results"]
        ]

        self.assertIn(self.task1.id, task_ids)
        self.assertIn(self.task2.id, task_ids)
        self.assertNotIn(self.other_task.id, task_ids)

    # =========================
    # RETRIEVE TASK
    # =========================

    def test_retrieve_task(self):
        url = reverse(
            "api-task-detail",
            kwargs={"pk": self.task1.pk}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["id"],
            self.task1.id
        )

    # =========================
    # UPDATE TASK
    # =========================

    def test_update_task(self):
        url = reverse(
            "api-task-detail",
            kwargs={"pk": self.task1.pk}
        )

        data = {
            "title": "Updated Django task",
            "description": "Updated description",
            "status": "in_progress",
            "priority": "high"
        }

        response = self.client.put(url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.task1.refresh_from_db()

        self.assertEqual(
            self.task1.title,
            "Updated Django task"
        )

        self.assertEqual(
            self.task1.status,
            "in_progress"
        )

    # =========================
    # PARTIAL UPDATE
    # =========================

    def test_partial_update_task(self):
        url = reverse(
            "api-task-detail",
            kwargs={"pk": self.task1.pk}
        )

        response = self.client.patch(
            url,
            {"status": "completed"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.task1.refresh_from_db()

        self.assertEqual(
            self.task1.status,
            "completed"
        )

        self.assertEqual(
            self.task1.title,
            "Django practice"
        )

    # =========================
    # DELETE TASK
    # =========================

    def test_delete_task(self):
        url = reverse(
            "api-task-detail",
            kwargs={"pk": self.task1.pk}
        )

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Task.objects.filter(pk=self.task1.pk).exists()
        )

    # =========================
    # SECURITY / OWNERSHIP
    # =========================

    def test_user_cannot_retrieve_other_user_task(self):
        url = reverse(
            "api-task-detail",
            kwargs={"pk": self.other_task.pk}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_user_cannot_update_other_user_task(self):
        url = reverse(
            "api-task-detail",
            kwargs={"pk": self.other_task.pk}
        )

        response = self.client.patch(
            url,
            {"title": "Hacked task"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_user_cannot_delete_other_user_task(self):
        url = reverse(
            "api-task-detail",
            kwargs={"pk": self.other_task.pk}
        )

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.assertTrue(
            Task.objects.filter(pk=self.other_task.pk).exists()
        )

    # =========================
    # FILTERING
    # =========================

    def test_filter_by_status(self):
        response = self.client.get(
            self.list_url,
            {"status": "pending"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        for task in response.data["results"]:
            self.assertEqual(task["status"], "pending")

    def test_filter_by_priority(self):
        response = self.client.get(
            self.list_url,
            {"priority": "high"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        for task in response.data["results"]:
            self.assertEqual(task["priority"], "high")

    # =========================
    # SEARCH
    # =========================

    def test_search_tasks(self):
        response = self.client.get(
            self.list_url,
            {"search": "Django"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertTrue(
            any(
                "Django" in task["title"]
                for task in response.data["results"]
            )
        )

    # =========================
    # PAGINATION
    # =========================

    def test_pagination(self):
        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn("count", response.data)
        self.assertIn("next", response.data)
        self.assertIn("previous", response.data)
        self.assertIn("results", response.data)

    # =========================
    # AUTHENTICATION
    # =========================

    def test_unauthenticated_user_cannot_access_tasks(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # =========================
    # SERIALIZER VALIDATION
    # =========================

    def test_create_task_with_short_title(self):
        data = {
            "title": "ab",
            "description": "Valid description",
            "status": "pending",
            "priority": "medium"
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("title", response.data)

    def test_create_task_with_long_description(self):
        data = {
            "title": "Valid title",
            "description": "a" * 501,
            "status": "pending",
            "priority": "medium"
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("description", response.data)

    def test_create_task_with_past_deadline(self):
        data = {
            "title": "Valid title",
            "description": "Valid description",
            "status": "pending",
            "priority": "medium",
            "deadline": (
                date.today() - timedelta(days=1)
            ).isoformat()
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("deadline", response.data)

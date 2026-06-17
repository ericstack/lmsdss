from rest_framework.test import APITestCase

from apps.circulation.models import BookRequest
from apps.members.models import User

from .models import Feedback, MaintenanceSetting, Notification


class SignalTests(APITestCase):
    def test_book_request_creates_notification(self):
        BookRequest.objects.create(book_title="Wanted", copies=1)
        n = Notification.objects.filter(kind=Notification.Kind.REQUEST)
        self.assertEqual(n.count(), 1)

    def test_feedback_creates_notification(self):
        Feedback.objects.create(subject="Nice", body="thanks")
        self.assertEqual(Notification.objects.filter(kind=Notification.Kind.FEEDBACK).count(), 1)


class MaintenanceSettingTests(APITestCase):
    def setUp(self):
        self.client.force_authenticate(User.objects.create_superuser("admin", "pw"))

    def test_singleton_get_and_put(self):
        res = self.client.get("/api/settings/maintenance/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["loan_days"], 7)  # default
        upd = self.client.put("/api/settings/maintenance/", {"loan_days": 14}, format="json")
        self.assertEqual(upd.data["loan_days"], 14)
        # still a singleton
        self.assertEqual(MaintenanceSetting.objects.count(), 1)

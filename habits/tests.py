from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from habits.models import Habit

from datetime import timedelta
from unittest.mock import patch

from django.utils import timezone

from habits.tasks import send_due_habit_reminders
User = get_user_model()


class HabitValidatorTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpassword123",
        )
        self.client.force_authenticate(user=self.user)

        self.pleasant_habit = Habit.objects.create(
            user=self.user,
            place="Парк",
            time="07:00",
            action="Послушать пение птиц",
            is_pleasant=True,
            periodicity=1,
            execution_time=60,
        )

    def get_valid_data(self):
        return {
            "place": "Дома",
            "time": "08:00",
            "action": "Выпить стакан воды",
            "is_pleasant": False,
            "periodicity": 1,
            "reward": "Посмотреть фильм",
            "execution_time": 90,
            "is_public": False,
        }

    def test_create_valid_habit(self):
        response = self.client.post(
            "/api/habits/",
            self.get_valid_data(),
            format="json",
        )
        self.assertEqual(response.status_code, 201)

    def test_execution_time_cannot_exceed_120(self):
        data = self.get_valid_data()
        data["execution_time"] = 150

        response = self.client.post(
            "/api/habits/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("execution_time", response.data)

    def test_periodicity_cannot_exceed_7(self):
        data = self.get_valid_data()
        data["periodicity"] = 10

        response = self.client.post(
            "/api/habits/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("periodicity", response.data)

    def test_reward_and_related_habit_cannot_be_used_together(self):
        data = self.get_valid_data()
        data["related_habit"] = self.pleasant_habit.pk

        response = self.client.post(
            "/api/habits/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("reward", response.data)

    def test_pleasant_habit_cannot_have_reward(self):
        data = self.get_valid_data()
        data["is_pleasant"] = True

        response = self.client.post(
            "/api/habits/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("is_pleasant", response.data)

    def test_related_habit_must_be_pleasant(self):
        ordinary_habit = Habit.objects.create(
            user=self.user,
            place="Дома",
            time="09:00",
            action="Сделать зарядку",
            is_pleasant=False,
            periodicity=1,
            execution_time=60,
        )

        data = self.get_valid_data()
        data["reward"] = ""
        data["related_habit"] = ordinary_habit.pk

        response = self.client.post(
            "/api/habits/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("related_habit", response.data)

    def test_cannot_use_another_users_related_habit(self):
        another_user = User.objects.create_user(
            username="anotheruser",
            email="another@example.com",
            password="anotherpassword123",
        )

        another_pleasant_habit = Habit.objects.create(
            user=another_user,
            place="Парк",
            time="07:00",
            action="Погулять в парке",
            is_pleasant=True,
            periodicity=1,
            execution_time=60,
        )

        data = self.get_valid_data()
        data["reward"] = ""
        data["related_habit"] = another_pleasant_habit.pk

        response = self.client.post(
            "/api/habits/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("related_habit", response.data)


class HabitReminderTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="reminderuser",
            email="reminder@example.com",
            password="testpassword123",
            telegram_chat_id="123456789",
        )

    def create_habit(self, **kwargs):
        now = timezone.localtime(timezone.now())

        data = {
            "user": self.user,
            "place": "Дома",
            "time": (now - timedelta(minutes=1)).time(),
            "action": "Выпить стакан воды",
            "is_pleasant": False,
            "periodicity": 1,
            "execution_time": 60,
        }
        data.update(kwargs)

        return Habit.objects.create(**data)

    @patch("habits.tasks.send_telegram_message")
    def test_sends_due_habit_reminder(self, mock_send):
        habit = self.create_habit()

        result = send_due_habit_reminders()

        self.assertEqual(result, "Отправлено напоминаний: 1")
        mock_send.assert_called_once()

        habit.refresh_from_db()
        self.assertIsNotNone(habit.last_notified_at)

    @patch("habits.tasks.send_telegram_message")
    def test_does_not_send_pleasant_habit(self, mock_send):
        self.create_habit(
            is_pleasant=True,
            action="Послушать пение птиц",
        )

        result = send_due_habit_reminders()

        self.assertEqual(result, "Отправлено напоминаний: 0")
        mock_send.assert_not_called()

    @patch("habits.tasks.send_telegram_message")
    def test_does_not_send_before_habit_time(self, mock_send):
        now = timezone.localtime(timezone.now())

        self.create_habit(
            time=(now + timedelta(hours=1)).time(),
        )

        result = send_due_habit_reminders()

        self.assertEqual(result, "Отправлено напоминаний: 0")
        mock_send.assert_not_called()

    @patch("habits.tasks.send_telegram_message")
    def test_does_not_send_twice_in_one_day(self, mock_send):
        habit = self.create_habit(
            last_notified_at=timezone.now(),
        )

        result = send_due_habit_reminders()

        self.assertEqual(result, "Отправлено напоминаний: 0")
        mock_send.assert_not_called()

        habit.refresh_from_db()
        self.assertIsNotNone(habit.last_notified_at)

    @patch("habits.tasks.send_telegram_message")
    def test_respects_habit_periodicity(self, mock_send):
        habit = self.create_habit(periodicity=2)

        Habit.objects.filter(pk=habit.pk).update(
            created_at=timezone.now() - timedelta(days=1),
        )

        result = send_due_habit_reminders()

        self.assertEqual(result, "Отправлено напоминаний: 0")
        mock_send.assert_not_called()

    @patch("habits.tasks.send_telegram_message")
    def test_skips_user_without_telegram_chat_id(self, mock_send):
        self.user.telegram_chat_id = None
        self.user.save(update_fields=("telegram_chat_id",))

        self.create_habit()

        result = send_due_habit_reminders()

        self.assertEqual(result, "Отправлено напоминаний: 0")
        mock_send.assert_not_called()

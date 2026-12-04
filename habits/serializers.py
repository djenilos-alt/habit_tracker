from rest_framework import serializers

from habits.models import Habit
from habits.validators import validate_habit_data


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = (
            "id",
            "user",
            "place",
            "time",
            "action",
            "is_pleasant",
            "related_habit",
            "periodicity",
            "reward",
            "execution_time",
            "is_public",
        )
        read_only_fields = ("id", "user")

    def validate(self, attrs):
        validate_habit_data(
            attrs,
            instance=self.instance,
            user=self.context["request"].user,
        )
        return attrs

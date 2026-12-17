from rest_framework import serializers


def validate_habit_data(attrs, instance=None, user=None):
    """Проверяет бизнес-правила создания и изменения привычки."""

    def get_value(field, default=None):
        if field in attrs:
            return attrs[field]

        if instance is not None:
            return getattr(instance, field)

        return default

    reward = get_value("reward", "")
    related_habit = get_value("related_habit")
    is_pleasant = get_value("is_pleasant", False)
    execution_time = get_value("execution_time")
    periodicity = get_value("periodicity", 1)

    errors = {}

    if execution_time is not None and execution_time > 120:
        errors["execution_time"] = (
            "Время выполнения не должно превышать 120 секунд."
        )

    if periodicity < 1 or periodicity > 7:
        errors["periodicity"] = (
            "Периодичность должна быть от 1 до 7 дней."
        )

    if reward and related_habit:
        errors["reward"] = (
            "Нельзя одновременно указывать вознаграждение "
            "и связанную привычку."
        )

    if is_pleasant and (reward or related_habit):
        errors["is_pleasant"] = (
            "У приятной привычки не может быть вознаграждения "
            "или связанной привычки."
        )

    if related_habit:
        if instance and related_habit.pk == instance.pk:
            errors["related_habit"] = (
                "Нельзя связать привычку саму с собой."
            )
        elif not related_habit.is_pleasant:
            errors["related_habit"] = (
                "Связанная привычка должна быть приятной."
            )
        elif user and related_habit.user_id != user.pk:
            errors["related_habit"] = (
                "Можно выбрать только свою привычку."
            )

    if errors:
        raise serializers.ValidationError(errors)

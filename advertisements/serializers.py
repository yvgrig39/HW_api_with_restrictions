from django.contrib.auth.models import User
from rest_framework import serializers

from advertisements.models import Advertisement


class UserSerializer(serializers.ModelSerializer):
    """Serializer для пользователя."""

    class Meta:
        model = User
        fields = ('id', 'username', 'first_name',
                  'last_name',)


class AdvertisementSerializer(serializers.ModelSerializer):
    """Serializer для объявления."""

    creator = UserSerializer(
        read_only=True,
    )

    class Meta:
        model = Advertisement
        fields = ('id', 'title', 'description', 'creator',
                  'status', 'created_at', )

    def create(self, validated_data):
        """Метод для создания"""
        validated_data["creator"] = self.context["request"].user
        return super().create(validated_data)

    def validate(self, data):
        """Метод для валидации. Вызывается при создании и обновлении."""
        # Получаем текущего пользователя
        user = self.context['request'].user

        # Проверяем статус
        status = data.get('status', 'OPEN')

        # Если создается или обновляется до OPEN
        if status == 'OPEN':
            # Считаем сколько открытых объявлений у пользователя
            open_ads_count = Advertisement.objects.filter(
                creator=user,
                status='OPEN'
            ).count()

            # Если это обновление, исключаем текущее объявление из подсчета
            if self.instance and self.instance.status == 'OPEN':
                open_ads_count -= 1

            if open_ads_count >= 10:
                raise serializers.ValidationError(
                    'У пользователя не может быть больше 10 открытых объявлений'
                )

        return data
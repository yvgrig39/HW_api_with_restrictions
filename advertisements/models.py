from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError  # ДОБАВЛЕН ИМПОРТ


class AdvertisementStatusChoices(models.TextChoices):
    """Статусы объявления."""

    OPEN = "OPEN", "Открыто"
    CLOSED = "CLOSED", "Закрыто"


class Advertisement(models.Model):
    """Объявление."""

    title = models.TextField()
    description = models.TextField(default='')
    status = models.TextField(
        choices=AdvertisementStatusChoices.choices,
        default=AdvertisementStatusChoices.OPEN
    )
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):
        """Валидация: не больше 10 открытых объявлений."""
        if self.status == AdvertisementStatusChoices.OPEN:
            open_ads = Advertisement.objects.filter(
                creator=self.creator,
                status=AdvertisementStatusChoices.OPEN
            )
            if self.pk:
                open_ads = open_ads.exclude(pk=self.pk)

            if open_ads.count() >= 10:
                raise ValidationError(
                    'У пользователя не может быть больше 10 открытых объявлений'
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
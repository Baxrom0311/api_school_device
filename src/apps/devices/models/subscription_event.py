from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.shared.models.base import AbstractBaseModel


class DeviceSubscriptionEvent(AbstractBaseModel):
    """Audit trail for manual subscription changes made by admins."""

    device = models.ForeignKey(
        "devices.Device",
        on_delete=models.CASCADE,
        related_name="subscription_events",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="device_subscription_events",
    )
    previous_status = models.CharField(max_length=20, blank=True, default="")
    new_status = models.CharField(max_length=20)
    previous_expires_at = models.DateTimeField(null=True, blank=True)
    new_expires_at = models.DateTimeField(null=True, blank=True)
    previous_grace_until = models.DateTimeField(null=True, blank=True)
    new_grace_until = models.DateTimeField(null=True, blank=True)
    note = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        verbose_name = _("Device Subscription Event")
        verbose_name_plural = _("Device Subscription Events")
        ordering = ["-created_at"]
        db_table = "device_subscription_events"
        indexes = [
            models.Index(fields=["device", "-created_at"], name="subevent_device_created"),
            models.Index(fields=["actor", "-created_at"], name="subevent_actor_created"),
        ]

    def __str__(self) -> str:
        return f"{self.device.device_id}: {self.previous_status} -> {self.new_status}"

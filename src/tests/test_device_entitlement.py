"""Tests for signed device subscription entitlement endpoint."""

from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework import status

from apps.devices.models import Device, DeviceSubscriptionEvent
from apps.devices.models.device import RegistrationStatus

pytestmark = pytest.mark.django_db


@pytest.fixture
def registered_device():
    return Device.objects.create(
        device_id="AABBCCDDEE10",
        school_name="Entitlement School",
        registration_status=RegistrationStatus.REGISTERED,
        subscription_expires_at=timezone.now() + timedelta(days=30),
        subscription_grace_until=timezone.now() + timedelta(days=37),
    )


def test_entitlement_by_device_id(api_client, registered_device):
    resp = api_client.post("/api/v1/device/entitlement/", {"device_id": "AA:BB:CC:DD:EE:10"})

    assert resp.status_code == status.HTTP_200_OK
    assert resp.data["device_id"] == "AABBCCDDEE10"
    assert resp.data["status"] == "active"
    assert resp.data["valid_until"] < resp.data["grace_until"]
    assert "." in resp.data["token"]


def test_entitlement_by_api_key(api_client, registered_device):
    resp = api_client.post("/api/v1/device/entitlement/", {"api_key": registered_device.api_key})

    assert resp.status_code == status.HTTP_200_OK
    assert resp.data["version"] == registered_device.entitlement_version


def test_entitlement_rejects_pending_device(api_client):
    device = Device.objects.create(
        device_id="AABBCCDDEE11",
        registration_status=RegistrationStatus.PENDING,
    )

    resp = api_client.post("/api/v1/device/entitlement/", {"api_key": device.api_key})

    assert resp.status_code == status.HTTP_403_FORBIDDEN


def test_subscription_change_bumps_entitlement_version(registered_device):
    version = registered_device.entitlement_version

    registered_device.subscription_expires_at = timezone.now() + timedelta(days=60)
    registered_device.save()

    registered_device.refresh_from_db()
    assert registered_device.entitlement_version == version + 1


def test_member_device_payload_contains_subscription_fields(user_client, regular_user):
    Device.objects.create(
        device_id="AABBCCDDEE12",
        owner=regular_user,
        registration_status=RegistrationStatus.REGISTERED,
        subscription_expires_at=timezone.now() + timedelta(days=10),
    )

    resp = user_client.get("/api/v1/member/my-devices/")

    assert resp.status_code == status.HTTP_200_OK
    item = resp.data["results"][0]
    assert item["subscription_status"] == "active"
    assert item["subscription_is_active"] is True
    assert item["subscription_expires_at"] is not None


def test_admin_subscription_update_creates_audit_event(admin_client, registered_device):
    new_expiry = timezone.now() + timedelta(days=90)

    resp = admin_client.patch(
        f"/api/v1/admin/devices/{registered_device.id}/",
        {"subscription_expires_at": new_expiry.isoformat()},
        format="json",
    )

    assert resp.status_code == status.HTTP_200_OK
    event = DeviceSubscriptionEvent.objects.get(device=registered_device)
    assert event.previous_status == "active"
    assert event.new_status == "active"
    assert event.actor is not None
    assert event.new_expires_at is not None


def test_admin_can_list_subscription_events(admin_client, registered_device):
    DeviceSubscriptionEvent.objects.create(
        device=registered_device,
        previous_status="active",
        new_status="expired",
    )

    resp = admin_client.get(f"/api/v1/admin/devices/{registered_device.id}/subscription-events/")

    assert resp.status_code == status.HTTP_200_OK
    assert resp.data["results"][0]["new_status"] == "expired"

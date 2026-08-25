from django.db import migrations


def fix_zero_entitlement_versions(apps, schema_editor):
    Device = apps.get_model("devices", "Device")
    Device.objects.filter(entitlement_version=0).update(entitlement_version=1)


class Migration(migrations.Migration):
    dependencies = [
        ("devices", "0029_alter_devicesubscriptionevent_created_at_and_more"),
    ]

    operations = [
        migrations.RunPython(fix_zero_entitlement_versions, migrations.RunPython.noop),
    ]

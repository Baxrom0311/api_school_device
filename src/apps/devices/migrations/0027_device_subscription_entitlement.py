from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("devices", "0026_add_schedule_history"),
    ]

    operations = [
        migrations.AddField(
            model_name="device",
            name="subscription_status",
            field=models.CharField(
                choices=[
                    ("active", "Active"),
                    ("past_due", "Past Due"),
                    ("expired", "Expired"),
                    ("cancelled", "Cancelled"),
                ],
                db_index=True,
                default="active",
                max_length=20,
                verbose_name="Subscription Status",
            ),
        ),
        migrations.AddField(
            model_name="device",
            name="subscription_expires_at",
            field=models.DateTimeField(blank=True, null=True, verbose_name="Subscription Expires At"),
        ),
        migrations.AddField(
            model_name="device",
            name="subscription_grace_until",
            field=models.DateTimeField(blank=True, null=True, verbose_name="Subscription Grace Until"),
        ),
        migrations.AddField(
            model_name="device",
            name="entitlement_version",
            field=models.PositiveIntegerField(
                default=1,
                help_text="Bump when subscription entitlement changes so devices refresh their token.",
                verbose_name="Entitlement Version",
            ),
        ),
    ]

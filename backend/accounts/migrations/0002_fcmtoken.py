import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='FCMToken',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('token', models.TextField(unique=True, verbose_name='FCM token')),
                ('platform', models.CharField(
                    choices=[('android', 'Android'), ('ios', 'iOS'), ('web', 'Web')],
                    db_index=True,
                    max_length=10,
                    verbose_name='Platform',
                )),
                ('device_id', models.CharField(
                    blank=True,
                    db_index=True,
                    default='',
                    max_length=255,
                    verbose_name='Device ID',
                )),
                ('is_active', models.BooleanField(db_index=True, default=True, verbose_name='Is active')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Created at')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='Updated at')),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='fcm_tokens',
                    to=settings.AUTH_USER_MODEL,
                    verbose_name='User',
                )),
            ],
            options={
                'verbose_name': 'FCM Token',
                'verbose_name_plural': 'FCM Tokens',
                'db_table': 'accounts_fcm_token',
                'indexes': [
                    models.Index(fields=['user', 'is_active'], name='acc_fcmtok_user_active_idx'),
                    models.Index(fields=['token'], name='acc_fcmtok_token_idx'),
                ],
            },
        ),
    ]

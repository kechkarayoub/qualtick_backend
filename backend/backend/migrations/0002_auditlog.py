# Generated migration for AuditLog model

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('backend', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='AuditLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True,
                                           serialize=False, verbose_name='ID')),
                ('actor_username', models.CharField(
                    blank=True, default='', max_length=150,
                    verbose_name='Actor Username',
                    help_text='Snapshot of username at the time of the action '
                              '(survives user deletion)')),
                ('action', models.CharField(
                    choices=[
                        ('create', 'Create'), ('read', 'Read'),
                        ('update', 'Update'), ('delete', 'Delete'),
                        ('login', 'Login'), ('logout', 'Logout'),
                        ('login_failed', 'Login Failed'),
                        ('password_change', 'Password Change'),
                        ('password_reset', 'Password Reset'),
                        ('email_change', 'Email Change'),
                        ('email_verify', 'Email Verify'),
                        ('phone_verify', 'Phone Verify'),
                        ('profile_update', 'Profile Update'),
                        ('account_delete', 'Account Delete'),
                        ('other', 'Other'),
                    ],
                    db_index=True, max_length=30, verbose_name='Action')),
                ('outcome', models.CharField(
                    choices=[('success', 'Success'), ('failure', 'Failure')],
                    db_index=True, default='success', max_length=10,
                    verbose_name='Outcome')),
                ('resource_type', models.CharField(
                    blank=True, db_index=True, default='', max_length=100,
                    verbose_name='Resource Type',
                    help_text='Django model label, e.g. "accounts.User"')),
                ('resource_id', models.CharField(
                    blank=True, db_index=True, default='', max_length=255,
                    verbose_name='Resource ID')),
                ('description', models.TextField(
                    blank=True, default='', verbose_name='Description',
                    help_text='Human-readable summary of the action')),
                ('ip_address', models.GenericIPAddressField(
                    blank=True, null=True, verbose_name='IP Address')),
                ('user_agent', models.TextField(
                    blank=True, default='', verbose_name='User Agent')),
                ('request_method', models.CharField(
                    blank=True, default='', max_length=10,
                    verbose_name='HTTP Method')),
                ('request_path', models.CharField(
                    blank=True, default='', max_length=500,
                    verbose_name='Request Path')),
                ('extra_data', models.JSONField(
                    blank=True, null=True, verbose_name='Extra Data',
                    help_text='Additional structured data (diff, payload snapshot, …)')),
                ('timestamp', models.DateTimeField(
                    auto_now_add=True, db_index=True, verbose_name='Timestamp')),
                ('user', models.ForeignKey(
                    blank=True, null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='audit_logs',
                    to=settings.AUTH_USER_MODEL,
                    verbose_name='User')),
            ],
            options={
                'verbose_name': 'Audit Log',
                'verbose_name_plural': 'Audit Logs',
                'db_table': 'backend_audit_log',
                'ordering': ['-timestamp'],
                'indexes': [
                    models.Index(fields=['user', 'timestamp'],
                                 name='backend_aud_user_ts_idx'),
                    models.Index(fields=['action', 'timestamp'],
                                 name='backend_aud_action_ts_idx'),
                    models.Index(fields=['resource_type', 'resource_id'],
                                 name='backend_aud_res_type_id_idx'),
                    models.Index(fields=['outcome', 'timestamp'],
                                 name='backend_aud_outcome_ts_idx'),
                    models.Index(fields=['ip_address'],
                                 name='backend_aud_ip_idx'),
                ],
            },
        ),
    ]

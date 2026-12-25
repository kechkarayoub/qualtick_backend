"""Initial migration for permissions app."""
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='UserPermission',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True,
                                           serialize=False, verbose_name='ID')),
                ('codename', models.CharField(
                    choices=[
                        ('manage_permissions',      'Manage user permissions'),
                        ('view_audit_logs',         'View audit logs'),
                        ('manage_users',            'Manage users'),
                        ('view_dashboard',          'View dashboard'),
                        ('manage_contact_messages', 'Manage contact messages'),
                    ],
                    db_index=True,
                    max_length=100,
                    verbose_name='Permission',
                )),
                ('granted', models.BooleanField(
                    db_index=True, default=True, verbose_name='Granted')),
                ('created_at', models.DateTimeField(
                    auto_now_add=True, verbose_name='Created at')),
                ('updated_at', models.DateTimeField(
                    auto_now=True, verbose_name='Updated at')),
                ('granted_by', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='permissions_granted',
                    to=settings.AUTH_USER_MODEL,
                    verbose_name='Granted by',
                )),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='custom_permissions',
                    to=settings.AUTH_USER_MODEL,
                    verbose_name='User',
                )),
            ],
            options={
                'verbose_name': 'User permission',
                'verbose_name_plural': 'User permissions',
                'db_table': 'permissions_user_permission',
                'ordering': ['user', 'codename'],
            },
        ),
        migrations.AddIndex(
            model_name='userpermission',
            index=models.Index(fields=['user', 'granted'],
                               name='permissions_user_granted_idx'),
        ),
        migrations.AddIndex(
            model_name='userpermission',
            index=models.Index(fields=['codename'],
                               name='permissions_codename_idx'),
        ),
        migrations.AlterUniqueTogether(
            name='userpermission',
            unique_together={('user', 'codename')},
        ),
    ]

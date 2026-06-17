"""Auto-provision a login account when a faculty record is created.

Mirrors the legacy `addFaculty` handler, which inserted a matching row into
`users`. The new account uses the faculty number as username and FACULTY access.
If the faculty record carries a legacy MD5 passcode, it is preserved so the
member can log in and be auto-upgraded; otherwise the account starts with an
unusable password. Wired up in MembersConfig.ready().
"""
import re

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Faculty, User

_MD5 = re.compile(r"^[0-9a-f]{32}$", re.I)


@receiver(post_save, sender=Faculty)
def create_faculty_user(sender, instance, created, **kwargs):
    if not created:
        return
    user, was_created = User.objects.get_or_create(
        username=instance.faculty_no,
        defaults={"access": User.Access.FACULTY, "is_staff": False, "active": instance.active},
    )
    if was_created:
        if instance.passcode and _MD5.match(instance.passcode):
            user.password = f"unsalted_md5${instance.passcode}"
        else:
            user.set_unusable_password()
        user.save(update_fields=["password"])

"""Send SMS notices for overdue borrowings (replaces the legacy over_due cron).

Finds borrowings past their due date that are not yet returned, resolves the
member's contact number, sends an SMS via the configured gateway, and records an
OverDue row so the same notice isn't re-sent. Intended to run on a schedule
(cron / Celery beat).

    python manage.py send_overdue_notices            # send pending notices
    python manage.py send_overdue_notices --dry-run  # list, send nothing
    python manage.py send_overdue_notices --force     # re-send even if already sent
"""
from datetime import date

from django.core.management.base import BaseCommand

from apps.engagement.models import MaintenanceSetting, MessageTemplate
from apps.engagement.sms import send_sms
from apps.members.models import Faculty, Student

from ...models import Borrowing, OverDue


class Command(BaseCommand):
    help = "Send SMS notices for overdue borrowings."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--force", action="store_true")

    def handle(self, *args, **opts):
        today = date.today()
        overdue = (
            Borrowing.objects.filter(returned=False, due_date__lt=today)
            .prefetch_related("items__book")
        )
        tpl = MessageTemplate.objects.filter(doc_id__startswith="OD").first()
        penalty = MaintenanceSetting.load().penalty_per_day

        sent = skipped = 0
        for b in overdue:
            notice, fresh = OverDue.objects.get_or_create(borrowing=b)
            if notice.sent and not opts["force"]:
                skipped += 1
                continue

            contact = self._contact(b.member_id)
            if not contact:
                self.stderr.write(f"  no contact for {b.member_id} ({b.borrow_no}); skipped")
                skipped += 1
                continue

            days_over = (today - b.due_date).days
            titles = ", ".join(i.book.book_title for i in b.items.all())
            message = self._message(tpl, b, titles, days_over, penalty)

            if opts["dry_run"]:
                self.stdout.write(f"  [dry-run] -> {contact}: {message}")
                sent += 1
                continue

            result = send_sms(contact, message)
            if result.get("ok"):
                notice.sent = True
                notice.prev_send = today
                notice.save(update_fields=["sent", "prev_send"])
                sent += 1
            else:
                self.stderr.write(f"  send failed for {b.member_id}: {result.get('error')}")
                skipped += 1

        verb = "Would send" if opts["dry_run"] else "Sent"
        self.stdout.write(self.style.SUCCESS(f"{verb} {sent} notice(s); {skipped} skipped."))

    @staticmethod
    def _contact(member_id):
        s = Student.objects.filter(student_id=member_id).first()
        if s and s.contact:
            return s.contact
        f = Faculty.objects.filter(faculty_no=member_id).first()
        return f.contact if f else None

    @staticmethod
    def _message(tpl, borrowing, titles, days_over, penalty):
        if tpl:
            return f"{tpl.header} {titles} is {days_over} day(s) overdue. {tpl.footer}".strip()
        fine = f" Fine: ~{penalty * days_over}." if penalty else ""
        return (
            f"Library notice: '{titles}' (borrow {borrowing.borrow_no}) is "
            f"{days_over} day(s) overdue. Please return it.{fine}"
        )

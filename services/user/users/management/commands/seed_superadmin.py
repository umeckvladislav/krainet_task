from django.core.management.base import BaseCommand

from users.models import User, UserRole


class Command(BaseCommand):
    help = "Create default superadmin if not exists"

    def handle(self, *args, **options):
        import os

        phone = os.getenv("SUPERADMIN_PHONE", "+79990000000")
        password = os.getenv("SUPERADMIN_PASSWORD", "SuperAdmin123!")

        if User.objects.filter(role=UserRole.SUPERADMIN).exists():
            self.stdout.write(self.style.WARNING("Superadmin already exists, skipping."))
            return

        user = User.objects.create_superadmin(phone=phone, password=password)
        self.stdout.write(self.style.SUCCESS(f"Superadmin created: {user.phone}"))

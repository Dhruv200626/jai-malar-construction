import os, django

os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_62mwsFpIlTyE@ep-long-fire-b3phtbht-pooler.c-4.ap-southeast-1.aws.neon.tech/jai-malar-db?sslmode=require"

django.setup()

from accounts.models import User

print("=== BEFORE ===")
for u in User.objects.all():
    print(f"  id={u.id}  email={u.email}  username={u.username}")

# Keep ONLY these 2 users, delete everything else
allowed_emails = [
    "hemantmohite071193@gmail.com",
    "mukeshmohite@gmail.com",
]

# Delete all other users
deleted = User.objects.exclude(email__in=allowed_emails).delete()
print(f"\nDeleted old users: {deleted}")

# Create / update hemant
u1, created = User.objects.get_or_create(email="hemantmohite071193@gmail.com")
u1.username   = "hemant"
u1.first_name = "Hemant"
u1.last_name  = "Mohite"
u1.is_active  = True
u1.is_superuser = True
u1.is_staff   = True
u1.set_password("Hemant@1234")
u1.save()
print(f"{'Created' if created else 'Updated'}: {u1.email}  password=Hemant@1234")

# Create / update mukesh
u2, created = User.objects.get_or_create(email="mukeshmohite@gmail.com")
u2.username   = "mukesh"
u2.first_name = "Mukesh"
u2.last_name  = "Mohite"
u2.is_active  = True
u2.is_superuser = True
u2.is_staff   = True
u2.set_password("Mukesh@1234")
u2.save()
print(f"{'Created' if created else 'Updated'}: {u2.email}  password=Mukesh@1234")

print("\n=== FINAL USERS ===")
for u in User.objects.all():
    print(f"  email={u.email}  username={u.username}  active={u.is_active}")

print("\n✅ Done!")

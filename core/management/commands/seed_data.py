from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from core.models import Patient, Doctor, Appointment
from datetime import datetime, timezone, timedelta


class Command(BaseCommand):
    help = 'Seed database with default groups, users, and sample data'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱 Seeding database...')

        # ============================================================
        # 1. Create groups
        # ============================================================
        patient_group, _ = Group.objects.get_or_create(name='Patient')
        doctor_group, _ = Group.objects.get_or_create(name='Doctor')
        receptionist_group, _ = Group.objects.get_or_create(name='Receptionist')
        self.stdout.write('  ✅ Groups: Patient, Doctor, Receptionist')

        # ============================================================
        # 2. Create users (idempotent — safe to run repeatedly)
        # ============================================================
        users_data = [
            ('nurse', 'nurse12345', receptionist_group, False),
            ('patient1', 'pass12345', patient_group, False),
            ('doctor1', 'pass12345', doctor_group, False),
        ]

        for username, password, group, is_staff in users_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'is_staff': is_staff, 'is_superuser': False}
            )
            user.set_password(password)
            user.is_staff = is_staff
            user.is_superuser = False
            user.save()
            user.groups.clear()
            user.groups.add(group)
            action = 'Created' if created else 'Updated'
            self.stdout.write(f'  ✅ {action} user: {username} → {group.name}')

        # ============================================================
        # 3. Create patient profile for patient1
        # ============================================================
        patient_user = User.objects.get(username='patient1')
        patient_profile, created = Patient.objects.get_or_create(
            user=patient_user,
            defaults={
                'name': 'Patient One',
                'age': 30,
                'phone': '08011111111',
            }
        )
        if not created and patient_profile.user_id != patient_user.id:
            patient_profile.user = patient_user
            patient_profile.save()
        self.stdout.write(f'  ✅ Patient profile: {patient_profile.name} (id={patient_profile.id})')

        # ============================================================
        # 4. Create doctor profile for doctor1
        # ============================================================
        doctor_user = User.objects.get(username='doctor1')
        doctor_profile, created = Doctor.objects.get_or_create(
            user=doctor_user,
            defaults={
                'name': 'Ayo',
                'specialty': 'General Medicine',
            }
        )
        if not created and doctor_profile.user_id != doctor_user.id:
            doctor_profile.user = doctor_user
            doctor_profile.save()
        self.stdout.write(f'  ✅ Doctor profile: Dr. {doctor_profile.name} (id={doctor_profile.id})')

        # ============================================================
        # 5. Add some extra sample data (only if DB is mostly empty)
        # ============================================================
        if Patient.objects.count() < 3:
            Patient.objects.get_or_create(
                name='Alice Johnson',
                defaults={'age': 28, 'phone': '08011112222'}
            )
            Patient.objects.get_or_create(
                name='Bob Smith',
                defaults={'age': 35, 'phone': '08033334444'}
            )
            self.stdout.write('  ✅ Sample patients: Alice Johnson, Bob Smith')

        if Doctor.objects.count() < 2:
            Doctor.objects.get_or_create(
                name='Bisayo',
                defaults={'specialty': 'Surgeon'}
            )
            self.stdout.write('  ✅ Sample doctor: Dr. Bisayo')

        # ============================================================
        # 6. Create one sample appointment
        # ============================================================
        if Appointment.objects.count() == 0:
            Appointment.objects.create(
                patient=patient_profile,
                doctor=doctor_profile,
                date=datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc),
                reason='Follow-up checkup'
            )
            self.stdout.write('  ✅ Sample appointment: Patient One → Dr. Ayo (Dec 15)')

        # ============================================================
        # Summary
        # ============================================================
        self.stdout.write(self.style.SUCCESS('🎉 Seeding complete!'))
        self.stdout.write('')
        self.stdout.write('   Login credentials:')
        self.stdout.write('   👑 dicky / dan543ab (admin)')
        self.stdout.write('   🧑‍💼 nurse / nurse12345 (receptionist)')
        self.stdout.write('   👤 patient1 / pass12345 (patient)')
        self.stdout.write('   👨‍⚕️ doctor1 / pass12345 (doctor)')

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.dispatch import receiver
from django.db.models.signals import post_save
from rest_framework.authtoken.models import Token


class Question(models.Model):
    category = models.CharField(max_length=50)
    question = models.TextField()

    def __str__(self):
        return self.question


class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    answer = models.TextField()
    is_correct = models.BooleanField()

    def __str__(self):
        return self.answer


class User(AbstractUser):
    bio = models.TextField(blank=True)
    profile_pic = models.ImageField(blank=True)
    type = models.TextField(blank=True)
    company_name = models.TextField(blank=True)

    def __str__(self):
        return self.username


class Client(models.Model):
    name = models.TextField(blank=True)

    def __str__(self):
        return self.name


class TransportType(models.Model):
    name = models.TextField(blank=True)

    def __str__(self):
        return self.name


class City(models.Model):
    name = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Status(models.Model):
    name = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Priority(models.Model):
    name = models.TextField(blank=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Application(models.Model):
    STATES = (
        ('ACTIVE', 'Active'),
        ('FINISHED', 'Finished'),
        ('CANCELLED', 'Cancelled'),
    )

    date = models.DateTimeField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)  # New field to capture the last updated time
    cancel_reason = models.TextField(blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='applications', null=True)
    status = models.ForeignKey(Status, on_delete=models.CASCADE, related_name='applications', null=True)
    manager = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='applications')
    transportType = models.ForeignKey(TransportType, on_delete=models.CASCADE, related_name='applications')
    priority = models.ForeignKey(Priority, on_delete=models.CASCADE, related_name='applications', null=True)
    cargo = models.TextField(blank=True)
    size = models.TextField(blank=True)
    weight = models.TextField(blank=True)
    price = models.TextField(blank=True)
    state = models.CharField(max_length=10, choices=STATES, default='ACTIVE')


class LoadingPoint(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='loading_points')
    point = models.ForeignKey(City, on_delete=models.CASCADE)
    address = models.TextField(blank=True)


class UnloadingPoint(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='unloading_points')
    point = models.ForeignKey(City, on_delete=models.CASCADE)
    address = models.TextField(blank=True)


class OfferStatus(models.Model):
    name = models.TextField(blank=True)
    style = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Offer(models.Model):
    # application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='offers', null=True)
    orderNumber = models.TextField(blank=False, null=True)

    created_date = models.DateTimeField(blank=True)
    logistician = models.ForeignKey(User, on_delete=models.CASCADE, related_name='offers')
    price = models.IntegerField()
    comment = models.TextField(blank=True)
    status = models.ForeignKey(OfferStatus, on_delete=models.CASCADE, related_name='offers', null=True)


class Document(models.Model):
    offer = models.OneToOneField(Offer, on_delete=models.CASCADE, related_name='document', null=True, blank=True)

    transport_type = models.TextField(null=True, blank=True)

    # Identity
    identity_front = models.FileField(upload_to='documents/identity/', null=True, blank=True, max_length=500)
    identity_back = models.FileField(upload_to='documents/identity/', null=True, blank=True, max_length=500)

    # Technical passport
    technical_passport_front = models.FileField(upload_to='documents/technical_passport/', null=True, blank=True, max_length=500)
    technical_passport_back = models.FileField(upload_to='documents/technical_passport/', null=True, blank=True, max_length=500)

    # Technical passport for the trailer (new)
    trailer_passport_front = models.FileField(upload_to='documents/trailer_passport/', null=True, blank=True, max_length=500)
    trailer_passport_back = models.FileField(upload_to='documents/trailer_passport/', null=True, blank=True, max_length=500)

    # Driving License (new)
    driving_license_front = models.FileField(upload_to='documents/driving_license/', null=True, blank=True, max_length=500)
    driving_license_back = models.FileField(upload_to='documents/driving_license/', null=True, blank=True, max_length=500)

    # Rental Agreements (new)
    rental_agreement_ats = models.FileField(upload_to='documents/rental_agreements/', null=True, blank=True, max_length=500)
    rental_agreement_ats_2 = models.FileField(upload_to='documents/rental_agreements/', null=True, blank=True, max_length=500)

    # Other Documents (new)
    waybill = models.FileField(upload_to='documents/other/', null=True, blank=True, max_length=500)
    employment_contract = models.FileField(upload_to='documents/other/', null=True, blank=True, max_length=500)

    # Video call screenshot (new)
    video_call_screenshot = models.FileField(upload_to='documents/other/', null=True, blank=True, max_length=500)

    # Checkboxes (new)
    phone_check = models.BooleanField(default=False)
    kaspi_kz_check = models.BooleanField(default=False)
    get_contact_check = models.BooleanField(default=False)
    technical_passport_call_check = models.BooleanField(default=False)
    blacklist_check = models.BooleanField(default=False)
    company_recommendations_check = models.BooleanField(default=False)

    # Control Questions
    are_floors_even = models.BooleanField(null=True, blank=True, verbose_name="Полы ровные")
    is_tent_intact = models.BooleanField(null=True, blank=True, verbose_name="Тент целый")
    has_seal_cable = models.BooleanField(null=True, blank=True, verbose_name="Пломбировочный трос имеется")
    does_ref_support_mode = models.BooleanField(null=True, blank=True, verbose_name="Если реф, режим поддерживает")
    is_ref_clean_no_smell = models.BooleanField(null=True, blank=True, verbose_name="Реф чистый, запахов нет")
    has_self_writer = models.BooleanField(null=True, blank=True, verbose_name="Самописец имеется")
    is_physical_person = models.BooleanField(null=True, blank=True, verbose_name="Машина оформлена на физ лицо")

    # Phone Numbers (new)
    phone_numbers = models.TextField(null=True,
                                     blank=True)  # Store as comma-separated values or use another model for this.

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Document for offer id {self.offer.id}'


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_auth_token(sender, instance=None, created=False, **kwargs):
    if created:
        Token.objects.create(user=instance)


def jwt_response_payload_handler(token, user=None, request=None):
    return {
        'token': token,
        'user': {
            'id': user.id,
            'username': user.username,
            'type': user.type
        }
    }
import random
import uuid
from datetime import datetime, timedelta
from django.contrib.auth.models import AbstractUser, User
from django.db import models
from rest_framework_simplejwt.tokens import RefreshToken
from baseapp.models import BaseModel
from config.settings import EMAIL_EXPIRATION_TIME, PHONE_EXPIRATION_TIME


ORDINARY_USER, MANAGER, ADMIN = ('ordinary_user', 'manager', 'admin')
VIA_PHONE, VIA_EMAIL = ('via_phone', 'via_email')
NEW, CODE_VERIFY, DONE, PHOTO_DONE = ('new', 'code_verify', 'done', 'photo_done')




class CustomUser(AbstractUser, BaseModel):
    USER_ROLE = (
        (ORDINARY_USER, ORDINARY_USER),
        (MANAGER, MANAGER),
        (ADMIN, ADMIN),
    )

    AUTH_TYPE = (
        (VIA_PHONE, VIA_PHONE),
        (VIA_EMAIL, VIA_EMAIL),
    )

    AUTH_STATUS = (
        (NEW, NEW),
        (CODE_VERIFY, CODE_VERIFY),
        (DONE, DONE),
        (PHOTO_DONE, PHOTO_DONE),
    )

    user_role = models.CharField(max_length=13, choices=USER_ROLE, default=ORDINARY_USER)
    auth_status = models.CharField(max_length=11, choices=AUTH_STATUS, default=NEW)
    auth_type = models.CharField(max_length=9, choices=AUTH_TYPE)
    email = models.EmailField(unique=True, blank=True, null=True)
    phone_number = models.CharField(max_length=13, unique=True, blank=True, null=True)
    photo = models.ImageField(upload_to='users/', blank=True, null=True)

    def __str__(self):
        return self.username

    def check_username(self):
        if not self.username:
            temp_username = str(uuid.uuid4()).split('-')[-1]
            while CustomUser.objects.filter(username=temp_username).exists():
                temp_username += str(random.randint(1, 10))

            self.username = temp_username

    def pass_check(self):
        if not self.password:
            temp_password = str(uuid.uuid4()).split('-')[-1]

            self.password = temp_password

    def check_email(self):
        if self.email:
            temp_email = self.email.lower()

            self.email = temp_email

    def token(self):
        refresh = RefreshToken.for_user(self)

        return {
            'refresh_token': str(refresh),
            'access_token': str(refresh.access_token),
        }

    def clean(self):
        return super().clean()


class CodeVerify(BaseModel):
    VERIFY_TYPE = (
        (VIA_PHONE, VIA_PHONE),
        (VIA_EMAIL, VIA_EMAIL),
    )

    code = models.CharField(max_length=4)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='codes')
    expire_time = models.DateTimeField()
    verify_type = models.CharField()
    is_used = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} code: {self.code}"

    def save(self, *args, **kwargs):
        if self.verify_type == VIA_EMAIL: 
            self.expire_time = datetime.now() + timedelta(minutes=EMAIL_EXPIRATION_TIME)
        else:
            self.expire_time = datetime.now() + timedelta(minutes=PHONE_EXPIRATION_TIME)

        return super().save(*args, **kwargs)
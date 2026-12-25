"""Accounts serializers"""
from datetime import date

import phonenumbers
from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from accounts.models import User
from backend.utils import get_db_alias


class UserSerializer(serializers.ModelSerializer):
    """Serializer for the User model."""
    class Meta:
        model = User
        fields = [
            "user_address", "user_birthday", "user_cin", "user_country", "current_language",
            "date_joined", "email",
            "first_name", "user_gender", "user_phone_number_verification_code",
            "user_phone_number_verification_code_generated_at",
            "id", "user_image_url", "user_initials_bg_color", "is_active",
            "is_user_email_validated", "is_user_deleted", "is_user_phone_number_validated",
            "last_name", "user_phone_number", "user_phone_number_to_verify",
            "user_phone_number_verified_by",
            "username", "nbr_phone_number_verification_code_used", "user_timezone",
        ]
        read_only_fields = [
            "id", "date_joined", "is_active", "is_user_deleted",
            "is_user_email_validated", "is_user_phone_number_validated",
            "user_phone_number_verification_code",
            "user_phone_number_verification_code_generated_at",
            "nbr_phone_number_verification_code_used",
            "user_phone_number_verified_by",
        ]

    def create(self, validated_data):
        """Create user on the resolved tenant DB alias."""
        db_alias = get_db_alias(
            db_alias=self.context.get('db_alias', ''),
            user=self.context.get('user'),
        )
        password = validated_data.pop('password', None)
        manager = User.objects.db_manager(db_alias) if db_alias else User.objects
        user = manager.create(**validated_data)
        if password:
            try:
                validate_password(password, user)
            except DjangoValidationError as exc:
                user.delete(using=db_alias or None)
                raise serializers.ValidationError({
                    'password': list(exc.messages)
                }) from exc
            user.set_password(password)
            user.save(using=db_alias or None, update_fields=['password'])
        return user
    # noinspection PyMethodMayBeStatic
    def validate_user_phone_number(self, value):
        """Validate phone number starts with +, country code, and contains only digits."""
        if value is None or value == "":
            return value
        try:
            # Parse and format the phone number
            parsed_number = phonenumbers.parse(
                value, settings.DEFAULT_PHONE_NUMBER_COUNTRY_CODE)
            if phonenumbers.is_valid_number(parsed_number):
                return phonenumbers.format_number(
                    parsed_number, phonenumbers.PhoneNumberFormat.E164)
            raise serializers.ValidationError(
                _("Invalid phone number.")
            )
        except phonenumbers.NumberParseException as exc:
            raise serializers.ValidationError(
                _("Phone number must start with a '+' followed by the country code "
                  "and the phone number.")
            ) from exc
    # noinspection PyMethodMayBeStatic
    def validate_user_phone_number_to_verify(self, value):
        """Validate phone number to verify starts with +, country code, and contains 
        only digits."""
        if value is None or value == "":
            return value
        try:
            # Parse and format the phone number
            parsed_number = phonenumbers.parse(
                value, settings.DEFAULT_PHONE_NUMBER_COUNTRY_CODE)
            if phonenumbers.is_valid_number(parsed_number):
                return phonenumbers.format_number(
                    parsed_number, phonenumbers.PhoneNumberFormat.E164)
            raise serializers.ValidationError(
                _("Invalid phone number.")
            )
        except phonenumbers.NumberParseException as exc:
            raise serializers.ValidationError(
                _("Phone number must start with a '+' followed by the country code "
                  "and the phone number.")
            ) from exc
    # noinspection PyMethodMayBeStatic
    def validate_user_birthday(self, value):
        """Validate user_birthday is at least MINIMUM_AGE_ALLOWED_FOR_USERS years 
        before today."""
        if value is None:
            return None
        today = date.today()
        min_date = date(
            today.year - settings.MINIMUM_AGE_ALLOWED_FOR_USERS, today.month, today.day
        )
        if value >= min_date:
            raise serializers.ValidationError(
                _("The minimum age allowed for users is: ") + str(
                    settings.MINIMUM_AGE_ALLOWED_FOR_USERS
                )
            )
        return value
    # noinspection PyMethodMayBeStatic
    def validate_password(self, value):
        """Validate the password using Django's password validators."""
        try:
            validate_password(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(
                list(exc.messages)
            ) from exc
        return value

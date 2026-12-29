from uuid import uuid4

from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.db import IntegrityError, transaction
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed

from .models import User


class ProfileSerializer(serializers.ModelSerializer):
    fullName = serializers.CharField(source="get_full_name")

    class Meta:
        model = User
        fields = ("id", "email", "fullName")


class Credentials(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(
        write_only=True, trim_whitespace=False, max_length=1024
    )

    def validate_email(self, value):
        return value.lower()


class LoginSerializer(Credentials):
    rememberMe = serializers.BooleanField(default=False)

    def validate(self, attrs):
        username = (
            User.objects.filter(email__iexact=attrs["email"])
            .values_list("username", flat=True)
            .first()
        )
        if username is None:
            User().set_password(attrs["password"])
        else:
            user = authenticate(username=username, password=attrs["password"])
            if user:
                return {**attrs, "user": user}
        raise AuthenticationFailed("Invalid email or password.")


class RegisterSerializer(Credentials):
    fullName = serializers.CharField(max_length=150)
    confirmPassword = serializers.CharField(write_only=True, trim_whitespace=False)
    acceptedDisclaimer = serializers.BooleanField()

    def validate(self, attrs):
        if not attrs["acceptedDisclaimer"]:
            raise serializers.ValidationError(
                {"acceptedDisclaimer": "Please accept the disclaimer."}
            )
        if attrs["password"] != attrs["confirmPassword"]:
            raise serializers.ValidationError(
                {"confirmPassword": "Passwords do not match."}
            )
        first, _, last = attrs["fullName"].partition(" ")
        user = User(
            username=uuid4().hex,
            email=attrs["email"],
            first_name=first,
            last_name=last.strip(),
        )
        try:
            validate_password(attrs["password"], user)
        except serializers.DjangoValidationError as error:
            raise serializers.ValidationError({"password": error.messages}) from error
        return {"user": user, "password": attrs["password"]}

    def create(self, validated_data):
        user = validated_data["user"]
        user.set_password(validated_data["password"])
        try:
            with transaction.atomic():
                user.save(force_insert=True)
        except IntegrityError as error:
            if User.objects.filter(email__iexact=user.email).exists():
                raise serializers.ValidationError(
                    {"email": "Email is already registered."}
                ) from error
            raise
        return user

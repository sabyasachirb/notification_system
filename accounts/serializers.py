from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
import logging

logger = logging.getLogger('accounts')


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(
        max_length=150,
        help_text="Username should be unique"
    )
    email = serializers.EmailField(
        help_text="Valid email address"
    )
    password = serializers.CharField(
        write_only=True,   
        min_length=8,
        help_text="Minimum 8 characters"
    )
    password2 = serializers.CharField(
        write_only=True,
        help_text="Must match password"
    )

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("A user with this username already exists.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({
                "password2": "Passwords do not match."
            })
        return data

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'], 
        )
        logger.info(f"New user registered: {user.username}")
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(
            username=data['username'],
            password=data['password'],
        )
        if user is None:
            raise serializers.ValidationError("Invalid username or password.")
        if not user.is_active:
            raise serializers.ValidationError("This account is deactivated.")
        data['user'] = user 
        return data
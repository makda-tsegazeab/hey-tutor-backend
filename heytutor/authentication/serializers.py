from rest_framework import serializers
from django.contrib.auth.models import User
import re
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from tutors.models import TutorProfile

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    email = serializers.EmailField(required=True)
    name = serializers.CharField(max_length=100, required=True)
    age = serializers.IntegerField(required=True, min_value=1, max_value=150)
    sex = serializers.ChoiceField(choices=TutorProfile.SEX_CHOICES, required=True)
    phone_number = serializers.CharField(max_length=20, required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'name', 'age', 'sex', 'phone_number']

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({"password": "Passwords must match."})

        password = data['password']
        if len(password) < 8:
            raise serializers.ValidationError({"password": "Password must be at least 8 characters long."})
        if not re.search(r'[A-Z]', password):
            raise serializers.ValidationError({"password": "Password must contain at least one uppercase letter."})
        if not re.search(r'[a-z]', password):
            raise serializers.ValidationError({"password": "Password must contain at least one lowercase letter."})
        if not re.search(r'[0-9]', password):
            raise serializers.ValidationError({"password": "Password must contain at least one digit."})
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise serializers.ValidationError({"password": "Password must contain at least one special character."})

        if User.objects.filter(email=data['email']).exists():
            raise serializers.ValidationError({"email": "A user with this email already exists."})

        return data

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )

        # Ensure all required fields are present
        tutor_data = {
            'name': validated_data.pop('name'),
            'age': validated_data.pop('age'),  # Explicitly ensure age is included
            'sex': validated_data.pop('sex'),
            'phone_number': validated_data.pop('phone_number'),
        }
        # Debug: Print to verify data
        print("Tutor data before save:", tutor_data)
        TutorProfile.objects.update_or_create(user=user, defaults=tutor_data)

        refresh = RefreshToken.for_user(user)
        return user

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = User.EMAIL_FIELD

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({"email": "No user found with this email."})
        except User.MultipleObjectsReturned:
            raise serializers.ValidationError({"email": "Multiple users found with this email. Please contact support."})

        if not user.check_password(password):
            raise serializers.ValidationError({"password": "Invalid password."})

        if not user.is_active:
            raise serializers.ValidationError({"detail": "No active account found with the given credentials."})

        refresh = RefreshToken.for_user(user)
        data = {"refresh": str(refresh), "access": str(refresh.access_token), "user_id": user.id}
        return data
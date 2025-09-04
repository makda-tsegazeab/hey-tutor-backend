from rest_framework import serializers
from bleach import clean
from .models import TutorProfile
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id']

class TutorProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    profile_pic = serializers.ImageField(
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
        required=False, allow_null=True
    )
    id_image_front = serializers.ImageField(
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
        required=False, allow_null=True
    )
    id_image_back = serializers.ImageField(
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
        required=False, allow_null=True
    )

    class Meta:
        model = TutorProfile
        fields = ['id', 'user', 'name', 'age', 'sex', 'grades_taught', 'subjects', 'phone_number', 'alternative_phone_number', 'min_price_per_hour', 'city_or_town', 'profile_pic', 'id_type', 'id_image_front', 'id_image_back', 'is_verified']

    def validate_name(self, value):
        value = clean(value.strip(), tags=[]).strip()
        if not value:
            raise serializers.ValidationError("Name cannot be empty.")
        return value

    def validate_subjects(self, value):
        if value:
            value = clean(value.strip(), tags=[]).strip()
            value = ','.join([s.strip() for s in value.split(',') if s.strip()])
            if not value:
                raise serializers.ValidationError("Subjects cannot be empty if provided.")
        return value

    def validate(self, data):
        grades = data.get('grades_taught')
        subjects = data.get('subjects')
        if grades and subjects:
            valid_subjects = self.get_valid_subjects(grades)
            subjects_list = [s.strip() for s in subjects.split(',') if s.strip()]
            for subject in subjects_list:
                if subject not in valid_subjects:
                    raise serializers.ValidationError({
                        "subjects": f"Invalid subject '{subject}' for grade {grades}. Valid subjects are: {', '.join(valid_subjects)}."
                    })
        return data

    def get_valid_subjects(self, grade):
        # Define grade-specific subjects
        grade_subjects = {
            'KG': ['Basic Skills', 'Colors', 'Numbers', 'Shapes'],
            '1-4': ['Math', 'English', 'Science', 'Social Studies'],
            '5-6': ['Math', 'English', 'Science', 'History'],
            '7-8': ['Math', 'English', 'Biology', 'Chemistry', 'Physics', 'History', 'Geography'],
            '9-10': ['Math', 'English', 'Biology', 'Chemistry', 'Physics', 'History', 'Geography'],
            '11-12': ['Math', 'English', 'Biology', 'Chemistry', 'Physics', 'History', 'Geography', 'Economics']
        }
        return grade_subjects.get(grade, [])

    def validate_city_or_town(self, value):
        if value:
            value = clean(value.strip(), tags=[]).strip()
            if not value:
                raise serializers.ValidationError("City or town cannot be empty if provided.")
        return value

    def validate_profile_pic(self, value):
        if value:
            max_size = 5 * 1024 * 1024  # 5MB
            if value.size > max_size:
                raise serializers.ValidationError("Profile picture must be less than 5MB.")
        return value

    def validate_id_image_front(self, value):
        if value:
            max_size = 5 * 1024 * 1024  # 5MB
            if value.size > max_size:
                raise serializers.ValidationError("ID image front must be less than 5MB.")
        return value

    def validate_id_image_back(self, value):
        if value:
            max_size = 5 * 1024 * 1024  # 5MB
            if value.size > max_size:
                raise serializers.ValidationError("ID image back must be less than 5MB.")
        return value

    def create(self, validated_data):
        request = self.context.get('request')
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            validated_data['user'] = request.user
        else:
            raise serializers.ValidationError({"detail": "Authentication required to create a profile."})
        return super().create(validated_data)
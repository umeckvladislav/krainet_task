from rest_framework import serializers

from users.models import User, UserRole


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "phone", "role", "avatar_url", "description", "is_verified", "created_at"]
        read_only_fields = ["id", "role", "is_verified", "created_at"]


class UserPublicSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "phone", "role", "avatar_url", "description"]


class TokenResponseSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserSerializer()


class BulkUsersRequestSerializer(serializers.Serializer):
    user_ids = serializers.ListField(child=serializers.UUIDField(), allow_empty=False)


class RoleUpdateSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=[UserRole.ORGANIZER, UserRole.USER])

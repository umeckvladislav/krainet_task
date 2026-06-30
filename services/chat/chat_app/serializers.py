from rest_framework import serializers

from chat_app.models import ChatMessage, ChatRoom


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ["id", "sender_role", "text", "created_at"]
        read_only_fields = fields


class ChatRoomSerializer(serializers.ModelSerializer):
    messages = ChatMessageSerializer(many=True, read_only=True)

    class Meta:
        model = ChatRoom
        fields = ["id", "event_id", "messages", "created_at"]

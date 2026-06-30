from rest_framework import serializers

from events_app.models import Event, EventAssignment, EventParticipant


class EventParticipantSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventParticipant
        fields = ["id", "user_id", "wishlist_id", "gift_sent", "joined_at"]
        read_only_fields = ["id", "joined_at"]


class EventSerializer(serializers.ModelSerializer):
    participants = EventParticipantSerializer(many=True, read_only=True)
    participants_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id",
            "organizer_id",
            "title",
            "description",
            "min_gift_amount",
            "max_gift_amount",
            "start_date",
            "end_date",
            "registration_deadline",
            "status",
            "draw_completed",
            "participants_count",
            "participants",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "organizer_id", "status", "draw_completed", "created_at", "updated_at"]

    def get_participants_count(self, obj) -> int:
        return obj.participants.count()


class EventListSerializer(serializers.ModelSerializer):
    participants_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id",
            "organizer_id",
            "title",
            "description",
            "min_gift_amount",
            "max_gift_amount",
            "start_date",
            "end_date",
            "registration_deadline",
            "status",
            "draw_completed",
            "participants_count",
            "created_at",
        ]

    def get_participants_count(self, obj) -> int:
        return obj.participants.count()


class EventAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventAssignment
        fields = ["santa_user_id", "recipient_user_id", "created_at"]

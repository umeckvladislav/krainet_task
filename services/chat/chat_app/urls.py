from django.urls import path

from chat_app.views import ChatMessagesView, EventChatView

urlpatterns = [
    path("events/<uuid:event_id>/room/", EventChatView.as_view(), name="event-chat-room"),
    path("rooms/<uuid:room_id>/messages/", ChatMessagesView.as_view(), name="chat-messages"),
]

from django.urls import path

from events_app.views import (
    EventAddParticipantsView,
    EventArchiveView,
    EventCompleteView,
    EventDetailView,
    EventDrawView,
    EventJoinView,
    EventListCreateView,
    EventParticipationView,
    EventStartView,
    InternalAssignmentView,
    InternalEventStatusView,
    MyAssignmentView,
)

urlpatterns = [
    path("", EventListCreateView.as_view(), name="event-list"),
    path("<uuid:event_id>/", EventDetailView.as_view(), name="event-detail"),
    path("<uuid:event_id>/start/", EventStartView.as_view(), name="event-start"),
    path("<uuid:event_id>/complete/", EventCompleteView.as_view(), name="event-complete"),
    path("<uuid:event_id>/archive/", EventArchiveView.as_view(), name="event-archive"),
    path("<uuid:event_id>/participants/", EventAddParticipantsView.as_view(), name="event-add-participants"),
    path("<uuid:event_id>/join/", EventJoinView.as_view(), name="event-join"),
    path("<uuid:event_id>/participation/", EventParticipationView.as_view(), name="event-participation"),
    path("<uuid:event_id>/draw/", EventDrawView.as_view(), name="event-draw"),
    path("<uuid:event_id>/my-assignment/", MyAssignmentView.as_view(), name="my-assignment"),
    path(
        "internal/<uuid:event_id>/assignments/<uuid:user_id>/",
        InternalAssignmentView.as_view(),
        name="internal-assignment",
    ),
    path("internal/<uuid:event_id>/", InternalEventStatusView.as_view(), name="internal-event-status"),
]

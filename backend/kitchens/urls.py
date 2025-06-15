# kitchens/urls.py
from django.urls import path
from . import views

from .views import (
    # ... import your other existing views ...
    KitchenCreateAPIView,
    MyKitchensAPIView,
    KitchenDetailView,
    KitchenCreateInviteView,
    KitchenInviteDetailView,
    KitchenInviteAcceptView,
    LeaveKitchenView,
    KitchenScheduleUpdateView,
    KitchenSearchAPIView,
    KitchenJoinRequestAPIView,
    ThemeListView,
    KitchenThemeView,

    # Import the two new views we just created
    ManagedKitchensAPIView,

    MemberOfKitchenAPIView,
    KitchenActiveCartView,
)

app_name = 'kitchens'

urlpatterns = [
    # Example: GET /api/kitchens/
    path('', MyKitchensAPIView.as_view(), name='my-kitchens-list'),
    # Example: POST /api/kitchens/create/
    path('create/', KitchenCreateAPIView.as_view(), name='create'),
    # Example: GET /api/kitchens/search/?q=my%20kitchen
    path('search/', KitchenSearchAPIView.as_view(), name='search'),
    # Example: GET /api/kitchens/<uuid>/
    path('<uuid:pk>/', KitchenDetailView.as_view(), name='detail'),

    # Example: POST /api/kitchens/<uuid>/join/
    path('<uuid:pk>/join/', KitchenJoinRequestAPIView.as_view(), name='join-request'),
    path('<uuid:pk>/create-invite/', KitchenCreateInviteView.as_view(), name='create-invite'),

    # POST /api/kitchens/invites/<uuid>/accept/ -> Accepts an invite
    path('invites/<uuid:pk>/accept/', KitchenInviteAcceptView.as_view(), name='invite-accept'),
    path('<uuid:pk>/leave/', LeaveKitchenView.as_view(), name='leave-kitchen'),
    #path('<uuid:pk>/schedule/', KitchenScheduleUpdateView.as_view(), name='kitchen-schedule-update'),
    path('<uuid:pk>/schedule/', KitchenScheduleUpdateView.as_view(), name='kitchen-schedule'),

    path('managed/', ManagedKitchensAPIView.as_view(), name='kitchens-managed'),
    path('member-of/', MemberOfKitchenAPIView.as_view(), name='kitchen-member-of'),
    path('<uuid:kitchen_id>/active-cart/', KitchenActiveCartView.as_view(), name='kitchen-active-cart'),

    path('themes/', ThemeListView.as_view(), name='themes-list'),
    path('kitchens/<uuid:kitchen_id>/theme/', KitchenThemeView.as_view(), name='kitchen-theme'),
]

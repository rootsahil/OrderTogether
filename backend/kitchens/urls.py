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

    # Import the two new views we just created
    ManagedKitchensAPIView,

    MemberOfKitchenAPIView,
)

app_name = 'kitchens'

urlpatterns = [
    # Example: GET /api/kitchens/
    path('', views.MyKitchensAPIView.as_view(), name='my-kitchens-list'),
    # Example: POST /api/kitchens/create/
    path('create/', views.KitchenCreateAPIView.as_view(), name='create'),
    # Example: GET /api/kitchens/search/?q=my%20kitchen
    path('search/', views.KitchenSearchAPIView.as_view(), name='search'),
    # Example: GET /api/kitchens/<uuid>/
    path('<uuid:pk>/', views.KitchenDetailView.as_view(), name='detail'),
    # Example: POST /api/kitchens/<uuid>/join/
    path('<uuid:pk>/join/', views.KitchenJoinRequestAPIView.as_view(), name='join-request'),
    path('<uuid:pk>/create-invite/', views.KitchenCreateInviteView.as_view(), name='create-invite'),
    path('invites/<uuid:pk>/', views.KitchenInviteDetailView.as_view(), name='invite-detail'),
    # POST /api/kitchens/invites/<uuid>/accept/ -> Accepts an invite
    path('invites/<uuid:pk>/accept/', views.KitchenInviteAcceptView.as_view(), name='invite-accept'),
    path('<uuid:pk>/leave/', views.LeaveKitchenView.as_view(), name='leave-kitchen'),
    path('<uuid:pk>/schedule/', views.KitchenScheduleUpdateView.as_view(), name='kitchen-schedule-update'),

    path('managed/', ManagedKitchensAPIView.as_view(), name='kitchens-managed'),
    path('member-of/', MemberOfKitchenAPIView.as_view(), name='kitchen-member-of'),
]

from django.http import HttpResponse
from django.urls import path
from . import views

def root_view(request):
    return HttpResponse("Root")

urlpatterns = [
    path('', root_view),
    path('items/', views.items, name='items'),
]

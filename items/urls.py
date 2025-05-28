from django.http import HttpResponse
from django.urls import path
from . import views

def root_view(request):
    return HttpResponse("Root")

urlpatterns = [
    path('', root_view),
    path('items/', views.items, name='items'),
    path('fetch-data/', views.fetch_data_view, name='fetch_data'),
    path('insert-data/', views.insert_data_view, name='insert_data'),
]

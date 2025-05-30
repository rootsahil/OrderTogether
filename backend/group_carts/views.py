# views.py
from rest_framework import generics
from .models import SharedCart
from .serializers import SharedCartSerializer

class SharedCartListAPI(generics.ListAPIView):
    queryset = SharedCart.objects.all()
    serializer_class = SharedCartSerializer


class SharedCartDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = SharedCart.objects.all()
    serializer_class = SharedCartSerializer
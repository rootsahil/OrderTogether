from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from supabase_utils import fetch_from_supabase, insert_to_supabase


def items(request):
    return HttpResponse("Items")


def fetch_data_view(request):
    data = fetch_from_supabase('FETCH')
    return JsonResponse(data, safe=False)


def insert_data_view(request):
    if request.method == 'POST':
        data = request.POST.dict()

    response = insert_to_supabase('INSERT', data)
    return JsonResponse(response, safe=False)

# Uncomment the required imports before adding the code

# from django.shortcuts import render
# from django.http import HttpResponseRedirect, HttpResponse
# from django.contrib.auth.models import User
# from django.shortcuts import get_object_or_404, render, redirect
# from django.contrib.auth import logout
# from django.contrib import messages
# from datetime import datetime
from requests.exceptions import RequestException
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST
from .restapis import post_review
from requests import RequestException
from .restapis import get_request
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError
from django.views.decorators.http import require_POST
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
import logging
import json
from django.views.decorators.csrf import csrf_exempt
# from .populate import initiate


# Get an instance of a logger
logger = logging.getLogger(__name__)


# Create your views here.

# Create a `login_request` view to handle sign in request
@csrf_exempt
def login_user(request):
    # Get username and password from request.POST dictionary
    data = json.loads(request.body)
    username = data['userName']
    password = data['password']
    # Try to check if provide credential can be authenticated
    user = authenticate(username=username, password=password)
    data = {"userName": username}
    if user is not None:
        # If user is valid, call login method to login current user
        login(request, user)
        data = {"userName": username, "status": "Authenticated"}
    return JsonResponse(data)

# Create a `logout_request` view to handle sign out request
# def logout_request(request):
def logout_user(request):
    username = request.user.get_username()
    logout(request)
    return JsonResponse({"userName": username, "status": "Logged out"})

# Create a `registration` view to handle sign up request
# @csrf_exempt
# def registration(request):
# ...

# # Update the `get_dealerships` view to render the index page with
# a list of dealerships
# def get_dealerships(request):
# ...

# Create a `get_dealer_reviews` view to render the reviews of a dealer
# def get_dealer_reviews(request,dealer_id):
# ...

# Create a `get_dealer_details` view to render the dealer details
# def get_dealer_details(request, dealer_id):
# ...

# Create a `add_review` view to submit a review
# def add_review(request):
# ...
@csrf_exempt
@require_POST
def registration(request):
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid JSON."}, status=400)

    fields = ("userName", "firstName", "lastName", "email", "password")
    if not isinstance(data, dict) or any(
        not isinstance(data.get(field), str) or not data[field].strip()
        for field in fields
    ):
        return JsonResponse({"error": "All five fields are required."}, status=400)

    username = data["userName"].strip()
    first_name = data["firstName"].strip()
    last_name = data["lastName"].strip()
    email = data["email"].strip()

    if max(len(username), len(first_name), len(last_name)) > 150 or len(email) > 254:
        return JsonResponse({"error": "One or more fields are too long."}, status=400)

    try:
        validate_email(email)
    except ValidationError:
        return JsonResponse({"error": "Enter a valid email address."}, status=400)

    try:
        get_user_model().objects.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=data["password"],
        )
    except IntegrityError:
        return JsonResponse({"error": "Username already exists."}, status=409)

    return JsonResponse({"userName": username, "status": "Registered"}, status=201)
def get_dealerships(request, state="All"):
    endpoint = "/fetchDealers" if state == "All" else f"/fetchDealers/{state}"

    try:
        dealers = get_request(endpoint)
    except RequestException:
        return JsonResponse({"status": 502, "error": "Could not fetch dealers."}, status=502)

    return JsonResponse({"status": 200, "dealers": dealers})


def get_dealer_details(request, dealer_id):
    try:
        dealer = get_request(f"/fetchDealer/{dealer_id}")
    except RequestException:
        return JsonResponse({"status": 502, "error": "Could not fetch dealer details."}, status=502)

    return JsonResponse({"status": 200, "dealer": dealer})
def get_dealer_reviews(request, dealer_id):
    reviews = get_request(f"/fetchReviews/dealer/{dealer_id}")

    if reviews is None:
        return JsonResponse(
            {"status": 502, "error": "Could not fetch reviews."},
            status=502,
        )

    return JsonResponse({"status": 200, "reviews": reviews})

from .models import CarModel


def get_cars(request):
    models = CarModel.objects.select_related("car_make").order_by(
        "car_make__name", "name", "year", "id"
    )
    cars = [
        {
            "id": car.id,
            "CarMake": car.car_make.name,
            "CarModel": car.name,
            "year": car.year,
            "dealer_id": car.dealer_id,
        }
        for car in models
    ]
    return JsonResponse({"status": 200, "CarModels": cars})

@require_POST
@csrf_protect
def add_review(request):
    if not request.user.is_authenticated:
        return JsonResponse({"status": 403, "message": "Please log in."}, status=403)

    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeError):
        return JsonResponse({"status": 400, "message": "Invalid JSON."}, status=400)

    if not isinstance(data, dict) or not str(data.get("review", "")).strip():
        return JsonResponse({"status": 400, "message": "Enter a review."}, status=400)

    data["name"] = request.user.get_username()

    try:
        post_review(data)
    except (RequestException, ValueError):
        return JsonResponse(
            {"status": 502, "message": "Could not save the review."},
            status=502,
        )

    return JsonResponse({"status": 200, "message": "Review saved."})
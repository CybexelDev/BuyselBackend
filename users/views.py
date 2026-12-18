from django.shortcuts import render,redirect
from developer.models import *
from agents.models import *
from django.shortcuts import render, get_object_or_404
from django.core.exceptions import ValidationError
from django.contrib import messages
from django.http import Http404
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models.functions import ExtractMonth
from rest_framework import status
import requests
from rest_framework.generics import ListAPIView
from developer.models import Blog
from rest_framework.generics import RetrieveAPIView
from .serializers import SingleBlogSerializer
from rest_framework.exceptions import NotFound
from django.conf import settings
import uuid
from django.http import QueryDict
from itertools import chain
from math import radians, sin, cos, sqrt, atan2
from jwt.exceptions import (
    ExpiredSignatureError,
    InvalidTokenError
)
from django.db.models import Q, Value
from django.db.models.functions import Replace, Lower
from users.models import Payment, UserProfile
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.db.models import IntegerField
from django.db.models.functions import Cast
from jwt import (
    ExpiredSignatureError,
    InvalidTokenError
)
import razorpay
import jwt
from .models import Wishlist
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from rest_framework.exceptions import AuthenticationFailed
from django.core.exceptions import ObjectDoesNotExist
from geopy.distance import geodesic
from math import radians, sin, cos, sqrt, atan2
from .models import  *
from developer.models import  *
from developer.models import Property, PropertyEnquiry
from .serializers import PropertyEnquirySerializer
from .utils import hashids
from django.db.models import Case, When, Value, IntegerField
from rest_framework_simplejwt.exceptions import InvalidToken
import cloudinary.uploader
from django.core.exceptions import ValidationError as DjangoValidationError
from uuid import UUID
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework.permissions import AllowAny
from .models import UserCreate, UserProfile
from rest_framework.exceptions import ParseError
from .serializers import UserProfileSerializer
from django.core.files.base import ContentFile
# from geopy.distance import geodesic
from . models import*
from agents.views import *
from math import radians, cos, sin, sqrt, atan2
from django.db.models import Min, Max
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.db.models import Sum
from django.db.models import Prefetch
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from cloudinary.uploader import upload
from django.utils import timezone
from django.http import FileResponse
from django.db.models.functions import Lower, Trim
import os
from django.contrib.auth.hashers import make_password
import hmac
import hashlib
from developer.models import Premium
from django.core.validators import validate_email
from django.db.models import F
import tempfile
from selenium import webdriver
from urllib.parse import quote
from django.db.models import Q
from .utils import send_otp_email
from rest_framework.decorators import api_view
from django.contrib.auth import authenticate
from django.db import transaction
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.exceptions import NotAuthenticated
from .authentication import UserJWTAuthentication
from agents.utils import check_plan_notifications
from agents.utils import create_notification
from .utils import *
import json
from django.core.cache import cache
import base64
from rest_framework.parsers import FormParser
from users.parsers import ImageCompressionMultiPartParser
from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from django.contrib.auth.hashers import check_password
from .serializers import *
from rest_framework_simplejwt.tokens import RefreshToken,TokenError
import re
from rest_framework.authentication import SessionAuthentication
from django.contrib.auth import get_user_model
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from rest_framework_simplejwt.authentication import JWTAuthentication
from cloudinary.utils import cloudinary_url
import secrets
from urllib.parse import urlencode
from rest_framework import generics
from datetime import timedelta
import random
from agents.authentication import AgentJWTAuthentication

razorpay_client = razorpay.Client(
    auth=(
        settings.RAZORPAY_KEY_ID,
        settings.RAZORPAY_KEY_SECRET
    )
)
from .image_compression import compress_video



def base(request):
    return render(request, 'base.html')


def base(request):
    return render(request, 'more.html')

def about(request):
    return render(request, 'about.html')




def more(request):
    return render(request,'more.html')


def blog(request):
    blogs = Blog.objects.all().order_by('-date')  # show latest first

    paginator = Paginator(blogs, 9)  # ✅ show 9 blogs per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'blog.html', {'page_obj': page_obj})


def validate_uuid(object_id):
    """
    Helper function to validate if the given object_id is a valid UUID.
    """
    try:
        return uuid.UUID(object_id)
    except ValueError:
        return None



def faq(request):
    return render(request,'faq.html')

def sitemap_view(request):
    file_path = os.path.join(settings.BASE_DIR, 'users/templates/sitemap.xml')
    return FileResponse(open(file_path, 'rb'), content_type='application/xml')



from .forms import AgentRegister
def agent_form(request):
    if request.method == 'POST':
        form = AgentRegister(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Agent registered successfully!'})
        else:
            errors = {field: error[0] for field, error in form.errors.items()}
            return JsonResponse({'success': False, 'errors': errors})

    return render(request, 'agent_form.html')



from .forms import PropertyForm

def property_form(request):
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        form = PropertyForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True})
        else:
            return JsonResponse({'success': False, 'errors': form.errors}, status=400)

    return render(request, 'property_form.html')



def index(request):
    purposes = Purpose.objects.all()
    categories = Category.objects.all()
    premium = Premium.objects.all()
    districts = Property.objects.values_list("district", flat=True).distinct()
    cities = Property.objects.values_list("city", flat=True).distinct()

    District = taluk = village = state = ""

    # Base queryset
    properties = Property.objects.all().order_by('-created_at')[:20]

    # ------------------- SEARCH -------------------
    query = request.GET.get("q", "").strip()
    if query:
        properties = Property.objects.filter(
            Q(label__icontains=query) |
            Q(description__icontains=query) |
            Q(city__icontains=query) |
            Q(district__icontains=query) |
            Q(category__name__icontains=query) |
            Q(purpose__name__icontains=query) |
            Q(state__icontains=query) |
            Q(city__icontains=query) |
            Q(price__icontains=query) |
            Q(location__icontains=query)
        ).order_by('-created_at')

    # ------------------- POST REQUESTS -------------------
    if request.method == 'POST':
        # --- Inbox form ---
        if "messages_text" in request.POST:
            name = request.POST.get("name", "").strip()
            pin_code = request.POST.get("pin_code", "").strip()
            contact = request.POST.get("contact", "").strip()
            messages_text = request.POST.get("messages_text", "").strip()

            link_pattern = re.compile(r"(https?:\/\/|www\.)", re.IGNORECASE)
            if (link_pattern.search(name) or link_pattern.search(contact) or
                link_pattern.search(pin_code) or link_pattern.search(messages_text)):
                return JsonResponse({"success": False, "error": "Links are not allowed."}, status=400)

            Inbox.objects.create(
                name=name,
                pin_code=pin_code,
                contact=contact,
                messages_text=messages_text
            )
            return redirect("index")

        # --- Dealings form ---
        elif "Dealings" in request.POST and "image" in request.FILES:
            name = request.POST.get("name", "").strip()
            email = request.POST.get("email", "").strip()
            address = request.POST.get("address", "").strip()
            phone_number = request.POST.get("phone_number", "").strip()
            Dealings = request.POST.get("Dealings", "").strip()

            url_pattern = re.compile(r"(https?:\/\/|www\.|\b\S+\.(com|net|org|in|info|io|gov|co)\b)", re.IGNORECASE)
            for field_value, field_name in [(name, "Name"), (address, "Address"), (phone_number, "Phone")]:
                if url_pattern.search(field_value):
                    return render(request, 'index.html', {
                        "agent_error": f"Links are not allowed in {field_name}.",
                        "show_agent_modal": True,
                        "purposes": purposes,
                        "properties": properties,
                        "categories": categories,
                        "premium": premium,
                        "districts": districts,
                        "cities": cities,
                    })

            AgentForm.objects.create(
                name=name,
                email=email,
                address=address,
                phone_number=phone_number,
                Dealings=Dealings,
                image=request.FILES.get("image")
            )
            return redirect("index")

        # --- Property form ---
        elif "about_the_property" in request.POST and "image" in request.FILES:
            category_name = request.POST.get("categories", "").strip()
            purpose_name = request.POST.get("purposes", "").strip()
            label = request.POST.get("label", "").strip()
            land_area = request.POST.get("land_area", "").strip()
            sq_ft = request.POST.get("sq_ft", "").strip()
            description = request.POST.get("about_the_property", "").strip()
            amenities = request.POST.get("amenities", "").strip()
            owner = request.POST.get("owner", "").strip()
            phone = request.POST.get("phone", "").strip()
            whatsapp = request.POST.get("whatsapp", "").strip()
            location = request.POST.get("locations", "").strip()
            city = request.POST.get("city", "").strip()
            District = request.POST.get("District", "").strip()
            taluk = request.POST.get("taluk", "").strip()
            village = request.POST.get("village", "").strip()
            state = request.POST.get("state", "").strip()
            pin_code = request.POST.get("pin_code", "").strip()
            land_mark = request.POST.get("land_mark", "").strip()
            duration = request.POST.get("duration", "").strip()
            price = request.POST.get("price", "").strip()
            total_price = request.POST.get("total_price", "").strip()

            # 🚫 Link validation
            url_pattern = re.compile(r"(https?:\/\/|www\.|\b\S+\.(com|net|org|in|info|io|gov|co)\b)", re.IGNORECASE)
            for field_value, field_name in [
                (label, "Label"), (description, "Description"), (amenities, "Amenities"),
                (owner, "Owner"), (phone, "Phone"), (whatsapp, "WhatsApp"), (land_mark, "Landmark")
            ]:
                if url_pattern.search(field_value):
                    return render(request, "index.html", {
                        "property_error": f"Links are not allowed in {field_name}.",
                        "show_property_modal": True,
                        "purposes": purposes,
                        "properties": properties,
                        "categories": categories,
                        "premium": premium,
                        "District": District,
                        "taluk": taluk,
                        "village": village,
                        "state": state,
                        "cities": cities,
                    })

            Propertylist.objects.create(
                categories=category_name,
                purposes=purpose_name,
                label=label,
                land_area=land_area,
                description=description,
                sq_ft=sq_ft,
                amenities=amenities,
                owner=owner,
                locations=location,
                price=price,
                about_the_property=description,
                pin_code=pin_code,
                land_mark=land_mark,
                phone=phone,
                image=request.FILES.get("image"),
                total_price=total_price,
                duration=duration,
                whatsapp=whatsapp,
                city=city,
                District=District,
                taluk=taluk,
                village=village,
                state=state,
            )
            messages.success(request, "Property added successfully!")
            return redirect("index")

    # ------------------- GET REQUEST -------------------
    return render(request, 'index.html', {
        "purposes": purposes,
        "properties": properties,
        "categories": categories,
        "premium": premium,
        "District": District,
        "taluk": taluk,
        "village": village,
        "state": state,
        "districts": districts,
        "cities": cities,
        "search_query": query,  # Pass current search term to template
    })




def haversine(lat1, lon1, lat2, lon2):
    """Calculate the great-circle distance between two points."""
    R = 6371  # Earth radius in km
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return R * c

def nearest_property(request):
    if request.method != "GET":
        return JsonResponse({"error": "GET method required"}, status=405)

    # Get user coordinates
    try:
        user_lat = float(request.GET.get("lat"))
        user_lng = float(request.GET.get("lng"))
    except (TypeError, ValueError):
        return JsonResponse({"error": "Invalid coordinates"}, status=400)

    properties = Property.objects.all()
    if not properties.exists():
        return JsonResponse({"error": "No properties found"}, status=404)

    results = []

    for prop in properties:
        lat = lng = None

        if prop.location:
            # Google Maps embed link: !2dLONG!3dLAT
            match = re.search(r"!2d([0-9.\-]+)!3d([0-9.\-]+)", prop.location)
            if match:
                lng = float(match.group(1))
                lat = float(match.group(2))

            # Google Maps share link: @LAT,LNG
            match2 = re.search(r"@([0-9.\-]+),([0-9.\-]+)", prop.location)
            if match2:
                lat = float(match2.group(1))
                lng = float(match2.group(2))

        if lat is not None and lng is not None:
            dist = haversine(user_lat, user_lng, lat, lng)

            # Get all images from RelatedManager safely
            images = (
                [request.build_absolute_uri(img.image.url) for img in prop.images.all()]
                if hasattr(prop, "images") and prop.images.exists()
                else [request.build_absolute_uri("/static/images/demo.png")]
            )

            results.append({
                "id": prop.id,
                "label": getattr(prop, "label", ""),
                "land_area": getattr(prop, "land_area", ""),
                "price": str(getattr(prop, "price", "")),
                "perprice": str(getattr(prop, "perprice", "")) if getattr(prop, "perprice", None) else "",
                "description": getattr(prop, "description", "") or "",
                "sq_ft": getattr(prop, "sq_ft", "") or "",
                "latitude": lat,
                "longitude": lng,
                "distance": round(dist, 2),
                "purpose_name": getattr(getattr(prop, "purpose", None), "name", "For Sale"),
                "images": images,
                "location": getattr(prop, "location", "") or "",
                "phone": getattr(prop, "phone", "") or "",
                "city": getattr(prop, "city", "") or "",
                "district": getattr(prop, "district", "") or "",
            })

    # Sort by nearest distance
    results.sort(key=lambda x: x["distance"])

    if not results:
        return JsonResponse({"error": "No nearby properties with valid coordinates"}, status=404)

    return JsonResponse(results, safe=False)



def properties(request):
    properties_list = Property.objects.all().order_by('-created_at')

    # 🔹 If nearby mode → DO NOT PAGINATE
    if request.GET.get("nearby") == "1":
        properties = properties_list  # full list
    else:
        paginator = Paginator(properties_list, 28)  # normal pagination
        page_number = request.GET.get('page')
        properties = paginator.get_page(page_number)

    purposes = Purpose.objects.all()
    categories = Category.objects.all()
    districts = Property.objects.values_list("district", flat=True).distinct()
    cities = Property.objects.values_list("city", flat=True).distinct()

    # Base queryset
    properties = Property.objects.all().order_by('-created_at')[:20]

    # ------------------- SEARCH -------------------
    query = request.GET.get("q", "").strip()
    if query:
        properties = Property.objects.filter(
            Q(label__icontains=query) |
            Q(description__icontains=query) |
            Q(city__icontains=query) |
            Q(district__icontains=query) |
            Q(category__name__icontains=query) |
            Q(purpose__name__icontains=query) |
            Q(state__icontains=query) |
            Q(city__icontains=query) |
            Q(price__icontains=query) |
            Q(location__icontains=query)
        ).order_by('-created_at')

    return render(request, 'properties.html', {
        "properties": properties,
        "districts": districts,
        "cities": cities,
        "purposes": purposes,
        "categories": categories,
        "search_query": query,
    })

def filter_properties(request):
    qs = Property.objects.all()

    purpose = request.GET.get("purpose")
    category = request.GET.get("category")
    district = request.GET.get("district")
    city = request.GET.get("city")
    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")

    if purpose:
        qs = qs.filter(purpose_id=purpose)
    if category:
        qs = qs.filter(category_id=category)
    if district:
        qs = qs.filter(district__iexact=district)
    if city:
        qs = qs.filter(city__iexact=city)

    if min_price:
        try:
            qs = qs.filter(price__gte=float(min_price))
        except ValueError:
            pass

    if max_price:
        try:
            qs = qs.filter(price__lte=float(max_price))
        except ValueError:
            pass

    data = [{
        "id": p.id,
        "label": p.label,
        "price": str(p.price),
        "perprice": str(p.perprice) if p.perprice else None,
        "sq_ft": p.sq_ft,
        "description": p.description,
        "purpose_name": p.purpose.name,
        "category_name": p.category.name,
        "district": p.district,
        "city": p.city,
        "location": p.location,
        "images": [img.image.url for img in p.images.all()],
    } for p in qs]

    return JsonResponse(data, safe=False)


def property_detail(request, pk):
    property_obj = get_object_or_404(Property, pk=pk)
    extra_images = property_obj.images.all()
    amenities = property_obj.amenities.split(",") if property_obj.amenities else []

    related_properties = Property.objects.filter(
        category=property_obj.category,
        purpose=property_obj.purpose,
        location__iexact=property_obj.location
    ).exclude(id=property_obj.id)

    if related_properties.count() < 6:
        related_properties = Property.objects.filter(
            category=property_obj.category,
            purpose=property_obj.purpose
        ).exclude(id=property_obj.id)

    related_properties = related_properties.order_by('?')[:6]

    return render(request, "detail_properties.html", {
        'property': property_obj,
        'extra_images': extra_images,
        'amenities': amenities,
        'related_properties': related_properties,
    })

from django.utils.safestring import mark_safe


@property
def map_embed(self):
    if not self.location:
        return ""

    # Check if the URL is already an embed link
    if "/embed?" in self.location:
        return mark_safe(
            f'<iframe src="{self.location}" class="w-full h-full rounded-md" style="border:0;" allowfullscreen loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>')

    # Otherwise, treat it as a plain address and generate embed URL using API
    address = quote(self.location)
    api_key = "YOUR_GOOGLE_API_KEY"  # replace with your key
    embed_url = f"https://www.google.com/maps/embed/v1/place?key={api_key}&q={address}"
    return mark_safe(
        f'<iframe src="{embed_url}" class="w-full h-full rounded-md" style="border:0;" allowfullscreen loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>')

def privacy(request):
    return render(request, 'privacy.html')

def contact(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        message = request.POST.get("message")

        # Block URLs/domains but allow emails
        url_pattern = re.compile(
            r'(https?://\S+|www\.\S+|(?<!@)\b[A-Za-z0-9-]+\.(com|net|org|in|info|io|gov|co)\b)',
            re.IGNORECASE
        )

        for field in [name, email, phone, message]:
            if url_pattern.search(field):
                messages.error(request, "Links are not allowed in any field.")
                return redirect("contact")

        Contact.objects.create(
            name=name,
            email=email,
            phone=phone,
            message=message
        )
        messages.success(request, "Your message has been submitted successfully!")
        return redirect("contact")

    return render(request, "contact.html")



def agents(request):
    premium = Premium.objects.all()
    agents = Agents.objects.all()

    user_city = request.GET.get("city", None)

    nearest_premium = Premium.objects.none()
    nearest_agents = Agents.objects.none()
    fallback_city_premium = None
    fallback_city_agents = None

    if user_city:
        # Primary filter
        nearest_premium = Premium.objects.filter(city__iexact=user_city)
        nearest_agents = Agents.objects.filter(agentscity__iexact=user_city)

        # Fallback for Premium
        if not nearest_premium.exists():
            fallback_city_premium = (
                Premium.objects.values_list("city", flat=True)
                .distinct()
                .first()
            )
            if fallback_city_premium:
                nearest_premium = Premium.objects.filter(city__iexact=fallback_city_premium)

        # Fallback for Agents
        if not nearest_agents.exists():
            fallback_city_agents = (
                Agents.objects.values_list("agentscity", flat=True)
                .distinct()
                .first()
            )
            if fallback_city_agents:
                nearest_agents = Agents.objects.filter(agentscity__iexact=fallback_city_agents)

    # Handle AgentForm submission
    if request.method == "POST" and "specialised" in request.POST and "photo" in request.FILES:
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        address = request.POST.get("address", "").strip()
        phone_number = request.POST.get("phone", "").strip()
        Dealings = request.POST.get("specialised", "").strip()
        image = request.FILES.get("photo")

        # Block links and special characters in name, address, phone
        url_pattern = re.compile(r"(https?:\/\/|www\.|\b\S+\.(com|net|org|in|info|io|gov|co)\b)", re.IGNORECASE)
        special_char_pattern = re.compile(r"[<>\/\[\]{}~`+\-*]")

        error_message = None
        for value, field_name in [(name, "Name"), (address, "Address"), (phone_number, "Phone")]:
            if url_pattern.search(value):
                error_message = f"❌ Links are not allowed in {field_name}."
                break
            if special_char_pattern.search(value):
                error_message = f"❌ Special characters < > / [ ] {{ }} ~ ` + - * are not allowed in {field_name}."
                break

        if error_message:
            return render(request, "agents.html", {
                "premium": premium,
                "agents": agents,
                "nearest_premium": nearest_premium,
                "nearest_agents": nearest_agents,
                "user_city": user_city,
                "fallback_city_premium": fallback_city_premium,
                "fallback_city_agents": fallback_city_agents,
                "agent_error": error_message,  # pass error to template
                "show_agent_modal": True,      # keep modal open
            })

        # Save the agent form
        AgentForm.objects.create(
            name=name,
            email=email,
            address=address,
            phone_number=phone_number,
            Dealings=Dealings,
            image=image
        )
        return redirect("agents")  # redirect after successful save

    return render(
        request,
        "agents.html",
        {
            "premium": premium,
            "agents": agents,
            "nearest_premium": nearest_premium,
            "nearest_agents": nearest_agents,
            "user_city": user_city,
            "fallback_city_premium": fallback_city_premium,
            "fallback_city_agents": fallback_city_agents,
        },
    )


def agent_detail(request, pk):
    agent = get_object_or_404(Premium, pk=pk)
    properties = agent.properties.all()  # fetch properties linked to this agent

    if request.method == "POST":
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        contact_method = request.POST.get("contact_method")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        message = request.POST.get("message")

        # Save contact request
        ContactRequest.objects.create(
            first_name=first_name,
            last_name=last_name,
            contact_method=contact_method,
            email=email,
            phone=phone,
            message=message,
        )

        # If AJAX request, return JSON for modal
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"success": True})

        # Normal POST fallback
        messages.success(request, "✅ Your message has been sent to this agent!")
        return redirect("agent_detail", pk=pk)

    return render(request, "agent_detail.html", {
        "premium": agent,
        "properties": properties
    })





def agent_property_detail(request, pk):
    property_obj = get_object_or_404(AgentProperty, pk=pk)
    extra_images = property_obj.images.all()  # related_name from AgentPropertyImage
    amenities = property_obj.amenities.split(",") if property_obj.amenities else []

    # Fetch related properties (same category, purpose, and location)
    related_properties = AgentProperty.objects.filter(
        category=property_obj.category,
        purpose=property_obj.purpose,
        location__iexact=property_obj.location
    ).exclude(id=property_obj.id)[:6]  # Exclude current property, limit 6

    return render(request, "agent_detail_properties.html", {
        'property': property_obj,       # ✅ fixed naming
        'extra_images': extra_images,   # ✅ pass extra images
        'amenities': amenities,
        'related_properties': related_properties,
    })

def gallery(request, pk):
    property_obj = get_object_or_404(Property, pk=pk)  # Use the correct model
    extra_images = PropertyImage.objects.filter(property=property_obj)

    return render(request, "gallery.html", {
        'property': property_obj,
        'extra_images': extra_images
    })


def property_gallery(request, pk):
    property_obj = get_object_or_404(AgentProperty, pk=pk)  # or your actual model name
    extra_images = AgentPropertyImage.objects.filter(property=property_obj)

    return render(request, "propertygallery.html", {
        'property': property_obj,
        'extra_images': extra_images
    })


@csrf_exempt
def upload_property_screenshot(request):
    if request.method == "POST":
        property_id = request.POST.get("property_id")
        screenshot_file = request.FILES.get("screenshot")

        if not property_id:
            return JsonResponse({"status": "error", "message": "Missing property ID"}, status=400)

        if not screenshot_file:
            return JsonResponse({"status": "error", "message": "No screenshot received"}, status=400)

        try:
            prop = Property.objects.get(id=property_id)
            prop.screenshot = screenshot_file
            prop.save()
            return JsonResponse({
                "status": "success",
                "screenshot_url": prop.screenshot.url
            })
        except Property.DoesNotExist:
            return JsonResponse({"status": "error", "message": "Property not found"}, status=404)

    return JsonResponse({"status": "error", "message": "Invalid request method"}, status=400)


@csrf_exempt
def upload_agents_screenshot(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid method"}, status=405)

    property_id = request.POST.get("property_id")
    screenshot = request.FILES.get("screenshot")

    if not property_id or not screenshot:
        return JsonResponse({"error": "Missing data"}, status=400)

    try:
        prop = AgentProperty.objects.get(id=property_id)
        prop.screenshot.save(f"property_{prop.id}.png", screenshot)
        prop.save()

        return JsonResponse({"success": True})

    except AgentProperty.DoesNotExist:
        return JsonResponse({"error": "Property not found"}, status=404)

















class PropertyViewSet(viewsets.ReadOnlyModelViewSet):

    serializer_class = PropertySerializer

    queryset = Property.objects.prefetch_related(
        "images",
        "category",
        "purpose"
    ).order_by("-id")

    # -------------------------
    # Convert Budget String
    # -------------------------

    def convert_budget_to_number(self, text):

        text = text.lower()

        number = re.findall(r"\d+", text)

        if not number:
            return None

        value = int(number[0])

        # Crore support
        if "crore" in text:
            value = value * 10000000

        # Lakh support
        elif "lakh" in text:
            value = value * 100000

        return value


    # -------------------------
    # Extract Price Number
    # -------------------------

    def extract_price(self, price):

        if not price:
            return None

        price = price.lower()

        number = re.findall(r"\d+", price)

        if not number:
            return None

        value = int(number[0])

        if "crore" in price:
            value = value * 10000000

        elif "lakh" in price:
            value = value * 100000

        return value


    # -------------------------
    # FILTER SYSTEM
    # -------------------------

    def get_queryset(self):

        queryset = super().get_queryset()

        category = self.request.query_params.get("category")
        purpose = self.request.query_params.get("purpose")
        city = self.request.query_params.get("city")
        budget = self.request.query_params.get("budget")

        # CATEGORY NAME
        if category:
            queryset = queryset.filter(
                category__name__iexact=category
            )

        # PURPOSE NAME
        if purpose:
            queryset = queryset.filter(
                purpose__name__iexact=purpose
            )

        # CITY
        if city:
            queryset = queryset.filter(
                city__iexact=city
            )

        # -------------------------
        # BUDGET FILTER
        # -------------------------

        if budget:

            budget_value = self.convert_budget_to_number(
                budget
            )

            if budget_value:

                filtered_ids = []

                for property in queryset:

                    price_value = self.extract_price(
                        property.price
                    )

                    if not price_value:
                        continue

                    # BELOW
                    if "below" in budget.lower():

                        if price_value <= budget_value:
                            filtered_ids.append(property.id)

                    # ABOVE
                    elif "above" in budget.lower():

                        if price_value >= budget_value:
                            filtered_ids.append(property.id)

                    # DEFAULT
                    else:

                        if price_value <= budget_value:
                            filtered_ids.append(property.id)

                queryset = queryset.filter(
                    id__in=filtered_ids
                )

        return queryset


class RequestCreateAPIView(APIView):

    authentication_classes = []   # public form
    permission_classes = []

    def post(self, request):

        serializer = RequestSerializer(data=request.data)

        if serializer.is_valid():

            serializer.save()

            return Response({

                "message":"Request Submitted Successfully",
                "data":serializer.data

            }, status=status.HTTP_201_CREATED)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )



class BudgetListAPIView(APIView):

    def get(self, request):

        try:
            budget = Budget.objects.all().order_by("created_at")

            serializer = BudgetSerializer(budget, many=True)

            return Response({
                "status": True,
                "budget": serializer.data
            }, status=200)

        except Exception as e:
            return Response({
                "status": False,
                "message": str(e)
            }, status=500)
        

class CategoryListView(APIView):
    def get(self, request):
        category = Category.objects.all().order_by("id")

        serializers = CategorySerializer(
            category,
            many=True
        )
        return Response({
            "category": serializers.data
        })

class PremiumPasswordChangeAPIView(APIView):

    def post(self, request):

        serializer = PremiumPasswordChangeSerializer(
            data=request.data
        )

        if serializer.is_valid():

            premium = serializer.validated_data["premium"]
            new_password = serializer.validated_data["new_password"]

            premium.password = new_password
            premium.save()

            return Response(
                {
                    "message": "Password Changed Successfully"
                },
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )



class FeaturedPropertyViewSet(viewsets.ModelViewSet):

    serializer_class = PropertyCardSerializer
    permission_classes = [AllowAny]
    authentication_classes = []
    http_method_names = ["get"]

    def get_queryset(self):

        return Property.objects.filter(
            is_featured=True,
            deleted=False
        ).prefetch_related(
            "images",
            "category",
            "purpose"
        )

    def get_user(self):

        auth_header = self.request.headers.get(
            "Authorization"
        )

        if not auth_header:
            return None

        try:

            token = auth_header.split(" ")[1]

            decoded = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=["HS256"]
            )

            user_id = decoded.get("user_id")

            if not user_id:
                return None

            try:

                user_id = uuid.UUID(
                    str(user_id)
                )

            except Exception:

                return None

            return UserCreate.objects.filter(
                id=user_id
            ).first()

        except Exception as e:
            return None

    def get_serializer_context(self):

        context = super().get_serializer_context()

        user = self.get_user()

        wishlist_ids = set()

        if user:

            wishlist_ids = Wishlist.objects.filter(
                user=user
            ).values_list(
                "property_uuid",
                flat=True
            )

            wishlist_ids = {
                str(i)
                for i in wishlist_ids
            }

        context["wishlist_ids"] = wishlist_ids

        return context

    def list(self, request, *args, **kwargs):

        context = self.get_serializer_context()

        user_properties = Property.objects.filter(
            is_featured=True,
            deleted=False
        ).prefetch_related(
            "images",
            "category",
            "purpose"
        )
        agent_properties = AgentProperty.objects.filter(
            is_featured=True,
            deleted=False,
            secret=False
        ).prefetch_related(
            "images",
            "category",
            "purpose"
        )

        user_data = PropertyCardSerializer(
            user_properties,
            many=True,
            context=context
        ).data

        agent_data = AgentPropertyCardSerializer(
            agent_properties,
            many=True,
            context=context
        ).data

        featured_data = (
            user_data +
            agent_data
        )

        return Response(
            featured_data,
            status=status.HTTP_200_OK
        )



class AgentFormView(APIView):

    # ✅ POST
    def post(self, request):

        serializer = AgentFormSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()

            return Response(
                {
                    "message": "Request Submitted Successfully",
                    "data": serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors,
                        status=status.HTTP_400_BAD_REQUEST)


    # ✅ GET ALL
    def get(self, request):

        agents = AgentForm.objects.all().order_by("-created_at")

        serializer = AgentFormSerializer(
            agents,
            many=True
        )

        return Response(
            {
                "message": "Agent List",
                "data": serializer.data
            }
        )

class RegisterAPI(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        email = request.data.get("email")

        if not email:
            return Response(
                {"error": "Email is required"},
                status=400
            )

        email = email.strip().lower()
        existing_user = UserCreate.objects.filter(
            email=email
        ).first()

        if existing_user:

            # If already verified
            if existing_user.is_verified:
                return Response(
                    {"error": "Email already registered"},
                    status=400
                )

        registration_data = request.session.get(
            "registration_data"
        )

        session_email = request.session.get(
            "registration_email"
        )

        session_otp = request.session.get(
            "registration_otp"
        )

        otp_created_at = request.session.get(
            "otp_created_at"
        )

        if registration_data and session_email:

            # Make sure session email matches
            if session_email == email:

                if otp_created_at:

                    otp_time = timezone.datetime.fromisoformat(
                        otp_created_at
                    )

                    # Make timezone aware
                    if timezone.is_naive(otp_time):
                        otp_time = timezone.make_aware(
                            otp_time
                        )

                    current_time = timezone.now()

                    if current_time < otp_time + timedelta(seconds=30):

                        return Response(
                            {
                                "error":
                                "Please wait before requesting OTP again"
                            },
                            status=429
                        )
                    if current_time > otp_time + timedelta(minutes=2):

                        request.session.pop(
                            "registration_data",
                            None
                        )

                        request.session.pop(
                            "registration_email",
                            None
                        )

                        request.session.pop(
                            "registration_otp",
                            None
                        )

                        request.session.pop(
                            "otp_created_at",
                            None
                        )

                        request.session.modified = True

                    else:

                        return Response(
                            {
                                "error":
                                "OTP already sent. Please verify within 2 minutes."
                            },
                            status=400
                        )
        serializer = RegisterSerializer(
            data=request.data
        )

        if serializer.is_valid():
            validated_data = {}

            for key, value in serializer.validated_data.items():

                # Convert values into session-safe values
                if isinstance(value, (str, int, float, bool)) or value is None:
                    validated_data[key] = value

                else:
                    validated_data[key] = str(value)
            otp = str(
                random.randint(100000, 999999)
            )

            otp_created_at = timezone.now()

            request.session["registration_data"] = validated_data

            request.session["registration_email"] = email

            request.session["registration_otp"] = otp

            request.session["otp_created_at"] = (
                otp_created_at.isoformat()
            )

            # Session expires after 2 minutes
            request.session.set_expiry(5 * 60)

            user_name = (
                validated_data.get("name")
                or validated_data.get("full_name")
                or validated_data.get("username")
                or "User"
            )

            request.session.modified = True
            send_otp_email(
                email,
                otp,
                user_name=user_name,
                purpose="registration"
            )

            return Response(
                {
                    "message": "OTP sent to email",
                    "email": email,
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=400
        )


class VerifyOTPAPI(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        serializer = VerifyOTPSerializer(
            data=request.data
        )

        if serializer.is_valid():

            email = serializer.validated_data["email"]
            entered_otp = serializer.validated_data["otp"]

            email = email.strip().lower()

            registration_data = request.session.get(
                "registration_data"
            )

            session_email = request.session.get(
                "registration_email"
            )

            session_otp = request.session.get(
                "registration_otp"
            )

            otp_created_at = request.session.get(
                "otp_created_at"
            )

            if not registration_data or not session_email:

                return Response(
                    {
                        "error":
                        "User not found"
                    },
                    status=404
                )

            if session_email != email:

                return Response(
                    {
                        "error":
                        "User not found"
                    },
                    status=404
                )

            if not session_otp or not otp_created_at:

                return Response(
                    {
                        "error":
                        "OTP not generated"
                    },
                    status=400
                )
            otp_time = timezone.datetime.fromisoformat(
                otp_created_at
            )

            if timezone.is_naive(otp_time):
                otp_time = timezone.make_aware(
                    otp_time
                )

            if timezone.now() > otp_time + timedelta(minutes=2):

                request.session.pop(
                    "registration_data",
                    None
                )

                request.session.pop(
                    "registration_email",
                    None
                )

                request.session.pop(
                    "registration_otp",
                    None
                )

                request.session.pop(
                    "otp_created_at",
                    None
                )

                request.session.modified = True

                return Response(
                    {
                        "error":
                        "OTP expired. Please register again."
                    },
                    status=400
                )

            if session_otp != entered_otp:

                return Response(
                    {
                        "error":
                        "Invalid OTP"
                    },
                    status=400
                )

            existing_user = UserCreate.objects.filter(
                email=email
            ).first()

            if existing_user:

                if existing_user.is_verified:

                    return Response(
                        {
                            "error":
                            "Email already registered"
                        },
                        status=400
                    )
            register_serializer = RegisterSerializer(
                data=registration_data
            )

            if not register_serializer.is_valid():

                return Response(
                    register_serializer.errors,
                    status=400
                )

            user = register_serializer.save()

            user.is_verified = True
            user.otp = None
            user.otp_created_at = None
            user.save()
            profile, created = UserProfile.objects.get_or_create(
                user=user
            )

            property_counts = get_property_remaining_counts(
                user
            )

            refresh = RefreshToken.for_user(user)

            image_url = profile.profile_image_url
            request.session.pop(
                "registration_data",
                None
            )

            request.session.pop(
                "registration_email",
                None
            )

            request.session.pop(
                "registration_otp",
                None
            )

            request.session.pop(
                "otp_created_at",
                None
            )

            request.session.modified = True

            response = Response(
                {
                    "message":
                    "Email verified successfully",

                    "access":
                    str(refresh.access_token),

                    "refresh":
                    str(refresh),
                    "login_as" : "user",
                    "remainingProperty":
                        property_counts.get(
                            "remaining_property",
                            0
                        ),

                    "user": {
                        "id":
                        uuid.uuid4().hex[:10],
                        "name":
                        user.name,
                        "email":
                        user.email,

                        "mobile":
                        user.mobile,

                        "image":
                        image_url
                    }
                }
            )

            return response

        return Response(
            serializer.errors,
            status=400
        )


class ResendOTPAPI(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        email = request.data.get("email")

        if not email:
            return Response(
                {
                    "error": "Email is required"
                },
                status=400
            )

        email = email.strip().lower()
        registration_data = request.session.get(
            "registration_data"
        )

        session_email = request.session.get(
            "registration_email"
        )

        session_otp = request.session.get(
            "registration_otp"
        )

        otp_created_at = request.session.get(
            "otp_created_at"
        )
        if not registration_data or not session_email:

            return Response(
                {
                    "error": "User not found"
                },
                status=404
            )
        if session_email != email:

            return Response(
                {
                    "error": "User not found"
                },
                status=404
            )
        if not session_otp or not otp_created_at:

            return Response(
                {
                    "error": "OTP not generated yet"
                },
                status=400
            )

        otp_time = timezone.datetime.fromisoformat(
            otp_created_at
        )

        if timezone.is_naive(otp_time):

            otp_time = timezone.make_aware(
                otp_time
            )

        current_time = timezone.now()
        if current_time < otp_time + timedelta(seconds=30):

            return Response(
                {
                    "error":
                    "Please wait before requesting OTP again"
                },
                status=429
            )
        otp = str(
            random.randint(100000, 999999)
        )

        new_otp_created_at = timezone.now()

        request.session["registration_otp"] = otp

        request.session["otp_created_at"] = (
            new_otp_created_at.isoformat()
        )
        request.session.set_expiry(
            2 * 60
        )
        user_name = (
            registration_data.get("name")
            or registration_data.get("full_name")
            or registration_data.get("username")
            or "User"
        )

        request.session.modified = True

        send_otp_email(
            email,
            otp,
            user_name=user_name,
            purpose="registration"
        )

        return Response(
            {
                "message":
                "OTP resent successfully"
            },
            status=200
        )
class ForgotPasswordAPI(APIView):

    def post(self, request):

        serializer = ForgotPasswordSerializer(
            data=request.data
        )

        if not serializer.is_valid():

            return Response(
                serializer.errors,
                status=400
            )

        email = serializer.validated_data["email"]

        try:

            user = UserCreate.objects.get(email=email)

            otp = user.generate_otp()

            user.otp = otp

            user.otp_created_at = timezone.now()

            user.save(
                update_fields=[
                    "otp",
                    "otp_created_at"
                ]
            )

            user_name = (
                getattr(user, "name", None)
                or getattr(user, "full_name", None)
                or getattr(user, "username", None)
                or "User"
            )

            email_sent = send_otp_email(email, otp,user_name=user_name,
                purpose="password_reset")

            if not email_sent:

                return Response(
                    {"error": "Failed to send OTP"},
                    status=500
                )

            return Response(
                {"message": "OTP sent successfully"},
                status=200
            )

        except UserCreate.DoesNotExist:

            return Response(
                {"error": "User not found"},
                status=404
            )

class VerifyForgotOTPAPI(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = VerifyForgotOTPSerializer(
            data=request.data
        )

        if not serializer.is_valid():

            return Response(serializer.errors, status=400)

        email = serializer.validated_data["email"]
        otp = serializer.validated_data["otp"]

        try:

            user = UserCreate.objects.get(email=email)

            if not user.otp or not user.otp_created_at:

                return Response(
                    {"error": "OTP not generated"},
                    status=400
                )

            if timezone.now() > user.otp_created_at + timedelta(minutes=5):

                return Response(
                    {"error": "OTP expired"},
                    status=400
                )

            if str(user.otp) != str(otp):

                return Response(
                    {"error": "Invalid OTP"},
                    status=400
                )

            # ✅ clear otp
            user.otp = None
            user.otp_created_at = None
            user.save(update_fields=["otp","otp_created_at"])

            # ✅ create reset token
            reset = PasswordResetToken.objects.create(
                user=user
            )

            return Response(
                {
                    "message":"OTP verified",


                    "reset_token": str(reset.token)
                },
                status=200
            )

        except UserCreate.DoesNotExist:

            return Response(
                {"error":"User not found"},
                status=404
            )
        

class ForgotPasswordResendOTPAPI(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        email = request.data.get("email", "").strip().lower()

        if not email:
            return Response(
                {"error": "Email is required"},
                status=400
            )

        try:
            user = UserCreate.objects.get(email=email)

            # ✅ ONLY VERIFIED USERS CAN RESET PASSWORD
            if not user.is_verified:
                return Response(
                    {"error": "User is not verified"},
                    status=400
                )

            # ✅ Prevent spam (30 sec cooldown)
            if user.otp_created_at and timezone.now() < user.otp_created_at + timedelta(seconds=30):
                return Response(
                    {"error": "Please wait before requesting OTP again"},
                    status=429
                )

            # ✅ Generate OTP
            otp = str(random.randint(100000, 999999))

            user.otp = otp
            user.otp_created_at = timezone.now()
            user.save(update_fields=["otp", "otp_created_at"])

            user_name = (
                getattr(user, "name", None)
                or getattr(user, "full_name", None)
                or getattr(user, "username", None)
                or "User"
            )

            # ✅ Send mail
            send_otp_email(user.email, otp, user_name=user_name, purpose="password_reset")

            return Response(
                {
                    "status": True,
                    "message": "OTP sent for password reset"
                },
                status=200
            )

        except UserCreate.DoesNotExist:
            return Response(
                {"error": "User not found"},
                status=404
            )


class UserChangePasswordAPI(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):

        new_password = request.data.get("new_password")

        if not new_password:
            return Response(
                {"error": "new_password is required"},
                status=400
            )
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return Response(
                {"error": "Reset token missing"},
                status=400
            )

        try:
            reset_token = auth_header.split(" ")[1]
        except IndexError:
            return Response(
                {"error": "Invalid Authorization header"},
                status=400
            )

        try:
            reset = PasswordResetToken.objects.get(token=reset_token)
        except PasswordResetToken.DoesNotExist:
            return Response(
                {"error": "Invalid reset token"},
                status=400
            )

        if reset.expires_at < timezone.now():
            return Response(
                {"error": "Reset token expired"},
                status=400
            )

        user = reset.user
        user.password = make_password(new_password)
        user.save(update_fields=["password"])

        reset.delete()

        return Response(
            {"message": "Password changed successfully"},
            status=200
        )


class UserLoginAPI(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        serializer = UserLoginSerializer(
            data=request.data
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=400
            )

        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        try:

            user = UserCreate.objects.get(
                email=email
            )

            if not user.is_verified:

                return Response(
                    {
                        "error": "Email not verified"
                    },
                    status=400
                )

            if not check_password(
                password,
                user.password
            ):

                return Response(
                    {
                        "error": "Invalid credentials"
                    },
                    status=400
                )

            is_plan = UserPlanSubscription.objects.filter(
                user=user,
                expiry_date__gte=timezone.now(),
                is_active=True
            ).exists()

            # =====================================
            # JWT TOKEN
            # =====================================
            refresh = RefreshToken.for_user(user)

            refresh["user_id"] = str(user.id)

            # =====================================
            # PROFILE
            # =====================================
            profile, created = UserProfile.objects.get_or_create(
                user=user
            )

            profile_image = profile.profile_image_url

            # =====================================
            # PROPERTY COUNTS
            # =====================================
            property_counts = get_property_remaining_counts(
                user
            )

            # =====================================
            # RESPONSE
            # =====================================
            return Response({

                "message": "Login successful",

                "access": str(
                    refresh.access_token
                ),

                "refresh": str(
                    refresh
                ),

                "login_as": "user",
                "is_plan": is_plan,

                "user": {

                    "id": str(user.id),
                    "email": user.email,
                    "name": user.name,
                    "image": profile_image,

                    "total_properties": (
                        property_counts.get(
                            "total_properties",
                            0
                        )
                    ),
                    "remaining_property": property_counts.get(
                        "remaining_property",
                        0
                    ),
                }

            }, status=200)

        except UserCreate.DoesNotExist:

            return Response(
                {
                    "error": "Invalid credentials"
                },
                status=400
            )

        except Exception as e:

            return Response(
                {
                    "error": str(e)
                },
                status=500
            )

class FacebookLoginAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        try:
            access_token = request.data.get("access_token")

            if not access_token:
                return Response(
                    {
                        "status": False,
                        "message": "Facebook access token is required"
                    },
                    status=400
                )

            facebook_url = "https://graph.facebook.com/me"

            params = {
                "fields": "id,name,email,picture.type(large)",
                "access_token": access_token,
            }

            facebook_response = requests.get(
                facebook_url,
                params=params,
                timeout=10
            )

            data = facebook_response.json()

            if facebook_response.status_code != 200 or "error" in data:
                return Response(
                    {
                        "status": False,
                        "message": "Invalid Facebook access token"
                    },
                    status=400
                )

            facebook_id = data.get("id")
            name = data.get("name")
            email = data.get("email")

            if not email:
                return Response(
                    {
                        "status": False,
                        "message": (
                            "Facebook did not provide an email address. "
                            "Please allow email permission and try again."
                        )
                    },
                    status=400
                )

            user = UserCreate.objects.filter(
                email=email
            ).first()

            if not user:
                user = UserCreate.objects.create(
                    name=name or "Facebook User",
                    email=email,
                    password="",
                    is_verified=True
                )

            profile, created = UserProfile.objects.get_or_create(
                user=user
            )

            profile.auth_provider = "facebook"

            image_url = None

            picture_data = data.get("picture", {}).get("data", {})

            if picture_data:
                image_url = picture_data.get("url")

            if image_url:
                profile.image = image_url

            profile.save()
            refresh = RefreshToken.for_user(user)
            refresh["user_id"] = str(user.id)
            return Response(
                {
                    "status": True,
                    "message": "Facebook login successful",

                    "access": str(
                        refresh.access_token
                    ),

                    "refresh": str(
                        refresh
                    ),

                    "user": {
                        "id": str(user.id),
                        "name": user.name,
                        "email": user.email,
                        "image": profile.profile_image_url,
                        "auth_provider": profile.auth_provider
                    }
                },
                status=200
            )

        except requests.RequestException:
            return Response(
                {
                    "status": False,
                    "message": "Unable to connect to Facebook"
                },
                status=503
            )

        except Exception as e:
            return Response(
                {
                    "status": False,
                    "message": "Facebook login failed",
                    "error": str(e)
                },
                status=500
            )






def handle_google_user(email, name, picture):
    user, _ = UserCreate.objects.get_or_create(
        email=email,
        defaults={
            "name": name,
            "is_verified": True
        }
    )

    profile, _ = UserProfile.objects.get_or_create(
        user=user,
        defaults={"auth_provider": "google"}
    )

    if profile.auth_provider != "google":
        profile.auth_provider = "google"

    if not profile.full_name:
        profile.full_name = name

    if picture and not profile.image:
        try:
            img_res = requests.get(picture, timeout=10)
            if img_res.status_code == 200:
                profile.image.save(
                    f"{email.split('@')[0]}.jpg",
                    ContentFile(img_res.content),
                    save=False
                )
        except Exception:
            pass

    profile.save()
    return user, profile


class GoogleLoginView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        try:

            access_token = request.data.get(
                "access_token"
            )

            if not access_token:

                return Response({
                    "error": "Access token required"
                }, status=400)

            google_res = requests.get(
                "https://www.googleapis.com/oauth2/v1/userinfo",
                params={
                    "access_token": access_token
                },
                timeout=10
            )

            if google_res.status_code != 200:

                return Response({
                    "error": "Invalid Google token",
                    "details": google_res.text
                }, status=400)

            user_info = google_res.json()
            
            email = user_info.get("email")
            name = user_info.get("name", "")
            picture = user_info.get("picture", "")

            if not email:

                return Response({
                    "error": "Email not found"
                }, status=400)
            user, profile = handle_google_user(
                email,
                name,
                picture
            )
            is_plan = UserPlanSubscription.objects.filter(
                user=user,
                expiry_date__gte=timezone.now(),
                is_active=True
            ).exists()

            refresh = RefreshToken.for_user(user)

            refresh["user_id"] = str(user.id)
            image_url = profile.profile_image_url

            property_counts = get_property_remaining_counts(
                user
            )

            return Response({

                "message": "Login successful",

                "access": str(
                    refresh.access_token
                ),

                "refresh": str(
                    refresh
                ),

                "login_as": "user",
                "is_plan": is_plan,

                "user": {

                    "id": str(user.id),

                    "email": user.email,

                    "name": user.name,

                    "auth_provider": profile.auth_provider,

                    "image": image_url,

                    "is_profile_complete": (
                        profile.is_profile_complete
                    ),

                    "total_properties": (
                        property_counts.get(
                            "total_properties",
                            0
                        )
                    ),
                    "remaining_property": property_counts.get(
                        "remaining_property",
                        0
                    ),
                }

            }, status=200)

        except requests.exceptions.Timeout:

            return Response({
                "error": "Google timeout"
            }, status=504)

        except Exception as e:

            return Response({
                "error": "Something went wrong",
                "details": str(e)
            }, status=500)

class FacebookLoginRedirectView(APIView):

    def get(self, request):
        redirect_uri = "http://127.0.0.1:8000/auth/facebook/callback/"

        facebook_auth_url = (
            "https://www.facebook.com/v19.0/dialog/oauth?"
            f"client_id={settings.FACEBOOK_APP_ID}"
            f"&redirect_uri={settings.FACEBOOK_REDIRECT_URI}"
            "&scope=email"
        )

        return redirect(facebook_auth_url)


class UserProfileView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]
    def get_user_from_token(self, request):

        auth_header = request.headers.get(
            "Authorization"
        )

        if not auth_header:
            return (
                None,
                Response(
                    {
                        "error":"Authorization header missing"
                    },
                    status=401
                )
            )


        try:
            token = auth_header.split(" ")[1]

            decoded = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=["HS256"]
            )


            user_id = decoded.get(
                "user_id"
            )

            user_uuid = uuid.UUID(
                str(user_id)
            )


            user = UserCreate.objects.get(
                id=user_uuid
            )


            return user,None


        except jwt.ExpiredSignatureError:
            return (
                None,
                Response(
                    {
                        "error":"Token expired"
                    },
                    status=401
                )
            )


        except jwt.InvalidTokenError:
            return (
                None,
                Response(
                    {
                        "error":"Invalid token"
                    },
                    status=401
                )
            )


        except UserCreate.DoesNotExist:
            return (
                None,
                Response(
                    {
                        "detail":"User not found",
                        "code":"user_not_found"
                    },
                    status=404
                )
            )


        except ValueError:
            return (
                None,
                Response(
                    {
                        "error":"Invalid UUID token"
                    },
                    status=400
                )
            )


        except Exception as e:

            return (
                None,
                Response(
                    {
                        "error":"Something went wrong"
                    },
                    status=400
                )
            )

    def get(self,request):

        user,error = self.get_user_from_token(
            request
        )

        if error:
            return error


        profile,_ = UserProfile.objects.get_or_create(
            user=user
        )


        serializer = UserProfileSerializer(
            profile,
            context={
                "request":request
            }
        )


        return Response(
            serializer.data
        )

    def put(self,request):

        user,error = self.get_user_from_token(
            request
        )

        if error:
            return error


        profile,_ = UserProfile.objects.get_or_create(
            user=user
        )


        serializer = UserProfileSerializer(
            profile,
            data=request.data,
            partial=True,
            context={"request": request}
        )


        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data
            )


        return Response(
            serializer.errors,
            status=400
        )




class UserProfileImageUpdateView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]
    parser_classes = [
        ImageCompressionMultiPartParser,
        FormParser,
    ]
    def get_user_from_token(
        self,
        request
    ):

        auth_header = request.headers.get(
            "Authorization"
        )

        if not auth_header:
            return (
                None,
                Response(
                    {
                        "error":"Authorization header missing"
                    },
                    status=401
                )
            )


        try:
            token = auth_header.split(
                " "
            )[1]


            decoded = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=["HS256"]
            )


            # UUID FIX
            user_uuid = uuid.UUID(
                str(
                    decoded.get(
                        "user_id"
                    )
                )
            )


            user = UserCreate.objects.get(
                id=user_uuid
            )


            return user,None


        except jwt.ExpiredSignatureError:
            return (
                None,
                Response(
                    {
                        "error":"Token expired"
                    },
                    status=401
                )
            )


        except jwt.InvalidTokenError:
            return (
                None,
                Response(
                    {
                        "error":"Invalid token"
                    },
                    status=401
                )
            )


        except UserCreate.DoesNotExist:
            return (
                None,
                Response(
                    {
                        "error":"User not found"
                    },
                    status=404
                )
            )


        except ValueError:
            return (
                None,
                Response(
                    {
                        "error":"Invalid UUID token"
                    },
                    status=401
                )
            )


        except Exception as e:

            return (
                None,
                Response(
                    {
                        "error":"Invalid or expired token"
                    },
                    status=401
                )
            )
    def put(
        self,
        request
    ):
        try:
            uploaded_files = request.FILES

        except ParseError as exc:
            detail = getattr(exc, "detail", str(exc))

            return Response(
                {
                    "status": False,
                    "image": detail,
                    "error": "Image compression failed. Please upload another image."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        user,error = self.get_user_from_token(
            request
        )

        if error:
            return error


        if "image" not in request.FILES:
            return Response(
                {
                    "error":"Image file is required"
                },
                status=400
            )
        image = request.FILES["image"]
        profile,_ = UserProfile.objects.get_or_create(
            user=user
        )


        # delete old cloudinary image
        try:
            if (
                profile.image and
                profile.image.public_id
            ):
                cloudinary.uploader.destroy(
                    profile.image.public_id
                )
        except:
            pass


        # save new image
        profile.image = request.FILES[
            "image"
        ]

        profile.save()


        return Response(
            {
                "message":"Profile image updated successfully",
                "image_url":profile.image.url
            }
        )


class RefreshTokenView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):

        refresh_token = (
            request.data.get("refresh")
            or request.COOKIES.get("refresh_token")
        )

        if not refresh_token:
            return Response(
                {"error": "Refresh token missing"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            refresh = RefreshToken(refresh_token)
            return Response({
                "access": str(refresh.access_token),
                "refresh": str(refresh)
            }, status=200)

        except TokenError:
            return Response(
                {"error": "Invalid or expired refresh token"},
                status=401
            )

class AmenitiesListCreateView(APIView):

    def get(self, request):
        amenities = Amenities.objects.all().order_by("-id")
        serializer = AmenitiesSerializer(amenities, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = AmenitiesSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserChangePasswordView(APIView):

    authentication_classes = []  # bypass default auth
    permission_classes = []

    def post(self, request):

        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return Response({"message": "Authorization token missing"}, status=401)

        try:
            token = auth_header.split(" ")[1]
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            user_id = payload.get("user_id")
        except Exception:
            return Response({"message": "Invalid token"}, status=401)

        # 🔎 Find user
        user_create = UserCreate.objects.filter(id=user_id).first()

        if not user_create:
            return Response({"message": "User not found"}, status=404)

        profile = UserProfile.objects.filter(user=user_create).first()

        if not profile:
            return Response({"message": "Profile not found"}, status=404)

        # ❌ BLOCK GOOGLE / FACEBOOK
        if profile.auth_provider in ["google", "facebook"]:
            return Response(
                {
                    "message": f"Password change not allowed for {profile.auth_provider} login users"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        old_password = request.data.get("old_password")
        new_password = request.data.get("new_password")
        confirm_password = request.data.get("confirm_password")

        if not check_password(old_password, user_create.password):
            return Response(
                {"message": "Old password incorrect"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_password != confirm_password:
            return Response(
                {"message": "Passwords do not match"},
                status=status.HTTP_400_BAD_REQUEST
            )

        user_create.password = make_password(new_password)
        user_create.save()

        return Response(
            {"message": "Password changed successfully"},
            status=status.HTTP_200_OK
        )

class LogoutAPIView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        response = Response({"message": "Logged out"})
        response.delete_cookie("refresh_token")

        return response



class InboxCreateAPIView(APIView):

    authentication_classes = []   
    permission_classes = []

    def post(self, request):

        serializer = InboxSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()

            return Response(
                {
                    "message": "Message Submitted Successfully",
                    "data": serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

class InboxListAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        agent = request.user
        agent_pin_code = str(agent.pin_code or "").strip()
        operating_cities = agent.operating_cities or []

        if not isinstance(operating_cities, list):
            operating_cities = []

        location_query = Q()

        if agent_pin_code:
            location_query |= Q(pin_code=agent_pin_code)

        for city in operating_cities:
            if isinstance(city, str) and city.strip():
                location_query |= Q(
                    cities__icontains=city.strip()
                )

        if not location_query:
            inbox_messages = Inbox.objects.none()
        else:
            inbox_messages = Inbox.objects.filter(
                location_query,
                is_removed=False
            ).order_by("-created_at").distinct()

        serializer = InboxSerializer(
            inbox_messages,
            many=True
        )

        return Response({
            "message": "Inbox messages fetched successfully",
            "data": serializer.data
        })

class InboxDeleteAPIView(APIView):
    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def delete(self, request, id):
        agent = request.user

        agent_pin_code = str(agent.pin_code or "").strip()

        agent_cities = agent.operating_cities or []

        if not isinstance(agent_cities, list):
            agent_cities = []

        agent_city_set = {
            city.strip().casefold()
            for city in agent_cities
            if isinstance(city, str) and city.strip()
        }

        inbox_messages = Inbox.objects.filter(
            is_removed=False
        )

        message = None

        for inbox_message in inbox_messages:
            pin_matches = (
                str(inbox_message.pin_code or "").strip()
                == agent_pin_code
            )

            inbox_cities = inbox_message.cities or []

            if not isinstance(inbox_cities, list):
                inbox_cities = []

            city_matches = any(
                isinstance(city, str)
                and city.strip().casefold() in agent_city_set
                for city in inbox_cities
            )

            if pin_matches or city_matches:
                if str(inbox_message.id) == str(id):
                    message = inbox_message
                    break

        if message is None:
            return Response({
                "status": False,
                "message": "Message not found"
            }, status=status.HTTP_404_NOT_FOUND)

        message.is_removed = True
        message.save()

        return Response({
            "status": True,
            "message": "Message deleted successfully"
        }, status=status.HTTP_200_OK)

class AgentRegisterAPIView(APIView):
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer = AgentRegisterSerializer(
            data=request.data,
            context={'request': request}
        )

        if serializer.is_valid():
            agent = serializer.save()

            profile_image = (
                agent.profile_image.url
                if agent.profile_image
                else agent.avatar_url
            )

#             # Build response
#             return Response({
#                 "status": True,
#                 "message": "Agent Registered Successfully",
#                 "agent_details": {
#                     "agent_code": getattr(agent, "agent_code", None),
#                     "username": agent.username,
#                     "email": agent.email,
#                     "phone_number": agent.phone_number,
#                     "agent_type": agent.agent_type,
#                     "plan": plan_name,
#                     "profile_image": profile_image
#                 }
#             }, status=status.HTTP_201_CREATED)

#         # If serializer not valid
#         return Response({
#             "status": False,
#             "errors": serializer.errors
#         }, status=status.HTTP_400_BAD_REQUEST)



class AgentLoginAPIView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer = AgentLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data["user"]

            refresh = RefreshToken.for_user(user)

            # Add role into token
            refresh['agent_type'] = user.agent_type
            refresh['agent_code'] = user.agent_code
            refresh['username'] = user.username

            profile_image = user.profile_image.url if user.profile_image else user.avatar_url

            agent_details = {
                "agent_id": user.agent_code,
                "username": user.username,
                "email": user.email,
                "phone_number": user.phone_number,
                "agent_type": user.agent_type,
                "secret_properties":user.secret_properties,
                "is_company_agent": user.is_company_agent,
                "city": user.city or "",
                "profile_image": profile_image
            }

            response = Response({
                "message": "Agent login successful",
                "access": str(refresh.access_token),
                "refresh": str(refresh),   # ← ADD THIS
                "agent_details": agent_details,
                "login_as": "agent",
                # "type": user.agent_type,
            })

            response.set_cookie(
                key="refresh_token",
                value=str(refresh),
                httponly=True,
                secure=False,
                samesite="Lax"
            )
            return response

        return Response(serializer.errors, status=400)

class AgentForgotPasswordAPI(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")

        if not email:
            return Response({"error": "Email is required"}, status=400)

        try:
            agent = AgentUserProfile.objects.get(email=email)

            
            if not agent.is_active:
                return Response({"error": "Agent is inactive"}, status=400)

            # ⛔ Rate limit (30 sec)
            if agent.reset_otp_created_at and \
               timezone.now() < agent.reset_otp_created_at + timedelta(seconds=30):
                return Response(
                    {"error": "Please wait before requesting OTP again"},
                    status=429
                )

            # ✅ Generate OTP
            otp = str(random.randint(100000, 999999))

            agent.reset_otp = otp
            agent.reset_otp_created_at = timezone.now()
            agent.save(update_fields=["reset_otp", "reset_otp_created_at"])
            agent_name = (
                getattr(agent, "name", None)
                or getattr(agent, "full_name", None)
                or getattr(agent, "username", None)
                or "Agent"
            )

            # ✅ SEND EMAIL HERE
            send_otp_email(agent.email, otp, user_name=agent_name, purpose="password_reset")

            return Response({"message": "OTP sent to email"}, status=200)

        except AgentUserProfile.DoesNotExist:
            return Response({"error": "Agent not found"}, status=404)

class AgentResendForgotOTP(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):

        email = request.data.get("email")

        if not email:
            return Response(
                {"error": "Email is required"},
                status=400
            )

        try:
            agent = AgentUserProfile.objects.get(email=email)

            # ❗ IMPORTANT: This is FORGOT PASSWORD → allow verified users
            if not agent.is_active:
                return Response(
                    {"error": "Agent account is inactive"},
                    status=400
                )

            # ❌ If OTP never generated
            if not agent.reset_otp_created_at:
                return Response(
                    {"error": "OTP not generated yet. Please request forgot password first."},
                    status=400
                )

            # ⛔ RATE LIMIT (30 sec)
            if timezone.now() < agent.reset_otp_created_at + timedelta(seconds=30):
                return Response(
                    {"error": "Please wait before requesting OTP again"},
                    status=429
                )

            # ✅ GENERATE NEW OTP
            otp = str(random.randint(100000, 999999))

            agent.reset_otp = otp
            agent.reset_otp_created_at = timezone.now()
            agent.save(update_fields=["reset_otp", "reset_otp_created_at"])
            agent_name = (
                getattr(agent, "name", None)
                or getattr(agent, "full_name", None)
                or getattr(agent, "username", None)
                or "Agent"
            )

            # ✅ SEND EMAIL
            send_otp_email(agent.email, otp, user_name=agent_name, purpose="password_reset")

            return Response(
                {"message": "OTP resent successfully"},
                status=200
            )

        except AgentUserProfile.DoesNotExist:
            return Response(
                {"error": "Agent not found"},
                status=404
            )


class AgentVerifyForgotOTP(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        otp = request.data.get("otp")

        if not email or not otp:
            return Response({"error": "Email and OTP required"}, status=400)

        try:
            agent = AgentUserProfile.objects.get(email=email)
            if agent.reset_otp != otp:
                return Response({"error": "Invalid OTP"}, status=400)

            if agent.reset_otp_created_at < timezone.now() - timedelta(minutes=5):
                return Response({"error": "OTP expired"}, status=400)

            token = uuid.uuid4()
            agent.reset_token = token
            agent.reset_otp = None
            agent.reset_otp_created_at = None

            agent.save(update_fields=["reset_token", "reset_otp", "reset_otp_created_at"])

            return Response({
                "message": "OTP verified",
                "reset_token": str(token)
            })

        except AgentUserProfile.DoesNotExist:
            return Response({"error": "Agent not found"}, status=404)

class AgentChangePasswordAPI(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):

        # ✅ Get token
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return Response({"error": "Reset token missing"}, status=400)

        try:
            token = auth_header.split(" ")[1]
        except:
            return Response({"error": "Invalid token format"}, status=400)

        new_password = request.data.get("new_password")

        if not new_password:
            return Response(
                {"error": "new_password is required"},
                status=400
            )

        try:
            validate_password(new_password)  
        except Exception as e:
            return Response({"error": str(e)}, status=400)

        try:
            agent = AgentUserProfile.objects.get(reset_token=token)

            agent.set_password(new_password)
            agent.reset_token = None
            agent.save(update_fields=["password", "reset_token"])

            return Response(
                {"message": "Password changed successfully"},
                status=200
            )

        except AgentUserProfile.DoesNotExist:
            return Response(
                {"error": "Invalid or expired token"},
                status=400
            )



class AgentPendingRegisterAPIView(APIView):

    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]

    parser_classes = (
        MultiPartParser,
        FormParser,
        JSONParser,
    )

    def post(self, request):
        if (
            not request.user
            or not request.user.is_authenticated
        ):

            return Response(
                {
                    "status": False,
                    "message": "Authentication required."
                },
                status=status.HTTP_401_UNAUTHORIZED
            )

        # data = {}

        # for key in request.POST.keys():

        #     values = request.POST.getlist(key)

        #     if len(values) > 1:
        #         data[key] = values
        #     else:
        #         data[key] = values[0]

        # for key in request.FILES.keys():

        #     files = request.FILES.getlist(key)

        #     if len(files) > 1:
        #         data[key] = files
        #     else:
        #         data[key] = files[0]

        # operating_cities = data.get("operating_cities")

        # if operating_cities is None or operating_cities == "":
        #     return Response(
        #         {
        #             "status": False,
        #             "message": "Operating cities are required."
        #         },
        #         status=status.HTTP_400_BAD_REQUEST
        #     )

        # if isinstance(operating_cities, str):
        #     try:
        #         operating_cities = json.loads(operating_cities)
        #     except json.JSONDecodeError:
        #         return Response(
        #             {
        #                 "status": False,
        #                 "message": "Operating cities must be a valid list."
        #             },
        #             status=status.HTTP_400_BAD_REQUEST
        #         )

        # if not isinstance(operating_cities, list):
        #     return Response(
        #         {
        #             "status": False,
        #             "message": "Operating cities must be a list."
        #         },
        #         status=status.HTTP_400_BAD_REQUEST
        #     )

        # cleaned_cities = []
        # seen_cities = set()

        # for city_name in operating_cities:

        #     if not isinstance(city_name, str):
        #         return Response(
        #             {
        #                 "status": False,
        #                 "message": "Each operating city must be text."
        #             },
        #             status=status.HTTP_400_BAD_REQUEST
        #         )

        #     city_name = city_name.strip()

        #     if not city_name:
        #         continue

        #     city_key = city_name.casefold()

        #     if city_key not in seen_cities:
        #         cleaned_cities.append(city_name)
        #         seen_cities.add(city_key)

        # if not cleaned_cities:
        #     return Response(
        #         {
        #             "status": False,
        #             "message": "Select at least one operating city."
        #         },
        #         status=status.HTTP_400_BAD_REQUEST
        #     )

        # data["operating_cities"] = cleaned_cities

        data = {}

        if request.content_type == "application/json":

            data = request.data.copy()

        else:

            for key in request.POST.keys():

                values = request.POST.getlist(key)

                if len(values) > 1:
                    data[key] = values
                else:
                    data[key] = values[0]

            for key in request.FILES.keys():

                files = request.FILES.getlist(key)

                if len(files) > 1:
                    data[key] = files
                else:
                    data[key] = files[0]

        # =========================================
        # OPERATING CITIES VALIDATION
        # =========================================

        operating_cities = data.get("operating_cities")

        if operating_cities is None or operating_cities == "":

            return Response(
                {
                    "status": False,
                    "message": "Operating cities are required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if isinstance(operating_cities, str):

            try:
                operating_cities = json.loads(operating_cities)

            except json.JSONDecodeError:

                return Response(
                    {
                        "status": False,
                        "message": "Operating cities must be a valid list."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

        if not isinstance(operating_cities, list):

            return Response(
                {
                    "status": False,
                    "message": "Operating cities must be a list."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        cleaned_cities = []
        seen_cities = set()

        for city_name in operating_cities:

            if not isinstance(city_name, str):

                return Response(
                    {
                        "status": False,
                        "message": "Each operating city must be text."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            city_name = city_name.strip()

            if not city_name:
                continue

            city_key = city_name.casefold()

            if city_key not in seen_cities:

                cleaned_cities.append(city_name)
                seen_cities.add(city_key)

        if not cleaned_cities:

            return Response(
                {
                    "status": False,
                    "message": "Select at least one operating city."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        data["operating_cities"] = cleaned_cities

        data["email"] = str(
            data.get("email", "")
        ).strip().lower()

        data["agent_type"] = str(
            data.get("agent_type", "")
        ).strip().lower()


        data["email"] = str(
            data.get("email", "")
        ).strip().lower()

        data["agent_type"] = str(
            data.get("agent_type", "")
        ).strip().lower()

        data["full_name"] = str(
            data.get("full_name", "")
        ).strip()

        data["phone_number"] = str(
            data.get("phone_number", "")
        ).strip()

        data["city"] = str(
            data.get("city", "")
        ).strip()

        data["pin_code"] = str(
            data.get("pin_code", "")
        ).strip()

        data["address"] = str(
            data.get("address", "")
        ).strip()

        if "total_deals_served" in data:

            data["deals_closed"] = data.get(
                "total_deals_served"
            )

            data.pop(
                "total_deals_served",
                None
            )

        data.pop(
            "submitted_by",
            None
        )

        plan_id = data.get("plan_id")
        if isinstance(plan_id, list):
            plan_ids = [
                str(value).strip()
                for value in plan_id
                if str(value).strip()
            ]
            if len(plan_ids) > 1:

                return Response(
                    {
                        "status": False,
                        "message": (
                            "Only one plan ID is allowed."
                        ),
                        "plan_ids": plan_ids
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            if len(plan_ids) == 1:
                plan_id = plan_ids[0]
            else:
                plan_id = None

        elif plan_id:

            plan_id = str(
                plan_id
            ).strip()
        if plan_id:

            try:

                plan_id = str(
                    UUID(plan_id)
                )

            except (
                ValueError,
                TypeError,
                AttributeError
            ):

                return Response(
                    {
                        "status": False,
                        "message": (
                            "Invalid plan ID. "
                            "Plan ID must be a valid UUID."
                        ),
                        "plan_id": plan_id
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
        data.pop(
            "plan_id",
            None
        )

        data["basic_plan"] = None
        data["premium_plan"] = None
        data["elite_plan"] = None

        agent_type = data.get(
            "agent_type"
        )

        if agent_type == "basic":

            if not plan_id:

                return Response(
                    {
                        "status": False,
                        "message": "Basic plan is required."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            try:

                basic_plan = AgentPlan.objects.filter(
                    pk=plan_id
                ).first()

            except (
                ValueError,
                TypeError,
                DjangoValidationError
            ):

                return Response(
                    {
                        "status": False,
                        "message": "Invalid basic plan ID."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            if not basic_plan:

                return Response(
                    {
                        "status": False,
                        "message": "Invalid basic plan ID."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            data["basic_plan"] = basic_plan.pk
        elif agent_type == "premium":
            if not plan_id:

                return Response(
                    {
                        "status": False,
                        "message": "Premium plan is required."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            try:

                premium_plan = PremiumPlan.objects.filter(
                    pk=plan_id
                ).first()

            except (
                ValueError,
                TypeError,
                DjangoValidationError
            ):

                return Response(
                    {
                        "status": False,
                        "message": "Invalid premium plan ID."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            if not premium_plan:

                return Response(
                    {
                        "status": False,
                        "message": "Invalid premium plan ID."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            data["premium_plan"] = premium_plan.pk

        elif agent_type == "elite":
            if not plan_id:

                return Response(
                    {
                        "status": False,
                        "message": "Elite plan is required."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            try:

                elite_plan = ElitePlan.objects.filter(
                    pk=plan_id
                ).first()

            except (
                ValueError,
                TypeError,
                DjangoValidationError
            ):

                return Response(
                    {
                        "status": False,
                        "message": "Invalid elite plan ID."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            if not elite_plan:

                return Response(
                    {
                        "status": False,
                        "message": "Invalid elite plan ID."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            data["elite_plan"] = elite_plan.pk
        else:

            return Response(
                {
                    "status": False,
                    "message": "Invalid agent type."
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        serializer = PendingAgentRegistrationSerializer(
            data=data
        )
        if not serializer.is_valid():

            errors = serializer.errors

            first_message = (
                "Please correct the errors below."
            )

            for field_errors in errors.values():

                if field_errors:

                    first_message = str(
                        field_errors[0]
                    )

                    break

            return Response(
                {
                    "status": False,
                    "message": first_message,
                    "errors": errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:

            registration = serializer.save(
                submitted_by=request.user
            )

        except DjangoValidationError as exc:

            first_message = str(exc)

            if hasattr(
                exc,
                "message_dict"
            ):

                for field_errors in (
                    exc.message_dict.values()
                ):

                    if field_errors:

                        first_message = str(
                            field_errors[0]
                        )

                        break

            elif getattr(
                exc,
                "messages",
                None
            ):

                first_message = str(
                    exc.messages[0]
                )

            return Response(
                {
                    "status": False,
                    "message": first_message
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        except Exception as exc:

            return Response(
                {
                    "status": False,
                    "message": (
                        "Unable to submit registration."
                    ),
                    "error": str(exc)
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if registration.agent_type == "basic":

            final_plan_id = (
                str(registration.basic_plan_id)
                if registration.basic_plan_id
                else None
            )

        elif registration.agent_type == "premium":

            final_plan_id = (
                str(registration.premium_plan_id)
                if registration.premium_plan_id
                else None
            )

        elif registration.agent_type == "elite":

            final_plan_id = (
                str(registration.elite_plan_id)
                if registration.elite_plan_id
                else None
            )

        else:

            final_plan_id = None

        return Response(
            {
                "status": True,

                "message": (
                    "Registration submitted. "
                    "Waiting for admin approval."
                ),

                "registration_id": str(
                    registration.id
                ),

                "submitted_by": (
                    str(
                        registration.submitted_by.id
                    )
                    if registration.submitted_by
                    else None
                ),

                "agent_type": registration.agent_type,

                "plan_id": final_plan_id
            },
            status=status.HTTP_201_CREATED
        )


class AgentTokenRefreshAPIView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        # Get refresh token from body or cookie
        refresh_token = request.data.get("refresh") or request.COOKIES.get("refresh_token")
        if not refresh_token:
            return Response({"error": "Refresh token not provided"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Create RefreshToken instance
            refresh = RefreshToken(refresh_token)

            # New access token
            new_access_token = str(refresh.access_token)

            # Optional: rotate refresh token for security
            new_refresh_token = str(refresh)  # refresh token can remain the same or rotate

            response = Response({
                "access": new_access_token,
                "refresh": new_refresh_token
            })

            # Optional: update the cookie if using cookie-based refresh token
            response.set_cookie(
                key="refresh_token",
                value=new_refresh_token,
                httponly=True,
                secure=False,
                samesite="Lax"
            )

            return response

        except TokenError:
            return Response({"error": "Invalid or expired refresh token"}, status=status.HTTP_401_UNAUTHORIZED)



class PremiumFeatureAPIView(APIView):
    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.agent_type not in ["premium", "elite"]:
            return Response({
                "error": "Only Premium and Elite agents allowed"
            }, status=403)

        return Response({
            "message": "Welcome Premium/Elite Agent"
        })
class EliteFeatureAPIView(APIView):
    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.agent_type != "elite":
            return Response({
                "error": "Only Elite agents allowed"
            }, status=403)

        return Response({
            "message": "Welcome Elite Agent"
        })




class SubmitAgentReviewAPIView(APIView):

    permission_classes = []
    authentication_classes = []

    def get_user_from_token(self, request):

        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None, Response(
                {"error": "Authorization header missing"},
                status=401
            )

        try:

            token = auth_header.split(" ")[1]

            decoded = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=["HS256"]
            )

            user_id = decoded.get("user_id")

            if not user_id:
                return None, Response(
                    {"error": "Invalid token payload"},
                    status=401
                )

            user = UserCreate.objects.filter(
                id=user_id
            ).first()

            if not user:
                return None, Response(
                    {"error": "User not found"},
                    status=404
                )

            return user, None

        except jwt.ExpiredSignatureError:
            return None, Response(
                {"error": "Token expired"},
                status=401
            )

        except jwt.InvalidTokenError:
            return None, Response(
                {"error": "Invalid token"},
                status=401
            )

        except Exception as e:
            return None, Response(
                {"error": str(e)},
                status=400
            )

    def post(self, request, agent_id):

        user, error = self.get_user_from_token(request)

        if error:
            return error

        profile, created = UserProfile.objects.get_or_create(
            user=user,
            defaults={
                "full_name": user.name or "",
                "mobile": user.mobile or "",
                "auth_provider": "mobile",
            }
        )

        updated = False

        # full name sync
        if user.name and profile.full_name != user.name:
            profile.full_name = user.name
            updated = True

        if user.mobile and profile.mobile != user.mobile:
            profile.mobile = user.mobile
            updated = True

        if hasattr(profile, "image"):

            try:

                if profile.image:
                    pass

            except Exception:
                pass

        if updated:
            profile.save()

        try:

            try:

                agent = AgentUserProfile.objects.get(
                    id=uuid.UUID(agent_id)
                )

            except ValueError:

                agent = AgentUserProfile.objects.get(
                    agent_code=agent_id
                )

        except AgentUserProfile.DoesNotExist:

            return Response(
                {"error": "Agent not found"},
                status=404
            )

        if AgentReview.objects.filter(
            agent=agent,
            user=user
        ).exists():

            return Response(
                {
                    "message":
                    "You already reviewed this agent"
                },
                status=400
            )
        
        serializer = AgentReviewSerializer(
            data=request.data
        )

        if serializer.is_valid():

            serializer.save(
                agent=agent,
                user=user
            )

            return Response({
                "status": True,
                "message": "Review submitted successfully"
            }, status=201)

        return Response(
            serializer.errors,
            status=400
        )



class ToggleReviewLikeAPIView(APIView):
    permission_classes = []            # 🔥 disable DRF auth
    authentication_classes = []        # 🔥 avoid mismatch

    def get_user_from_token(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None, Response({"error": "Authorization header missing"}, status=401)

        try:
            token = auth_header.split(" ")[1]

            decoded = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=["HS256"]
            )

            user_id = decoded.get("user_id")

            if not user_id:
                return None, Response({"error": "Invalid token payload"}, status=401)

            user = UserCreate.objects.filter(id=user_id).first()

            if not user:
                return None, Response({"error": "User not found"}, status=404)

            return user, None

        except jwt.ExpiredSignatureError:
            return None, Response({"error": "Token expired"}, status=401)

        except jwt.InvalidTokenError:
            return None, Response({"error": "Invalid token"}, status=401)

        except Exception as e:
            return None, Response({"error": str(e)}, status=400)

    def post(self, request, review_id):

        # ✅ STEP 1: Get logged-in user
        user, error = self.get_user_from_token(request)
        if error:
            return error

        # ✅ STEP 2: Get Review (UUID supported)
        try:
            review = AgentReview.objects.get(id=review_id)
        except AgentReview.DoesNotExist:
            return Response({"error": "Review not found"}, status=404)

        # ✅ STEP 3: Ensure profile exists (optional but safe)
        UserProfile.objects.get_or_create(
            user=user,
            defaults={
                "full_name": user.name or "",
                "auth_provider": "mobile"
            }
        )

        # ✅ STEP 4: Toggle Like
        if review.likes.filter(id=user.id).exists():
            review.likes.remove(user)
            liked = False
        else:
            review.likes.add(user)
            liked = True

        return Response({
            "liked": liked,
            "total_likes": review.likes.count()
        })



class AgentListFrontendAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        agent_type = request.GET.get("type")  # all / Agent / PremiumAgent / EliteAgent

        agents = AgentUserProfile.objects.filter(is_active=True)

        # Mapping frontend → DB values
        type_mapping = {
            "Agent": "basic",
            "PremiumAgent": "premium",
            "EliteAgent": "elite"
        }

        if agent_type and agent_type != "all":
            mapped_type = type_mapping.get(agent_type)

            if mapped_type:
                agents = agents.filter(agent_type=mapped_type)
            else:
                return Response(
                    {"error": "Invalid agent type"},
                    status=400
                )

        # Elite → Premium → Basic
        agents = agents.annotate(
            agent_priority=Case(
                When(agent_type="elite", then=Value(1)),
                When(agent_type="premium", then=Value(2)),
                When(agent_type="basic", then=Value(3)),
                default=Value(4),
                output_field=IntegerField(),
            )
        ).order_by("agent_priority")

        serializer = AgentListFrontendSerializer(agents, many=True)

        return Response(serializer.data)

class AgentReviewListAPIView(APIView):

    authentication_classes = [UserJWTAuthentication]  # ✅ ADD THIS
    permission_classes = [AllowAny]  # keep public access

    def get(self, request, agent_id):

        try:
            try:
                agent = AgentUserProfile.objects.get(id=uuid.UUID(agent_id))
            except ValueError:
                agent = AgentUserProfile.objects.get(agent_code=agent_id)

        except AgentUserProfile.DoesNotExist:
            return Response({"error": "Agent not found"}, status=404)

        reviews = AgentReview.objects.filter(agent=agent).order_by("-created_at")

        serializer = AgentReviewSerializer(
            reviews,
            many=True,
            context={"request": request}
        )

        return Response(serializer.data)
    
class AgentListAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []   # ⭐ IMPORTANT FIX

    def get(self, request):
        agents = AgentUserProfile.objects.all()
        serializer = AgentSerializer(agents, many=True)
        return Response(serializer.data)

class AgentProfileAPIView(APIView):
    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]
    # parser_classes = (MultiPartParser, FormParser)
    parser_classes = (
        ImageCompressionMultiPartParser,
        FormParser,
    )

    def handle_exception(self, exc):
        if isinstance(exc, ParseError):
            return Response({
                "status": False,
                "errors": "Image can't be compressed. Please upload another image."
            }, status=400)

        return super().handle_exception(exc)


    # 🔹 Get Profile
    def get(self, request):
        serializer = AgentProfileSerializer(request.user)
        return Response({
            "status": True,
            "data": serializer.data
        })

    # 🔹 Update Profile
    def patch(self, request):
        serializer = AgentProfileSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                "status": True,
                "message": "Profile Updated Successfully",
                "data": serializer.data
            })
        return Response({
            "status": False,
            "errors": serializer.errors
        }, status=400)

    # 🔹 PUT same as PATCH
    def put(self, request):
        return self.patch(request)

class PublicAgentProfileAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request, agent_code):
        try:
            agent = AgentUserProfile.objects.get(agent_code=agent_code)

            serializer = AgentProfileSerializer(agent, context={'request': request})

            return Response({
                "status": True,
                "data": serializer.data
            })

        except AgentUserProfile.DoesNotExist:
            return Response({
                "status": False,
                "message": "Agent not found"
            }, status=404)



class AgentJWTAuthentication(JWTAuthentication):

    def get_user(self, validated_token):
        user_id = validated_token.get("user_id")   # ✅ CHANGE HERE

        if not user_id:
            raise AuthenticationFailed("Invalid token")

        try:
            user_uuid = uuid.UUID(user_id)
            return AgentUserProfile.objects.get(id=user_uuid)
        except Exception:
            raise AuthenticationFailed("Agent not found")
        

from collections import defaultdict


class PlanListAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    # ================= HELPERS =================

    def get_premium_key(self, validity):
        return {
            90: "starter",
            180: "growth",
            365: "pro"
        }.get(validity)

    def get_elite_key(self, days):
        return {
            90: "silver",
            180: "gold",
            365: "platinum"
        }.get(days)

    def format_duration(self, days):
        return {
            90: "3 Months",
            180: "6 Months",
            365: "12 Months"
        }.get(days, f"{days} Days")

    # ================= FEATURE BUILDERS =================

    def build_premium_features(self, plan):
        return [
            f"{plan.total_listing} Property Listings",
            f"{plan.residential_limit} Residential Listings",
            f"{plan.commercial_limit} Commercial Listings",
            f"Edit: {plan.edit}",
            f"Enquiries: {plan.enquiries.strip()}",
            f"{plan.priority_search}",
            f"{plan.meta_ads.strip()}",
            f"{plan.bulk_whatsapp}",
            f"{plan.poster} Posters",
            f"{plan.social_media.strip()}",
            f"Lead Follow: {plan.lead_follow}",
            f"{plan.lead_management.strip()}",
            f"{plan.validity} Days Validity"
        ]

    def build_elite_features(self, plan):
        return [
            f"{plan.total_property_listings} Property Listings",
            f"{plan.featured_listings_limit} featured Listings",
            f"{plan.priority_search.strip()}",
            f"{plan.meta_ads_promotion.strip()}",
            f"{plan.bulk_whatsapp_messages}",
            f"{plan.poster_creation}",
            f"{plan.social_media_marketing.strip()}",
            f"{plan.lead_followup_support}",
            f"{plan.lead_management.strip()}",
            f"{plan.plan_validity_days} Days Validity"
        ]

    def build_ad_features(self, ad):
        return [
            f"{ad.ads_per_day} Ad(s) per day",
            f"Display Duration: {ad.display_seconds} seconds",
            f"Format: {ad.ad_format.capitalize()}",
            f"Package Type: {ad.package_type.capitalize()}",
            f"Price per day: ₹{ad.price_per_day}"
        ]

    def build_reel_features(self, reel):
        return [
            f"Format: {reel.reel_format}",
            f"Duration: {reel.duration}",
            f"{reel.description}",
            f"Price per day: ₹{reel.price_per_day}"
        ]

    # ================= GET =================

    def get(self, request):

        agent = request.user

        premium_plans_qs = PremiumPlan.objects.all()
        elite_plans_qs = ElitePlan.objects.all()

        ad_packages = AdvertisementPackage.objects.all()
        reel_packages = ReelPackage.objects.all()

        active_subscriptions = list(

            Subscription.objects.filter(
                agent=agent,
                is_active=True
            )

        )

        # =================================================
        # SORT BY PLAN PRICE (HIGHER PRICE = HIGHER PRIORITY)
        # =================================================

        def get_subscription_price(subscription):

            if subscription.plan_type == "premium":

                plan = PremiumPlan.objects.filter(
                    name=subscription.plan_name
                ).first()

                if plan:
                    return plan.price

            elif subscription.plan_type == "elite":

                plan = ElitePlan.objects.filter(
                    name=subscription.plan_name
                ).first()

                if plan:
                    return plan.price

            return 0
        active_subscriptions.sort(
            key=get_subscription_price,
            reverse=True
        )
        
        current_plan = None

        if active_subscriptions:

            highest_subscription = active_subscriptions[0]

            if highest_subscription.plan_type == "premium":

                plan = PremiumPlan.objects.filter(
                    name=highest_subscription.plan_name
                ).first()

                if plan:

                    current_plan = {
                        "plan_id": str(plan.id),
                        "plan_type": "premium",
                        "plan_key": self.get_premium_key(plan.validity),
                        "name": plan.name,
                        "start_date": highest_subscription.start_date,
                        "expiry_date": highest_subscription.end_date,
                        "is_active": highest_subscription.is_active
                    }

            elif highest_subscription.plan_type == "elite":

                plan = ElitePlan.objects.filter(
                    name=highest_subscription.plan_name
                ).first()

                if plan:

                    current_plan = {
                        "plan_id": str(plan.id),
                        "plan_type": "elite",
                        "plan_key": self.get_elite_key(
                            plan.plan_validity_days
                        ),
                        "name": plan.name,
                        "start_date": highest_subscription.start_date,
                        "expiry_date": highest_subscription.end_date,
                        "is_active": highest_subscription.is_active
                    }

        # ================= PREMIUM =================

        premium_plans = []

        for plan in premium_plans_qs:

            premium_plans.append({

                # ✅ CHANGED id -> plan_id
                "plan_id": str(plan.id),

                # ✅ ADDED PLAN TYPE
                "plan_type": "premium",

                "plan_key": self.get_premium_key(
                    plan.validity
                ),

                "label": plan.name,

                "duration": self.format_duration(
                    plan.validity
                ),

                "price": plan.price,

                "savings": self.format_duration(
                    plan.validity
                ),

                "features": self.build_premium_features(
                    plan
                )
            })

        # ================= ELITE =================

        elite_plans = []

        for plan in elite_plans_qs:

            elite_plans.append({

                # ✅ CHANGED id -> plan_id
                "plan_id": str(plan.id),

                # ✅ ADDED PLAN TYPE
                "plan_type": "elite",

                "plan_key": self.get_elite_key(
                    plan.plan_validity_days
                ),

                "label": plan.name,

                "duration": self.format_duration(
                    plan.plan_validity_days
                ),

                "price": plan.price,

                "savings": self.format_duration(
                    plan.plan_validity_days
                ),

                "features": self.build_elite_features(
                    plan
                )
            })

        # ================= GROUPED ADS =================

        ads_grouped = defaultdict(lambda: {
            "id": None,
            "name": "",
            "plans": []
        })

        for ad in ad_packages:

            group = ads_grouped[ad.name]

            group["id"] = group["id"] or str(ad.id)
            group["name"] = ad.name

            group["plans"].append({

                "plan_id": str(ad.id),

                "type": ad.package_type.lower(),

                "plan_type": ad.ad_format,

                "price_per_day": ad.price_per_day,

                "features": self.build_ad_features(ad)
            })

        formatted_ads = list(
            ads_grouped.values()
        )

        # ================= GROUPED REELS =================

        reels_grouped = defaultdict(lambda: {
            "id": None,
            "name": "",
            "plans": []
        })

        for reel in reel_packages:

            group = reels_grouped[reel.name]

            group["id"] = group["id"] or str(reel.id)
            group["name"] = reel.name

            group["plans"].append({

                "plan_id": str(reel.id),

                "type": reel.reel_type.lower(),

                "plan_type": reel.reel_type,

                "price_per_day": reel.price_per_day,

                "features": self.build_reel_features(
                    reel
                )
            })

        formatted_reels = list(
            reels_grouped.values()
        )
        
        # ================= ACTIVE SUBSCRIPTIONS =================

        # active_subscriptions = Subscription.objects.filter(
        #     agent=agent,
        #     is_active=True
        # ).order_by("start_date")

        upgrade_subscription = None
        subscriptions_data = []

        for subscription in active_subscriptions:

            subscriptions_data.append({

                "subscription_id": str(subscription.id),

                "plan_name": subscription.plan_name,

                "property_limit": subscription.property_limit,

                "used_listings": subscription.used_listings,

                "remaining_listings": (
                    subscription.property_limit -
                    subscription.used_listings
                ),

                "start_date": subscription.start_date,

                "end_date": subscription.end_date,

                "is_active": subscription.is_active

            })

        current_subscription = (
            subscriptions_data[0]
            if len(subscriptions_data) >= 1
            else None
        )

        upgrade_subscription = (
            subscriptions_data[1]
            if len(subscriptions_data) >= 2
            else None
        )

        is_upgrade_plan = (
            upgrade_subscription is not None
        )
        # ================= PLAN RESPONSE =================

        plans_response = []

        if getattr(agent, "elite_plan", None):

            plans_response.append({
                "id": "elite",
                "name": "Elite Agent",
                "plans": elite_plans
            })

        elif getattr(agent, "plan", None):

            plans_response.append({
                "id": "premium",
                "name": "Premium Agent",
                "plans": premium_plans
            })

        else:

            plans_response = [
                {
                    "id": "premium",
                    "name": "Premium Agent",
                    "plans": premium_plans
                },
                {
                    "id": "elite",
                    "name": "Elite Agent",
                    "plans": elite_plans
                }
            ]

        return Response({

            "is_upgrade_plan": (
                upgrade_subscription is not None
            ),

            "current_plan": current_plan,

            "current_active_subscriptions": {
                "current_plan": current_subscription,
                "upgrade_plan": upgrade_subscription
            },

            "plans": plans_response,

            "advertisement_packages": formatted_ads,

            "reel_packages": formatted_reels

        })      


class AgentUpgradePlanAPIView(APIView):
    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        agent = request.user

        plan_type = request.data.get("plan_type")   # premium / elite
        plan_key = request.data.get("plan_key")     # starter / growth / pro / silver etc

        if not plan_type or not plan_key:
            return Response({
                "status": False,
                "message": "plan_type and plan_key are required"
            }, status=400)

        # ================= PREMIUM =================
        if plan_type == "premium":

            plan_map = {
                "starter": 90,
                "growth": 180,
                "pro": 365
            }

            validity = plan_map.get(plan_key)

            if not validity:
                return Response({"status": False, "message": "Invalid premium plan"}, status=400)

            try:
                plan = PremiumPlan.objects.get(validity=validity)
            except PremiumPlan.DoesNotExist:
                return Response({"status": False, "message": "Plan not found"}, status=404)

            agent.activate_premium_plan(plan)

            # 🔔 Notification
            create_notification(
                agent,
                "Plan Upgraded",
                f"You have successfully upgraded to {plan.name}",
                "system"
            )

        # ================= ELITE =================
        elif plan_type == "elite":

            plan_map = {
                "silver": 90,
                "gold": 180,
                "platinum": 365
            }

            days = plan_map.get(plan_key)

            if not days:
                return Response({"status": False, "message": "Invalid elite plan"}, status=400)

            try:
                plan = ElitePlan.objects.get(plan_validity_days=days)
            except ElitePlan.DoesNotExist:
                return Response({"status": False, "message": "Plan not found"}, status=404)

            agent.activate_elite_plan(plan)

            # 🔔 Notification
            create_notification(
                agent,
                "Plan Upgraded",
                f"You have successfully upgraded to {plan.name}",
                "system"
            )

        else:
            return Response({
                "status": False,
                "message": "Invalid plan type"
            }, status=400)

        # ================= RESPONSE =================
        return Response({
            "status": True,
            "message": "Plan upgraded successfully",
            "plan_type": plan_type,
            "plan_name": plan.name,
            "expiry_date": agent.plan_expiry_date
        })






class AgentUsageSummaryAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        agent = request.user

        properties = agent.properties.all()

        total_used = properties.count()

        total_limit, residential_limit, commercial_limit = agent.get_plan_limits()

        residential_used = properties.filter(category__name__iexact="residential").count()
        commercial_used = properties.filter(category__name__iexact="commercial").count()

        return Response({
            "total": {
                "used": total_used,
                "limit": total_limit,
                "remaining": max(total_limit - total_used, 0)
            },
            "residential": {
                "used": residential_used,
                "limit": residential_limit,
                "remaining": max(residential_limit - residential_used, 0)
            },
            "commercial": {
                "used": commercial_used,
                "limit": commercial_limit,
                "remaining": max(commercial_limit - commercial_used, 0)
            }
        })


def check_plan_expiry_notifications():
    agents = AgentUserProfile.objects.all()

    for agent in agents:
        if not agent.plan_expiry_date:
            continue

        days_left = (agent.plan_expiry_date - timezone.now()).days

        # 🔔 Expiring soon (3 days before)
        if 0 < days_left <= 3:
            if not Notification.objects.filter(
                agent=agent,
                type="expiry",
                title="Plan Expiring Soon"
            ).exists():

                Notification.objects.create(
                    agent=agent,
                    title="Plan Expiring Soon",
                    message=f"Your plan will expire in {days_left} day(s)",
                    type="expiry"
                )

        # 🔔 Expired
        if days_left < 0:
            if not Notification.objects.filter(
                agent=agent,
                type="expiry",
                title="Plan Expired"
            ).exists():

                Notification.objects.create(
                    agent=agent,
                    title="Plan Expired",
                    message="Your plan has expired. Please renew.",
                    type="expiry"
                )

class AgentNotificationListAPI(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [AgentJWTAuthentication]

    def get(self, request):

        # 🔥 CHECK PLAN NOTIFICATIONS
        check_plan_notifications(request.user)

        notifications = Notification.objects.filter(
            agent_id=request.user.id
        ).order_by('-created_at')

        data = [
            {
                "id": n.id,
                "title": n.title,
                "message": n.message,
                "type": n.type,
                "is_read": n.is_read,
                "created_at": n.created_at
            }
            for n in notifications
        ]

        return Response(data)

# ================= MARK AS READ =================
class MarkNotificationReadAPI(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [AgentJWTAuthentication]

    def post(self, request, id):
        try:
            notification = Notification.objects.get(
                id=id,
                agent_id=request.user.id   # ✅ FIXED
            )

            notification.is_read = True
            notification.save()

            return Response({"message": "Marked as read"}, status=200)

        except Notification.DoesNotExist:
            return Response({"error": "Notification not found"}, status=404)


# ================= UNREAD COUNT =================
class UnreadNotificationCountAPI(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [AgentJWTAuthentication]

    def get(self, request):
        count = Notification.objects.filter(
            agent_id=request.user.id,   # ✅ FIXED
            is_read=False
        ).count()

        return Response({"unread_count": count})



class AgentPlanCombinedAPIView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        from developer.models import PremiumPlan, ElitePlan,AgentPlan
        # from .models import AgentPlan   # ✅ import your basic plan

        # ✅ Add BASIC agent type
        agent_types = [
            {"id": 1, "name": "elite agent"},
            {"id": 2, "name": "premium agent"},
            {"id": 3, "name": "basic agent"},   # ✅ NEW
        ]

        plans = []

        # ✅ Elite plans → agent_type = 1
        for plan in ElitePlan.objects.all():
            plans.append({
                "id": plan.id,
                "name": plan.name,
                "agent_type": 1
            })

        # ✅ Premium plans → agent_type = 2
        for plan in PremiumPlan.objects.all():
            plans.append({
                "id": plan.id,
                "name": plan.name,
                "agent_type": 2
            })

        # ✅ Basic plans → agent_type = 3
        for plan in AgentPlan.objects.all():
            plans.append({
                "id": plan.id,
                "name": plan.name,
                "agent_type": 3
            })

        return Response({
            "agent_types": agent_types,
            "plans": plans
        })


class AgentPlanListAPIView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        plans = AgentPlan.objects.all()
        serializer = AgentPlanSerializer(plans, many=True)
        return Response(serializer.data)
    
class PremiumPlanListAPIView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        plans = PremiumPlan.objects.all()
        serializer = PremiumPlanSerializer(plans, many=True)
        return Response(serializer.data)
    
class ElitePlanListAPIView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        plans = ElitePlan.objects.all()
        serializer = ElitePlanSerializer(plans, many=True)
        return Response(serializer.data)

class AgentPlansAPIView(APIView):

    def get(self, request):

        plan_type = request.GET.get("plan_type")
        plan_key = request.GET.get("plan_key")

        response_data = []

        # =====================================================
        # BASIC PLANS
        # =====================================================

        if not plan_type or plan_type.lower() == "basic":

            basic_queryset = AgentPlan.objects.all()

            if plan_key:
                basic_queryset = basic_queryset.filter(
                    name__iexact=plan_key
                )

            basic_serializer = AgentPlanSerializer(
                basic_queryset,
                many=True
            )

            basic_plans = []

            for item in basic_serializer.data:

                basic_plans.append({
                    "plan_id": item["id"],
                    "plan_type": item["plan_type"],
                    "plan_key": item["name"].lower().replace(" ", "_"),
                    "label": item["name"],
                    "duration": f'{item["validity"]} Days',
                    "price": item["price"],
                    "savings": f'{item["validity"]} Days',
                    "features": [
                        f'Agent Badge: {item["agent_badge"]}',
                        f'Priority Search: {item["priority_search"]}',
                        f'Meta Ads: {item["meta_ads"]}',
                        f'Bulk Whatsapp: {item["bulk_whatsapp"]}',
                        f'Poster: {item["poster"]}',
                        f'Social Media: {item["social_media"]}',
                        f'{item["validity"]} Days Validity'
                    ]
                })

            response_data.append({
                "id": "basic",
                "name": "Basic Agent",
                "plans": basic_plans
            })

        # =====================================================
        # PREMIUM PLANS
        # =====================================================

        if not plan_type or plan_type.lower() == "premium":

            premium_queryset = PremiumPlan.objects.all()

            if plan_key:
                premium_queryset = premium_queryset.filter(
                    name__iexact=plan_key
                )

            premium_serializer = PremiumPlanSerializer(
                premium_queryset,
                many=True
            )

            premium_plans = []

            for item in premium_serializer.data:

                premium_plans.append({
                    "plan_id": item["id"],
                    "plan_type": item["plan_type"],
                    "plan_key": item["name"].lower(),
                    "label": item["name"],
                    "duration": f'{item["validity"]} Days',
                    "price": item["price"],
                    "savings": f'{item["validity"]} Days',
                    "features": [
                        f'{item["total_listing"]} Property Listings',
                        f'{item["residential_limit"]} Residential Listings',
                        f'{item["commercial_limit"]} Commercial Listings',
                        f'Edit: {item["edit"]}',
                        f'Enquiries: {item["enquiries"]}',
                        f'{item["priority_search"]}',
                        f'{item["meta_ads"]}',
                        f'{item["bulk_whatsapp"]}',
                        f'{item["poster"]}',
                        f'{item["social_media"]}',
                        f'Lead Follow: {item["lead_follow"]}',
                        f'{item["lead_management"]}',
                        f'{item["validity"]} Days Validity'
                    ]
                })

            response_data.append({
                "id": "premium",
                "name": "Premium Agent",
                "plans": premium_plans
            })

        # =====================================================
        # ELITE PLANS
        # =====================================================

        if not plan_type or plan_type.lower() == "elite":

            elite_queryset = ElitePlan.objects.all()

            if plan_key:
                elite_queryset = elite_queryset.filter(
                    name__iexact=plan_key
                )

            elite_serializer = ElitePlanSerializer(
                elite_queryset,
                many=True
            )

            elite_plans = []

            for item in elite_serializer.data:

                elite_plans.append({
                    "plan_id": item["id"],
                    "plan_type": item["plan_type"],
                    "plan_key": item["name"].lower(),
                    "label": item["name"],
                    "duration": f'{item["plan_validity_days"]} Days',
                    "price": item["price"],
                    "savings": f'{item["plan_validity_days"]} Days',
                    "features": [
                        f'{item["total_property_listings"]} Property Listings',
                        f'{item["featured_listings_limit"]} featured Listings',
                        f'{item["priority_search"]}',
                        f'{item["meta_ads_promotion"]}',
                        f'{item["bulk_whatsapp_messages"]}',
                        f'{item["poster_creation"]}',
                        f'{item["social_media_marketing"]}',
                        f'{item["lead_followup_support"]}',
                        f'{item["lead_management"]}',
                        f'{item["plan_validity_days"]} Days Validity'
                    ]
                })

            response_data.append({
                "id": "elite",
                "name": "Elite Agent",
                "plans": elite_plans
            })

        return Response({
            "status": True,
            "message": "Plans fetched successfully",
            "plans": response_data
        }, status=status.HTTP_200_OK)



class AllPlansAPIView(APIView):

    authentication_classes = []   # ✅ IMPORTANT FIX
    permission_classes = [AllowAny]

    def get(self, request):

        try:

            user = None
            agent = None

            # =====================================================
            # SAFE TOKEN PARSE (NO AUTH CLASS USED)
            # =====================================================

            auth_header = request.headers.get("Authorization")

            if auth_header:

                try:
                    token = auth_header.split(" ")[1]

                    decoded = jwt.decode(
                        token,
                        settings.SECRET_KEY,
                        algorithms=["HS256"]
                    )

                    user_id = decoded.get("user_id")
                    username = decoded.get("username")

                    # ================= USER =================
                    if user_id:
                        user = UserProfile.objects.filter(user_id=user_id).first()

                    # ================= AGENT =================
                    if not user and username:
                        agent = AgentUserProfile.objects.filter(username=username).first()

                except Exception:
                    user = None
                    agent = None

            normal = AgentPlan.objects.all()
            premium = PremiumPlan.objects.all()
            elite = ElitePlan.objects.all()
            userplans = Userplan.objects.all()

            if not user and not agent:
                return Response({
                    "user_plans": UserplanSerializer(userplans, many=True).data,
                    "normal_plans": AgentPlanSerializer(normal, many=True).data,
                    "premium_plans": PremiumPlanSerializer(premium, many=True).data,
                    "elite_plans": ElitePlanSerializer(elite, many=True).data,
                })

            if agent:
                return Response({
                    "user_plans": UserplanSerializer(userplans, many=True).data,
                    "normal_plans": AgentPlanSerializer(normal, many=True).data,
                    "premium_plans": PremiumPlanSerializer(premium, many=True).data,
                    "elite_plans": ElitePlanSerializer(elite, many=True).data,
                })


            # property_count = Property.objects.filter(user=user.user).count()
            property_count = user.total_property_used or 0
            active_subscriptions = UserPlanSubscription.objects.filter(
                user=user.user,
                is_active=True
            ).order_by("purchased_at")

            is_upgrade_plan = active_subscriptions.count() > 1

            upgrade_plan = None

            if is_upgrade_plan:

                upgrade_subscription = active_subscriptions.last()

                upgrade_plan = {
                    # "subscription_id": str(upgrade_subscription.id),
                    "plan_name": upgrade_subscription.plan.name,
                    "start_date": upgrade_subscription.purchased_at,
                    "expiry_date": upgrade_subscription.expiry_date,
                    "is_active": upgrade_subscription.is_active
                }

            return Response({
                "property_count": property_count,
                "is_upgrade_plan": is_upgrade_plan,
                "user_plans": UserplanSerializer(userplans, many=True).data,
                "normal_plans": AgentPlanSerializer(normal, many=True).data,
                "premium_plans": PremiumPlanSerializer(premium, many=True).data,
                "elite_plans": ElitePlanSerializer(elite, many=True).data,
            })

        except Exception as e:
            return Response({
                "status": False,
                "message": str(e)
            }, status=500)


class AgentContactCreateAPIView(APIView):
    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def handle_exception(self, exc):
        if isinstance(exc, NotAuthenticated):
            return Response(
                {"error": "Please login to contact agent"},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return super().handle_exception(exc)

    def post(self, request, agent_id):
        try:
            agent = AgentUserProfile.objects.get(id=agent_id)
        except AgentUserProfile.DoesNotExist:
            return Response({"error": "Agent not found"}, status=404)

        serializer = AgentContactSerializer(data=request.data)

        if serializer.is_valid():
            user = request.user

            # ✅ take from request OR fallback
            email = request.data.get("email") or getattr(user, "email", "")
            first_name = request.data.get("first_name") or getattr(user, "name", "Guest")
            last_name = request.data.get("last_name")  # optional

            serializer.save(
                agent=agent,
                user=user,
                email=email,
                first_name=first_name,
                last_name=last_name  # can be None or ""
            )

            return Response({
                "status": True,
                "message": "Message sent successfully"
            })

        return Response(serializer.errors, status=400)


class AgentContactListAPIView(APIView):
    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # ✅ request.user is AgentUserProfile here
        agent = request.user  

        contacts = AgentContact.objects.filter(agent=agent).order_by('-created_at')
        serializer = AgentContactSerializer(contacts, many=True)

        return Response(serializer.data)


class AgentContactDeleteAPIView(APIView):
    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def delete(self, request, id):
        try:
            contact = AgentContact.objects.get(id=id, agent=request.user)
        except AgentContact.DoesNotExist:
            return Response({
                "status": False,
                "message": "Contact message not found"
            }, status=404)

        contact.delete()

        return Response({
            "status": True,
            "message": "Contact message deleted successfully"
        })

        
class   ChangePasswordAPIView(APIView):
    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)

        if serializer.is_valid():
            agent = request.user
            current_password = serializer.validated_data['current_password']
            new_password = serializer.validated_data['new_password']

            # Check current password
            if not agent.check_password(current_password):
                return Response({
                    "error": "Current password is incorrect"
                }, status=status.HTTP_400_BAD_REQUEST)

            # Set new password
            agent.set_password(new_password)
            agent.save()

            return Response({
                "message": "Password updated successfully"
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




class AmenitiesAPIView(View):
    def get(self, request):
        try:
            subcategory_id = request.GET.get("subcategory_id")
            amenities = Amenities.objects.all()
            if subcategory_id:
                amenities = amenities.filter(subcategory_id=subcategory_id)
            amenities = amenities.order_by("name")

            data = [
                {"id": a.id, "name": a.name, "icon": a.icon.url if a.icon else None}
                for a in amenities
            ]

            return JsonResponse({"status": True, "message": "Amenities fetched successfully", "data": data})
        except Exception as e:
            return JsonResponse({"status": False, "message": str(e), "data": []})


class CategoryListAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        categories = Category.objects.all().order_by("name")
        data = [{"id": c.id, "name": c.name, "icon": c.icon.url if c.icon else None} for c in categories]
        return Response({"status": True, "data": data})


class SubcategoryListAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        category_id = request.GET.get("category_id")
        subcategories = Subcategory.objects.all()
        if category_id:
            subcategories = subcategories.filter(category_id=category_id)
        data = [
            {"id": s.id, "name": s.name, "image": s.image.url if s.image else None, "category_id": s.category_id}
            for s in subcategories
        ]
        return Response({"status": True, "data": data})

class SubcategoryFieldListAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        subcategory_id = request.GET.get("subcategory_id")

        if not subcategory_id:
            return Response({
                "status": False,
                "message": "subcategory_id is required"
            })

        fields = SubcategoryField.objects.filter(
            subcategory_id=subcategory_id
        ).prefetch_related("options") 

        data = []

        for f in fields:
            opts = f.options.all()
            if f.field_type in ["select", "countable"]:
                options = [opt.name for opt in opts]

            elif f.field_type == "multi_select":
                options = [
                    {
                        "name": opt.name,
                        "icon": opt.icon.url if opt.icon else None
                    }
                    for opt in opts
                ]
            else:
                options = []

            field_dict = {
                "id": f.id,
                "field_name": f.field_name,
                "field_type": f.field_type,
                "required": f.required,
                "icon": f.icon.url if f.icon else None
            }

            if options:
                field_dict["options"] = options

            data.append(field_dict)

        return Response({
            "status": True,
            "data": data
        })
    

class PurposeListAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        purposes = Purpose.objects.all().order_by("name")
        data = [{"id": p.id, "name": p.name} for p in purposes]
        return Response({"status": True, "data": data})


class PropertyMetaAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        try:
            category_id = request.GET.get("category_id")

            # ================== CATEGORIES ==================
            categories = Category.objects.all().order_by("name")
            category_data = [
                {
                    "id": c.id,
                    "name": c.name,
                    "icon": c.icon.url if c.icon else None
                }
                for c in categories
            ]

            # ================== SUBCATEGORIES ==================
            subcategories = Subcategory.objects.all().order_by("name")

            if category_id:
                subcategories = subcategories.filter(category_id=category_id)

            # ✅ Prefetch fields + options
            subcategories = subcategories.prefetch_related(
                "subcategoryfield_set__options"
            )

            subcategory_data = []

            for s in subcategories:
                field_list = []

                for f in s.subcategoryfield_set.all():
                    opts = f.options.all()

                    # ✅ Build options properly
                    if f.field_type in ["select", "countable"]:
                        options = [opt.name for opt in opts]

                    elif f.field_type == "multi_select":
                        options = [
                            {
                                "name": opt.name,
                                "icon": opt.icon.url if opt.icon else None
                            }
                            for opt in opts
                        ]
                    else:
                        options = []

                    # ✅ FULL field data (FIXED)
                    field_dict = {
                        "id": f.id,
                        "field_name": f.field_name,
                        "field_type": f.field_type,
                        "required": f.required,
                        "icon": f.icon.url if f.icon else None
                    }

                    # ✅ Add options only if present
                    if options:
                        field_dict["options"] = options

                    field_list.append(field_dict)

                subcategory_data.append({
                    "id": s.id,
                    "name": s.name,
                    "category_id": s.category_id,
                    "fields": field_list
                })

            # ================== PURPOSES ==================
            purposes = Purpose.objects.all().order_by("name")
            purpose_data = [{"id": p.id, "name": p.name} for p in purposes]

            # ================== AMENITIES ==================
            amenities = Amenities.objects.all().order_by("name")
            amenities_data = [
                {
                    "id": a.id,
                    "name": a.name,
                    "icon": a.icon.url if a.icon else None
                }
                for a in amenities
            ]

            return Response({
                "status": True,
                # "message": "Property meta fetched successfully",
                "data": {
                    "categories": category_data,
                    "subcategories": subcategory_data,
                    "purposes": purpose_data,
                    "amenities": amenities_data
                }
            })

        except Exception as e:
            return Response({
                "status": False,
                "message": str(e),
                "data": {}
            })

class AgentPropertyListAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        properties = AgentProperty.objects.filter(
            agent=user,
            deleted=False
            # ,secret=False
        ).annotate(
            visited_count=Count(
                "property_marks",
                filter=Q(
                    property_marks__agent=user,
                    property_marks__is_visited=True
                )
            )
        ).select_related(
            "category",
            "subcategory",
            "purpose"
        ).prefetch_related(
            "amenities",
            "images",
            "selling_points",
            "landmarks",
            "field_values"
        ).order_by('-created_at')

        serializer = AgentPropertySerializer(
            properties,
            many=True,
            context={'request': request}
        )
        total_properties = properties.count()

        active_subscriptions = Subscription.objects.filter(
            agent=user,
            is_active=True
        )

        total_limit = sum(
            sub.property_limit
            for sub in active_subscriptions
        )

        total_used = sum(
            sub.used_listings
            for sub in active_subscriptions
        )

        remaining_listings = max(
            total_limit - total_used,
            0
        )

        subscription_details = []

        for subscription in active_subscriptions:

            subscription_details.append({

                "subscription_id": str(
                    subscription.id
                ),

                "plan_name":
                    subscription.plan_name,

                "property_limit":
                    subscription.property_limit,

                "used_listings":
                    subscription.used_listings,

                "remaining_listings":
                    max(
                        subscription.property_limit -
                        subscription.used_listings,
                        0
                    ),

                "start_date":
                    subscription.start_date,

                "end_date":
                    subscription.end_date,

                "is_active":
                    subscription.is_active
            })
        total_edit_limit = 0

        for sub in active_subscriptions:

            edit_value = None

            if sub.plan_type == "premium":

                premium = PremiumPlan.objects.filter(
                    name=sub.plan_name
                ).first()

                if premium:
                    edit_value = premium.edit

            elif sub.plan_type == "elite":

                elite = ElitePlan.objects.filter(
                    name=sub.plan_name
                ).first()

                if elite:
                    edit_value = elite.edit

            if not edit_value:
                continue

            match = re.search(r"\d+", str(edit_value))

            if match:
                total_edit_limit += int(match.group())

        total_used_edits = sum(
            s.edit_used for s in active_subscriptions
        )

        remaining_edits = max(total_edit_limit - total_used_edits, 0)


        return Response({
            "status": True,

            "remaining_property": remaining_listings,
            "remaining_edit_count": remaining_edits,

            # "total_limit": total_limit,

            # "used_properties": total_properties,

            "data": serializer.data
        })


class AgentPropertyLimitAPIView(APIView):
    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        agent = request.user
        total_limit, residential_limit, commercial_limit = agent.get_plan_limits()

        total_used = AgentProperty.objects.filter(agent_id=agent.id).count()
        residential_used = AgentProperty.objects.filter(agent_id=agent.id, category__name__iexact="Residential").count()
        commercial_used = AgentProperty.objects.filter(agent_id=agent.id, category__name__iexact="Commercial").count()

        data = {
            "agent_name": agent.username,
            "agent_type": agent.agent_type,
            "plan_active": agent.is_plan_active(),
            "plan_expiry_date": agent.plan_expiry_date,
            "total_limit": total_limit,
            "total_used": total_used,
            "total_remaining": max(total_limit - total_used, 0),
        }

        if agent.plan:
            data.update({
                "residential_limit": residential_limit,
                "residential_used": residential_used,
                "residential_remaining": max(residential_limit - residential_used, 0),
                "commercial_limit": commercial_limit,
                "commercial_used": commercial_used,
                "commercial_remaining": max(commercial_limit - commercial_used, 0),
            })

        return Response(data)




# class AgentPropertyAPIView(APIView):
#     authentication_classes = [AgentJWTAuthentication]
#     permission_classes = [IsAuthenticated]
#     # parser_classes = [MultiPartParser, FormParser]
#     parser_classes = [
#         ImageCompressionMultiPartParser,
#         FormParser,
#     ]

#     def parse_list_field(self, request, field_name):

#         raw_values = request.data.getlist(field_name)

#         if not raw_values:

#             value = request.data.get(field_name)

#             if value:
#                 raw_values = [value]

#         parsed = []

#         for v in raw_values:

#             if not v:
#                 continue

#             if isinstance(v, str):

#                 try:
#                     decoded = json.loads(v)
#                 except Exception:
#                     continue

#             else:
#                 decoded = v

#             if isinstance(decoded, list):

#                 parsed.extend(decoded)

#             elif isinstance(decoded, dict):

#                 parsed.append(decoded)

#         return parsed

    
#     def handle_exception(self, exc):
#         if isinstance(exc, ParseError):
#             return Response({
#                 "status": False,
#                 "message": "Image can't be compressed. Please upload another image."
#             }, status=400)

#         return super().handle_exception(exc)


#     def get_category_type(self, category_name):

#         category_name = category_name.lower().strip()

#         if any(
#             keyword in category_name
#             for keyword in [
#                 "residential",
#                 "land / plot"
#             ]
#         ):
#             return "residential"

#         if any(
#             keyword in category_name
#             for keyword in [
#                 "commercial",
#                 "industrial"
#             ]
#         ):
#             return "commercial"

#         return None

#     def get_premium_plan(self, subscription):

#         premium = PremiumPlan.objects.filter(
#             name__iexact=str(
#                 subscription.plan_name
#             ).strip()
#         ).first()

#         return premium

#     def get_subscription_category_usage(
#         self,
#         subscription
#     ):

#         residential_used = AgentProperty.objects.filter(
#             subscription=subscription
#         ).filter(
#             Q(
#                 category__name__icontains="residential"
#             )
#             |
#             Q(
#                 category__name__icontains="land / plot"
#             )
#         ).count()

#         commercial_used = AgentProperty.objects.filter(
#             subscription=subscription
#         ).filter(
#             Q(
#                 category__name__icontains="commercial"
#             )
#             |
#             Q(
#                 category__name__icontains="industrial"
#             )
#         ).count()

#         return (
#             residential_used,
#             commercial_used
#         )

#     def select_subscription(
#         self,
#         active_subscriptions,
#         category_type
#     ):

#         selected_subscription = None

#         for subscription in active_subscriptions.order_by(
#             "end_date"
#         ):

#             if subscription.plan_type == "elite":

#                 used_listings = (
#                     subscription.used_listings or 0
#                 )

#                 property_limit = (
#                     subscription.property_limit or 0
#                 )

#                 if used_listings < property_limit:

#                     selected_subscription = (
#                         subscription
#                     )

#                     break

#                 continue

#             premium = self.get_premium_plan(
#                 subscription
#             )

#             if not premium:

#                 continue

#             (
#                 residential_used,
#                 commercial_used
#             ) = self.get_subscription_category_usage(
#                 subscription
#             )

#             if category_type == "residential":

#                 residential_limit = (
#                     premium.residential_limit or 0
#                 )

#                 if residential_used < residential_limit:

#                     selected_subscription = (
#                         subscription
#                     )

#                     break

#             elif category_type == "commercial":

#                 commercial_limit = (
#                     premium.commercial_limit or 0
#                 )

#                 if commercial_used < commercial_limit:

#                     selected_subscription = (
#                         subscription
#                     )

#                     break

#         return selected_subscription

#     def get_category_remaining(
#         self,
#         active_subscriptions,
#         agent
#     ):

#         residential_limit = 0
#         commercial_limit = 0

#         for subscription in active_subscriptions:

#             if subscription.plan_type == "elite":

#                 continue

#             premium = self.get_premium_plan(
#                 subscription
#             )

#             if not premium:

#                 continue

#             residential_limit += (
#                 premium.residential_limit or 0
#             )

#             commercial_limit += (
#                 premium.commercial_limit or 0
#             )

       
#         residential_used = AgentProperty.objects.filter(
#             agent=agent
#         ).filter(
#             Q(
#                 category__name__icontains="residential"
#             )
#             |
#             Q(
#                 category__name__icontains="land / plot"
#             )
#         ).count()

#         commercial_used = AgentProperty.objects.filter(
#             agent=agent
#         ).filter(
#             Q(
#                 category__name__icontains="commercial"
#             )
#             |
#             Q(
#                 category__name__icontains="industrial"
#             )
#         ).count()

#         residential_remaining = max(
#             residential_limit - residential_used,
#             0
#         )

#         commercial_remaining = max(
#             commercial_limit - commercial_used,
#             0
#         )

#         return (
#             residential_remaining,
#             commercial_remaining
#         )

#     def get_total_remaining(
#         self,
#         active_subscriptions
#     ):

#         total_limit = 0
#         total_used = 0

#         for subscription in active_subscriptions:

#             if subscription.plan_type == "elite":

#                 total_limit += (
#                     subscription.property_limit or 0
#                 )

#                 total_used += (
#                     subscription.used_listings or 0
#                 )

#                 continue

#             premium = self.get_premium_plan(
#                 subscription
#             )

#             if not premium:

#                 continue

#             total_limit += (
#                 (premium.residential_limit or 0)
#                 +
#                 (premium.commercial_limit or 0)
#             )

#             (
#                 residential_used,
#                 commercial_used
#             ) = self.get_subscription_category_usage(
#                 subscription
#             )

#             total_used += (
#                 residential_used
#                 +
#                 commercial_used
#             )

#         remaining = max(
#             total_limit - total_used,
#             0
#         )

#         return remaining

    
#     def post(self, request):

#         agent = request.user

       
#         category_id = request.data.get(
#             "category"
#         )

#         if not category_id:

#             return Response({

#                 "status": False,

#                 "message":
#                     "Category is required"

#             }, status=400)

#         try:

#             category = Category.objects.get(
#                 id=category_id
#             )

#         except Category.DoesNotExist:

#             return Response({

#                 "status": False,

#                 "message":
#                     "Invalid category"

#             }, status=400)

#         category_name = (
#             category.name
#             .lower()
#             .strip()
#         )

#         category_type = self.get_category_type(
#             category_name
#         )

#         active_subscriptions = (
#             Subscription.objects.filter(
#                 agent=agent,
#                 is_active=True
#             )
#             .order_by("end_date")
#         )

#         if not active_subscriptions.exists():

#             return Response({

#                 "status": False,

#                 "message":
#                     "No active subscription found. Please upgrade your plan."

#             }, status=400)

#         remaining_property = (
#             self.get_total_remaining(
#                 active_subscriptions
#             )
#         )


#         (
#             residential_remaining,
#             commercial_remaining
#         ) = self.get_category_remaining(
#             active_subscriptions,
#             agent
#         )

#         if remaining_property <= 0:

#             create_notification(
#                 agent,
#                 "Property Limit Reached",
#                 "You have reached your total property listing limit. Please upgrade your plan.",
#                 "usage"
#             )

#             return Response({

#                 "status": False,

#                 "message":
#                     "Property limit reached. Please upgrade your plan.",

#                 "remaining_property":
#                     0,

#                 "residential_remaining":
#                     residential_remaining,

#                 "commercial_remaining":
#                     commercial_remaining

#             }, status=400)

#         selected_subscription = (
#             self.select_subscription(
#                 active_subscriptions,
#                 category_type
#             )
#         )

#         if (
#             category_type == "residential"
#             and not selected_subscription
#         ):

#             create_notification(
#                 agent,
#                 "Residential Limit Reached",
#                 "You have reached your residential property listing limit. Please upgrade your plan.",
#                 "usage"
#             )

#             return Response({

#                 "status": False,

#                 "message":
#                     "Residential property limit reached. Please upgrade your plan.",

#                 "remaining_property":
#                     remaining_property,

#                 "residential_remaining":
#                     residential_remaining,

#                 "commercial_remaining":
#                     commercial_remaining

#             }, status=400)

#         if (
#             category_type == "commercial"
#             and not selected_subscription
#         ):

#             create_notification(
#                 agent,
#                 "Commercial Limit Reached",
#                 "You have reached your commercial property listing limit. Please upgrade your plan.",
#                 "usage"
#             )

#             return Response({

#                 "status": False,

#                 "message":
#                     "Commercial property limit reached. Please upgrade your plan.",

#                 "remaining_property":
#                     remaining_property,

#                 "residential_remaining":
#                     residential_remaining,

#                 "commercial_remaining":
#                     commercial_remaining

#             }, status=400)

#         if (
#             category_type is None
#             and not selected_subscription
#         ):

#             return Response({

#                 "status": False,

#                 "message":
#                     "No subscription available for this property category. Please upgrade your plan.",

#                 "remaining_property":
#                     remaining_property,

#                 "residential_remaining":
#                     residential_remaining,

#                 "commercial_remaining":
#                     commercial_remaining

#             }, status=400)

#         serializer = AgentPropertySerializer(

#             data=request.data,

#             context={

#                 "request":
#                     request,

#                 "amenities_list":
#                     self.parse_list_field(
#                         request,
#                         "amenities"
#                     ),

#                 "selling_points_list":
#                     self.parse_list_field(
#                         request,
#                         "selling_points"
#                     ),

#                 "landmarks_list":
#                     self.parse_list_field(
#                         request,
#                         "landmarks"
#                     ),

#                 "field_values":
#                     self.parse_list_field(
#                         request,
#                         "field_values"
#                     ),

#             }
#         )

#         if not serializer.is_valid():

#             return Response(
#                 serializer.errors,
#                 status=400
#             )

#         with transaction.atomic():

#             property_obj = serializer.save(

#                 subscription=
#                     selected_subscription,

#                 paid=True

#             )

#             selected_subscription.used_listings = (
#                 selected_subscription.used_listings
#                 or 0
#             ) + 1

#             selected_subscription.save(
#                 update_fields=[
#                     "used_listings"
#                 ]
#             )

#             agent.total_property_used = (
#                 agent.total_property_used
#                 or 0
#             ) + 1

#             agent.save(
#                 update_fields=[
#                     "total_property_used"
#                 ]
#             )

#         selected_featured_subscription = None

#         active_featured_subscriptions = (
#             Subscription.objects.filter(
#                 agent=agent,
#                 is_active=True,
#                 featured_limit__gt=0
#             )
#             .order_by("end_date")
#         )

#         for subscription in (
#             active_featured_subscriptions
#         ):

#             if (
#                 subscription.featured_used
#                 <
#                 subscription.featured_limit
#             ):

#                 selected_featured_subscription = (
#                     subscription
#                 )

#                 break

#         if selected_featured_subscription:

#             property_obj.is_featured = True

#             property_obj.save(
#                 update_fields=[
#                     "is_featured"
#                 ]
#             )

#             selected_featured_subscription.featured_used = (
#                 selected_featured_subscription.featured_used
#                 or 0
#             ) + 1

#             selected_featured_subscription.save(
#                 update_fields=[
#                     "featured_used"
#                 ]
#             )

#         else:

#             property_obj.is_featured = False

#             property_obj.save(
#                 update_fields=[
#                     "is_featured"
#                 ]
#             )

#         images = request.FILES.getlist(
#             "images"
#         )

#         for img in images:
#             print(
#                 "Image:", img.name,
#                 "| Size in KB:", round(img.size / 1024, 2),
#                 "| Content type:", img.content_type
#             )

#             AgentPropertyImage.objects.create(
#                 property=property_obj,
#                 image=img
#             )

#         if (
#             not property_obj.image
#             and property_obj.images.exists()
#         ):

#             property_obj.image = (
#                 property_obj.images
#                 .first()
#                 .image
#             )

#             property_obj.save()

#         active_subscriptions = (
#             Subscription.objects.filter(
#                 agent=agent,
#                 is_active=True
#             )
#             .order_by("end_date")
#         )

#         remaining = (
#             self.get_total_remaining(
#                 active_subscriptions
#             )
#         )

#         (
#             residential_remaining,
#             commercial_remaining
#         ) = self.get_category_remaining(
#             active_subscriptions,
#             agent
#         )

#         if (
#             remaining <= 2
#             and remaining > 0
#         ):

#             create_notification(
#                 agent,
#                 "Listing Limit Warning",
#                 f"Only {remaining} property listings remaining.",
#                 "usage"
#             )

#         if remaining == 0:

#             create_notification(
#                 agent,
#                 "Property Limit Reached",
#                 "You have used all your property listings. Please upgrade your plan.",
#                 "usage"
#             )

#         return Response({

#             "status": True,

#             "message":
#                 "Property created successfully",

#             "remaining_listings":
#                 remaining,

#             "data":
#                 AgentPropertySerializer(
#                     property_obj,
#                     context={
#                         "request": request
#                     }
#                 ).data

#         })


from django.db import transaction
from django.db.models import Q, F
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ParseError


class AgentPropertyAPIView(APIView):
    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]
    parser_classes = [
        ImageCompressionMultiPartParser,
        FormParser,
    ]

    def parse_list_field(self, request, field_name):
        raw_values = request.data.getlist(field_name)

        if not raw_values:
            value = request.data.get(field_name)
            if value:
                raw_values = [value]

        parsed = []

        for value in raw_values:
            if not value:
                continue

            if isinstance(value, str):
                try:
                    decoded = json.loads(value)
                except Exception:
                    continue
            else:
                decoded = value

            if isinstance(decoded, list):
                parsed.extend(decoded)
            elif isinstance(decoded, dict):
                parsed.append(decoded)

        return parsed

    def handle_exception(self, exc):
        if isinstance(exc, ParseError):
            return Response({
                "status": False,
                "message": "Image can't be compressed. Please upload another image."
            }, status=400)

        return super().handle_exception(exc)

    # --------------------------------------------------
    # CATEGORY TYPE
    # --------------------------------------------------

    def get_category_type(self, category_name):
        category_name = (category_name or "").lower().strip()

        if any(keyword in category_name for keyword in [
            "residential",
            "land / plot"
        ]):
            return "residential"

        if any(keyword in category_name for keyword in [
            "commercial",
            "industrial"
        ]):
            return "commercial"

        return None

    # --------------------------------------------------
    # GET PREMIUM PLAN
    # --------------------------------------------------

    def get_premium_plan(self, subscription):
        return PremiumPlan.objects.filter(
            name__iexact=str(subscription.plan_name).strip()
        ).first()

    # --------------------------------------------------
    # GET USED LISTINGS
    # USED_LISTINGS IS THE PERMANENT COUNTER
    # NEVER CALCULATE IT FROM PROPERTY ROWS
    # --------------------------------------------------

    def get_subscription_used_count(self, subscription):
        return subscription.used_listings or 0

    # --------------------------------------------------
    # PREMIUM CATEGORY USAGE
    # COUNT ALL CREATED PROPERTIES
    # INCLUDING DELETED / EXPIRED PROPERTIES
    # --------------------------------------------------

    def get_subscription_category_usage(self, subscription):

        properties = AgentProperty.objects.filter(
            subscription=subscription
        )

        residential_used = properties.filter(
            Q(category__name__icontains="residential") |
            Q(category__name__icontains="land / plot")
        ).count()

        commercial_used = properties.filter(
            Q(category__name__icontains="commercial") |
            Q(category__name__icontains="industrial")
        ).count()

        return residential_used, commercial_used

    # --------------------------------------------------
    # SELECT SUBSCRIPTION
    # CHECK USED_LISTINGS BEFORE ALLOWING CREATION
    # --------------------------------------------------

    def select_subscription(self, active_subscriptions, category_type):

        for subscription in sorted(
            active_subscriptions,
            key=lambda sub: sub.end_date
        ):

            plan_type = (
                subscription.plan_type or ""
            ).lower().strip()

            property_limit = subscription.property_limit or 0
            used_listings = self.get_subscription_used_count(
                subscription
            )

            # IMPORTANT:
            # If used_listings reaches property_limit,
            # NEVER create another property using this subscription.
            if used_listings >= property_limit:
                continue

            # --------------------------------------------------
            # ELITE: ONE COMBINED LIMIT
            # --------------------------------------------------

            if plan_type == "elite":
                return subscription

            # --------------------------------------------------
            # PREMIUM: SEPARATE CATEGORY LIMITS
            # --------------------------------------------------

            if plan_type == "premium":

                premium = self.get_premium_plan(subscription)

                if not premium:
                    continue

                residential_used, commercial_used = (
                    self.get_subscription_category_usage(
                        subscription
                    )
                )

                if category_type == "residential":

                    residential_limit = (
                        premium.residential_limit or 0
                    )

                    if residential_used < residential_limit:
                        return subscription

                elif category_type == "commercial":

                    commercial_limit = (
                        premium.commercial_limit or 0
                    )

                    if commercial_used < commercial_limit:
                        return subscription

        return None

    # --------------------------------------------------
    # CATEGORY REMAINING
    # PREMIUM ONLY
    # --------------------------------------------------

    def get_category_remaining(self, active_subscriptions):

        residential_remaining = 0
        commercial_remaining = 0

        for subscription in active_subscriptions:

            plan_type = (
                subscription.plan_type or ""
            ).lower().strip()

            if plan_type != "premium":
                continue

            premium = self.get_premium_plan(subscription)

            if not premium:
                continue

            residential_used, commercial_used = (
                self.get_subscription_category_usage(
                    subscription
                )
            )

            residential_remaining += max(
                (premium.residential_limit or 0) - residential_used,
                0
            )

            commercial_remaining += max(
                (premium.commercial_limit or 0) - commercial_used,
                0
            )

        return residential_remaining, commercial_remaining

    # --------------------------------------------------
    # TOTAL REMAINING
    # USE STORED USED_LISTINGS FOR BOTH PLANS
    # --------------------------------------------------

    def get_total_remaining(self, active_subscriptions):

        total_remaining = 0

        for subscription in active_subscriptions:

            plan_type = (
                subscription.plan_type or ""
            ).lower().strip()

            if plan_type not in ["premium", "elite"]:
                continue

            property_limit = subscription.property_limit or 0

            used_listings = self.get_subscription_used_count(
                subscription
            )

            total_remaining += max(
                property_limit - used_listings,
                0
            )

        return total_remaining

    # --------------------------------------------------
    # POST
    # --------------------------------------------------

    def post(self, request):

        agent = request.user

        category_id = request.data.get("category")

        if not category_id:
            return Response({
                "status": False,
                "message": "Category is required"
            }, status=400)

        try:
            category = Category.objects.get(id=category_id)

        except Category.DoesNotExist:
            return Response({
                "status": False,
                "message": "Invalid category"
            }, status=400)

        category_type = self.get_category_type(category.name)

        if category_type is None:
            return Response({
                "status": False,
                "message": "Invalid property category."
            }, status=400)

        # --------------------------------------------------
        # SEPARATE IMAGES AND VIDEOS FROM SAME FIELD
        # --------------------------------------------------

        uploaded_files = request.FILES.getlist("images")

        image_files = []
        video_files = []

        for media in uploaded_files:

            content_type = media.content_type or ""

            if content_type.startswith("image/"):

                image_files.append(media)

            elif content_type.startswith("video/"):

                video_files.append(media)

            else:

                return Response({
                    "status": False,
                    "message": f"Unsupported file type: {media.name}"
                }, status=400)

        # --------------------------------------------------
        # COMPRESS ALL VIDEOS BEFORE SAVING PROPERTY
        # --------------------------------------------------

        compressed_video_files = []

        for video in video_files:

            try:

                compressed_video = compress_video(video)

                if not compressed_video:
                    raise ValueError("Video compression returned an empty file.")

                compressed_video_files.append(compressed_video)

            except (ValueError, RuntimeError, OSError) as exc:

                return Response({
                    "status": False,
                    "message": (
                        f"Unable to compress video '{video.name}'. "
                        f"Please upload another video. Details: {str(exc)}"
                    )
                }, status=400)


        serializer = AgentPropertySerializer(
            data=request.data,
            context={
                "request": request,
                "amenities_list": self.parse_list_field(
                    request, "amenities"
                ),
                "selling_points_list": self.parse_list_field(
                    request, "selling_points"
                ),
                "landmarks_list": self.parse_list_field(
                    request, "landmarks"
                ),
                "field_values": self.parse_list_field(
                    request, "field_values"
                ),
            }
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=400
            )

        # --------------------------------------------------
        # CREATE PROPERTY AND UPDATE SUBSCRIPTION COUNTERS
        # --------------------------------------------------

        with transaction.atomic():

            # Lock subscriptions to prevent simultaneous requests
            # from using the same available listing slot.
            active_subscriptions = list(
                Subscription.objects.select_for_update().filter(
                    agent=agent,
                    is_active=True
                ).order_by("end_date")
            )

            if not active_subscriptions:
                return Response({
                    "status": False,
                    "message": "No active subscription found. Please upgrade your plan."
                }, status=400)

            remaining_property = self.get_total_remaining(
                active_subscriptions
            )

            residential_remaining, commercial_remaining = (
                self.get_category_remaining(active_subscriptions)
            )

            # --------------------------------------------------
            # TOTAL LIMIT CHECK
            # --------------------------------------------------

            if remaining_property <= 0:
                return Response({
                    "status": False,
                    "message": "Property limit reached. Please upgrade your plan.",
                    "remaining_property": 0,
                    "residential_remaining": residential_remaining,
                    "commercial_remaining": commercial_remaining
                }, status=400)

            # --------------------------------------------------
            # SELECT SUBSCRIPTION WITH AVAILABLE CAPACITY
            # --------------------------------------------------

            selected_subscription = self.select_subscription(
                active_subscriptions,
                category_type
            )

            if not selected_subscription:

                if category_type == "residential":
                    message = (
                        "Residential property limit reached. "
                        "Please upgrade your plan."
                    )
                else:
                    message = (
                        "Commercial property limit reached. "
                        "Please upgrade your plan."
                    )

                return Response({
                    "status": False,
                    "message": message,
                    "remaining_property": remaining_property,
                    "residential_remaining": residential_remaining,
                    "commercial_remaining": commercial_remaining
                }, status=400)

            # --------------------------------------------------
            # FINAL COUNTER CHECK BEFORE SAVING
            # --------------------------------------------------

            selected_subscription.refresh_from_db()

            current_used = (
                selected_subscription.used_listings or 0
            )

            current_limit = (
                selected_subscription.property_limit or 0
            )

            if current_used >= current_limit:
                return Response({
                    "status": False,
                    "message": "Property limit reached. Please upgrade your plan.",
                    "remaining_property": remaining_property,
                    "residential_remaining": residential_remaining,
                    "commercial_remaining": commercial_remaining
                }, status=400)

            # --------------------------------------------------
            # SAVE PROPERTY
            # --------------------------------------------------

            property_obj = serializer.save(
                subscription=selected_subscription,
                paid=True
            )

            # --------------------------------------------------
            # INCREMENT USED_LISTINGS BY ONE
            # NEVER RESET IT FROM PROPERTY COUNT
            # --------------------------------------------------

            Subscription.objects.filter(
                id=selected_subscription.id
            ).update(
                used_listings=F("used_listings") + 1
            )

            selected_subscription.refresh_from_db()

            # --------------------------------------------------
            # UPDATE AGENT TOTAL PROPERTY COUNT
            # --------------------------------------------------

            agent.total_property_used = (
                agent.total_property_used or 0
            ) + 1

            agent.save(
                update_fields=["total_property_used"]
            )

            # --------------------------------------------------
            # FEATURED LISTING
            # --------------------------------------------------

            selected_featured_subscription = None

            for subscription in active_subscriptions:

                if (
                    (subscription.featured_used or 0)
                    <
                    (subscription.featured_limit or 0)
                ):
                    selected_featured_subscription = subscription
                    break

            if selected_featured_subscription:

                property_obj.is_featured = True

                property_obj.save(
                    update_fields=["is_featured"]
                )

                Subscription.objects.filter(
                    id=selected_featured_subscription.id
                ).update(
                    featured_used=F("featured_used") + 1
                )

            else:

                property_obj.is_featured = False

                property_obj.save(
                    update_fields=["is_featured"]
                )

            # --------------------------------------------------
            # PROPERTY IMAGES
            # --------------------------------------------------

            # images = request.FILES.getlist("images")

            # for img in images:

            #     print(
            #         "Image:", img.name,
            #         "| Size in KB:", round(img.size / 1024, 2),
            #         "| Content type:", img.content_type
            #     )

            #     AgentPropertyImage.objects.create(
            #         property=property_obj,
            #         image=img
            #     )

            # if (
            #     not property_obj.image
            #     and property_obj.images.exists()
            # ):

            #     property_obj.image = (
            #         property_obj.images.first().image
            #     )

            #     property_obj.save(
            #         update_fields=["image"]
            #     )

            # --------------------------------------------------
            # PROPERTY IMAGES
            # --------------------------------------------------

            for img in image_files:

                AgentPropertyImage.objects.create(
                    property=property_obj,
                    image=img
                )


            # --------------------------------------------------
            # PROPERTY VIDEOS
            # --------------------------------------------------

            for video in video_files:

                AgentPropertyVideo.objects.create(
                    property=property_obj,
                    video=video
                )


            # --------------------------------------------------
            # SET FIRST IMAGE AS MAIN PROPERTY IMAGE
            # --------------------------------------------------

            if (
                not property_obj.image
                and property_obj.images.exists()
            ):

                property_obj.image = (
                    property_obj.images.first().image
                )

                property_obj.save(
                    update_fields=["image"]
                )

            # --------------------------------------------------
            # REFRESH SUBSCRIPTIONS AND GET REMAINING COUNTS
            # --------------------------------------------------

            active_subscriptions = list(
                Subscription.objects.filter(
                    agent=agent,
                    is_active=True
                ).order_by("end_date")
            )

            remaining = self.get_total_remaining(
                active_subscriptions
            )

            residential_remaining, commercial_remaining = (
                self.get_category_remaining(active_subscriptions)
            )

        # --------------------------------------------------
        # NOTIFICATIONS
        # --------------------------------------------------

        if 0 < remaining <= 2:

            create_notification(
                agent,
                "Listing Limit Warning",
                f"Only {remaining} property listings remaining.",
                "usage"
            )

        if remaining == 0:

            create_notification(
                agent,
                "Property Limit Reached",
                "You have used all your property listings. Please upgrade your plan.",
                "usage"
            )

        return Response({
            "status": True,
            "message": "Property created successfully",
            "remaining_listings": remaining,
            # "residential_remaining": residential_remaining,
            # "commercial_remaining": commercial_remaining,
            "data": AgentPropertySerializer(
                property_obj,
                context={"request": request}
            ).data
        })


class PublicPropertyListAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):

        queryset = AgentProperty.objects.all()

        category = request.GET.get("category")

        if category:
            queryset = queryset.filter(
                category__name__icontains=category
            )

        search = request.GET.get("search")

        if search:
            queryset = queryset.filter(
                Q(price__icontains=search) |
                Q(city__icontains=search) |
                Q(label__icontains=search)
            )

        queryset = queryset.distinct().order_by("-created_at")

        serializer = AgentPropertySerializer(
            queryset,
            many=True,
            context={"request": request}
        )

        return Response({
            # "status": True,
            # "count": queryset.count(),
            "data": serializer.data
        })


class PublicPropertyDetailAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request, uuid):

        try:
            property_obj = AgentProperty.objects.select_related(
                "category",
                "subcategory",
                "purpose",
                "agent"
            ).prefetch_related(
                "amenities",
                "images",
                "selling_points",
                "landmarks",
                "field_values"
            ).get(uuid=uuid)   # ✅ FIXED HERE

        except AgentProperty.DoesNotExist:
            return Response(
                {"status": False, "error": "Property not found"},
                status=404
            )

        serializer = AgentPropertySerializer(
            property_obj,
            context={"request": request}
        )

        return Response({
            "status": True,
            "data": serializer.data
        })

class AgentPropertyDetailAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]
    # parser_classes = [MultiPartParser, FormParser]
    parser_classes = [
        ImageCompressionMultiPartParser,
        FormParser,
    ]

    def handle_exception(self, exc):

        if isinstance(exc, ParseError):

            return Response({
                "status": False,
                "message": "Image can't be compressed. Please upload another image."
            }, status=400)

        return super().handle_exception(exc)
    def get_object(self, request, id):

        try:

            return AgentProperty.objects.get(
                id=id,
                agent=request.user,
                deleted=False
            )

        except AgentProperty.DoesNotExist:

            return None
    def parse_list_field(self, request, field_name):

        if hasattr(request.data, 'getlist'):

            values = request.data.getlist(field_name)

            if values:

                try:

                    if (
                        isinstance(values[0], str)
                        and (
                            values[0].startswith("[")
                            or values[0].startswith("{")
                        )
                    ):

                        return json.loads(values[0])

                except json.JSONDecodeError:
                    pass

            return values

        else:

            raw = request.data.get(field_name, "[]")

            try:
                return json.loads(raw)

            except json.JSONDecodeError:
                return []
    def get(self, request, id):

        property_obj = self.get_object(
            request,
            id
        )

        if not property_obj:

            return Response({
                "error": "Property not found"
            }, status=404)

        serializer = AgentPropertySerializer(
            property_obj,
            context={'request': request}
        )

        return Response({
            "status": True,
            "data": serializer.data
        })

    def put(self, request, id):

        property_obj = self.get_object(
            request,
            id
        )
        if not property_obj:

            return Response({
                "status": False,
                "message": "Property not found"
            }, status=404)

        agent = request.user

        active_subscriptions = Subscription.objects.filter(
            agent=agent,
            is_active=True
        ).order_by("end_date")

        total_edit_limit = sum(
            subscription.edit_limit
            for subscription in active_subscriptions
        )

        total_used_edits = sum(
            subscription.edit_used
            for subscription in active_subscriptions
        )

        remaining_edits = max(
            total_edit_limit - total_used_edits,
            0
        )


        if remaining_edits <= 0:

            return Response({

                "status": False,

                "message":
                "Edit limit reached. Upgrade your plan.",

                "remaining_edits": 0

            }, status=400)

        if not property_obj:

            return Response({
                "error": "Property not found"
            }, status=404)

        old_category = property_obj.category.name.lower().strip()

        new_category_id = request.data.get("category")

        if new_category_id:

            try:

                new_category = Category.objects.get(
                    id=new_category_id
                )

                new_category_name = new_category.name.lower().strip()

            except Category.DoesNotExist:

                return Response({

                    "status": False,

                    "message": "Invalid category"

                }, status=400)

        else:

            new_category_name = old_category


        def get_group(category_name):

            if any(
                keyword in category_name
                for keyword in ["residential", "land / plot"]
            ):
                return "residential"

            if any(
                keyword in category_name
                for keyword in ["commercial", "industrial"]
            ):
                return "commercial"

            return None


        old_group = get_group(old_category)

        new_group = get_group(new_category_name)

        if old_group != new_group:

            residential_limit = 0
            commercial_limit = 0

            residential_used = 0
            commercial_used = 0

            for subscription in active_subscriptions:

                premium = PremiumPlan.objects.filter(
                    name=subscription.plan_name
                ).first()

                # Skip Elite plans
                if not premium:
                    continue

                residential_limit += premium.residential_limit
                commercial_limit += premium.commercial_limit

                residential_used += AgentProperty.objects.filter(

                    agent=agent

                ).filter(

                    Q(category__name__icontains="residential") |
                    Q(category__name__icontains="land / plot")

                ).exclude(

                    id=property_obj.id

                ).count()

                commercial_used += AgentProperty.objects.filter(

                    agent=agent

                ).filter(

                    Q(category__name__icontains="commercial") |
                    Q(category__name__icontains="industrial")

                ).exclude(

                    id=property_obj.id

                ).count()

            residential_remaining = max(

                residential_limit - residential_used,

                0

            )

            commercial_remaining = max(

                commercial_limit - commercial_used,

                0

            )


            if new_group == "residential":

                if residential_remaining <= 0:

                    return Response({

                        "status": False,

                        "message": "Residential property limit reached."

                    }, status=400)

            if new_group == "commercial":

                if commercial_remaining <= 0:

                    return Response({

                        "status": False,

                        "message": "Commercial property limit reached."

                    }, status=400)

        amenities_list = self.parse_list_field(
            request,
            'amenities'
        )

        selling_points_list = self.parse_list_field(
            request,
            'selling_points'
        )

        landmarks_list = self.parse_list_field(
            request,
            'landmarks'
        )

        field_values = self.parse_list_field(
            request,
            'field_values'
        )

        # --------------------------------------------------
        # SEPARATE IMAGE AND VIDEO FILES
        # --------------------------------------------------

        uploaded_files = request.FILES.getlist("images")

        image_files = []
        video_files = []

        for media in uploaded_files:

            content_type = (
                getattr(media, "content_type", "") or ""
            ).lower()

            file_name = media.name.lower()

            if content_type.startswith("image/") or file_name.endswith((
                ".jpg", ".jpeg", ".png", ".webp",
                ".gif", ".bmp"
            )):

                image_files.append(media)

            elif content_type.startswith("video/") or file_name.endswith((
                ".mp4", ".mov", ".avi", ".mkv",
                ".webm", ".m4v", ".mpeg", ".mpg"
            )):

                video_files.append(media)

            else:

                return Response({
                    "status": False,
                    "message": f"Unsupported file type: {media.name}"
                }, status=400)


        # --------------------------------------------------
        # COMPRESS NEWLY UPLOADED VIDEOS
        # --------------------------------------------------

        compressed_video_files = []

        for video in video_files:

            try:
                compressed_video = compress_video(video)

                if not compressed_video or compressed_video.size == 0:
                    raise ValueError("Compressed video is empty.")

                # Ensure the compressed file is open and positioned at the beginning.
                if compressed_video.file.closed:
                    raise ValueError("Compressed video file is already closed.")

                compressed_video.seek(0)

                compressed_video_files.append(compressed_video)

            except (ValueError, RuntimeError, OSError) as exc:

                return Response({
                    "status": False,
                    "message": (
                        f"Unable to compress video '{video.name}'. "
                        f"Please upload another video. Details: {str(exc)}"
                    )
                }, status=400)


        serializer = AgentPropertySerializer(
            property_obj,
            data=request.data,
            partial=True,
            context={
                'request': request,
                'amenities_list': amenities_list,
                'selling_points_list': selling_points_list,
                'landmarks_list': landmarks_list,
                'field_values': field_values
            }
        )

        # if serializer.is_valid():

        #     property_obj = serializer.save()
           
        #     selected_subscription = None

        #     for subscription in active_subscriptions:

                

        #         if subscription.edit_used < subscription.edit_limit:

        #             selected_subscription = subscription

        #             break

        #     if not selected_subscription:

        #         return Response({

        #             "status": False,

        #             "message": "No subscription has remaining edit limit."

        #         }, status=400)

        #     selected_subscription.edit_used += 1
        #     selected_subscription.save()


        #     # images = request.FILES.getlist('images')

        #     # if images:

        #     #     property_obj.images.all().delete()

        #     #     for img in images:

        #     #         AgentPropertyImage.objects.create(
        #     #             property=property_obj,
        #     #             image=img
        #     #         )

        #     #     first_image = property_obj.images.first()

        #     #     if first_image:

        #     #         property_obj.image = first_image.image
        #     #         property_obj.save()

        #     uploaded_files = request.FILES.getlist("images")

        #     if uploaded_files:

        #         image_files = []
        #         video_files = []

        #         # Separate images and videos
        #         for media in uploaded_files:

        #             file_name = media.name.lower()

        #             content_type = (
        #                 getattr(media, "content_type", "") or ""
        #             ).lower()

        #             if file_name.endswith((
        #                 ".jpg", ".jpeg", ".png", ".webp",
        #                 ".gif", ".bmp"
        #             )) or content_type.startswith("image/"):

        #                 image_files.append(media)

        #             elif file_name.endswith((
        #                 ".mp4", ".mov", ".avi", ".mkv",
        #                 ".webm", ".m4v", ".mpeg", ".mpg"
        #             )) or content_type.startswith("video/"):

        #                 video_files.append(media)

        #             else:

        #                 return Response({
        #                     "status": False,
        #                     "message": f"Unsupported file type: {media.name}"
        #                 }, status=status.HTTP_400_BAD_REQUEST)

        #         # Delete existing images
        #         if image_files:

        #             property_obj.images.all().delete()

        #         # Delete existing videos
        #         if video_files:

        #             property_obj.videos.all().delete()

        #         # Save new images
        #         for img in image_files:

        #             AgentPropertyImage.objects.create(
        #                 property=property_obj,
        #                 image=img
        #             )

        #         # Save new videos
        #         for video in video_files:

        #             AgentPropertyVideo.objects.create(
        #                 property=property_obj,
        #                 video=video
        #             )

        #         # Update main image
        #         first_image = property_obj.images.first()

        #         if first_image:

        #             property_obj.image = first_image.image

        #             property_obj.save(
        #                 update_fields=["image"]
        #             )

        #     return Response({

        #         "status": True,
        #         "message": "Property updated successfully",

        #         "data": AgentPropertySerializer(
        #             property_obj,
        #             context={'request': request}
        #         ).data
        #     })

        if serializer.is_valid():

            # --------------------------------------------------
            # CHECK SUBSCRIPTION BEFORE SAVING PROPERTY
            # --------------------------------------------------

            selected_subscription = None

            for subscription in active_subscriptions:

                if subscription.edit_used < subscription.edit_limit:

                    selected_subscription = subscription
                    break

            if not selected_subscription:

                return Response({
                    "status": False,
                    "message": "No subscription has remaining edit limit."
                }, status=400)

            # --------------------------------------------------
            # SAVE PROPERTY DETAILS
            # --------------------------------------------------

            property_obj = serializer.save()

            # --------------------------------------------------
            # UPDATE SUBSCRIPTION EDIT COUNT
            # --------------------------------------------------

            selected_subscription.edit_used += 1
            selected_subscription.save(update_fields=["edit_used"])

            # --------------------------------------------------
            # REPLACE IMAGES ONLY IF NEW IMAGES ARE UPLOADED
            # --------------------------------------------------

            if image_files:

                property_obj.images.all().delete()

                for img in image_files:

                    img.seek(0)

                    AgentPropertyImage.objects.create(
                        property=property_obj,
                        image=img
                    )

                # Update main image
                first_image = property_obj.images.first()

                if first_image:

                    property_obj.image = first_image.image

                    property_obj.save(
                        update_fields=["image"]
                    )

            # --------------------------------------------------
            # REPLACE VIDEOS ONLY IF NEW VIDEOS ARE UPLOADED
            # --------------------------------------------------

            if video_files:

                property_obj.videos.all().delete()

                for compressed_video in compressed_video_files:

                    # Important: use compressed video, NOT original video.
                    compressed_video.seek(0)

                    AgentPropertyVideo.objects.create(
                        property=property_obj,
                        video=compressed_video
                    )

            # --------------------------------------------------
            # SUCCESS RESPONSE
            # --------------------------------------------------

            return Response({
                "status": True,
                "message": "Property updated successfully",
                "data": AgentPropertySerializer(
                    property_obj,
                    context={'request': request}
                ).data
            })

        return Response(
            serializer.errors,
            status=400
        )

    def delete(self, request, id):

        property_obj = self.get_object(
            request,
            id
        )

        if not property_obj:

            return Response({
                "error": "Property not found"
            }, status=404)

        agent = request.user

        property_obj.soft_delete()

        if agent.properties_listed > 0:

            agent.properties_listed -= 1
            agent.save()

        return Response({

            "status": True,
            "message": "Property deleted successfully"

        })
    

class AgentPropertyEnquiryCreateAPI(APIView):

    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, id):

        try:
            property_obj = AgentProperty.objects.get(id=int(id))
        except (AgentProperty.DoesNotExist, ValueError):
            return Response({"error": "Property not found"}, status=404)

        serializer = AgentPropertyEnquirySerializer(
            data=request.data,
            context={"request": request}
        )

        serializer.is_valid(raise_exception=True)

        serializer.save(
            user=request.user,
            agent_property=property_obj
        )

        return Response({
            "status": True,
            "message": "Enquiry submitted successfully",
            "data": serializer.data
        })


class AgentPropertyEnquiryListAPI(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        enquiries = AgentPropertyEnquiry.objects.filter(
            agent_property__agent=user
        ).order_by("-created_at")

        data = [
            {
                "id": e.id,
                "property": e.agent_property.label,
                "price": e.agent_property.price,   # ✅ ADD THIS LINE
                "name": e.name,
                "email": e.email,
                "phone": e.phone,
                "message": e.message,
                "date": e.created_at.strftime("%Y-%m-%d")
            }
            for e in enquiries
        ]

        return Response({
            "status": True,
            "count": len(data),
            "data": data
        })

class AgentPropertyEnquiryDetailAPI(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, id):

        try:
            enquiry = AgentPropertyEnquiry.objects.get(id=id)
        except AgentPropertyEnquiry.DoesNotExist:
            return Response({"error": "Enquiry not found"}, status=404)

        property_obj = enquiry.agent_property

        # Property Images
        images = [
            img.image.url for img in property_obj.images.all()
        ]

        # Amenities
        amenities = [
            amenity.name for amenity in property_obj.amenities.all()
        ]

        # Field Values
        field_values = [
            {
                "field": fv.field.field_name,
                "value": fv.value
            }
            for fv in property_obj.field_values.all()
        ]

        # Selling Points
        selling_points = [
            sp.point for sp in property_obj.selling_points.all()
        ]

        # Landmarks
        landmarks = [
            {
                "name": lm.name,
                "distance": lm.distance
            }
            for lm in property_obj.landmarks.all()
        ]

        data = {
            "enquiry": {
                "id": enquiry.id,
                "name": enquiry.name,
                "email": enquiry.email,
                "phone": enquiry.phone,
                "message": enquiry.message,
                "date": enquiry.created_at.strftime("%Y-%m-%d"),
            },
            "property": {
                "id": property_obj.id,
                "label": property_obj.label,
                "description": property_obj.description,
                "price": property_obj.price,
                "perprice": property_obj.perprice,
                "land_area": property_obj.land_area,
                "sq_ft": property_obj.sq_ft,
                "category": property_obj.category.name,
                "subcategory": property_obj.subcategory.name if property_obj.subcategory else None,
                "purpose": property_obj.purpose.name,
                "city": property_obj.city,
                "district": property_obj.district,
                "state": property_obj.state,
                "location": property_obj.location,
                "pincode": property_obj.pincode,
                "image": property_obj.image.url if property_obj.image else None,
                "screenshot": property_obj.screenshot.url if property_obj.screenshot else None,
                "images": images,
                "amenities": amenities,
                "field_values": field_values,
                "selling_points": selling_points,
                "landmarks": landmarks,
                "agent_phone": property_obj.phone,
                "agent_whatsapp": property_obj.whatsapp,
            }
        }

        return Response({
            "status": True,
            "data": data
        })

class DashboardAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        agent_properties = AgentProperty.objects.filter(agent=user,deleted=False)

        total_properties = agent_properties.count()
        total_added_properties = user.total_property_used or 0

        enquiries_qs = AgentPropertyEnquiry.objects.filter(
            property__agent=user
        )

        total_enquiries = enquiries_qs.count()
        active_subscriptions = Subscription.objects.filter(
            agent=user,
            is_active=True
        )

        total_limit = 0
        total_used = 0

        active_subscriptions = Subscription.objects.filter(
            agent=user,
            is_active=True
        )

        total_limit = sum(
            sub.property_limit
            for sub in active_subscriptions
        )

        total_used = sum(
            sub.used_listings
            for sub in active_subscriptions
        )

        remaining_listings = max(
            total_limit - total_used,
            0
        )

        total_added_properties = user.total_property_used or 0
        subscription_properties_count = AgentProperty.objects.filter(
            agent=user,
            subscription__isnull=False
        ).count()

        deleted_property_count = max(
            total_added_properties - subscription_properties_count,
            0
        )
        soft_deleted_count = AgentProperty.objects.filter(
            agent=user,
            deleted=True
        ).count()

        deleted_property_count += soft_deleted_count

        current_year = timezone.now().year

        monthly = (
            enquiries_qs
            .filter(created_at__year=current_year)
            .annotate(month=ExtractMonth("created_at"))
            .values("month")
            .annotate(count=Count("id"))
            .order_by("month")
        )

        month_map = {
            1: "Jan", 2: "Feb", 3: "Mar",
            4: "Apr", 5: "May", 6: "Jun",
            7: "Jul", 8: "Aug", 9: "Sep",
            10: "Oct", 11: "Nov", 12: "Dec"
        }

        month_counts = {m["month"]: m["count"] for m in monthly}

        monthly_data = [
            {"month": month_map[i], "count": month_counts.get(i, 0)}
            for i in range(1, 13)
        ]

        # ================= RECENT =================
        latest = enquiries_qs.order_by("-created_at")[:5]

        recent_data = [
            {
                # "property": e.agent_property.label,
                "property": e.property.label,
                "name": e.name,
                "email": e.email,
                "phone": e.phone,
                "message": e.message,
                "date": e.created_at.strftime("%Y-%m-%d")
            }
            for e in latest
        ]

        return Response({
            "status": True,
            "data": {
                "total_properties": total_properties,
                "total_enquiries": total_enquiries,
                "deleted_property_count": deleted_property_count,
                "remaining_listings": remaining_listings,   # ✅ FIX ADDED
                "monthly_enquiries": monthly_data,
                "recent_enquiries": recent_data
            }
        })
    





class TestimonialListAPI(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        testimonials = Testimonial.objects.select_related("user").order_by("-id")

        data = [
            {
                "id": t.id,
                "name": t.user.name,
                "image": t.display_image,
                "rating": float(t.rating),
                "opinion": t.opinion,
                "description": t.description,
                "designation": t.designation,
            }
            for t in testimonials
        ]

        return Response({"data": data})

class PropertyListAPI(generics.ListAPIView):
            serializer_class = PropertyCardSerializer
            permission_classes = [AllowAny]

            def get_queryset(self):
                return (
                    Property.objects
                    .select_related("owner")
                    .prefetch_related("images")
                    .order_by("-created_at")
                )

            def get_serializer_context(self):
                context = super().get_serializer_context()
                request = self.request

                wishlist_ids = set()
                auth_header = request.headers.get("Authorization")

                if auth_header and auth_header.startswith("Bearer "):
                    try:
                        token = auth_header.split(" ")[1]

                        decoded = jwt.decode(
                            token,
                            settings.SECRET_KEY,
                            algorithms=["HS256"]
                        )

                        user_id = decoded.get("user_id")

                        if user_id:
                            wishlist_ids = set(
                                Wishlist.objects.filter(user_id=user_id)
                                .values_list("property_id", flat=True)
                            )

                    except Exception:
                        pass  # silently ignore for unauth users

                context["wishlist_ids"] = wishlist_ids
                return context

class WishlistView(APIView):
            authentication_classes = []
            permission_classes = [AllowAny]

            #  Get user from JWT
            def get_user_from_token(self, request):
                auth_header = request.headers.get("Authorization")

                if not auth_header:
                    return None, Response({"error": "Authorization header missing"}, status=401)

                try:
                    token = auth_header.split(" ")[1]

                    decoded = jwt.decode(
                        token,
                        settings.SECRET_KEY,
                        algorithms=["HS256"]
                    )

                    user_id = int(decoded.get("user_id"))
                    user = UserCreate.objects.get(id=user_id)

                    return user, None

                except jwt.ExpiredSignatureError:
                    return None, Response({"error": "Token expired"}, status=401)
                except jwt.InvalidTokenError:
                    return None, Response({"error": "Invalid token"}, status=401)
                except UserCreate.DoesNotExist:
                    return None, Response({"detail": "User not found"}, status=404)
                except Exception:
                    return None, Response({"error": "Something went wrong"}, status=400)

            #  GET wishlist
            def get(self, request):
                user, error = self.get_user_from_token(request)
                if error:
                    return error

                wishlist = Wishlist.objects.filter(user=user)

                #  Efficient query
                properties = Property.objects.filter(
                    id__in=wishlist.values_list("property_id", flat=True)
                ).select_related("owner").prefetch_related("images")

                serializer = WishlistSerializer(
                    properties,
                    many=True,
                    context={"wishlist_ids": set(properties.values_list("id", flat=True))}
                )

                return Response(serializer.data)

            # ➕ ADD to wishlist
            def post(self, request):
                user, error = self.get_user_from_token(request)
                if error:
                    return error

                masked_id = request.data.get("id")

                if not masked_id:
                    return Response({"error": "property id is required"}, status=400)

                #  Decode masked ID
                decoded = hashids.decode(masked_id)

                if not decoded:
                    return Response({"error": "Invalid property_id"}, status=400)

                real_id = decoded[0]

                try:
                    property_obj = Property.objects.get(id=real_id)
                except Property.DoesNotExist:
                    return Response({"error": "Property not found"}, status=404)

                wishlist, created = Wishlist.objects.get_or_create(
                    user=user,
                    property=property_obj
                )

                if not created:
                    return Response({"message": "Already in wishlist"})

                return Response({"message": "Added to wishlist"})

            # ❌ REMOVE from wishlist
            def delete(self, request):
                user, error = self.get_user_from_token(request)
                if error:
                    return error

                masked_id = request.data.get("property_id")

                if not masked_id:
                    return Response({"error": "property_id is required"}, status=400)

                # 🔓 Decode masked ID
                decoded = hashids.decode(masked_id)

                if not decoded:
                    return Response({"error": "Invalid property_id"}, status=400)

                real_id = decoded[0]

                try:
                    wishlist = Wishlist.objects.get(user=user, property_id=real_id)
                    wishlist.delete()
                    return Response({"message": "Removed from wishlist"})
                except Wishlist.DoesNotExist:
                    return Response({"error": "Not in wishlist"}, status=404)



class PropertyListAPI(generics.ListAPIView):
    serializer_class = PropertyCardSerializer
    permission_classes = [AllowAny]
    authentication_classes = []

    # -----------------------------
    # SAFE INT CONVERTER
    # -----------------------------
    def safe_int(self, value):
        try:
            return int(str(value).replace(",", "").strip())
        except:
            return None

    # -----------------------------
    # QUERYSET FILTER
    # -----------------------------
    def get_queryset(self):

        queryset = Property.objects.select_related(
            "owner", "category", "purpose"
        ).prefetch_related("images").order_by("-created_at")

        request = self.request

        category = (request.GET.get("category") or "").strip()
        purpose = (request.GET.get("purpose") or "").strip()
        city = (request.GET.get("city") or "").strip()
        price_range = (request.GET.get("price_range") or "").strip()

        # -----------------------------
        # CATEGORY FILTER
        # -----------------------------
        if category and category.lower() != "all":
            queryset = queryset.filter(
                category__name__icontains=category
            )

        # -----------------------------
        # PURPOSE FILTER
        # -----------------------------
        if purpose and purpose.lower() != "all":
            queryset = queryset.filter(
                purpose__name__icontains=purpose
            )

        # -----------------------------
        # CITY FILTER
        # -----------------------------
        if city:
            queryset = queryset.filter(
                city__icontains=city
            )

        # -----------------------------
        # PRICE RANGE FILTER
        # (based on integer conversion)
        # -----------------------------
        if price_range:

            if price_range == "below_5":
                queryset = queryset.filter(price__lt="500000")

            elif price_range == "5_10":
                queryset = queryset.filter(price__gte="500000", price__lte="1000000")

            elif price_range == "10_25":
                queryset = queryset.filter(price__gte="1000000", price__lte="2500000")

            elif price_range == "25_50":
                queryset = queryset.filter(price__gte="2500000", price__lte="5000000")

            elif price_range == "above_50":
                queryset = queryset.filter(price__gt="5000000")

        return queryset

    # -----------------------------
    # WISHLIST CONTEXT
    # -----------------------------
    def get_serializer_context(self):
        context = super().get_serializer_context()
        request = self.request

        wishlist_ids = set()
        auth_header = request.headers.get("Authorization")

        if auth_header:
            parts = auth_header.strip().split()

            if len(parts) == 2 and parts[0].lower() == "bearer":
                token = parts[1]

                try:
                    decoded = jwt.decode(
                        token,
                        settings.SECRET_KEY,
                        algorithms=["HS256"]
                    )

                    user_id = decoded.get("user_id") or decoded.get("id")

                    if user_id:
                        wishlist_ids = set(
                            Wishlist.objects.filter(user_id=user_id)
                            .values_list("property_id", flat=True)
                        )

                except (ExpiredSignatureError, InvalidTokenError):
                    pass

        context["wishlist_ids"] = wishlist_ids
        return context



class WishlistView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    def get_user_from_token(self, request):

        auth = request.headers.get(
            "Authorization"
        )

        if not auth:

            return None, Response({
                "error": "Authorization header missing"
            }, status=401)

        try:

            token = auth.split()[1]

            decoded = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=["HS256"]
            )

            user = UserCreate.objects.get(
                id=decoded.get("user_id")
            )

            return user, None

        except Exception:

            return None, Response({
                "error": "Invalid token"
            }, status=401)

    def get(self, request):

        user, error = self.get_user_from_token(
            request
        )

        if error:
            return error

        wishlist = Wishlist.objects.filter(
            user=user
        ).exclude(
            property_uuid__in=Property.objects.filter(
                deleted=True
            ).values_list("id", flat=True)
        ).exclude(
            property_uuid__in=AgentProperty.objects.filter(
                Q(deleted=True) | Q(secret=True)
            ).values_list("id", flat=True)
        )

        serializer = WishlistSerializer(
            wishlist,
            many=True
        )

        return Response(
            serializer.data
        )

    def post(self, request):

        user, error = self.get_user_from_token(
            request
        )

        if error:
            return error

        property_id = request.data.get("id")

        if not property_id:

            return Response({
                "error": "id required"
            }, status=400)

        exists = (

            Property.objects.filter(
                id=property_id,
                deleted=False
            ).exists()

            or

            AgentProperty.objects.filter(
                id=property_id,
                deleted=False,
                secret=False
            ).exists()
        )

        if not exists:

            return Response({
                "error": "Property not found"
            }, status=404)

        obj, created = Wishlist.objects.get_or_create(

            user=user,

            property_uuid=property_id
        )

        if not created:

            return Response({
                "message": "Already in wishlist"
            })

        return Response({
            "message": "Added to wishlist"
        })

    def delete(self, request):

        user, error = self.get_user_from_token(
            request
        )

        if error:
            return error

        property_id = request.data.get(
            "property_id"
        )

        if not property_id:

            return Response({
                "error": "id required"
            }, status=400)

        deleted, _ = Wishlist.objects.filter(

            user=user,

            property_uuid=property_id

        ).delete()

        if deleted:

            return Response({
                "message": "Removed from wishlist"
            })

        return Response({
            "error": "Not in wishlist"
        }, status=404)




class PropertyDetailAPIView(generics.RetrieveAPIView):
    serializer_class = PropertyDetailSerializer
    authentication_classes = []
    permission_classes = [AllowAny]

    queryset = (
        Property.objects.select_related(
            "owner",
            "purpose",
            "category"
        ).prefetch_related(
            "amenities",
            "images"
        )
    )

    # =========================
    # UUID BASED LOOKUP
    # =========================
    def get_object(self):

        uuid_value = self.kwargs.get("uuid")

        if not uuid_value:
            raise NotFound("Property id not provided")

        try:
            property_obj = self.get_queryset().get(uuid=uuid_value)

            # =========================
            # TRACK VIEWS (SAFE)
            # =========================
            user = self.request.user if self.request.user.is_authenticated else None

            if user:
                PropertyView.objects.get_or_create(
                    user=user,
                    property=property_obj
                )

            return property_obj

        except Property.DoesNotExist:
            raise NotFound("Property not found")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context





class PropertyEnquiryCreateView(generics.CreateAPIView):
    queryset = PropertyEnquiry.objects.all()
    serializer_class = PropertyEnquirySerializer

    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):

        user = request.user

        if not user or not user.is_authenticated:
            return Response(
                {"message": "User needs to login"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        try:
            property_hash = request.data.get("property_hash_id")

            if not property_hash:
                return Response(
                    {"error": "property_hash_id is required"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # -------------------------------
            # ✅ DECODE HASH → REAL ID
            # -------------------------------
            decoded = hashids.decode(property_hash)

            if not decoded:
                return Response(
                    {"error": "Invalid property ID"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            property_id = decoded[0]

            # -------------------------------
            # ✅ GET PROPERTY + OWNER
            # -------------------------------
            property_obj = Property.objects.select_related("owner").filter(id=property_id).first()

            if not property_obj:
                return Response(
                    {"error": "Property not found"},
                    status=status.HTTP_404_NOT_FOUND
                )

            # -------------------------------
            # ✅ CREATE ENQUIRY
            # -------------------------------
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)

            serializer.save(
                user=user,
                property=property_obj,
                owner=property_obj.owner,
                # property_hash_id=property_hash
            )

            return Response(
                {
                    "message": "Enquiry submitted successfully",
                    "data": serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        except AuthenticationFailed as e:
            return Response(
                {
                    "detail": str(e),
                    "code": "user_not_found"
                },
                status=status.HTTP_401_UNAUTHORIZED
            )

from uuid import UUID
from itertools import chain

class RelatedPropertiesAPIView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request, uuid_id):
        try:
            uuid_obj = UUID(str(uuid_id))
        except ValueError:
            return Response(
                {"error": "Invalid UUID"},
                status=400
            )

        current_property = None

        obj = Property.objects.select_related(
            "category",
            "purpose"
        ).filter(
            id=uuid_obj,
            deleted=False
        ).first()

        if obj:
            current_property = obj

        if not current_property:

            obj = AgentProperty.objects.select_related(
                "category",
                "purpose"
            ).filter(
                id=uuid_obj,
                deleted=False,
                secret=False
            ).first()

            if obj:
                current_property = obj

        if not current_property:
            return Response(
                {"error": "Property not found"},
                status=404
            )

        user_related = Property.objects.filter(
            category=current_property.category,
            purpose=current_property.purpose,
            deleted=False
        ).exclude(
            id=current_property.id   
        ).select_related(
            "user"
        ).prefetch_related(
            "images"
        ).filter(
            expiry_date__gte=timezone.now()
        )

        agent_related = AgentProperty.objects.filter(
            category=current_property.category,
            purpose=current_property.purpose,
            deleted=False,
            secret=False
        ).exclude(
            id=current_property.id   
        ).select_related(
            "agent"
        )

        combined = list(chain(user_related, agent_related))

        combined.sort(
            key=lambda x: x.created_at,
            reverse=True
        )

        combined = combined[:10]
        serializer = CombinedPropertyListSerializer(
            combined,
            many=True,
            context={
                "request": request,
                "wishlist_ids": set()
            }
        )

        return Response({
            "count": len(combined),
            "data": serializer.data
        })


class ContactCreateAPIView(APIView):

    def post(self,request):
        serializer = ContactSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(
                {
                    "message":"Content submitted successfully",
                    "data":serializer.data
                },
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    

class BlogListingAPIView(APIView):

    authentication_classes = []     
    permission_classes = [AllowAny]

    def get(self,request):
        blogs = Blog.objects.all().order_by("-date")
        serializer = BlogListSerializer(
            blogs,
            many=True,
            context = {"request":request}
        )

        return Response(serializer.data,status=status.HTTP_200_OK)


class SingleBlogAPIView(RetrieveAPIView):

    authentication_classes = []     
    permission_classes = [AllowAny]

    queryset = Blog.objects.all()
    serializer_class = SingleBlogSerializer
    lookup_field = "id"






class BlogByCategoryAPIView(ListAPIView):

    authentication_classes = []     #
    permission_classes = [AllowAny]

    serializer_class = BlogListSerializer

    def get_queryset(self):
        queryset = Blog.objects.select_related("category")

        category = self.request.query_params.get("category")

        if category:
            queryset = queryset.filter(
                category__name__iexact=category
            )

        return queryset
    


class BlogNameSearchAPIView(ListAPIView):

    authentication_classes = []     # ✅ allow without login
    permission_classes = [AllowAny]
    serializer_class = BlogListSerializer

    def get_queryset(self):
        name = self.request.query_params.get("name")

        if name:
            return Blog.objects.filter(
                blog_head__icontains=name
            )

        return Blog.objects.none()



class BulkWishlistDeleteAPIView(APIView):
    
    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def delete(self, request):

        user = request.user   
        deleted_count, _ = Wishlist.objects.filter(user=user).delete()

        return Response(
            {
                "message": "Wishlist cleared successfully",
                "deleted_items": deleted_count
            },
            status=status.HTTP_200_OK
        )


class WishlistFilterAPIView(APIView):

    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user
        purpose_name = request.query_params.get("purpose")
        wishlist_qs = Wishlist.objects.filter(user_id=user.id)

        property_ids = list(
            wishlist_qs.values_list("property_uuid", flat=True)
        )

        property_ids = [pid for pid in property_ids if pid]

        wishlist_ids = set(str(pid) for pid in property_ids)
        user_properties = Property.objects.filter(
            id__in=property_ids,
            deleted=False
        ).select_related(
            "user",
            "purpose",
            "category"
        ).prefetch_related(
            "images"
        )
        agent_properties = AgentProperty.objects.filter(
            id__in=property_ids,
            deleted=False,
            secret=False
        ).select_related(
            "agent",
            "purpose",
            "category"
        )
        combined = list(user_properties) + list(agent_properties)
        if purpose_name and purpose_name.strip().lower() != "all":

            purpose_name = purpose_name.strip().lower()

            combined = [
                obj for obj in combined
                if obj.purpose and obj.purpose.name.lower() == purpose_name
            ]

        results = []

        for obj in combined:

            results.append({

                "id": str(obj.id),
                "property_type": "user" if isinstance(obj, Property) else "agent",

                "label": obj.label,
                "city": obj.city,
                "perprice": getattr(obj, "perprice", None),
                "price": obj.price,
                "sq_ft": str(getattr(obj, "sq_ft", "")),
                "land_area": obj.land_area,
                "owner": (
                    obj.owner if isinstance(obj, Property) and obj.owner
                    else getattr(obj, "user", None)
                ),

                "whatsapp": getattr(obj, "whatsapp", None),
                "phone": getattr(obj, "phone", None),
                "location": obj.location,
                "images": (
                    [img.image.url for img in obj.images.all()]
                    if hasattr(obj, "images") and obj.images.exists()
                    else ([obj.image.url] if getattr(obj, "image", None) else [])
                ),
                "is_wishlisted": str(obj.id) in wishlist_ids,
            })

        return Response(results, status=status.HTTP_200_OK)
    

from decimal import Decimal, InvalidOperation

class WishlistSortingAPIView(APIView):

    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user
        sort_by = request.query_params.get("sort", "default")
        wishlist_qs = Wishlist.objects.filter(user_id=user.id)

        wishlist_ids = set(
            str(i) for i in wishlist_qs.values_list(
                "property_uuid", flat=True
            )
        )

        user_properties = Property.objects.filter(
            id__in=wishlist_ids,
            deleted=False
        )

        agent_properties = AgentProperty.objects.filter(
            id__in=wishlist_ids,
            deleted=False,
            secret=False
        )

        properties = list(user_properties) + list(agent_properties)

        def safe_price(obj):

            try:
                raw_price = str(obj.price or "").strip().lower()

                if not raw_price:
                    return Decimal("0")
                price = (
                    raw_price
                    .replace(",", "")
                    .replace("₹", "")
                    .replace("rs.", "")
                    .replace("rs", "")
                    .strip()
                )
                pattern = re.compile(
                    r"(\d+(?:\.\d+)?)\s*"
                    r"(crores?|cr|c|"
                    r"lakhs?|lacs?|lac|lakh|l|lacks|"
                    r"thousands?|thousand|"
                    r"kilo|k)?",
                    re.IGNORECASE
                )

                matches = list(pattern.finditer(price))

                if not matches:
                    try:
                        return Decimal(price)
                    except (InvalidOperation, ValueError):
                        return Decimal("0")

                total = Decimal("0")
                found_number = False

                for match in matches:

                    number_text = match.group(1)

                    if not number_text:
                        continue

                    amount = Decimal(number_text)
                    unit = (match.group(2) or "").lower()

                    if unit in (
                        "c", "cr", "crore", "crores"
                    ):
                        amount *= Decimal("10000000")

                    elif unit in (
                        "l", "lac", "lacs",
                        "lakh", "lakhs"
                    ):
                        amount *= Decimal("100000")

                    elif unit in (
                        "k", "kilo",
                        "thousand", "thousands"
                    ):
                        amount *= Decimal("1000")

                    total += amount
                    found_number = True

                return total if found_number else Decimal("0")

            except (InvalidOperation, ValueError, TypeError):
                return Decimal("0")
            
        def has_invalid_price(obj):
            price = str(obj.price or "").strip().lower()

            if price in ("n/a", "na", "n.a.", "n.a", ""):
                return True

            return safe_price(obj) <= Decimal("0")

        if sort_by == "latest":
            properties.sort(
                key=lambda x: x.created_at,
                reverse=True
            )

        elif sort_by == "price_low_to_high":
            properties.sort(
                key=lambda x: (
                    has_invalid_price(x),
                    safe_price(x)
                )
            )

        elif sort_by == "price_high_to_low":
            properties.sort(
                key=lambda x: (
                    has_invalid_price(x),
                    -safe_price(x)
                )
            )

        results = []

        for obj in properties:

            results.append({
                "id": str(obj.id),
                "property_type": (
                    "user"
                    if isinstance(obj, Property)
                    else "agent"
                ),
                "label": obj.label,
                "city": obj.city,
                "perprice": getattr(obj, "perprice", None),
                "price": obj.price,
                "sq_ft": str(getattr(obj, "sq_ft", "")),
                "land_area": obj.land_area,
                "owner": (
                    getattr(obj, "owner", "")
                    if isinstance(obj, AgentProperty)
                    else (
                        obj.owner if obj.owner else None
                    )
                ),
                "whatsapp": getattr(obj, "whatsapp", None),
                "phone": getattr(obj, "phone", None),
                "location": obj.location,

                "images": (
                    [img.image.url for img in obj.images.all()]
                    if hasattr(obj, "images") and obj.images.exists()
                    else (
                        [obj.image.url]
                        if getattr(obj, "image", None)
                        else []
                    )
                ),

                "is_wishlisted": str(obj.id) in wishlist_ids,
            })

        return Response(
            results,
            status=status.HTTP_200_OK
        )



class UserProfileUpdateView(APIView):

    authentication_classes = [UserJWTAuthentication]  
    permission_classes = [IsAuthenticated]            
    def put(self, request):

        user = request.user   

        serializer = UserProfileUpdateSerializer(
            data=request.data,
            partial=True
        )

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        serializer.update(user, serializer.validated_data)

        return Response(
            {"message": "Profile updated successfully"},
            status=200
        )




class MyActivityView(APIView):

    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        # ✅ Wishlist count
        wishlist_count = Wishlist.objects.filter(
            user=user
        ).count()

        # ✅ Enquiries count
        property_enquiries_count = PropertyEnquiry.objects.filter(
            user=user
        ).count()

        agent_property_enquiries_count = AgentPropertyEnquiry.objects.filter(
            user=user
        ).count()

        enquiries_count = (
            property_enquiries_count +
            agent_property_enquiries_count
        )
        user_profile = UserProfile.objects.filter( user=user ).first()

        if user_profile:  
            properties_listed_count = ( user_profile.total_property_used if user_profile.total_property_used is not None else 0 ) 
        else: 
            user_add = UserCreate.objects.filter( email=user.email ).first() 
            if user_add: 
                properties_listed_count = Property.objects.filter( user=user_add ).count() 
            else: 
                properties_listed_count = 0
        viewed_properties_count = PropertyView.objects.filter(
            user=user
        ).count()

        return Response({
            "wishlist_count": wishlist_count,
            "enquiries_count": enquiries_count,
            "properties_listed_count": properties_listed_count,
            "viewed_properties_count": viewed_properties_count,
        })

class UpdateAgentReviewAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]  # ✅ bypass default auth

    def get_user_from_token(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None

        try:
            token = auth_header.split(" ")[1]

            decoded = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=["HS256"]
            )

            user_id = decoded.get("user_id")

            if not user_id:
                return None

            # ✅ FIX: convert to UUID safely
            user_uuid = uuid.UUID(str(user_id))

            return UserCreate.objects.filter(id=user_uuid).first()

        except Exception:
            return None

    def put(self, request, review_id):

        user = self.get_user_from_token(request)

        if not user:
            return Response({"error": "User not found"}, status=401)

        try:
            review = AgentReview.objects.get(id=review_id)
        except AgentReview.DoesNotExist:
            return Response({"error": "Review not found"}, status=404)

        if review.user != user:
            return Response(
                {"error": "You can edit only your own review"},
                status=403
            )

        rating = request.data.get("rating")
        review_text = request.data.get("review")

        if rating is not None:
            review.rating = rating

        if review_text:
            review.review = review_text

        review.save()

        return Response({
            "message": "Review updated successfully",
            "data": {
                "id": str(review.id),
                "rating": review.rating,
                "review": review.review
            }
        }, status=200)



class DeleteAgentReviewAPIView(APIView):
    authentication_classes = []   # ❌ disable default JWT (important)
    permission_classes = []       # ❌ handle manually

    def get_user_from_token(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None

        try:
            token = auth_header.split(" ")[1]

            decoded = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=["HS256"]
            )

            user_id = decoded.get("user_id")

            # ✅ UUID SAFE QUERY
            return UserCreate.objects.filter(id=user_id).first()

        except Exception as e:
            return None

    def delete(self, request, review_id):

        user = self.get_user_from_token(request)

        if not user:
            return Response(
                {"error": "User not found"},
                status=401
            )

        try:
            review = AgentReview.objects.get(id=review_id)
        except AgentReview.DoesNotExist:
            return Response(
                {"error": "Review not found"},
                status=404
            )

        if review.user != user:
            return Response(
                {"error": "You can delete only your own review"},
                status=403
            )

        review.delete()

        return Response({
            "message": "Review deleted successfully"
        }, status=200)


class ActiveSliderAdsAPIView(ListAPIView):
    serializer_class = SliderAdSerializer
    authentication_classes = []
    permission_classes = []

    def get_queryset(self):
        return SliderAd.objects.filter(is_active=True).order_by('-created_at')


class BannerAdsAPIView(ListAPIView):
    serializer_class = BannerAdSerializer
    authentication_classes = []
    permission_classes = []

    def get_queryset(self):
        return BannerAd.objects.filter(is_active=True).order_by('-created_at')

class AgentDetailAPIView(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_logged_user(self, request):

        auth_header = request.headers.get(
            "Authorization"
        )

        if not auth_header:
            return None

        try:

            token = auth_header.split(" ")[1]

            decoded = AccessToken(token)

            user_id = decoded.get("user_id")

            if not user_id:
                return None

            return UserCreate.objects.filter(
                id=user_id
            ).first()

        except Exception:
            return None
    def get(self, request, agent_id):

        logged_user = self.get_logged_user(
            request
        )

        agent = None

        try:

            uuid_obj = uuid.UUID(agent_id)

            agent = AgentUserProfile.objects.filter(
                id=uuid_obj
            ).first()

        except ValueError:
            pass

        if not agent:

            agent = AgentUserProfile.objects.filter(
                agent_code=agent_id
            ).first()

        if not agent:

            return Response({
                "error": "Agent not found"
            }, status=404)

        agent_data = AgentDetailSerializer(
            agent,
            context={
                "request": request
            }
        ).data

        queryset = AgentProperty.objects.filter(
            agent=agent,
            deleted=False, 
            secret=False
        )

        category = request.GET.get(
            "category"
        )

        if category:

            queryset = queryset.filter(
                category__name__icontains=category
            )

        search = request.GET.get(
            "search"
        )

        if search:

            queryset = queryset.filter(

                Q(label__icontains=search) |

                Q(price__icontains=search) |

                Q(city__icontains=search)

            )

        queryset = queryset.distinct()

        total_properties = queryset.count()

        properties_data = []

        if agent.agent_type in [

            "premium",
            "elite"

        ]:

            queryset = queryset.order_by(
                "-created_at"
            )

            properties_data = AgentPropertySerializer(

                queryset,

                many=True,

                context={
                    "request": request
                }

            ).data
            agent_data["secret_properties"] = bool(
                agent.secret_properties
            )
            wishlist_ids = []
            if logged_user:

                wishlist_ids = list(

                    Wishlist.objects.filter(
                        user=logged_user
                    ).values_list(
                        "property_uuid",
                        flat=True
                    )

                )

                wishlist_ids = [
                    str(i)
                    for i in wishlist_ids
                ]

            for property_data in properties_data:

                property_data["is_wishlist"] = (

                    str(property_data["id"])
                    in wishlist_ids

                )

        reviews = agent_data.get(
            "reviews",
            []
        )

        if logged_user:

            user_review_ids = list(

                AgentReview.objects.filter(

                    user=logged_user,
                    agent=agent

                ).values_list(
                    "id",
                    flat=True
                )
            )

            user_review_ids = [
                str(i)
                for i in user_review_ids
            ]

            for review in reviews:

                review["is_owner"] = (

                    str(review.get("id"))
                    in user_review_ids

                )

        agent_data["properties_count"] = (
            total_properties
        )

        agent_data["properties"] = (
            properties_data
        )

        return Response(
            agent_data,
            status=200
        )



from django.db.models import Q, Value, IntegerField, CharField
from django.db.models.functions import (
    Lower,
    Replace,
    Trim,
    Cast,
    Coalesce,
)


class PropertyFilterAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @staticmethod
    def normalize_text(value):
       
        if value is None:
            return ""

        return re.sub(r"[\s\-_]+", "", str(value).strip().lower())

    @staticmethod
    def normalize_db_field(field_name):
        
        expression = Lower(
            Trim(
                Coalesce(
                    field_name,
                    Value(""),
                    output_field=CharField(),
                )
            )
        )

        for separator in [" ", "-", "_"]:
            expression = Replace(
                expression,
                Value(separator),
                Value(""),
            )

        return expression

    def filter_any_location(self, queryset, value):
       
        normalized_value = self.normalize_text(value)

        if not normalized_value:
            return queryset

        return queryset.filter(
            Q(normalized_city__contains=normalized_value)
            | Q(normalized_district__contains=normalized_value)
            | Q(normalized_state__contains=normalized_value)
        )

    def apply_location_annotations(self, queryset):
       
        return queryset.annotate(
            normalized_city=self.normalize_db_field("city"),
            normalized_district=self.normalize_db_field("district"),
            normalized_state=self.normalize_db_field("state"),
        )

    def apply_filters(self, queryset, request_data):
        

        purpose = request_data.get("purpose")
        category = request_data.get("category")

        state = request_data.get("state")
        district = request_data.get("district")
        city = request_data.get("city")

        min_price = request_data.get("min_price")
        max_price = request_data.get("max_price")

        # Purpose filter
        if purpose and str(purpose).strip().lower() != "all":
            queryset = queryset.filter(
                purpose__name__icontains=str(purpose).strip()
            )

        # Category filter
        if category and str(category).strip().lower() != "all":
            queryset = queryset.filter(
                category__name__icontains=str(category).strip()
            )

        
        for location in [state, district, city]:
            if location and str(location).strip().lower() != "all":
                queryset = self.filter_any_location(queryset, location)

       
        if min_price not in (None, "") or max_price not in (None, ""):
            try:
                min_value = (
                    int(min_price)
                    if min_price not in (None, "")
                    else None
                )

                max_value = (
                    int(max_price)
                    if max_price not in (None, "")
                    else None
                )

            except (ValueError, TypeError):
                raise ValueError("Prices must be valid integers.")

            if (
                min_value is not None
                and max_value is not None
                and min_value > max_value
            ):
                raise ValueError("min_price cannot exceed max_price.")

            queryset = queryset.annotate(
                price_int=Cast("price", IntegerField())
            )

            if min_value is not None:
                queryset = queryset.filter(price_int__gte=min_value)

            if max_value is not None:
                queryset = queryset.filter(price_int__lte=max_value)

        return queryset

    def post(self, request):
        
        user_queryset = (
            Property.objects
            .filter(deleted=False)
            .select_related("category", "purpose", "user")
            .prefetch_related("images", "amenities")
        )

       
        agent_queryset = (
            AgentProperty.objects
            .filter(deleted=False,secret=False)
            .select_related("category", "purpose", "agent")
            .prefetch_related("images", "amenities")
        )

       
        user_queryset = self.apply_location_annotations(user_queryset)
        agent_queryset = self.apply_location_annotations(agent_queryset)

       
        try:
            user_queryset = self.apply_filters(
                user_queryset,
                request.data,
            )

            agent_queryset = self.apply_filters(
                agent_queryset,
                request.data,
            )

        except ValueError as exc:
            return Response(
                {"error": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Order both querysets by newest first
        user_queryset = user_queryset.order_by("-created_at")
        agent_queryset = agent_queryset.order_by("-created_at")

        # Serialize user properties
        user_properties = list(user_queryset)
        user_serializer = PropertyCardSerializer(
            user_properties,
            many=True,
            context={"request": request},
        )

        # Serialize agent properties
        agent_properties = list(agent_queryset)
        agent_serializer = AgentPropertyCardSerializer(
            agent_properties,
            many=True,
            context={"request": request},
        )

        # Combine both results and maintain global newest-first ordering
        combined_results = []

        for obj, serialized_data in zip(
            user_properties,
            user_serializer.data,
        ):
            combined_results.append(
                (obj.created_at, dict(serialized_data))
            )

        for obj, serialized_data in zip(
            agent_properties,
            agent_serializer.data,
        ):
            combined_results.append(
                (obj.created_at, dict(serialized_data))
            )

        combined_results.sort(
            key=lambda item: item[0],
            reverse=True,
        )

        data = [item[1] for item in combined_results]

        return Response(
            {
                "count": len(data),
                "data": data,
            },
            status=status.HTTP_200_OK,
        )



from decimal import Decimal, InvalidOperation
from itertools import chain


class PropertySearchAPIView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]
    PRICE_PATTERN = re.compile(
        r"(?<![\w.])"
        r"(\d[\d,]*(?:\.\d+)?)"
        r"\s*"
        r"(crores?|cr|c|lakhs?|lacs?|lacks?|lack|l|"
        r"thousands?|thousand|k|hundreds?|h)?"
        r"(?!\w)",
        re.IGNORECASE
    )

    PRICE_MULTIPLIERS = {
        "": Decimal("1"),

        "c": Decimal("10000000"),
        "cr": Decimal("10000000"),
        "crore": Decimal("10000000"),
        "crores": Decimal("10000000"),

        "l": Decimal("100000"),
        "lac": Decimal("100000"),
        "lacs": Decimal("100000"),
        "lack": Decimal("100000"),
        "lacks": Decimal("100000"),
        "lakh": Decimal("100000"),
        "lakhs": Decimal("100000"),

        "k": Decimal("1000"),
        "thousand": Decimal("1000"),
        "thousands": Decimal("1000"),

        "h": Decimal("100"),
        "hundred": Decimal("100"),
        "hundreds": Decimal("100"),
    }

    @classmethod
    def get_price_parts(cls, value):
        

        if value is None:
            return []

        value = str(value).strip().lower()

        if not value:
            return []

        value = value.replace("₹", "")
        value = re.sub(
            r"\b(?:rs\.?|inr|rupees?)\b",
            "",
            value,
            flags=re.IGNORECASE
        )

        parts = []

        for match in cls.PRICE_PATTERN.finditer(value):
            number_text = match.group(1).replace(",", "")
            unit = (match.group(2) or "").lower()

            try:
                amount = Decimal(number_text)
                multiplier = cls.PRICE_MULTIPLIERS.get(unit)

                if multiplier is not None:
                    parts.append(amount * multiplier)

            except (InvalidOperation, ValueError):
                continue

        return parts

    @classmethod
    def normalize_price(cls, value):
        
        parts = cls.get_price_parts(value)

        if not parts:
            return None

        return sum(parts, Decimal("0"))

    @classmethod
    def extract_price(cls, raw_input):
        
        matches = list(cls.PRICE_PATTERN.finditer(raw_input))

        if not matches:
            return None, raw_input

        price_values = []
        remaining_parts = []
        last_position = 0

        for match in matches:
            token = match.group(0).strip()

            if not cls.get_price_parts(token):
                continue

            price_values.append(token)

            remaining_parts.append(
                raw_input[last_position:match.start()]
            )

            last_position = match.end()

        if not price_values:
            return None, raw_input

        remaining_parts.append(raw_input[last_position:])

        text_query = " ".join(remaining_parts)
        text_query = re.sub(r"\s+", " ", text_query).strip()

        return price_values, text_query

    @classmethod
    def price_matches(cls, stored_price, searched_prices):
        
        stored_parts = cls.get_price_parts(stored_price)

        if not stored_parts:
            return False

        stored_total = sum(stored_parts, Decimal("0"))

        searched_parts = []

        for searched_price in searched_prices:
            searched_parts.extend(
                cls.get_price_parts(searched_price)
            )

        if not searched_parts:
            return False

        searched_total = sum(searched_parts, Decimal("0"))

        if stored_total == searched_total:
            return True

        for start in range(len(stored_parts)):
            subtotal = Decimal("0")

            for end in range(start, len(stored_parts)):
                subtotal += stored_parts[end]

                if subtotal == searched_total:
                    return True

        return False

    
    @classmethod
    def price_starts_with(cls, stored_price, search_number):
        if stored_price is None:
            return False

        stored_price = str(stored_price).strip().lower()
        search_number = str(search_number).strip().replace(",", "")

        if not search_number:
            return False

        pattern = (
            r"(?<![\w.])"
            + re.escape(search_number)
            + r"\d*(?:\.\d+)?\s*"
            + r"(?:crores?|cr|c|lakhs?|lacs?|lacks?|lack|l|"
              r"thousands?|thousand|k|hundreds?|h)?"
            + r"(?!\w)"
        )

        if re.search(pattern, stored_price, re.IGNORECASE):
            return True

        numeric_price = re.sub(r"[^\d.]", "", stored_price)

        if numeric_price.startswith(search_number):
            return True

        return False


    def get(self, request):

        raw_input = request.query_params.get(
            "label", ""
        ).strip().lower()

        searched_prices, text_query = self.extract_price(raw_input)

        search_words = text_query.split()

        user_properties = Property.objects.filter(
            deleted=False
        ).select_related(
            "user",
            "category",
            "purpose"
        ).prefetch_related(
            "images"
        )

        agent_properties = AgentProperty.objects.filter(
            deleted=False,
            secret=False
        ).select_related(
            "agent",
            "category",
            "purpose"
        ).prefetch_related(
            "images"
        )

        for word in search_words:

            escaped_word = re.escape(word)
            word_prefix_regex = rf"(^|\W){escaped_word}"

            user_properties = user_properties.filter(
                Q(label__iregex=word_prefix_regex)
                | Q(city__iregex=word_prefix_regex)
                | Q(district__iregex=word_prefix_regex)
                | Q(state__iregex=word_prefix_regex)
            )

            agent_properties = agent_properties.filter(
                Q(label__iregex=word_prefix_regex)
                | Q(city__iregex=word_prefix_regex)
                | Q(district__iregex=word_prefix_regex)
                | Q(state__iregex=word_prefix_regex)
            )

        combined = list(
            chain(user_properties, agent_properties)
        )

        
        if searched_prices:
            plain_number_search = (
                len(searched_prices) == 1
                and re.fullmatch(
                    r"\s*[\d,]+(?:\.\d+)?\s*",
                    searched_prices[0]
                )
            )

            if plain_number_search:

                search_number = (
                    searched_prices[0]
                    .replace(",", "")
                    .strip()
                )

                combined = [
                    property_obj
                    for property_obj in combined
                    if self.price_starts_with(
                        getattr(property_obj, "price", None),
                        search_number
                    )
                ]

            else:

                combined = [
                    property_obj
                    for property_obj in combined
                    if self.price_matches(
                        getattr(property_obj, "price", None),
                        searched_prices
                    )
                ]


        combined.sort(
            key=lambda obj: obj.created_at,
            reverse=True
        )

        wishlist_ids = set()

        auth = request.headers.get("Authorization")

        if auth:
            try:
                token_parts = auth.split()

                if len(token_parts) >= 2:

                    token = token_parts[1]

                    decoded = jwt.decode(
                        token,
                        settings.SECRET_KEY,
                        algorithms=["HS256"]
                    )

                    user_id = decoded.get("user_id")

                    if user_id:
                        wishlist_ids = set(
                            str(value)
                            for value in Wishlist.objects.filter(
                                user_id=user_id
                            ).values_list(
                                "property_uuid",
                                flat=True
                            )
                        )

            except Exception:
                pass

        serializer = CombinedPropertyListSerializer(
            combined,
            many=True,
            context={
                "request": request,
                "wishlist_ids": wishlist_ids
            }
        )

        return Response({
            "count": len(combined),
            "data": serializer.data
        })


class PropertyEnquiryByUserAPIView(APIView):

    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]


    def get(self, request):

        user = request.user

        # enquiries received on properties owned by logged-in user
        enquiries = PropertyEnquiry.objects.filter(
            owner=user
        ).select_related(
            "user",
            "property"
        ).order_by("-created_at")


        serializer = PropertyEnquirySerializer(
            enquiries,
            many=True
        )

        return Response(
            {
                # "status": True,
                # "count": enquiries.count(),
                "data": serializer.data
            },
            status=200
        )


from math import radians, sin, cos, sqrt, atan2
from .models import Property
from .serializers import PropertySerializer


class NearbyPropertyAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    # ---------------------------
    # HAVERSINE FUNCTION
    # ---------------------------
    def haversine(self, lat1, lon1, lat2, lon2):
        R = 6371  # KM
        dlat = radians(lat2 - lat1)
        dlon = radians(lon2 - lon1)

        a = sin(dlat / 2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2)**2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))

        return R * c

    # ---------------------------
    # EXTRACT LAT/LNG FROM URL
    # ---------------------------
    def extract_lat_lng(self, url):
        lat = lng = None

        if not url:
            return None, None

        # Pattern 1: @LAT,LNG
        match = re.search(r"@([0-9.\-]+),([0-9.\-]+)", url)
        if match:
            lat = float(match.group(1))
            lng = float(match.group(2))
            return lat, lng

        # Pattern 2: !2dLONG!3dLAT
        match = re.search(r"!2d([0-9.\-]+)!3d([0-9.\-]+)", url)
        if match:
            lng = float(match.group(1))
            lat = float(match.group(2))
            return lat, lng

        return None, None

    # ---------------------------
    # MAIN API
    # ---------------------------
    def get(self, request):

        # ✅ USER LOCATION
        try:
            user_lat = float(request.GET.get("lat"))
            user_lng = float(request.GET.get("lng"))
        except (TypeError, ValueError):
            return Response({"error": "lat & lng required"}, status=400)

        # ✅ OPTIONAL RADIUS (KM)
        radius = request.GET.get("radius")
        radius = float(radius) if radius else None

        properties = Property.objects.all()

        results = []

        for prop in properties:

            lat, lng = self.extract_lat_lng(prop.location)

            if lat is None or lng is None:
                continue

            distance = self.haversine(user_lat, user_lng, lat, lng)

            # ✅ APPLY RADIUS FILTER
            if radius and distance > radius:
                continue

            results.append((prop, distance))

        # ✅ SORT BY NEAREST
        results.sort(key=lambda x: x[1])

        results = results[:20]

        props = [item[0] for item in results]

        serializer = PropertySerializer(
            props,
            many=True,
            context={"request": request}
        ).data

        # ✅ ADD DISTANCE INTO RESPONSE
        final_data = []
        for i, item in enumerate(serializer):
            item["distance_km"] = round(results[i][1], 2)
            final_data.append(item)

        return Response({
            # "status": True,
            # "count": len(final_data),
            "data": final_data
        })

class AgentSearchAPIView(ListAPIView):
    serializer_class = AgentListFrontendSerializer
    permission_classes = [AllowAny]
    authentication_classes = []

    def get_queryset(self):
        queryset = AgentUserProfile.objects.all()

        search = self.request.query_params.get("search", "").strip()
        username = self.request.query_params.get("username", "").strip()
        city = self.request.query_params.get("city", "").strip()
        agent_type = self.request.query_params.get("agent_type", "").strip()

        if search:
            queryset = queryset.filter(
                Q(username__icontains=search) |
                Q(city__icontains=search) |
                Q(agent_type__icontains=search)
            )

        if username:
            queryset = queryset.filter(username__icontains=username)

        if city:
            queryset = queryset.filter(city__icontains=city)

        if agent_type:
            queryset = queryset.filter(agent_type__iexact=agent_type)

        return queryset.order_by("-created_at")


class AgentCityListAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):

        cities = (
            AgentUserProfile.objects
            .filter(is_agent=True, is_active=True)  # ✅ only active agents
            .exclude(city__isnull=True)
            .exclude(city__exact="")
            .values_list("city", flat=True)
            .distinct()
            .order_by("city")
        )

        return Response({
            "cities": list(cities)
        })

    def post(self, request):

        city = request.data.get("city")

        #  VALIDATION
        if not city or not str(city).strip():
            return Response({
                "count": 0,
                "data": [],
                "message": "City is required"
            })

        city = str(city).strip()

        # BASE QUERY (ONLY ACTIVE AGENTS)
        queryset = AgentUserProfile.objects.filter(
            is_agent=True,
            is_active=True
        )

        # SMART FILTER (CASE-INSENSITIVE + SAFE)
        queryset = queryset.filter(
            city__icontains=city
        )

        queryset = queryset.order_by("-created_at")

        #  NO RESULT HANDLING
        if not queryset.exists():
            return Response({
                "count": 0,
                "data": [],
                "message": "No agents found for this city"
            })

        # SERIALIZER
        serializer = AgentListFrontendSerializer(
            queryset,
            many=True,
            context={"request": request}
        )

        return Response({
            # "count": queryset.count(),
            "data": serializer.data
        })

class EnquiryDetailAPIView(APIView):

    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]


    def get(self, request, enquiry_id):

        try:
            enquiry = PropertyEnquiry.objects.select_related(
                "property",
                "owner",
                "user"
            ).prefetch_related(
                "property__images"
            ).get(
                id=enquiry_id
            )

        except PropertyEnquiry.DoesNotExist:
            return Response(
                {"error": "Enquiry not found"},
                status=status.HTTP_404_NOT_FOUND
            )


        # ---------------------------------
        # only property owner can view
        # ---------------------------------
        if enquiry.owner != request.user:
            return Response(
                {
                    "error": "Unauthorized"
                },
                status=status.HTTP_403_FORBIDDEN
            )


        serializer = EnquiryDetailSerializer(
            enquiry,
            context={
                "request": request
            }
        )

        return Response({
            "status": True,
            "data": serializer.data
        })
    





def normalize_location_key(value):
    if value is None:
        return ""
    return re.sub(
        r"[\s_-]+",
        "",
        str(value).strip().lower()
    )


def normalize_location_value(value):

    if value is None:
        return ""

    value = str(value).strip()

    if not value:
        return ""

    normalized = normalize_location_key(value)
    invalid_values = {
        "na",
        "n/a",
        "null",
        "none",
        "nil",
        "n.a.",
        "notavailable",
        "notapplicable",
        "undefined",
    }

    if normalized in invalid_values:
        return ""

    if re.fullmatch(r"legacycity\d*", normalized):
        return ""

    return value



def normalize_location_key(value):
    """
    Create a common key for matching equivalent location names.
    """

    if value is None:
        return ""

    return re.sub(
        r"[\s_-]+",
        "",
        str(value).strip().casefold()
    )


def normalize_location_value(value):
    if value is None:
        return ""

    value = str(value).strip()

    if not value:
        return ""

    normalized = normalize_location_key(value)

    invalid_values = {
        "",
        "na",
        "n/a",
        "null",
        "none",
        "nil",
        "n.a.",
        "notavailable",
        "notapplicable",
        "undefined",
    }

    if normalized in invalid_values:
        return ""

    if re.fullmatch(r"legacycity\d*", normalized):
        return ""

    return value


class PropertyFilterOptionsAPIView(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):

        categories = list(
            Category.objects.values(
                "id",
                "name"
            ).order_by("name")
        )

        
        purposes = list(
            Purpose.objects.values(
                "id",
                "name"
            ).order_by("name")
        )

        location_map = {}

        user_properties = Property.objects.filter(
            deleted=False
        ).values(
            "state",
            "district",
            "city"
        ).order_by(
            "state",
            "district",
            "city"
        )

        agent_properties = AgentProperty.objects.filter(
            deleted=False,
            secret=False
        ).values(
            "state",
            "district",
            "city"
        ).order_by(
            "state",
            "district",
            "city"
        )

        all_properties = (
            list(user_properties)
            + list(agent_properties)
        )
        for item in all_properties:

            state = normalize_location_value(
                item.get("state")
            )

            district = normalize_location_value(
                item.get("district")
            )

            city = normalize_location_value(
                item.get("city")
            )

            if not state or not district or not city:
                continue

            state_key = normalize_location_key(state)
            district_key = normalize_location_key(district)
            city_key = normalize_location_key(city)

            if state_key not in location_map:
                location_map[state_key] = {
                    "name": state,
                    "districts": {}
                }

            districts_map = location_map[state_key]["districts"]

            if district_key not in districts_map:
                districts_map[district_key] = {
                    "name": district,
                    "cities": {}
                }

            cities_map = districts_map[district_key]["cities"]

            if city_key not in cities_map:
                cities_map[city_key] = city
        states_data = []

        for state_data in location_map.values():

            districts_data = []

            for district_data in state_data["districts"].values():

                cities_data = sorted(
                    district_data["cities"].values(),
                    key=str.casefold
                )

                districts_data.append({
                    "name": district_data["name"],
                    "cities": cities_data
                })

            districts_data.sort(
                key=lambda item: item["name"].casefold()
            )

            states_data.append({
                "name": state_data["name"],
                "districts": districts_data
            })

        states_data.sort(
            key=lambda item: item["name"].casefold()
        )

        return Response({
            "categories": categories,
            "purposes": purposes,
            "locations": states_data
        })



class CityDistrictFilterAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):

        city = request.GET.get("city")
        district = request.GET.get("district")

        queryset = Property.objects.all()

        if city:
            queryset = queryset.filter(city__iexact=city.strip())

        if district:
            queryset = queryset.filter(district__iexact=district.strip())

        cities = list(
            queryset.values_list("city", flat=True)
            .exclude(city__isnull=True)
            .exclude(city__exact="")
            .distinct()
        )

        districts = list(
            queryset.values_list("district", flat=True)
            .exclude(district__isnull=True)
            .exclude(district__exact="")
            .distinct()
        )

        return Response({
            # "status": True,
            "cities": cities,
            "districts": districts
        })

class RecentEnquiryAPIView(APIView):

    permission_classes = [IsAuthenticated]
    authentication_classes = [UserJWTAuthentication]

    def get(self, request):
        user = request.user
        property_enquiries = (
            PropertyEnquiry.objects
            .select_related(
                "property",
                "property__user"
            )
            .filter(user=user)
            .order_by("-created_at")
        )
        agent_enquiries = (
            AgentPropertyEnquiry.objects
            .select_related(
                "property",
                "property__agent"
            )
            .filter(user=user)
            .order_by("-created_at")
        )
        property_data = RecentEnquirySerializer(
            property_enquiries,
            many=True
        ).data
        agent_data = RecentAgentEnquirySerializer(
            agent_enquiries,
            many=True
        ).data

        for item in property_data:

            item["enquiry_type"] = "property"

        for item in agent_data:

            item["enquiry_type"] = "agent_property"
        combined_data = list(
            chain(property_data, agent_data)
        )
        combined_data.sort(
            key=lambda x: x["created_at"],
            reverse=True
        )
        combined_data = combined_data[:10]

        return Response({

            "count": len(combined_data),

            "data": combined_data

        }, status=status.HTTP_200_OK)

class AgentPropertyLocationAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, agent_id):
        agent = None

        try:
            uuid_obj = uuid.UUID(agent_id)
            agent = AgentUserProfile.objects.filter(id=uuid_obj).first()
        except ValueError:
            pass

        if not agent:
            agent = AgentUserProfile.objects.filter(agent_code=agent_id).first()

        if not agent:
            return Response({"error": "Agent not found"}, status=404)
        queryset = AgentProperty.objects.filter(agent=agent)

        city = request.GET.get("city")
        if not city:
            cities = list(
                queryset.exclude(city__isnull=True)
                .exclude(city__exact="")
                .values_list("city", flat=True)
                .distinct()
            )

            return Response({
                "agent_id": str(agent.id),
                "cities": cities
            })

        queryset = queryset.filter(city__icontains=city)

        queryset = queryset.order_by("-created_at")

        serializer = AgentPropertySerializer(
            queryset,
            many=True,
            context={"request": request}
        )

        return Response({
            "agent_id": str(agent.id),
            "selected_city": city,
            "count": queryset.count(),
            "data": serializer.data
        })
    



class AgentPropertyCityFilterAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, agent_id):

        agent = None

        try:
            uuid_obj = uuid.UUID(agent_id)
            agent = AgentUserProfile.objects.filter(
                id=uuid_obj
            ).first()
        except ValueError:
            pass

        if not agent:
            agent = AgentUserProfile.objects.filter(
                agent_code=agent_id
            ).first()


        if not agent:
            return Response(
                {"error": "Agent not found"},
                status=404
            )

        if agent.agent_type not in ["premium", "elite"]:
            return Response({
                "agent_type": agent.agent_type,
                "cities": [],
                "message": "City filters only available for premium/elite agents"
            })


        cities = (
            AgentProperty.objects.filter(
                agent=agent,
                deleted=False,
                secret=False
            )
            .exclude(city__isnull=True)
            .exclude(city__exact="")
            .annotate(
                clean_city=Lower(Trim("city"))
            )
            .exclude(
                clean_city__startswith="legacy city"
            )
            .exclude(
                clean_city="n/a"
            )
            .order_by("clean_city")              
            .values_list("city", flat=True)
            .distinct()
        )


        return Response({
            "agent_id": str(agent.id),
            "agent_name": agent.username,
            "agent_type": agent.agent_type,
            "cities": list(cities)
        })

    def post(self, request, agent_id):

        city = request.data.get("city")

        if not city:
            return Response({
                "error":"city is required"
            }, status=400)


        agent = None

        try:
            uuid_obj = uuid.UUID(agent_id)
            agent = AgentUserProfile.objects.filter(
                id=uuid_obj
            ).first()

        except ValueError:
            pass


        if not agent:
            agent = AgentUserProfile.objects.filter(
                agent_code=agent_id
            ).first()


        if not agent:
            return Response(
                {"error":"Agent not found"},
                status=404
            )


        queryset = AgentProperty.objects.filter(
            agent=agent,
            deleted=False,
            secret=False
        ).annotate(
            clean_city=Lower(Trim("city"))
        ).filter(
            clean_city=city.strip().lower()
        ).order_by("-created_at")


        serializer = AgentPropertySerializer(
            queryset,
            many=True,
            context={"request": request}
        )


        return Response({
            "agent_id": str(agent.id),
            "selected_city": city,
            "count": queryset.count(),
            "properties": serializer.data
        })
    


class AgentPropertySearchAPIView(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_agent(self, agent_id):

        agent = None
        try:

            uuid_obj = uuid.UUID(agent_id)

            agent = AgentUserProfile.objects.filter(
                id=uuid_obj
            ).first()

        except ValueError:
            pass

        if not agent:

            agent = AgentUserProfile.objects.filter(
                agent_code=agent_id
            ).first()

        return agent

    def get(self, request, agent_id):
        search = request.GET.get(
            "search",
            ""
        ).strip()

        category = request.GET.get(
            "category",
            ""
        ).strip()
        agent = self.get_agent(agent_id)

        if not agent:

            return Response({
                "error": "Agent not found"
            }, status=404)

        if agent.agent_type not in [
            "premium",
            "elite"
        ]:

            return Response({
                "agent_type": agent.agent_type,
                "properties": [],
                "message": "Search only available for premium/elite agents"
            })

        queryset = AgentProperty.objects.filter(
            deleted=False,
            secret=False
        ).select_related(
            "category",
            "subcategory",
            "purpose",
            "agent"
        ).prefetch_related(
            "images"
        ).filter(
            agent=agent
        )
        
        if search:
            normalized_search = search.lower().replace(" ", "").strip()

            queryset = queryset.annotate(
                normalized_city=Replace(
                    Lower("city"), Value(" "), Value("")
                ),
                normalized_district=Replace(
                    Lower("district"), Value(" "), Value("")
                ),
                normalized_state=Replace(
                    Lower("state"), Value(" "), Value("")
                ),
            ).filter(
                Q(label__icontains=search)
                | Q(price__icontains=search)
                | Q(normalized_city__contains=normalized_search)
                | Q(normalized_district__contains=normalized_search)
                | Q(normalized_state__contains=normalized_search)
            )



        if category:

            queryset = queryset.filter(
                category__name__icontains=category
            )
        queryset = queryset.distinct().order_by(
            "-created_at"
        )

        serializer = AgentPropertySerializer(
            queryset,
            many=True,
            context={
                "request": request
            }
        )
        return Response({

            "agent_id": str(agent.id),

            "agent_name": agent.username,

            "agent_type": agent.agent_type,

            # "search": search,

            # "category": category,

            "count": queryset.count(),

            "properties": serializer.data

        })

class CombinedPropertyListAPIView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):

        user_properties = Property.objects.filter(
            deleted=False
        ).select_related(
            "user",
            "category",
            "purpose"
        ).prefetch_related(
            "images"
        )

        agent_properties = AgentProperty.objects.filter(
            deleted=False,
            secret=False
        ).select_related(
            "agent",
            "category",
            "purpose"
        ).prefetch_related(
            "images"
        )

        category = request.GET.get("category")
        purpose = request.GET.get("purpose")
        city = request.GET.get("city")
        search = request.GET.get("search")
        price_range = request.GET.get("price_range")

        if category:

            user_properties = user_properties.filter(
                category__name__icontains=category
            )

            agent_properties = agent_properties.filter(
                category__name__icontains=category
            )

        if purpose:

            user_properties = user_properties.filter(
                purpose__name__icontains=purpose
            )

            agent_properties = agent_properties.filter(
                purpose__name__icontains=purpose
            )

        if city:

            user_properties = user_properties.filter(
                city__icontains=city
            )

            agent_properties = agent_properties.filter(
                city__icontains=city
            )

        if search:

            user_properties = user_properties.filter(
                Q(label__icontains=search) |
                Q(city__icontains=search) |
                Q(price__icontains=search)
            )

            agent_properties = agent_properties.filter(
                Q(label__icontains=search) |
                Q(city__icontains=search) |
                Q(price__icontains=search)
            )

        user_properties = list(user_properties)
        agent_properties = list(agent_properties)

        if price_range:

            user_properties = [
                p for p in user_properties
                if self.check_price_range(
                    p.price,
                    price_range
                )
            ]

            agent_properties = [
                p for p in agent_properties
                if self.check_price_range(
                    p.price,
                    price_range
                )
            ]

        combined = user_properties + agent_properties
        combined.sort(
            key=lambda x: x.created_at,
            reverse=True
        )

        wishlist_ids = set()

        auth = request.headers.get(
            "Authorization"
        )

        if auth:

            try:

                token = auth.split()[1]

                decoded = jwt.decode(
                    token,
                    settings.SECRET_KEY,
                    algorithms=["HS256"]
                )

                user_id = (
                    decoded.get("user_id")
                    or decoded.get("id")
                )

                if user_id:

                    wishlist_ids = set(
                        str(x)
                        for x in Wishlist.objects.filter(
                            user_id=user_id
                        ).values_list(
                            "property_uuid",
                            flat=True
                        )
                    )

            except (
                ExpiredSignatureError,
                InvalidTokenError
            ):
                pass

        for item in combined:
            item.id = str(item.id)

            if hasattr(item, "uuid") and item.uuid:
                item.uuid = str(item.uuid)

        serializer = CombinedPropertyListSerializer(
            combined,
            many=True,
            context={
                "request": request,
                "wishlist_ids": wishlist_ids
            }
        )

        return Response({
            "count": len(combined),
            "data": serializer.data
        })

    def convert_price_to_number(self, price):

        if price is None:
            return None

        cleaned = str(price).strip().lower()

        invalid_prices = [
            "",
            "n/a",
            "na",
            "n.a.",
            "n.a",
            "not available",
            "price on request",
            "contact for price",
            "contact for pricing",
            "ask for price",
        ]

        if cleaned in invalid_prices:
            return None

        cleaned = (
            cleaned
            .replace("₹", "")
            .replace("rs.", "")
            .replace("rs", "")
            .replace(",", "")
            .strip()
        )
        cleaned = re.sub(r"\blacs?\b", "lakh", cleaned)
        cleaned = re.sub(r"\blacks?\b", "lakh", cleaned)
        cleaned = re.sub(r"\blakhs?\b", "lakh", cleaned)
        cleaned = re.sub(r"\bcrores?\b", "crore", cleaned)
        cleaned = re.sub(r"\bcr\b", "crore", cleaned)
        cleaned = re.sub(r"\bthousands?\b", "thousand", cleaned)

        match = re.fullmatch(
            r"(\d+(?:\.\d+)?)\s*k",
            cleaned
        )

        if match:
            return float(match.group(1)) * 1000
        pattern = (
            r"(\d+(?:\.\d+)?)\s*(crore|lakh|thousand)"
        )

        matches = list(re.finditer(pattern, cleaned))

        if matches:
            amount = 0
            remaining = cleaned

            for match in reversed(matches):
                value = float(match.group(1))
                unit = match.group(2)

                if unit == "crore":
                    multiplier = 10000000
                elif unit == "lakh":
                    multiplier = 100000
                else:
                    multiplier = 1000

                amount += value * multiplier

                remaining = (
                    remaining[:match.start()]
                    + " "
                    + remaining[match.end():]
                )

            remaining = remaining.strip()

            if remaining:
                remaining_match = re.fullmatch(
                    r"(\d+(?:\.\d+)?)",
                    remaining
                )

                if remaining_match:
                    amount += float(remaining_match.group(1))
                else:
                    return None

            return amount
        try:
            return float(cleaned)
        except (ValueError, TypeError):
            return None

    def check_price_range(self, price, price_range):

        amount = self.convert_price_to_number(price)
 
        if amount is None:
            return False

        # Below ₹5 Lakhs
        if price_range == "Below ₹5 Lakhs":
            return amount < 500000

        # ₹5 – 10 Lakhs
        elif price_range == "₹5 – 10 Lakhs":
            return 500000 <= amount <= 1000000

        # ₹10 – 25 Lakhs
        elif price_range == "₹10 – 25 Lakhs":
            return 1000000 < amount <= 2500000

        # ₹25 – 50 Lakhs
        elif price_range == "₹25 – 50 Lakhs":
            return 2500000 < amount <= 5000000

        # Above ₹50 Lakhs
        elif price_range == "Above ₹50 Lakhs":
            return amount > 5000000

        return True

        
from uuid import UUID
from users.models import UserProfile

class UniversalPropertyDetailAPIView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]
    def get_logged_user(self, request):

        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None

        try:

            token = auth_header.split(" ")[1]

            decoded = AccessToken(token)

            user_id = decoded.get("user_id")

            if user_id:

                return UserCreate.objects.filter(
                    id=user_id
                ).first()

        except Exception:
            pass

        return None


    def get_logged_agent(self, request):

        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None

        try:

            token = auth_header.split(" ")[1]

            decoded = AccessToken(token)

            agent_id = decoded.get("user_id")

            if agent_id:

                return AgentUserProfile.objects.filter(
                    id=agent_id
                ).first()

        except Exception:
            pass
        # except Exception as e:
        #     print("Agent authentication error:", str(e))

        return None

    # =====================================================
    # GET PROFILE IMAGE
    # =====================================================

    def get_profile_image(self, person, request):

        if not person:
            return None

        # ===== USER PROFILE =====

        try:

            profile = UserProfile.objects.filter(
                user=person
            ).first()

            if profile:

                if profile.image:

                    try:

                        return request.build_absolute_uri(
                            profile.image.url
                        )

                    except:

                        return profile.image.url

                if hasattr(profile, "profile_image_url"):

                    return profile.profile_image_url

        except:
            pass

        # ===== AGENT PROFILE =====

        if getattr(person, "profile_image", None):

            try:

                return request.build_absolute_uri(
                    person.profile_image.url
                )

            except:

                return person.profile_image.url

        # ===== AGENT AVATAR =====

        if getattr(person, "avatar_url", None):

            return person.avatar_url

        return None

    # =====================================================
    # GET PROPERTY IMAGES + VIDEOS
    # =====================================================

    def get_property_media(self, obj, data, request):

        media = list(data.get("images", []) or [])

        videos_manager = getattr(obj, "videos", None)

        if videos_manager is not None:

            for video_obj in videos_manager.all():

                try:
                    video_url = video_obj.video.url

                    if video_url:
                        media.append(
                            request.build_absolute_uri(video_url)
                        )

                except (ValueError, AttributeError):
                    continue

        return media

    # =====================================================
    # OWNER NAME
    # =====================================================

    def get_owner_name(self, owner_text, user_obj):

        # =========================================
        # MANUAL OWNER NAME
        # =========================================

        if owner_text and str(owner_text).strip():

            return str(owner_text).strip()

        # =========================================
        # FALLBACK USER NAME
        # =========================================

        if user_obj:

            if hasattr(user_obj, "name"):

                if user_obj.name:

                    return user_obj.name

            if hasattr(user_obj, "username"):

                if user_obj.username:

                    return user_obj.username

            if hasattr(user_obj, "email"):

                if user_obj.email:

                    return user_obj.email

        return ""

    # =====================================================
    # GET
    # =====================================================

    def get(self, request, uuid_id):
        logged_user = self.get_logged_user(request)

        logged_agent = self.get_logged_agent(request)

        # =========================================
        # VALIDATE UUID
        # =========================================

        try:

            uuid_obj = UUID(str(uuid_id))

        except ValueError:

            return Response({
                "error": "Invalid UUID format"
            }, status=400)
        
        obj = Property.objects.filter(
            id=uuid_obj
        ).first()

        if obj:

            is_wishlist = False

            # if request.user.is_authenticated:
            #     is_wishlist = Wishlist.objects.filter(
            #         user=request.user,
            #         property_uuid=obj.id
            #     ).exists()
            if logged_user:

                is_wishlist = Wishlist.objects.filter(
                    user=logged_user,
                    property_uuid=obj.id
                ).exists()

            serializer = UserPropertySerializer(
                obj,
                context={"request": request}
            )

          
        obj = Property.objects.filter(
            id=uuid_obj,
            deleted=False
        ).first()

        if obj:

            serializer = UserPropertySerializer(
                obj,
                context={
                    "request": request
                }
            )

            data = serializer.data

            return Response({

                "id": str(obj.id),

                "property_code": (
                    obj.property_code
                ),

                "label": data.get("label"),

                # "images": data.get(
                #     "images",
                #     []
                # ),

                "images": self.get_property_media(
                    obj,
                    data,
                    request
                ),

                "purpose": (
                    obj.purpose.name
                    if obj.purpose else None
                ),

                "category": {

                    "id": obj.category.id,

                    "name": obj.category.name,

                    "image": None
                },

                "description": obj.description,

                "city": obj.city,

                "state": obj.state,

                "location": obj.location,

                "land_mark": data.get(
                    "landmarks",
                    []
                ),

                "created_at": obj.created_at.strftime(
                    "%Y-%m-%d"
                ),

                "property_features": data.get(
                    "features",
                    []
                ),

                "price_details": {

                    "price": obj.price,

                    "sq_ft": str(obj.sq_ft),

                    "land_area": obj.land_area,

                    "perprice": obj.perprice
                },

                # =================================================
                # CONTACT DETAILS
                # =================================================

                "contact_details": {

                    # OWNER FIELD
                    # if empty -> user.name

                    "owner": self.get_owner_name(
                        obj.owner,
                        obj.user
                    ),
                    "property_owner" : "user",

                    "whatsapp": obj.whatsapp,

                    "phone": obj.phone,

                    # PROFILE IMAGE ALWAYS FROM USER

                    "owner_profile_image": (
                        self.get_profile_image(
                            obj.user,
                            request
                        )
                    )
                },

                "amenities": [

                    {
                        "name": a.name,

                        "icon": (
                            request.build_absolute_uri(
                                a.icon.url
                            )

                            if getattr(
                                a,
                                "icon",
                                None
                            )

                            else None
                        )
                    }

                    for a in obj.amenities.all()
                ],

                "key_selling_points": data.get(
                    "selling_points",
                    []
                ),

                "location_details": {

                    "village": obj.village,

                    "city": obj.city,

                    "state": obj.state,

                    "pincode": obj.pincode
                },
                "is_wishlist": is_wishlist
            })

        # =====================================================
        # AGENT PROPERTY
        # =====================================================

        obj = AgentProperty.objects.filter(
            id=uuid_obj,
            deleted=False
        ).first()

        if obj:

            is_wishlist = False

            # if request.user.is_authenticated:
            #     is_wishlist = Wishlist.objects.filter(
            #         user=request.user,
            #         property_uuid=obj.id
            #     ).exists()
            if logged_user:

                is_wishlist = Wishlist.objects.filter(
                    user=logged_user,
                    property_uuid=obj.id
                ).exists()

            serializer = AgentPropertySerializer(
                obj,
                context={"request": request}
            )

        if obj:

            serializer = AgentPropertySerializer(
                obj,
                context={
                    "request": request
                }
            )

            data = serializer.data

            agent_obj = obj.agent

            return Response({

                "id": str(obj.id),

                "property_code": f"AG-{obj.id}",

                "label": data.get("label"),

                # "images": data.get(
                #     "images",
                #     []
                # ),

                "images": self.get_property_media(
                    obj,
                    data,
                    request
                ),

                "purpose": (
                    obj.purpose.name
                    if obj.purpose else None
                ),

                "category": {

                    "id": obj.category.id,

                    "name": obj.category.name,

                    "image": None
                },

                "description": obj.description,

                "city": obj.city,

                "state": obj.state,

                "location": obj.location,

                "land_mark": data.get(
                    "landmarks",
                    []
                ),

                "created_at": obj.created_at.strftime(
                    "%Y-%m-%d"
                ),

                "property_features": data.get(
                    "features",
                    []
                ),

                "price_details": {

                    "price": obj.price,

                    "sq_ft": str(obj.sq_ft),

                    "land_area": obj.land_area,

                    "perprice": obj.perprice
                },

                "contact_details": {

                    "owner": self.get_owner_name(
                        obj.owner,
                        agent_obj
                    ),
                    "property_owner" : "agent",

                    "whatsapp": obj.whatsapp,

                    "phone": obj.phone,

                    "owner_profile_image": (
                        self.get_profile_image(
                            agent_obj,
                            request
                        )
                    ),
                },

                **(
                    {
                        "market_staff": obj.market_staff
                    }
                    if logged_agent
                    and str(obj.agent_id) == str(logged_agent.id)
                    else {}
                ),

                "amenities": [

                    {
                        "name": a.name,

                        "icon": (
                            request.build_absolute_uri(
                                a.icon.url
                            )

                            if getattr(
                                a,
                                "icon",
                                None
                            )

                            else None
                        )
                    }

                    for a in obj.amenities.all()
                ],

                "key_selling_points": data.get(
                    "selling_points",
                    []
                ),

                "location_details": {

                    "village": obj.village,

                    "city": obj.city,

                    "state": obj.state,

                    "pincode": obj.pincode
                },
                "is_wishlist": is_wishlist
            })

        return Response({
            "error": "Property not found"
        }, status=404)



from uuid import UUID


class UniversalPropertyEnquiryAPI(APIView):

    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):

        user = request.user
        uuid_id = request.data.get("property")

        if not uuid_id:
            return Response(
                {"error": "property id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # ================= VALIDATE UUID =================
        try:
            uuid_obj = UUID(str(uuid_id))
        except ValueError:
            return Response(
                {"error": "Invalid UUID"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # ================= USER PROPERTY =================
        prop = Property.objects.filter(id=uuid_obj).first()   # 🔥 FIX

        if prop:

            serializer = PropertyEnquirySerializer(data=request.data)

            if not serializer.is_valid():
                return Response(serializer.errors, status=400)

            enquiry = serializer.save(
                user=user,
                property=prop
            )

            return Response({
                "status": True,
                "message": "Enquiry sent successfully",
                "type": "user_property",
                "data": PropertyEnquirySerializer(enquiry).data
            }, status=201)

        # ================= AGENT PROPERTY =================
        agent_prop = AgentProperty.objects.filter(id=uuid_obj).first()  # 🔥 FIX

        if agent_prop:

            serializer = AgentPropertyEnquirySerializer(data=request.data)

            if not serializer.is_valid():
                return Response(serializer.errors, status=400)

            enquiry = serializer.save(
                user=user,
                property=agent_prop
            )

            return Response({
                "status": True,
                "message": "Enquiry sent successfully",
                "type": "agent_property",
                "data": AgentPropertyEnquirySerializer(enquiry).data
            }, status=201)

        return Response(
            {"error": "Property not found"},
            status=status.HTTP_404_NOT_FOUND
        )


class NearbyPropertyAPIView(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []
    def haversine(
        self,
        lat1,
        lon1,
        lat2,
        lon2
    ):

        R = 6371.0

        dlat = radians(
            lat2 - lat1
        )

        dlon = radians(
            lon2 - lon1
        )

        a = (
            sin(dlat / 2) ** 2
            +
            cos(radians(lat1))
            *
            cos(radians(lat2))
            *
            sin(dlon / 2) ** 2
        )

        c = 2 * atan2(
            sqrt(a),
            sqrt(1 - a)
        )

        return R * c

    def extract_coordinates_from_url(
        self,
        url
    ):

        if not url:
            return None, None

        url = str(url).strip()

        match = re.search(
            r'!3d(-?\d+(?:\.\d+)?)!4d(-?\d+(?:\.\d+)?)',
            url
        )

        if match:
            try:
                lat = float(match.group(1))
                lng = float(match.group(2))

                if self.valid_coordinates(lat, lng):
                    return lat, lng

            except (ValueError, TypeError):
                pass

        match = re.search(
            r'@(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)',
            url
        )

        if match:

            try:

                lat = float(
                    match.group(1)
                )

                lng = float(
                    match.group(2)
                )

                return lat, lng

            except (ValueError, TypeError):

                pass

        match = re.search(
            r'!2d(-?\d+(?:\.\d+)?)!3d(-?\d+(?:\.\d+)?)',
            url
        )

        if match:

            try:

                lng = float(
                    match.group(1)
                )

                lat = float(
                    match.group(2)
                )

                return lat, lng

            except (ValueError, TypeError):

                pass

        match = re.search(
            r'(?:[?&]q=|[?&]query=)(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)',
            url
        )

        if match:

            try:

                lat = float(
                    match.group(1)
                )

                lng = float(
                    match.group(2)
                )

                return lat, lng

            except (ValueError, TypeError):

                pass

        match = re.search(
            r'/place/(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)',
            url
        )

        if match:

            try:

                lat = float(
                    match.group(1)
                )

                lng = float(
                    match.group(2)
                )

                return lat, lng

            except (ValueError, TypeError):

                pass

        return None, None

    def resolve_short_google_url(
        self,
        url
    ):

        if not url:
            return None

        url = str(url).strip()

        if (
            "goo.gl/maps/" not in url
            and
            "maps.app.goo.gl/" not in url
        ):
            return url

        try:

            response = requests.get(
                url,
                allow_redirects=True,
                timeout=5,
                headers={
                    "User-Agent": (
                        "Mozilla/5.0 "
                        "(Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 "
                        "(KHTML, like Gecko) "
                        "Chrome/151.0 Safari/537.36"
                    )
                }
            )

            if response.url:

                return response.url

        except requests.RequestException:

            pass

        except Exception:

            pass

        return None

    def extract_lat_lng(
        self,
        url
    ):

        if not url:
            return None, None

        url = str(url).strip()

        lat, lng = (
            self.extract_coordinates_from_url(
                url
            )
        )

        if lat is not None and lng is not None:

            return lat, lng

        resolved_url = (
            self.resolve_short_google_url(
                url
            )
        )

        if not resolved_url:

            return None, None

        lat, lng = (
            self.extract_coordinates_from_url(
                resolved_url
            )
        )

        if lat is not None and lng is not None:

            return lat, lng

        return None, None
    def valid_coordinates(
        self,
        lat,
        lng
    ):

        if lat is None or lng is None:

            return False

        if lat < -90 or lat > 90:

            return False

        if lng < -180 or lng > 180:

            return False

        return True

    
    def get(
        self,
        request
    ):

        

        try:

            user_lat = float(
                request.GET.get("lat")
            )

            user_lng = float(
                request.GET.get("lng")
            )

        except (
            TypeError,
            ValueError
        ):

            return Response(
                {
                    "error": "lat & lng required"
                },
                status=400
            )

        if not self.valid_coordinates(
            user_lat,
            user_lng
        ):

            return Response(
                {
                    "error": "Invalid latitude or longitude"
                },
                status=400
            )

        radius = request.GET.get(
            "radius"
        )

        if radius:

            try:

                radius = float(
                    radius
                )

                if radius < 0:

                    radius = None

            except (
                TypeError,
                ValueError
            ):

                radius = None

        else:

            radius = None
        user_properties = (
            Property.objects.filter(deleted=False)
            .select_related(
                "user",
                "category",
                "purpose"
            )
            .prefetch_related(
                "images"
            )
        )
        agent_properties = (
            AgentProperty.objects.filter(deleted=False,secret=False)
            .select_related(
                "agent",
                "category",
                "purpose"
            )
        )

        all_properties = list(
            chain(
                user_properties,
                agent_properties
            )
        )

        wishlist_ids = set()

        auth = request.headers.get(
            "Authorization"
        )

        if auth:

            try:

                parts = auth.split()

                if len(parts) >= 2:

                    token = parts[1]

                    decoded = jwt.decode(
                        token,
                        settings.SECRET_KEY,
                        algorithms=["HS256"]
                    )

                    user_id = (
                        decoded.get("user_id")
                        or
                        decoded.get("id")
                    )

                    if user_id:

                        wishlist_ids = set(
                            str(x)
                            for x in
                            Wishlist.objects.filter(
                                user_id=user_id
                            ).values_list(
                                "property_uuid",
                                flat=True
                            )
                        )

            except (
                ExpiredSignatureError,
                InvalidTokenError
            ):

                pass

            except Exception:

                pass
        results = []
        coordinate_cache = {}
        for prop in all_properties:
            
            import time  

            location_url = getattr(prop, "location", None)

            if not location_url:
                continue

            # url_start = time.time()

            # lat, lng = self.extract_lat_lng(location_url)

            # if not self.valid_coordinates(
            #     lat,
            #     lng
            # ):

            #     continue
            cache_key = location_url.strip()

            if cache_key in coordinate_cache:
                lat, lng = coordinate_cache[cache_key]
            else:
                lat, lng = self.extract_lat_lng(location_url)
                coordinate_cache[cache_key] = (lat, lng)

            if not self.valid_coordinates(lat, lng):
                continue

          
            distance = self.haversine(
                user_lat,
                user_lng,
                lat,
                lng
            )

          
            if (
                radius is not None
                and
                distance > radius
            ):

                continue

            results.append(
                (
                    prop,
                    distance
                )
            )

        results.sort(
            key=lambda x: x[1]
        )
        results = results[:20]
        properties = [
            item[0]
            for item in results
        ]

        serialized = (
            CombinedPropertyListSerializer(
                properties,
                many=True,
                context={
                    "request": request,
                    "wishlist_ids": wishlist_ids
                }
            ).data
        )

        final = []

        for i, item in enumerate(
            serialized
        ):

            item["distance_km"] = round(
                results[i][1],
                2
            )

            final.append(
                item
            )
        return Response(
            {
                "count": len(final),
                "data": final
            }
        )



class PropertiesFilterAPIView(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []


    def post(self, request):

        # --------------------------------
        # QUERYSETS
        # --------------------------------
        user_queryset = Property.objects.filter(
            deleted=False
        ).select_related(
            "user",
            "category",
            "purpose"
        ).prefetch_related(
            "images"
        )


        agent_queryset = AgentProperty.objects.filter(
            deleted=False
        ).select_related(
            "agent",
            "category",
            "purpose"
        ).order_by("-created_at")


        purpose = request.data.get("purpose")
        category = request.data.get("category")
        state = request.data.get("state")  
        city = request.data.get("city")
        district = request.data.get("district")
        min_price = request.data.get("min_price")
        max_price = request.data.get("max_price")


        # -------------------------
        # PURPOSE
        # -------------------------
        if purpose and purpose.lower() != "all":

            user_queryset = user_queryset.filter(
                purpose__name__icontains=purpose
            )

            agent_queryset = agent_queryset.filter(
                purpose__name__icontains=purpose
            )


        # -------------------------
        # CATEGORY
        # -------------------------
        if category and category.lower() != "all":

            user_queryset = user_queryset.filter(
                category__name__icontains=category
            )

            agent_queryset = agent_queryset.filter(
                category__name__icontains=category
            )

        if state and state.lower() != "all":

            user_queryset = user_queryset.filter(
                state__icontains=state
            )

            agent_queryset = agent_queryset.filter(
                state__icontains=state
            )


        # -------------------------
        # CITY
        # -------------------------
        if city and city.lower() != "all":

            user_queryset = user_queryset.filter(
                city__icontains=city
            )

            agent_queryset = agent_queryset.filter(
                city__icontains=city
            )


        # -------------------------
        # DISTRICT
        # -------------------------
        if district and district.lower() != "all":

            user_queryset = user_queryset.filter(
                district__icontains=district
            )

            agent_queryset = agent_queryset.filter(
                district__icontains=district
            )


        # -------------------------
        # PRICE FILTER
        # -------------------------
        if min_price or max_price:

            user_queryset = user_queryset.annotate(
                price_int=Cast(
                    "price",
                    IntegerField()
                )
            )

            agent_queryset = agent_queryset.annotate(
                price_int=Cast(
                    "price",
                    IntegerField()
                )
            )


            if min_price:
                try:
                    min_price = int(min_price)

                    user_queryset = user_queryset.filter(
                        price_int__gte=min_price
                    )

                    agent_queryset = agent_queryset.filter(
                        price_int__gte=min_price
                    )
                except:
                    pass


            if max_price:
                try:
                    max_price = int(max_price)

                    user_queryset = user_queryset.filter(
                        price_int__lte=max_price
                    )

                    agent_queryset = agent_queryset.filter(
                        price_int__lte=max_price
                    )
                except:
                    pass


        # -------------------------
        # COMBINE
        # -------------------------
        combined = list(
            chain(
                user_queryset,
                agent_queryset
            )
        )


        combined.sort(
            key=lambda x: x.created_at,
            reverse=True
        )


        # -------------------------
        # WISHLIST FIX
        # -------------------------
        wishlist_ids = set()

        auth = request.headers.get(
            "Authorization"
        )

        if auth:
            try:
                token = auth.split()[1]

                decoded = jwt.decode(
                    token,
                    settings.SECRET_KEY,
                    algorithms=["HS256"]
                )

                user_id = (
                    decoded.get("user_id")
                    or decoded.get("id")
                )


                if user_id:
                    wishlist_ids = set(
                        str(x)
                        for x in Wishlist.objects.filter(
                            user_id=user_id
                        ).values_list(
                            "property_uuid",
                            flat=True
                        )
                    )

            except (
                ExpiredSignatureError,
                InvalidTokenError
            ):
                pass


        serializer = CombinedPropertyListSerializer(
            combined,
            many=True,
            context={
                "request": request,
                "wishlist_ids": wishlist_ids
            }
        )


        return Response(
            {
                "count": len(combined),
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )


class UnifiedJWTAuthentication(BaseAuthentication):

    def authenticate(self, request):

        token = self.get_token(request)
        if not token:
            return None

        try:
            payload = jwt.decode(token, options={"verify_signature": False})
        except Exception:
            raise AuthenticationFailed("Invalid token")

        email = payload.get("email")

        if email:
            email = email.lower().strip()

            user = UserCreate.objects.filter(email=email).first()
            if user:
                return (user, token)

            agent = AgentUserProfile.objects.filter(email=email).first()
            if agent:
                return (agent, token)

        user_id = payload.get("user_id") or payload.get("id")

        if user_id:

            user = UserCreate.objects.filter(id=user_id).first()
            if user:
                return (user, token)

            agent = AgentUserProfile.objects.filter(id=user_id).first()
            if agent:
                return (agent, token)

        role = payload.get("role") or payload.get("type")

        if role == "agent":
            raise AuthenticationFailed("Agent token missing valid identity mapping")

        if role == "user":
            raise AuthenticationFailed("User token missing valid identity mapping")

        raise AuthenticationFailed("Invalid token payload")

    def get_token(self, request):
        auth = request.headers.get("Authorization")

        if not auth:
            return None

        parts = auth.split()
        if len(parts) != 2:
            return None

        return parts[1]

class UnifiedEnquiryListAPIView(APIView):

    authentication_classes = [UnifiedJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        if not user or not hasattr(user, "id"):
            return Response(
                {"status": False, "message": "Invalid user"},
                status=401
            )

        result = []
        if isinstance(user, UserCreate):

            enquiries = PropertyEnquiry.objects.filter(
                property__user=user
            ).select_related("property")

            for e in enquiries:
                local_time = timezone.localtime(e.created_at)

                result.append({
                    "enquiry_id": str(e.id),
                    # "type": "user_property",
                    "name": e.name,
                    "email": e.email,
                    "phone": e.phone,
                    "property": e.property.label,
                    "price": e.property.price,
                    # "time": e.created_at.strftime("%Y-%m-%d %H:%M:%S")
                    "time": local_time.strftime("%d-%m-%Y %H:%M:%S")
                })

        elif isinstance(user, AgentUserProfile):

            enquiries = AgentPropertyEnquiry.objects.filter(
                property__agent=user
            ).select_related("property")

            for e in enquiries:
                local_time = timezone.localtime(e.created_at)

                result.append({
                    "enquiry_id": str(e.id),
                    # "type": "agent_property",
                    "name": e.name,
                    "email": e.email,
                    "phone": e.phone,
                    "property": e.property.label,
                    "price": e.property.price,
                    # "time": e.created_at.strftime("%Y-%m-%d %H:%M:%S")
                    "time": local_time.strftime("%d-%m-%Y %H:%M:%S")
                })

        return Response({
            # "status": True,
            # "role": user.__class__.__name__,
            # "count": len(result),
            "data": sorted(result, key=lambda x: x["time"], reverse=True)
        })

    def post(self, request):
        return Response(
            {"status": False, "message": "POST not allowed"},
            status=405
        )

from django.shortcuts import get_object_or_404

class   EnquiryDetailAPIView(APIView):

    authentication_classes = [UnifiedJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get_user(self, request):
        user = request.user
        if not user or not hasattr(user, "id"):
            return None
        return user

    def get(self, request, enquiry_id):

        user = self.get_user(request)

        if not user:
            return Response(
                {"status": False, "message": "Invalid user"},
                status=401
            )

        enquiry = PropertyEnquiry.objects.filter(id=enquiry_id).first()

        if enquiry:

            if not isinstance(user, UserCreate) or enquiry.property.user != user:
                return Response(
                    {"status": False, "message": "Not allowed"},
                    status=403
                )

            return Response({
                # "status": True,
                # "type": "user_property",
                "data": {
                    "enquiry_id": str(enquiry.id),
                    "name": enquiry.name,
                    "email": enquiry.email,
                    "phone": enquiry.phone,
                    "message": enquiry.message,

                    # "created_at": enquiry.created_at.strftime("%B %d, %Y %I:%M %p"),
                    "created_at": timezone.localtime(
                            enquiry.created_at
                        ).strftime("%B %d, %Y %I:%M %p"),

                    "property": {
                        "id": str(enquiry.property.id),
                        "label": enquiry.property.label,
                        "price": enquiry.property.price,
                        "description": enquiry.property.description,
                        # "image": enquiry.property.image.url if enquiry.property.image else None,
                        "image": (
                            enquiry.property.images.first().image.url
                            if enquiry.property.images.exists()
                            else None
                        ),
                        # "location": {
                        #     "city": enquiry.property.city,
                        #     "district": enquiry.property.district,
                        #     "state": enquiry.property.state
                        # }
                        "location": ", ".join(
                            filter(None, [
                                enquiry.property.city,
                                enquiry.property.district,
                                enquiry.property.state
                            ])
                        )
                    }
                }
            })

       
        enquiry = AgentPropertyEnquiry.objects.filter(id=enquiry_id).first()

        if enquiry:

            if not isinstance(user, AgentUserProfile) or enquiry.property.agent != user:
                return Response(
                    {"status": False, "message": "Not allowed"},
                    status=403
                )

            return Response({
                # "status": True,
                # "type": "user_property",
                "data": {
                    "enquiry_id": str(enquiry.id),
                    "name": enquiry.name,
                    "email": enquiry.email,
                    "phone": enquiry.phone,
                    "message": enquiry.message,

                    # "created_at": enquiry.created_at.strftime("%B %d, %Y %I:%M %p"),
                    "created_at": timezone.localtime(
                            enquiry.created_at
                        ).strftime("%B %d, %Y %I:%M %p"),

                    "property": {
                        "id": str(enquiry.property.id),
                        "label": enquiry.property.label,
                        "price": enquiry.property.price,
                        "description": enquiry.property.description,
                        "image": enquiry.property.image.url if enquiry.property.image else None,
                        "location": ", ".join(
                            filter(None, [
                                enquiry.property.city,
                                enquiry.property.district,
                                enquiry.property.state
                            ])
                        )
                    }
                }
            })

       
        return Response(
            {"status": False, "message": "Enquiry not found"},
            status=404
        )

class UserPropertyDetailAPIView(APIView):

    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]
    # parser_classes = [MultiPartParser, FormParser]
    parser_classes = [
        ImageCompressionMultiPartParser,
        FormParser,
    ]


    def compress_uploaded_videos(self, request):

        data = QueryDict("", mutable=True)

        # Copy normal form fields without deep-copying uploaded files
        for key in request.data.keys():

            if key in request.FILES:
                continue

            values = request.data.getlist(key)

            data.setlist(key, values)

        # Process uploaded files separately
        for field_name in request.FILES:

            uploaded_files = request.FILES.getlist(field_name)

            compressed_files = []

            for uploaded_file in uploaded_files:

                content_type = getattr(
                    uploaded_file,
                    "content_type",
                    ""
                ) or ""

                if content_type.startswith("video/"):

                    try:

                        compressed_file = compress_video(
                            uploaded_file
                        )

                        compressed_files.append(
                            compressed_file
                        )

                    except (ValueError, RuntimeError) as exc:

                        raise ValueError(str(exc))

                else:

                    compressed_files.append(uploaded_file)

            if compressed_files:

                data.setlist(
                    field_name,
                    compressed_files
                )

        return data

    def handle_exception(self, exc):

        if isinstance(exc, ParseError):

            return Response({
                "status": False,
                "message": "Image can't be compressed. Please upload another image."
            }, status=status.HTTP_400_BAD_REQUEST)

        return super().handle_exception(exc)

    def get_object(self, request, id):

        try:

            return Property.objects.filter(
                id=id,
                user=request.user,
                deleted=False
            ).select_related(
                "category",
                "subcategory",
                "purpose",
                "package"
            ).first()

        except Exception:
            return None

    def parse_json(self, value):

        if not value:
            return None

        if isinstance(value, list):
            return value

        if isinstance(value, dict):
            return value

        if isinstance(value, str):

            try:
                return json.loads(value)

            except Exception:
                return value

        return value

    def parse_list_field(self, request, field_name):

        raw_values = request.data.getlist(field_name)

        if not raw_values:

            single_value = request.data.get(field_name)

            if single_value:
                raw_values = [single_value]

        parsed = []

        for value in raw_values:

            if not value:
                continue

            if isinstance(value, str):

                try:
                    decoded = json.loads(value)

                except Exception:
                    decoded = value

            else:
                decoded = value

            if isinstance(decoded, list):

                parsed.extend(decoded)

            elif isinstance(decoded, dict):

                parsed.append(decoded)

            else:

                parsed.append(decoded)

        return parsed

    def get(self, request, id):

        obj = self.get_object(
            request,
            id
        )

        if not obj:

            return Response({

                "status": False,
                "message": "Property not found"

            }, status=status.HTTP_404_NOT_FOUND)

        limit_data = get_property_remaining_counts(request.user)

        if obj.subscription:
            limit_data = get_property_remaining_counts(
                request.user
            )

        serializer = UserPropertySerializer(
            obj,
            context={
                "request": request
            }
        )

        return Response({

            "status": True,

            "remaining_property":
            limit_data["remaining_property"],

            "residential_remaining":
            limit_data["residential_remaining"],

            "commercial_remaining":
            limit_data["commercial_remaining"],

            "data":
            serializer.data

        }, status=status.HTTP_200_OK)

    def put(self, request, id):

        obj = self.get_object(
            request,
            id
        )

        if not obj:

            return Response({

                "status": False,
                "message": "Property not found"

            }, status=status.HTTP_404_NOT_FOUND)

        limit_data = get_property_remaining_counts(
            request.user
        )

        use_subscription = None

        active_subscriptions = (
            UserPlanSubscription.objects
            .filter(
                user=request.user,
                is_active=True,
                expiry_date__gt=timezone.now()
            )
            .order_by("id")
        )

        for sub in active_subscriptions:

            if sub.is_unlimited_edit:

                use_subscription = sub
                break

            if (
                not sub.has_no_edit
                and
                sub.remaining_edit > 0
            ):

                use_subscription = sub
                break

        single_property_for_edit = None

        if use_subscription is None:

            single_properties = (
                Property.objects
                .filter(
                    user=request.user,
                    single_property_package__isnull=False
                )
                .filter(
                    single_property_edit_limit__gt=0
                )
                .order_by("created_at")
            )

            for single_property in single_properties:

                edit_limit = (
                    single_property.single_property_edit_limit
                    or 0
                )

                edit_used = (
                    single_property.single_property_edit_used
                    or 0
                )

                if edit_used < edit_limit:

                    single_property_for_edit = (
                        single_property
                    )

                    break

        if (
            use_subscription is None
            and
            single_property_for_edit is None
        ):

            return Response({

                "status": False,

                "message":
                "Edit limit exceeded"

            }, status=status.HTTP_400_BAD_REQUEST)

        # data = (
        #     request.data.dict()
        #     if hasattr(request.data, "dict")
        #     else request.data.copy()
        # )

        try:

            data = self.compress_uploaded_videos(request)

        except (ValueError, RuntimeError) as exc:

            return Response({

                "status": False,

                "message": str(exc)

            }, status=status.HTTP_400_BAD_REQUEST)
        for field in [
            "id",
            "user",
            "property_code",
            "created_at",
            "updated_at"

        ]:

            data.pop(field, None)

        new_category_id = data.get("category")

        if new_category_id:

            try:

                new_category = Category.objects.get(
                    id=new_category_id
                )

            except Category.DoesNotExist:

                return Response({

                    "status": False,
                    "message": "Invalid category"

                }, status=status.HTTP_400_BAD_REQUEST)

            category_name = (
                new_category.name.lower()
            )

            is_residential = any(
                keyword in category_name
                for keyword in [
                    "residential",
                    "land / plot",
                ]
            )

            is_commercial = any(
                keyword in category_name
                for keyword in [
                    "commercial",
                    "industrial"
                ]
            )

            old_category_name = (
                obj.category.name.lower()
                if obj.category
                else ""
            )

            old_is_residential = any(
                keyword in old_category_name
                for keyword in [
                    "residential",
                    "land / plot",
                ]
            )

            old_is_commercial = any(
                keyword in old_category_name
                for keyword in [
                    "commercial",
                    "industrial"
                ]
            )

            if (
                old_is_residential != is_residential
            ):

                if (
                    is_residential
                    and
                    limit_data["residential_remaining"] <= 0
                ):

                    return Response({

                        "status": False,

                        "message":
                        "Residential property limit exceeded"

                    }, status=status.HTTP_400_BAD_REQUEST)

            if (
                old_is_commercial != is_commercial
            ):

                if (
                    is_commercial
                    and
                    limit_data["commercial_remaining"] <= 0
                ):

                    return Response({

                        "status": False,

                        "message":
                        "Commercial property limit exceeded"

                    }, status=status.HTTP_400_BAD_REQUEST)

            new_subcategory = data.get("subcategory")

            if new_subcategory:

                try:

                    subcategory_obj = Subcategory.objects.get(
                        name__iexact=new_subcategory.strip()
                    )

                    data["subcategory"] = subcategory_obj.pk

                except Subcategory.DoesNotExist:

                    return Response({

                        "status": False,
                        "message": "Invalid subcategory"

                    }, status=status.HTTP_400_BAD_REQUEST)

        context = {

            "request": request,

            "amenities_list":
            self.parse_list_field(
                request,
                "amenities"
            ),

            "selling_points_list":
            self.parse_list_field(
                request,
                "selling_points"
            ),

            "land_mark_list":
            self.parse_list_field(
                request,
                "landmarks"
            ),

            "features_list":
            self.parse_list_field(
                request,
                "field_values"
            ),
        }

        serializer = UserPropertySerializer(

            obj,

            data=data,

            partial=False,

            context=context

        )

        if not serializer.is_valid():

            return Response({

                "status": False,
                "errors": serializer.errors

            }, status=status.HTTP_400_BAD_REQUEST)

        old_category_name = (
            obj.category.name
            if obj.category
            else ""
        )

        instance = serializer.save()

        new_category_name = (
            instance.category.name.lower().strip()
            if instance.category
            else ""
        )

        if (
            old_category_name.lower().strip()
            !=
            new_category_name
        ):

            request.user.profile.change_property_category(
                old_category_name,
                new_category_name
            )
            if instance.subscription:

                instance.subscription.change_property_category(
                    old_category_name,
                    new_category_name
                )

        if use_subscription:

            if use_subscription.is_unlimited_edit:
                pass

            elif (
                not use_subscription.has_no_edit
                and
                use_subscription.remaining_edit > 0
            ):

                use_subscription.edit_used += 1

                use_subscription.save(
                    update_fields=[
                        "edit_used"
                    ]
                )

        elif single_property_for_edit:

            single_property_for_edit.single_property_edit_used += 1

            single_property_for_edit.save(
                update_fields=[
                    "single_property_edit_used"
                ]
            )

        limit_data = get_property_remaining_counts(
            request.user
        )
        return Response({

            "status": True,

            "message":
            "Property updated successfully",

            "remaining_property":
            limit_data["remaining_property"],

            "residential_remaining":
            limit_data["residential_remaining"],

            "commercial_remaining":
            limit_data["commercial_remaining"],

            "data":
            UserPropertySerializer(
                instance,
                context={
                    "request": request
                }
            ).data

        }, status=status.HTTP_200_OK)
    
    def delete(self, request, id):

        obj = self.get_object(
            request,
            id
        )

        if not obj:

            return Response({

                "status": False,
                "message": "Property not found"

            }, status=status.HTTP_404_NOT_FOUND)

        obj.soft_delete()
        limit_data = get_property_remaining_counts(
            request.user
        )

        return Response({

            "status": True,

            "message":
            "Property deleted successfully",

            "remaining_property":
            limit_data["remaining_property"],

            "residential_remaining":
            limit_data["residential_remaining"],

            "commercial_remaining":
            limit_data["commercial_remaining"]

        }, status=status.HTTP_200_OK)



from django.core.exceptions import ValidationError


class AgentContactMessageCreateAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):

        name = request.data.get("name")
        message = request.data.get("message")

        # ===============================
        # REQUIRED VALIDATION
        # ===============================
        if not name:
            return Response({
                "message": "name is required"
            }, status=400)

        if not message:
            return Response({
                "message": "message is required"
            }, status=400)

        # ===============================
        # CREATE OBJECT
        # ===============================
        contact_message = AgentContactMessage(
            agent=request.user,
            name=name,
            message=message
        )

        # ===============================
        # DATABASE / MODEL VALIDATION
        # ===============================
        try:

            contact_message.full_clean()

        except ValidationError as e:

            errors = e.message_dict

            # Return validation error in message field
            first_error = next(
                (
                    error
                    for field_errors in errors.values()
                    for error in field_errors
                ),
                "Invalid data"
            )

            return Response({
                "message": first_error
            }, status=400)

        # ===============================
        # SAVE
        # ===============================
        contact_message.save()

        # ===============================
        # RESPONSE
        # ===============================
        serializer = AgentContactMessageSerializer(
            contact_message
        )

        return Response({

            "status": True,

            "message": "Message sent successfully",

            "data": serializer.data

        })


from users.models import (
    Userplan,
    UserProfile,
    UserCreate
)
from users.serializers import (
    UserPlanActivateSerializer
)
from users.authentication import (
    UserJWTAuthentication
)


class ActivateUserPlanAPIView(APIView):

    # =====================================
    # CUSTOM JWT AUTH
    # =====================================

    authentication_classes = [
        UserJWTAuthentication
    ]

    permission_classes = [
        IsAuthenticated
    ]

    def post(self, request):

        serializer = UserPlanActivateSerializer(
            data=request.data
        )

        if not serializer.is_valid():

            return Response(
                {
                    "status": False,
                    "errors": serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # =====================================
        # PLAN UUID
        # =====================================

        try:

            plan_uuid = uuid.UUID(
                serializer.validated_data["plan_id"]
            )

        except Exception:

            return Response(
                {
                    "status": False,
                    "message": "Invalid plan UUID"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # =====================================
        # PLAN
        # =====================================

        try:

            plan = Userplan.objects.get(
                id=plan_uuid
            )

        except Userplan.DoesNotExist:

            return Response(
                {
                    "status": False,
                    "message": "Plan not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # =====================================
        # AUTH USER
        # =====================================

        user = request.user

        # =====================================
        # PROFILE
        # =====================================

        profile = UserProfile.objects.filter(
            user_id=user.id
        ).first()

        if not profile:

            return Response(
                {
                    "status": False,
                    "message": "Profile not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # =====================================
        # VALIDITY DAYS
        # =====================================

        numbers = re.findall(
            r"\d+",
            str(plan.validity)
        )

        validity_days = (
            int(numbers[0])
            if numbers else 30
        )

        start_date = timezone.now()

        expiry_date = (
            start_date
            + timedelta(days=validity_days)
        )

        # =====================================
        # UPDATE USER
        # =====================================

        UserCreate.objects.filter(
            id=user.id
        ).update(
            role="owner",
            last_plan_expiry=expiry_date
        )

        # =====================================
        # UPDATE PROFILE
        # =====================================

        UserProfile.objects.filter(
            id=profile.id
        ).update(
            user_plan_id=plan.id,
            is_paid_user=True,
            user_role="owner",
            plan_start_date=start_date,
            plan_expiry_date=expiry_date
        )

        # =====================================
        # ADD PLAN
        # =====================================

        user.user_plans.add(plan)

        # =====================================
        # RESPONSE
        # =====================================

        return Response(
            {
                "status": True,
                "message": "Plan activated successfully",
                "data": {
                    "plan_id": str(plan.id),
                    "plan_name": plan.name,
                    "price": str(plan.price),
                    "validity": plan.validity,
                    "user_role": "owner",
                    # "is_paid_user": True,
                    "plan_start_date": start_date,
                    "plan_expiry_date": expiry_date
                }
            },
            status=status.HTTP_200_OK
        )




class CurrentUserPlanAPIView(APIView):

    authentication_classes = [
        UserJWTAuthentication
    ]

    permission_classes = [
        IsAuthenticated
    ]

    def get(self, request):

        user = request.user

        profile = UserProfile.objects.filter(
            user=user
        ).first()

        if not profile:

            return Response(
                {
                    "status": False,
                    "message": "Profile not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # ==========================================
        # EXPIRE OLD PLANS
        # =========================================

        UserPlanSubscription.objects.filter(
            user=user,
            is_active=True,
            expiry_date__lt=timezone.now()
        ).update(
            is_active=False
        )

        # ==========================================
        # ACTIVE SUBSCRIPTIONS
        # ==========================================

        subscriptions = (
            UserPlanSubscription.objects
            .filter(
                user=user,
                is_active=True,
                expiry_date__gt=timezone.now()
            )
            .select_related("plan")
            .order_by("-purchased_at")
        )
        has_upgrade_plan = subscriptions.count() > 1

        # ==========================================
        # NO ACTIVE PLAN
        # ==========================================

        if not subscriptions.exists():

            return Response({
                "status": True,
                "message": "No active plan",
            }, 
            status= status.HTTP_404_NOT_FOUND
            )

        # ==========================================
        # HIGHEST PLAN
        # ==========================================

        highest_subscription = max(
            subscriptions,
            key=lambda x: (
                int(
                    "".join(
                        filter(
                            str.isdigit,
                            str(
                                x.plan.property_listing_limit
                            )
                        )
                    ) or 999999
                )
            )
        )

        total_properties = Property.objects.filter(
            user=user
        ).count()

        residential_properties = Property.objects.filter(
            user=user,
            category__name__iexact="Residential"
        ).count()

        commercial_properties = Property.objects.filter(
            user=user,
            category__name__iexact="Commercial"
        ).count()

        active_plan = highest_subscription.plan

        # ==========================================
        # PLAN LIMIT
        # ==========================================

        # ==========================================
        # TOTAL LIMIT FROM ALL ACTIVE PLANS
        # ==========================================

        total_property_limit = 0
        total_residential_limit = 0
        total_commercial_limit = 0

        for sub in subscriptions:

            plan = sub.plan

            # Property limit
            try:

                property_limit = int(
                    "".join(
                        filter(
                            str.isdigit,
                            str(plan.property_listing_limit)
                        )
                    ) or 0
                )

            except Exception:

                property_limit = 0

            total_property_limit += property_limit

            # Listing Type Example:
            # "6 Residential / 6 Commercial"

            listing_type = str(
                getattr(
                    plan,
                    "listing_type",
                    ""
                )
            )

            numbers = re.findall(
                r"\d+",
                listing_type
            )

            if len(numbers) >= 2:

                total_residential_limit += int(
                    numbers[0]
                )

                total_commercial_limit += int(
                    numbers[1]
                )

        # ==========================================
        # ACTIVE SUBSCRIPTIONS
        # ==========================================

        active_subscriptions = []

        for sub in subscriptions:

            active_subscriptions.append({

                "plan_id":
                str(sub.plan.id),

                "plan_name":
                sub.plan.name,

                "is_primary":
                sub.is_primary,

                "purchased_at":
                sub.purchased_at,

                "expiry_date":
                sub.expiry_date,

                "property_limit":
                sub.plan.property_listing_limit
            })

        # ==========================================
        # RESPONSE
        # ==========================================

        return Response({

            "status": True,

            "message":
            "Current plan fetched successfully",
            "is_upgrade_plan":
                has_upgrade_plan,

            "data": {

                # ======================================
                # ACTIVE PLAN
                # ======================================
                

                "plan_id":
                str(active_plan.id),

                "plan_type":
                "owner_plan",

                "name":
                active_plan.name,

                "validity":
                active_plan.validity,

                "price":
                str(active_plan.price),

                "features": {

                    "property_listing_limit":
                    getattr(
                        active_plan,
                        "property_listing_limit",
                        None
                    ),

                    "listing_type":
                    getattr(
                        active_plan,
                        "listing_type",
                        None
                    ),

                    "enquiry_limit":
                    getattr(
                        active_plan,
                        "enquiry_limit",
                        None
                    ),

                    "property_edit_option":
                    getattr(
                        active_plan,
                        "property_edit_option",
                        None
                    ),

                    "property_visibility":
                    getattr(
                        active_plan,
                        "property_visibility",
                        None
                    ),

                    "priority_search":
                    getattr(
                        active_plan,
                        "priority_search",
                        None
                    ),

                    "meta_ads_promotion":
                    getattr(
                        active_plan,
                        "meta_ads_promotion",
                        None
                    ),

                    "bulk_whatsapp_message":
                    getattr(
                        active_plan,
                        "bulk_whatsapp_message",
                        None
                    ),

                    "poster_creation":
                    getattr(
                        active_plan,
                        "poster_creation",
                        None
                    ),

                    "social_media_marketing":
                    getattr(
                        active_plan,
                        "social_media_marketing",
                        None
                    ),

                    "lead_follow_support":
                    getattr(
                        active_plan,
                        "lead_follow_support",
                        None
                    ),

                    "best_suited_for":
                    getattr(
                        active_plan,
                        "best_suited_for",
                        None
                    )
                },

                "plan_start_date":
                highest_subscription.purchased_at,

                "plan_expiry_date":
                highest_subscription.expiry_date,

                "is_paid_user":
                profile.is_paid_user,

                "user_role":
                profile.user_role,

                # ======================================
                # CURRENT PLAN LIMITS
                # ======================================

                "property_limit":
                total_property_limit,

                "residential_limit":
                total_residential_limit,

                "commercial_limit":
                total_commercial_limit,

                "remaining_property":
                max(
                    total_property_limit -
                    profile.total_property_used,
                    0
                ),

                "remaining_residential":
                max(
                    total_residential_limit -
                    profile.residential_property_used,
                    0
                ),

                "remaining_commercial":
                max(
                    total_commercial_limit -
                    profile.commercial_property_used,
                    0
                ),

                # ======================================
                # PROPERTY USAGE TRACKER
                # ======================================

                "property_used":
                profile.total_property_used,

                "residential_used":
                profile.residential_property_used,

                "commercial_used":
                profile.commercial_property_used,

                # ======================================
                # ACTUAL PROPERTY COUNTS
                # ======================================

                "total_properties":
                total_properties,

                "total_residential_properties":
                residential_properties,

                "total_commercial_properties":
                commercial_properties,

                # ======================================
                # EDIT OPTION
                # ======================================

                "property_edit_option":
                active_plan.property_edit_option,

                # ======================================
                # UPGRADE INFORMATION
                # ======================================

                "active_subscription_count":
                subscriptions.count(),

                "active_subscriptions":
                active_subscriptions,

                # ======================================
                # CURRENT ACTIVE SUBSCRIPTION
                # ======================================

                "current_active_subscription": {

                    "plan_id":
                    str(highest_subscription.plan.id),

                    "plan_name":
                    highest_subscription.plan.name,

                    "property_limit":
                    highest_subscription.plan.property_listing_limit,

                    "is_primary":
                    highest_subscription.is_primary,

                    "purchased_at":
                    highest_subscription.purchased_at,

                    "expiry_date":
                    highest_subscription.expiry_date
                },

                # ======================================
                # UPGRADE PLAN
                # ======================================

                "upgrade_plan": (

                    {
                        "plan_id":
                        str(
                            subscriptions.exclude(
                                id=highest_subscription.id
                            ).first().plan.id
                        ),

                        "plan_name":
                        subscriptions.exclude(
                            id=highest_subscription.id
                        ).first().plan.name,

                        "property_limit":
                        subscriptions.exclude(
                            id=highest_subscription.id
                        ).first().plan.property_listing_limit,

                        "expiry_date":
                        subscriptions.exclude(
                            id=highest_subscription.id
                        ).first().expiry_date
                    }

                    if subscriptions.count() > 1

                    else None
                )
            }

        })

class OwnerDashboardAPIView(APIView):

    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        try:

            user = request.user

            counts = get_property_remaining_counts(user)

            total_properties = counts["total_properties"]

            enquiries_qs = PropertyEnquiry.objects.filter(
                property__user=user
            )

            total_enquiries = enquiries_qs.count()
            current_property_count = Property.objects.filter(
                user=user,
                deleted=False
            ).count()

            deleted_property_count = max(
                total_properties - current_property_count,
                0
            )

            current_year = timezone.now().year

            monthly = (
                enquiries_qs
                .filter(created_at__year=current_year)
                .annotate(
                    month=ExtractMonth("created_at")
                )
                .values("month")
                .annotate(
                    count=Count("id")
                )
                .order_by("month")
            )

            month_map = {
                1: "Jan",
                2: "Feb",
                3: "Mar",
                4: "Apr",
                5: "May",
                6: "Jun",
                7: "Jul",
                8: "Aug",
                9: "Sep",
                10: "Oct",
                11: "Nov",
                12: "Dec"
            }

            month_counts = {
                item["month"]: item["count"]
                for item in monthly
            }

            monthly_data = [
                {
                    "month": month_map[i],
                    "count": month_counts.get(i, 0)
                }
                for i in range(1, 13)
            ]

            return Response({

                "status": True,

                "message":
                "Owner dashboard fetched successfully",

                "data": {

                    "property_listed":
                    total_properties,

                    "deleted_property_count":
                    deleted_property_count,


                    "remaining_property":
                    counts["remaining_property"],

                    "residential_remaining":
                    counts["residential_remaining"],

                    "commercial_remaining":
                    counts["commercial_remaining"],

                    "total_enquiries":
                    total_enquiries,

                    "monthly_enquiries":
                    monthly_data
                }

            }, status=status.HTTP_200_OK)

        except Exception as e:

            return Response({

                "status": False,
                "message": str(e)

            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserPropertyListAPIView(APIView):

    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        properties = (
            Property.objects
            .filter(user=user,deleted=False)
            .select_related(
                "category",
                "subcategory",
                "purpose",
                "package"
            )
            .prefetch_related("amenities")
            .order_by("-created_at")
        )

        counts = get_property_remaining_counts(user)

        edit_data = get_edit_remaining_count(user)

        active_subscriptions = (
            UserPlanSubscription.objects
            .filter(
                user=user,
                is_active=True,
                expiry_date__gt=timezone.now()
            )
            .select_related("plan")
            .order_by("purchased_at")
        )

        has_active_plan = active_subscriptions.exists()

        has_single_property_package = (
            not has_active_plan 
        )

        serializer = UserPropertySerializer(
            properties,
            many=True,
            context={
                "request": request
            }
        )

        remaining_property = counts.get(
            "remaining_property",
            0
        )

        subscription_total_property = 0
        subscription_used_property = 0

        for subscription in active_subscriptions:

            listing_type = str(
                subscription.plan.listing_type or ""
            ).lower()

            residential_match = re.search(
                r"(\d+)\s*residential",
                listing_type
            )

            residential_limit = (
                int(residential_match.group(1))
                if residential_match
                else 0
            )

            commercial_match = re.search(
                r"(\d+)\s*commercial",
                listing_type
            )

            commercial_limit = (
                int(commercial_match.group(1))
                if commercial_match
                else 0
            )

            subscription_total_property += (
                residential_limit +
                commercial_limit
            )

            subscription_used_property += (
                subscription.residential_property_used or 0
            )

            subscription_used_property += (
                subscription.commercial_property_used or 0
            )

        residential_remaining = counts.get(
            "residential_remaining",
            0
        )

        residential_subscription_total = 0
        residential_subscription_used = 0

        for subscription in active_subscriptions:

            listing_type = str(
                subscription.plan.listing_type or ""
            ).lower()

            residential_match = re.search(
                r"(\d+)\s*residential",
                listing_type
            )

            residential_limit = (
                int(residential_match.group(1))
                if residential_match
                else 0
            )

            residential_subscription_total += (
                residential_limit
            )

            residential_subscription_used += (
                subscription.residential_property_used or 0
            )

        commercial_remaining = counts.get(
            "commercial_remaining",
            0
        )

        commercial_subscription_total = 0
        commercial_subscription_used = 0

        for subscription in active_subscriptions:

            listing_type = str(
                subscription.plan.listing_type or ""
            ).lower()

            commercial_match = re.search(
                r"(\d+)\s*commercial",
                listing_type
            )

            commercial_limit = (
                int(commercial_match.group(1))
                if commercial_match
                else 0
            )

            commercial_subscription_total += (
                commercial_limit
            )

            commercial_subscription_used += (
                subscription.commercial_property_used or 0
            )

        FREE_PROPERTY_LIMIT = 2

        residential_total = (
            FREE_PROPERTY_LIMIT
            +
            residential_subscription_total
        )

        commercial_total = (
            FREE_PROPERTY_LIMIT
            +
            commercial_subscription_total
        )

        total_property = (
            FREE_PROPERTY_LIMIT
            +
            subscription_total_property
        )

        used_property = max(
            total_property -
            remaining_property,
            0
        )

        residential_used = max(
            residential_total -
            residential_remaining,
            0
        )

        commercial_used = max(
            commercial_total -
            commercial_remaining,
            0
        )

        remaining_edit = edit_data.get(
            "remaining_edit",
            0
        )

        total_edit = 0
        used_edit = 0
        has_unlimited_edit = False

        for subscription in active_subscriptions:

            if subscription.is_unlimited_edit:

                has_unlimited_edit = True
                break

            total_edit += (
                subscription.edit_limit_count or 0
            )

            used_edit += (
                subscription.edit_used or 0
            )

        single_property_edit_total = 0
        single_property_edit_used = 0

        for prop in properties:

            if prop.single_property_package:

                single_property_edit_total += (
                    prop.single_property_edit_limit or 0
                )

                single_property_edit_used += (
                    prop.single_property_edit_used or 0
                )

        if not has_unlimited_edit:

            total_edit += (
                single_property_edit_total
            )

            used_edit += (
                single_property_edit_used
            )

        if has_unlimited_edit:

            edit_count = [
                0,
                "Unlimited"
            ]

        else:

            used_edit = min(
                used_edit,
                total_edit
            )

            edit_count = [
                used_edit,
                total_edit
            ]

        property_edit_data = []

        for prop in properties:

            if prop.single_property_package:

                remaining = max(
                    (
                        prop.single_property_edit_limit or 0
                    )
                    -
                    (
                        prop.single_property_edit_used or 0
                    ),
                    0
                )

            else:

                remaining = None

            property_edit_data.append({
                "property_id": prop.id,
                "remaining_edit": remaining
            })

        return Response({

            "status": True,

            "message":
                "Properties fetched successfully",

            "is_plan_chosen":
                has_active_plan,

            "has_single_property_package":
                has_single_property_package,

            "remaining_property": counts["remaining_property"],

            "residential_remaining": counts["residential_remaining"],

            "commercial_remaining": counts["commercial_remaining"],

            "remaining_edit_count": edit_data["remaining_edit"],

            "remaining_used": [
                used_property,
                total_property
            ],

            "residential_used": [
                residential_used,
                residential_total
            ],

            "commercial_used": [
                commercial_used,
                commercial_total
            ],

            "used_edit_count":
                edit_count,

            "single_property_edit":
                property_edit_data,

            "data":
                serializer.data

        }, status=status.HTTP_200_OK)


class UserPropertyCreateAPIView(APIView):

    authentication_classes = [UserJWTAuthentication]
    permission_classes = [IsAuthenticated]
    # parser_classes = [MultiPartParser, FormParser]
    parser_classes = [
        ImageCompressionMultiPartParser,
        FormParser,
    ]

    def handle_exception(self, exc):

        if isinstance(exc, ParseError):

            return Response({
                "status": False,
                "message": "Image can't be compressed. Please upload another image."
            }, status=400)

        return super().handle_exception(exc)

    # =====================================================
    # PARSE LIST FIELD
    # =====================================================

    def parse_list_field(self, request, field_name):

        raw_values = request.data.getlist(field_name)

        if not raw_values:

            value = request.data.get(field_name)

            if value:
                raw_values = [value]

        parsed = []

        for v in raw_values:

            if not v:
                continue

            if isinstance(v, str):

                try:
                    decoded = json.loads(v)

                except:
                    decoded = v

            else:
                decoded = v

            if isinstance(decoded, list):

                parsed.extend(decoded)

            elif isinstance(decoded, dict):

                parsed.append(decoded)

            else:

                parsed.append(decoded)

        return parsed

    # =====================================================
    # POST
    # =====================================================

    def post(self, request):

        user = request.user

        # =================================================
        # GET REMAINING COUNTS
        # =================================================

        counts = get_property_remaining_counts(user)

        remaining_property = counts[
            "remaining_property"
        ]

        residential_remaining = counts[
            "residential_remaining"
        ]

        commercial_remaining = counts[
            "commercial_remaining"
        ]

        # =================================================
        # CATEGORY VALIDATION
        # =================================================

        category_id = request.data.get("category")

        if not category_id:

            return Response({

                "status": False,
                "message": "Category is required"

            }, status=400)

        try:

            category = Category.objects.get(
                id=category_id
            )

        except Category.DoesNotExist:

            return Response({

                "status": False,
                "message": "Invalid category"

            }, status=400)

        category_name = (
            category.name.lower().strip()
        )

        if remaining_property <= 0:

            return Response({

                "status": False,

                "message":
                "Property limit exceeded",

                "remaining_property":
                remaining_property,

                "residential_remaining":
                residential_remaining,

                "commercial_remaining":
                commercial_remaining

            }, status=400)

        if category_name in ["residential", "land / plot"]:

            if residential_remaining <= 0:

                return Response({

                    "status": False,
                    "message": "Residential property limit exceeded",

                    "remaining_property": remaining_property,
                    "residential_remaining": residential_remaining,
                    "commercial_remaining": commercial_remaining

                }, status=400)

        if category_name in ["commercial", "industrial"]:
            if commercial_remaining <= 0:
                return Response({

                    "status": False,
                    "message": "Commercial property limit exceeded",

                    "remaining_property": remaining_property,
                    "residential_remaining": residential_remaining,
                    "commercial_remaining": commercial_remaining

                }, status=400)

        # =================================================
        # SERIALIZER
        # =================================================

        serializer = UserPropertySerializer(

            data=request.data,

            context={

                "request": request,

                "amenities_list":
                self.parse_list_field(
                    request,
                    "amenities"
                ),

                "selling_points_list":
                self.parse_list_field(
                    request,
                    "selling_points"
                ),

                "land_mark_list":
                self.parse_list_field(
                    request,
                    # "land_mark"
                    "landmarks"
                ),

                "features_list":
                self.parse_list_field(
                    request,
                    "field_values"
                ),
            }
        )

        # =================================================
        # VALIDATION
        # =================================================

        if not serializer.is_valid():

            return Response({

                "status": False,
                "errors": serializer.errors

            }, status=400)

        # =================================================
        # SEPARATE IMAGE AND VIDEO FILES
        # =================================================

        media_files = request.FILES.getlist("images")

        image_files = []
        video_files = []

        for media in media_files:

            content_type = (
                getattr(media, "content_type", "") or ""
            ).lower()

            file_name = media.name.lower()

            if content_type.startswith("image/") or file_name.endswith((
                ".jpg", ".jpeg", ".png", ".webp",
                ".gif", ".bmp"
            )):

                image_files.append(media)

            elif content_type.startswith("video/") or file_name.endswith((
                ".mp4", ".mov", ".avi", ".mkv",
                ".webm", ".m4v", ".mpeg", ".mpg"
            )):

                video_files.append(media)

            else:

                return Response({
                    "status": False,
                    "message": f"Unsupported file type: {media.name}"
                }, status=400)


        # =================================================
        # COMPRESS ALL UPLOADED VIDEOS
        # =================================================

        compressed_video_files = []

        for video in video_files:

            try:

                compressed_video = compress_video(video)

                if not compressed_video or compressed_video.size == 0:

                    raise ValueError("Compressed video is empty.")

                compressed_video.seek(0)

                compressed_video_files.append(compressed_video)

            except (ValueError, RuntimeError, OSError) as exc:

                return Response({
                    "status": False,
                    "message": (
                        f"Unable to compress video '{video.name}'. "
                        f"Please upload another video. Details: {str(exc)}"
                    )
                }, status=400)

        active_subscription = get_available_subscription(
            user,
            category_name
        )
        profile = user.profile

        if not active_subscription:

            if profile.total_property_used >= 2:

                return Response({
                    "status": False,
                    "message": "Your without plan limit reached. Please purchase a plan to continue."
                }, status=400)

        # IF USER HAS NO SUBSCRIPTION
        # STORE PROPERTY IN REDIS

        if not active_subscription:

            cache_key = (
                f"pending_property_{user.id}_{uuid.uuid4()}"
            )

            # image = request.FILES.get("image")

            # images = request.FILES.getlist("images")

            image = request.FILES.get("image")

            # media_files = request.FILES.getlist("images")

            # images = []
            # videos = []

            # for media in media_files:

            #     content_type = media.content_type or ""

            #     if content_type.startswith("image/"):

            #         images.append(media)

            #     elif content_type.startswith("video/"):

            #         videos.append(media)

            #     else:

            #         return Response({

            #             "status": False,

            #             "message": "Only image and video files are allowed."

            #         }, status=400)

            property_data = serializer.validated_data.copy()

            # ---------------------------------------------

            # property_data["category"] = str(
            #     property_data["category"].id
            # )

            # property_data["purpose"] = str(
            #     property_data["purpose"].id
            # )

            # if property_data.get("subcategory"):

            #     property_data["subcategory"] = str(
            #         property_data["subcategory"].id
            #     )

            # property_data["user"] = str(user.id)
            # ---------------------------------------------
            # CONVERT MODEL / UUID / STRING SAFELY
            # ---------------------------------------------

            category = property_data.get("category")

            if category:

                property_data["category"] = str(

                    category.id

                    if hasattr(category, "id")

                    else category

                )

            purpose = property_data.get("purpose")

            if purpose:

                property_data["purpose"] = str(

                    purpose.id

                    if hasattr(purpose, "id")

                    else purpose

                )

            subcategory = property_data.get("subcategory")

            if subcategory:

                property_data["subcategory"] = str(

                    subcategory.id

                    if hasattr(subcategory, "id")

                    else subcategory

                )

            property_data["user"] = str(user.id)

            # ---------------------------------------------

            property_data["amenities"] = [

                str(x.id)

                for x in serializer.context[
                    "amenities_list"
                ]

                if hasattr(x, "id")
            ]

            property_data["selling_points"] = (
                serializer.context["selling_points_list"]
            )

            property_data["landmarks"] = (
                serializer.context["land_mark_list"]
            )

            property_data["field_values"] = (
                serializer.context["features_list"]
            )

            # ---------------------------------------------
            # STORE IMAGES
            # ---------------------------------------------

            if image:

                property_data["main_image"] = base64.b64encode(

                    image.read()

                ).decode()

                property_data["main_image_name"] = image.name

            # =============================================
            # STORE MULTIPLE IMAGES IN REDIS
            # =============================================

            multiple_images = []

            for img in image_files:

                img.seek(0)

                multiple_images.append({
                    "name": img.name,
                    "content": base64.b64encode(
                        img.read()
                    ).decode()
                })

            property_data["multiple_images"] = multiple_images


            # =============================================
            # STORE COMPRESSED VIDEOS IN REDIS
            # =============================================

            multiple_videos = []

            for video in compressed_video_files:

                video.seek(0)

                multiple_videos.append({
                    "name": video.name,
                    "content": base64.b64encode(
                        video.read()
                    ).decode()
                })

            property_data["multiple_videos"] = multiple_videos

            # multiple_images = []

            # for img in images:

            #     multiple_images.append({

            #         "name": img.name,

            #         "content": base64.b64encode(

            #             img.read()

            #         ).decode()

            #     })

            # property_data["multiple_images"] = multiple_images

            # ---------------------------------------------
            single_plan = SinglePropertyPackage.objects.filter(
                is_active=True
            ).first()

            if not single_plan:

                return Response({

                    "status": False,

                    "message": "Single Property Package not available"

                }, status=400)

            cache.set(

                cache_key,

                property_data,

                timeout=60 * 30

            )

            return Response({

                "status": True,
                "payment_required": True,
                "message": "Property validated successfully",
                "plan_id": str(single_plan.id),
                "plan_name": single_plan.name,
                # "payment_id": str(payment.id),
                # "order_id": razorpay_order["id"],
                "cache_key": cache_key,
                "amount": 5000

            })

        # =================================================
        # SAVE PROPERTY
        # =================================================

        property_obj = serializer.save(
            package=(
                active_subscription.plan
                if active_subscription
                else None
            ),
              
            subscription=active_subscription,
            paid="yes" if active_subscription else "no"
        )
        request.user.profile.increase_property_usage(
            property_obj.category.name
        )
        if active_subscription:
            active_subscription.increase_property_usage(
                property_obj.category.name
            )

        # =================================================
        # SINGLE IMAGE
        # =================================================

        image = request.FILES.get("image")

        if image:

            property_obj.image = image
            property_obj.save()

        # =================================================
        # MULTIPLE IMAGES
        # =================================================

        # images = request.FILES.getlist("images")

        # if images:

        #     PropertyImage.objects.bulk_create([

        #         PropertyImage(
        #             property=property_obj,
        #             image=img
        #         )

        #         for img in images
        #     ])


        # =================================================
        # SAVE MULTIPLE IMAGES
        # =================================================

        for img in image_files:

            img.seek(0)

            PropertyImage.objects.create(
                property=property_obj,
                image=img
            )


        # =================================================
        # SAVE COMPRESSED VIDEOS
        # =================================================

        for video in compressed_video_files:

            video.seek(0)

            PropertyVideo.objects.create(
                property=property_obj,
                video=video
            )

        # media_files = request.FILES.getlist("images")

        # for media in media_files:

        #     content_type = media.content_type or ""

        #     # =========================================
        #     # SAVE IMAGES
        #     # =========================================

        #     if content_type.startswith("image/"):

        #         PropertyImage.objects.create(

        #             property=property_obj,

        #             image=media

        #         )

        #     # =========================================
        #     # SAVE VIDEOS
        #     # =========================================

        #     elif content_type.startswith("video/"):

        #         PropertyVideo.objects.create(

        #             property=property_obj,

        #             video=media

        #         )

            # else:

            #     return Response({

            #         "status": False,

            #         "message": "Only image and video files are allowed."

            #     }, status=400)

        # =================================================
        # REFRESH COUNTS
        # =================================================

        updated_counts = (
            get_property_remaining_counts(user)
        )

        # =================================================
        # RESPONSE
        # =================================================

        return Response({

            "status": True,

            "message":
            "Property created successfully",

            "remaining_property":
            updated_counts["remaining_property"],

            "residential_remaining":
            updated_counts["residential_remaining"],

            "commercial_remaining":
            updated_counts["commercial_remaining"],

            "data":
            UserPropertySerializer(

                property_obj,

                context={
                    "request": request
                }

            ).data

        }, status=201)

        

class CreatePaymentAPIView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    def get_auth_user(self, request):

        auth_header = request.headers.get(
            "Authorization"
        )

        if not auth_header:

            return None, None, None

        try:

            token = auth_header.split(" ")[1]

            decoded = AccessToken(token)

        except Exception:

            return None, None, None

        user = None
        agent = None

        user_id = decoded.get("user_id")

        username = decoded.get("username")

        # =================================================
        # USER
        # =================================================

        if user_id:

            user = UserCreate.objects.filter(
                id=user_id
            ).first()

        # =================================================
        # AGENT
        # =================================================

        if not user and username:

            agent = AgentUserProfile.objects.filter(
                username=username
            ).first()

        role = None

        if user:

            role = "user"

        elif agent:

            role = "agent"

        return user, agent, role

    # =====================================================
    # GET PLAN OBJECT USING ONLY plan_id
    # =====================================================

    def get_plan_object(self, plan_id):
        # =================================================
        # SINGLE PROPERTY PACKAGE
        # =================================================

        single_property = SinglePropertyPackage.objects.filter(
            id=plan_id,
            is_active=True
        ).first()

        if single_property:

            return single_property, "single_property"

        # =================================================
        # OWNER PLAN
        # =================================================

        owner_plan = Userplan.objects.filter(
            id=plan_id
        ).first()

        if owner_plan:

            return owner_plan, "owner_plan"

        # =================================================
        # PREMIUM PLAN
        # =================================================

        premium_plan = PremiumPlan.objects.filter(
            id=plan_id
        ).first()

        if premium_plan:

            return premium_plan, "premium"

        # =================================================
        # ELITE PLAN
        # =================================================

        elite_plan = ElitePlan.objects.filter(
            id=plan_id
        ).first()

        if elite_plan:

            return elite_plan, "elite"

        # =================================================
        # AGENT PLAN
        # =================================================

        agent_plan = AgentPlan.objects.filter(
            id=plan_id
        ).first()

        if agent_plan:

            return agent_plan, "basic"

        # =================================================
        # SLIDER ADS
        # =================================================

        slider_plan = AdvertisementPackage.objects.filter(
            id=plan_id,
            ad_format="slider"
        ).first()

        if slider_plan:

            return slider_plan, "slider"

        # =================================================
        # BANNER ADS
        # =================================================

        banner_plan = AdvertisementPackage.objects.filter(
            id=plan_id,
            ad_format="banner"
        ).first()

        if banner_plan:

            return banner_plan, "banner"

        # =================================================
        # SHORT REEL
        # =================================================

        short_reel = ReelPackage.objects.filter(
            id=plan_id,
            reel_type="short_reel"
        ).first()

        if short_reel:

            return short_reel, "short_reel"

        # =================================================
        # CINEMATIC REEL
        # =================================================

        cinematic_reel = ReelPackage.objects.filter(
            id=plan_id,
            reel_type="cinematic_reel"
        ).first()

        if cinematic_reel:

            return cinematic_reel, "cinematic_reel"

        return None, None
    def get_plan_price(self, plan, plan_type):

        if plan_type in [
            "slider",
            "banner",
            "short_reel",
            "cinematic_reel"
        ]:

            return float(plan.price_per_day)

        return float(plan.price)

    # =====================================================
    # GET PLAN NAME
    # =====================================================

    def get_plan_name(self, plan):

        return plan.name

    # =====================================================
    # GET PLAN VALIDITY
    # =====================================================

    def get_plan_validity(self, plan, plan_type):

        # =================================================
        # OWNER PLAN
        # =================================================

        if plan_type == "owner_plan":

            return getattr(
                plan,
                "validity",
                None
            )

        # =================================================
        # PREMIUM PLAN
        # =================================================
        elif plan_type == "single_property":

            return None

        elif plan_type == "premium":

            return getattr(
                plan,
                "validity",
                None
            )

        # =================================================
        # ELITE PLAN
        # =================================================

        elif plan_type == "elite":

            return getattr(
                plan,
                "plan_validity_days",
                None
            )

        return None
    
    def deactivate_expired_plans(self, user):

        subscriptions = UserPlanSubscription.objects.filter(
            user=user,
            is_active=True
        )

        for sub in subscriptions:

            if (
                sub.expiry_date
                and timezone.now() > sub.expiry_date
            ):

                sub.is_active = False

                sub.save(
                    update_fields=["is_active"]
                )
            
    def deactivate_expired_agent_plans(self, agent):

        Subscription.objects.filter(
            agent=agent,
            is_active=True,
            end_date__lt=timezone.now().date()
        ).update(
            is_active=False
        )

    # =====================================================
    # POST
    # =====================================================

    def post(self, request):

        try:

            # =================================================
            # AUTH USER
            # =================================================

            user, agent, role = self.get_auth_user(
                request
            )

            if not role:

                return Response({
                    "status": False,
                    "message": "Invalid token"
                }, status=401)

            pending_registration = None

            if role == "user" and user:
                pending_registration = (
                    PendingAgentRegistration.objects.filter(
                        submitted_by=user,
                        status="pending"
                    )
                    .order_by("-created_at")
                    .first()
                )

            plan_id = request.data.get("plan_id")
            plan, plan_type = self.get_plan_object(plan_id)
            

            if role == "user" and plan_type == "owner_plan":
                profile = user.profile

                if profile.total_property_used < 2:
                    return Response({
                        "status": False,
                        "message": "You must add at least 2 properties before selecting a plan",
                        "property_count": profile.total_property_used,
                        "required": 2
                    }, status=400)

            plan_id = request.data.get(
                "plan_id"
            )

            if not plan_id:

                return Response({
                    "status": False,
                    "message": "plan_id required"
                }, status=400)
            try:

                plan_id = uuid.UUID(
                    str(plan_id)
                )

            except Exception:

                return Response({
                    "status": False,
                    "message":
                    "Invalid UUID plan_id"
                }, status=400)

            plan, plan_type = self.get_plan_object(
                plan_id
            )
            if role == "agent" and plan_type in [
                "slider",
                "banner"
            ]:

                AdvertisementRequestNotification.objects.create(

                    title="New Advertisement Request",

                    message=(
                        f"{agent.username} requested the "
                        f"{plan.name}. Please contact the agent "
                        f"to discuss the advertisement requirements."
                    ),

                    notification_type="advertisement_request",

                    advertisement_package=plan,

                    agent=agent
                )

                return Response({

                    "status": True,

                    "message": (
                        "Your advertisement request has been submitted successfully. "
                        "Our team will contact you shortly to discuss your advertisement requirements."
                    )

                }, status=201)
            # =================================================
            # AGENT PLAN LIMIT
            # =================================================

            if role == "agent" and plan_type not in [
                "short_reel",
                "cinematic_reel",
            ]:

                self.deactivate_expired_agent_plans(agent)

                active_agent_subscriptions = Subscription.objects.filter(
                    agent=agent,
                    is_active=True,
                    end_date__gt=timezone.now().date()
                )

                if active_agent_subscriptions.count() >= 2:

                    return Response({

                        "status": False,

                        "message": "Maximum 2 active agent plans allowed"

                    }, status=400)
            
            if role == "user" and plan_type == "owner_plan":

                # ==========================================
                # AUTO EXPIRE OLD PLANS
                # ==========================================

                self.deactivate_expired_plans(user)

                active_subscription_count = UserPlanSubscription.objects.filter(
                    user=user,
                    is_active=True,
                    expiry_date__gt=timezone.now()
                ).count()

                # ==========================================
                # MAX 2 ACTIVE PLANS
                # ==========================================

                if active_subscription_count >= 2:

                    return Response({
                        "status": False,
                        "message": "Maximum 2 active plans allowed"
                    }, status=400)

            # =================================================
            # PRICE
            # =================================================

            amount = self.get_plan_price(
                plan,
                plan_type
            )

            amount_paise = int(
                amount * 100
            )

            # =================================================
            # RAZORPAY
            # =================================================

            client = razorpay.Client(auth=(

                settings.RAZORPAY_KEY_ID,

                settings.RAZORPAY_KEY_SECRET
            ))

            razorpay_order = client.order.create({

                "amount": amount_paise,

                "currency": "INR",

                "payment_capture": 1
            })
            payment = Payment.objects.create(

                user=user if role == "user" else None,

                agent=agent if role == "agent" else None,
                pending_registration=pending_registration,

                plan_type=plan_type,

                amount=amount,

                razorpay_order_id=razorpay_order["id"],
                user_plan=(
                    plan if plan_type == "owner_plan"
                    else None
                ),
                premium_plan=(
                    plan if plan_type == "premium"
                    else None
                ),
                elite_plan=(
                    plan if plan_type == "elite"
                    else None
                ),
                agent_plan=(
                    plan if plan_type == "basic"
                    else None
                ),
                single_property_package=(
                    plan if plan_type == "single_property"
                    else None
                ),
                reel_package=(
                    plan if plan_type in [
                        "short_reel",
                        "cinematic_reel"
                    ] else None
                ),
                payment_status="created"
            )
            payment_data = {

                "payment_db_id":
                str(payment.id),

                "plan_id":
                str(plan.id),

                "plan_type":
                plan_type,

                "plan_name":
                self.get_plan_name(plan),

                "plan_price":
                str(amount),

                "plan_validity":
                self.get_plan_validity(
                    plan,
                    plan_type
                ),

                "razorpay_order_id":
                razorpay_order["id"],

                "amount":
                amount_paise,

                "currency":
                "INR",

                "payment_status":
                payment.payment_status,

                "created_at":
                payment.created_at
            }
            if payment.pending_registration:

                payment_data["agent"] = {

                    "agent_id":
                    str(payment.pending_registration.id),

                    "name":
                    payment.pending_registration.full_name,

                    "email":
                    payment.pending_registration.email,

                    "mobile":
                    payment.pending_registration.phone_number,

                    "agent_type":
                    payment.pending_registration.agent_type,

                    "status":
                    payment.pending_registration.status
                }
            elif role == "user" and user:

                payment_data["user"] = {

                    "user_id":
                    str(user.id),

                    "name":
                    user.name,

                    "email":
                    user.email,

                    "mobile":
                    user.mobile,

                    "role":
                    user.role
                }

            elif role == "agent" and agent:

                payment_data["agent"] = {

                    "agent_id":
                    str(agent.id),

                    "name":
                    agent.username,

                    "email":
                    agent.email,

                    "mobile":
                    agent.phone_number,

                    "agent_type":
                    agent.agent_type
                }
            return Response({

                "status": True,

                "message":
                "Order created successfully",

                "payment":
                payment_data

            }, status=201)

        except Exception as e:

            return Response({

                "status": False,

                "message":
                "Payment creation failed",

                "error":
                str(e)

            }, status=400)



class VerifyPaymentAPIView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    # =================================================
    # VALIDITY HELPER
    # =================================================
    def get_validity_days(self, validity):

        if not validity:
            return 30

        try:
            nums = re.findall(r"\d+", str(validity))
            return int(nums[0]) if nums else int(validity)
        except Exception:
            return 30

    # =================================================
    # GET PLAN DETAILS
    # =================================================
    def get_plan_details(self, payment):

        plan_map = [
            "user_plan",
            "premium_plan",
            "elite_plan",
            "agent_plan",
            "single_property_package"
        ]

        for key in plan_map:
            plan = getattr(payment, key, None)
            if plan:
                return {
                    "name": plan.name,
                    "validity": getattr(plan, "validity", None),
                    "price": getattr(plan, "price", None)
                }

        if getattr(payment, "advertisement_package", None):
            return {
                "name": payment.advertisement_package.name,
                "validity": "1 Day",
                "price": payment.advertisement_package.price_per_day
            }

        if getattr(payment, "reel_package", None):
            return {
                "name": payment.reel_package.name,
                "validity": "1 Day",
                "price": payment.reel_package.price_per_day
            }

        return {
            "name": None,
            "validity": None,
            "price": None
        }
    # =================================================
    # DEACTIVATE EXPIRED AGENT PLANS
    # =================================================
    def deactivate_expired_agent_plans(self, agent):

        Subscription.objects.filter(
            agent=agent,
            is_active=True,
            end_date__lt=timezone.now().date()
        ).update(
            is_active=False
        )
    def post(self, request):

        try:

            payment_id = request.data.get("payment_id")
            razorpay_order_id = request.data.get("razorpay_order_id")
            razorpay_payment_id = request.data.get("razorpay_payment_id")
            razorpay_signature = request.data.get("razorpay_signature")

            if not all([payment_id, razorpay_order_id, razorpay_payment_id, razorpay_signature]):
                return Response({
                    "status": False,
                    "message": "All payment fields required"
                }, status=400)

            payment = Payment.objects.filter(
                id=payment_id,
                razorpay_order_id=razorpay_order_id
            ).first()

            if not payment:
                return Response({
                    "status": False,
                    "message": "Payment not found"
                }, status=404)

            if payment.payment_status == "success":
                return Response({
                    "status": True,
                    "message": "Payment already verified"
                })

            generated_signature = hmac.new(
                settings.RAZORPAY_KEY_SECRET.encode(),
                f"{razorpay_order_id}|{razorpay_payment_id}".encode(),
                hashlib.sha256
            ).hexdigest()

            if generated_signature != razorpay_signature:
                return Response({
                    "status": False,
                    "message": "Invalid payment signature"
                }, status=400)

            payment.razorpay_payment_id = razorpay_payment_id
            payment.razorpay_signature = razorpay_signature
            payment.payment_status = "success"
            payment.paid_at = timezone.now()
            payment.save()

            if payment.plan_type in [
                "short_reel",
                "cinematic_reel"
            ]:

                # =========================================================
                # REEL PACKAGE
                # =========================================================

                reel_package = payment.reel_package

                # ---------------------------------------------------------
                # Get reel package details
                # ---------------------------------------------------------

                if reel_package:

                    plan_name = reel_package.name

                    plan_price = reel_package.price_per_day

                    plan_validity = ""

                else:

                    plan_name = ""

                    plan_price = payment.amount

                    plan_validity = ""


                # =========================================================
                # CREATE REEL PURCHASE NOTIFICATION
                # =========================================================

                ReelPurchaseNotification.objects.create(

                    title="New Reel Package Purchased",

                    message=(
                        f"{payment.agent.username} "
                        f"purchased "
                        f"{reel_package.name}"
                        if reel_package
                        else
                        f"{payment.agent.username} "
                        f"purchased a reel package"
                    ),

                    notification_type="reel_purchase",

                    payment=payment,

                    agent=payment.agent
                )


                # =========================================================
                # PAYMENT RESPONSE
                # =========================================================

                return Response(
                    {
                        "status": True,

                        "message": (
                            "Payment verified successfully. "
                            "Our team will contact you shortly "
                            "to discuss your reel requirements."
                        ),

                        "payment": {

                            # -------------------------------------------------
                            # Payment ID
                            # -------------------------------------------------

                            "payment_db_id": str(
                                payment.id
                            ),

                            # -------------------------------------------------
                            # Agent details
                            # -------------------------------------------------

                            "paid_by": (
                                payment.agent.username
                                if payment.agent
                                else ""
                            ),

                            "paid_email": (
                                payment.agent.email
                                if payment.agent
                                else ""
                            ),

                            # -------------------------------------------------
                            # Plan details
                            # -------------------------------------------------

                            "plan_type": payment.plan_type,

                            "plan_name": plan_name,

                            "plan_validity": plan_validity,

                            # -------------------------------------------------
                            # Payment amount
                            # -------------------------------------------------

                            "plan_price": plan_price,

                            "amount_paid": str(
                                payment.amount
                            ),

                            # -------------------------------------------------
                            # Payment status
                            # -------------------------------------------------

                            "payment_status": (
                                payment.payment_status
                            ),

                            "paid_at": payment.paid_at,

                            "created_at": payment.created_at
                        }
                    },

                    status=status.HTTP_200_OK
                )

            if payment.single_property_package:

                cache_key = request.data.get("cache_key")

                if not cache_key:

                    return Response({

                        "status": False,

                        "message": "cache_key required"

                    }, status=400)

                property_data = cache.get(cache_key)

                if not property_data:

                    return Response({

                        "status": False,

                        "message": "Property data expired"

                    }, status=400)

                # Category
                category_value = property_data.get("category")

                if str(category_value).isdigit():
                    category = Category.objects.get(id=int(category_value))
                else:
                    category = Category.objects.get(name__iexact=category_value)

                # Purpose
                purpose_value = property_data.get("purpose")

                if str(purpose_value).isdigit():
                    purpose = Purpose.objects.get(id=int(purpose_value))
                else:
                    purpose = Purpose.objects.get(name__iexact=purpose_value)

                # Subcategory
                subcategory = None

                subcategory_value = property_data.get("subcategory")

                if subcategory_value:

                    if str(subcategory_value).isdigit():
                        subcategory = Subcategory.objects.get(
                            id=int(subcategory_value)
                        )

                    else:
                        subcategory = Subcategory.objects.get(
                            name__iexact=subcategory_value
                        )

                property_obj = Property.objects.create(

                    user=payment.user,

                    category=category,

                    subcategory=subcategory,

                    purpose=purpose,

                    label=property_data.get("label"),

                    description=property_data.get("description"),

                    price=property_data.get("price"),

                    perprice=property_data.get("perprice"),

                    deposit=property_data.get("deposit"),

                    phone=property_data.get("phone"),

                    whatsapp=property_data.get("whatsapp"),

                    city=property_data.get("city"),

                    district=property_data.get("district"),

                    state=property_data.get("state"),

                    taluk=property_data.get("taluk"),

                    village=property_data.get("village"),

                    pincode=property_data.get("pincode"),

                    location=property_data.get("location"),

                    selling_points=property_data.get("selling_points"),

                    land_mark=property_data.get("landmarks"),

                    paid="yes",

                    single_property_package=payment.single_property_package,

                    single_property_edit_limit=payment.single_property_package.edit_limit,

                    single_property_edit_used=0
                )

                # =============================================
                # RESTORE MAIN PROPERTY IMAGE
                # =============================================

                main_image = property_data.get("main_image")

                if main_image:

                    temp_path = None

                    try:

                        image_bytes = base64.b64decode(main_image)

                        suffix = os.path.splitext(
                            property_data.get("main_image_name", "image.jpg")
                        )[1] or ".jpg"

                        with tempfile.NamedTemporaryFile(
                            suffix=suffix,
                            delete=False
                        ) as temp_file:

                            temp_file.write(image_bytes)

                            temp_path = temp_file.name

                        upload_result = cloudinary.uploader.upload(
                            temp_path,
                            folder="properties"
                        )

                        property_obj.image = upload_result["public_id"]
                        property_obj.save(update_fields=["image"])

                    except Exception as e:

                        print("MAIN IMAGE ERROR:", str(e))

                    finally:

                        if temp_path and os.path.exists(temp_path):
                            os.remove(temp_path)


                # =============================================
                # RESTORE MULTIPLE PROPERTY IMAGES
                # =============================================

                for img in property_data.get("multiple_images", []):

                    temp_path = None

                    try:

                        image_bytes = base64.b64decode(
                            img["content"]
                        )

                        suffix = os.path.splitext(
                            img["name"]
                        )[1] or ".jpg"

                        with tempfile.NamedTemporaryFile(
                            suffix=suffix,
                            delete=False
                        ) as temp_file:

                            temp_file.write(image_bytes)

                            temp_path = temp_file.name

                        upload_result = cloudinary.uploader.upload(
                            temp_path,
                            folder="properties/multiple"
                        )

                        PropertyImage.objects.create(

                            property=property_obj,

                            image=upload_result["public_id"]

                        )

                    except Exception as e:

                        print("MULTIPLE IMAGE ERROR:", str(e))

                    finally:

                        if temp_path and os.path.exists(temp_path):
                            os.remove(temp_path)


                # =============================================
                # RESTORE MULTIPLE PROPERTY VIDEOS
                # =============================================

                for video in property_data.get("multiple_videos", []):

                    temp_path = None

                    try:

                        video_bytes = base64.b64decode(
                            video["content"]
                        )

                        suffix = os.path.splitext(
                            video["name"]
                        )[1] or ".mp4"

                        with tempfile.NamedTemporaryFile(
                            suffix=suffix,
                            delete=False
                        ) as temp_file:

                            temp_file.write(video_bytes)

                            temp_path = temp_file.name

                        # UPLOAD VIDEO TO CLOUDINARY
                        upload_result = cloudinary.uploader.upload_large(

                            temp_path,

                            folder="properties/videos",

                            resource_type="video"

                        )

                        # SAVE VIDEO PUBLIC ID
                        PropertyVideo.objects.create(

                            property=property_obj,

                            video=upload_result["public_id"]

                        )

                    except Exception as e:

                        print("MULTIPLE VIDEO ERROR:", str(e))

                    finally:

                        if temp_path and os.path.exists(temp_path):
                            os.remove(temp_path)

                # for img in property_data.get("multiple_images", []):

                #     try:

                #         image_bytes = base64.b64decode(
                #             img["content"]
                #         )

                #         suffix = os.path.splitext(
                #             img["name"]
                #         )[1]

                #         with tempfile.NamedTemporaryFile(
                #             suffix=suffix,
                #             delete=False
                #         ) as temp_file:

                #             temp_file.write(image_bytes)

                #             temp_path = temp_file.name

                #         # Upload to Cloudinary
                #         upload_result = cloudinary.uploader.upload(
                #             temp_path,
                #             folder="properties/multiple"
                #         )

                #         # Save only the public_id
                #         PropertyImage.objects.create(

                #             property=property_obj,

                #             image=upload_result["public_id"]

                #         )

                #     except Exception as e:

                #         print("MULTIPLE IMAGE ERROR:", str(e))

                #     finally:

                #         if os.path.exists(temp_path):
                #             os.remove(temp_path)

                #     # Don't stop payment verification if image upload fails
                #     pass
                if property_data.get("amenities"):

                    amenities = Amenities.objects.filter(

                        id__in=property_data["amenities"]

                    )

                    property_obj.amenities.set(amenities)
                PropertyFeature.objects.filter(
                    property=property_obj
                ).delete()

                for feature in property_data.get("field_values", []):

                    if not isinstance(feature, dict):
                        continue

                    field_name = str(
                        feature.get("name", "")
                    ).strip()

                    if not field_name:
                        continue

                    field = SubcategoryField.objects.filter(

                        subcategory=property_obj.subcategory,

                        field_name__iexact=field_name

                    ).first()

                    if not field:
                        continue

                    PropertyFeature.objects.create(

                        property=property_obj,

                        field=field,

                        value=json.dumps({

                            "option": feature.get("option"),

                            "value": feature.get("value"),

                            "icon": feature.get("icon")

                        })

                    )
                profile = UserProfile.objects.get(user=payment.user)
                payment.user.profile.increase_property_usage(
                    property_obj.category.name
                )
                cache.delete(cache_key)
                return Response({

                    "status": True,

                    "message": "Payment verified successfully",

                    "property_id": str(property_obj.id),

                    "payment": {

                        "payment_db_id": str(payment.id),

                        "plan_type": payment.plan_type,

                        "plan_name": payment.single_property_package.name,

                        "amount_paid": str(payment.amount),

                        "payment_status": payment.payment_status,

                        "paid_at": payment.paid_at

                    }

                })

            if payment.agent:

                agent = payment.agent

                self.deactivate_expired_agent_plans(agent)

                active_subscriptions = Subscription.objects.filter(
                    agent=agent,
                    is_active=True,
                    end_date__gt=timezone.now().date()
                )

                if active_subscriptions.count() >= 2:

                    return Response({

                        "status": False,

                        "message": "Maximum 2 active agent plans allowed"

                    }, status=400)

                plan_name = ""

                validity_days = 30

                property_limit = 0
                featured_limit = 0

                if payment.premium_plan:
                    plan_type = "premium"
                    plan_name = payment.premium_plan.name

                    validity_days = payment.premium_plan.validity

                    property_limit = payment.premium_plan.total_listing

                elif payment.elite_plan:
                    plan_type = "elite"
                    plan_name = payment.elite_plan.name

                    validity_days = payment.elite_plan.plan_validity_days

                    property_limit = payment.elite_plan.total_property_listings
                    featured_limit = payment.elite_plan.featured_listings_limit

                elif payment.agent_plan:
                    plan_type = "basic"
                    plan_name = payment.agent_plan.name

                    validity_days = getattr(
                        payment.agent_plan,
                        "validity",
                        30
                    )

                    property_limit = getattr(
                        payment.agent_plan,
                        "property_limit",
                        0
                    )
                edit_limit = 0

                if payment.premium_plan and payment.premium_plan.edit:

                    match = re.search(
                        r"(\d+)",
                        str(payment.premium_plan.edit)
                    )

                    if match:
                        edit_limit = int(match.group(1))

                elif payment.elite_plan and payment.elite_plan.edit:

                    match = re.search(
                        r"(\d+)",
                        str(payment.elite_plan.edit)
                    )

                    if match:
                        edit_limit = int(match.group(1))

                Subscription.objects.create(
                    payment=payment,
                    agent=agent,
                    plan_type=plan_type,
                    plan_name=plan_name,
                    property_limit=property_limit,
                    used_listings=0,
                    edit_limit=edit_limit,
                    edit_used=0,
                    featured_limit=featured_limit,
                    featured_used=0,
                    start_date=timezone.now().date(),
                    end_date=timezone.now().date() + timedelta(days=int(validity_days)),
                    is_active=True
                )


            if payment.pending_registration:

                pending = payment.pending_registration

                if pending.status != "pending":
                    return Response(
                        {
                            "status": False,
                            "message": "This registration has already been processed."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

                try:

                    with transaction.atomic():

                        # =================================================
                        # 1. APPROVE PENDING REGISTRATION
                        # =================================================

                        pending.status = "approved"
                        pending.save()

                        # =================================================
                        # 2. FIND AUTO-CREATED AGENT
                        # =================================================

                        agent = AgentUserProfile.objects.filter(
                            email__iexact=pending.email
                        ).first()

                        if not agent:

                            raise Exception(
                                "Agent profile creation failed after approval."
                            )

                        # =================================================
                        # 3. EXPIRE OLD SUBSCRIPTIONS
                        # =================================================

                        self.deactivate_expired_agent_plans(agent)

                        today = timezone.now().date()

                        # =================================================
                        # 4. CHECK ACTIVE SUBSCRIPTIONS
                        # =================================================

                        active_count = Subscription.objects.filter(
                            agent=agent,
                            is_active=True,
                            end_date__gte=today
                        ).count()

                        if active_count >= 2:

                            raise Exception(
                                "Maximum 2 active agent plans allowed."
                            )

                        # =================================================
                        # 5. DEFAULT VALUES
                        # =================================================

                        plan_type = "basic"

                        plan_name = "Basic Agent Plan"

                        validity_days = 30

                        property_limit = 0

                        featured_limit = 0

                        edit_limit = 0

                        # =================================================
                        # 6. PREMIUM PLAN
                        # =================================================

                        if pending.premium_plan:

                            plan_type = "premium"

                            plan_name = pending.premium_plan.name

                            validity_days = (
                                pending.premium_plan.validity
                            )

                            property_limit = (
                                pending.premium_plan.total_listing
                            )

                            if pending.premium_plan.edit:

                                match = re.search(
                                    r"(\d+)",
                                    str(pending.premium_plan.edit)
                                )

                                if match:
                                    edit_limit = int(
                                        match.group(1)
                                    )

                        # =================================================
                        # 7. ELITE PLAN
                        # =================================================

                        elif pending.elite_plan:

                            plan_type = "elite"

                            plan_name = pending.elite_plan.name

                            validity_days = (
                                pending.elite_plan.plan_validity_days
                            )

                            property_limit = (
                                pending.elite_plan.total_property_listings
                            )

                            featured_limit = (
                                pending.elite_plan.featured_listings_limit
                            )

                            if pending.elite_plan.edit:

                                match = re.search(
                                    r"(\d+)",
                                    str(pending.elite_plan.edit)
                                )

                                if match:
                                    edit_limit = int(
                                        match.group(1)
                                    )

                        # =================================================
                        # 8. BASIC PLAN
                        # =================================================

                        elif payment.agent_plan:

                            plan_type = "basic"

                            plan_name = payment.agent_plan.name

                            validity_days = getattr(
                                payment.agent_plan,
                                "validity",
                                30
                            )

                            property_limit = getattr(
                                payment.agent_plan,
                                "property_limit",
                                0
                            )

                        # =================================================
                        # 9. VALIDATE VALIDITY
                        # =================================================

                        try:

                            validity_days = int(
                                validity_days
                            )

                        except (
                            TypeError,
                            ValueError
                        ):

                            validity_days = 30

                        # =================================================
                        # 10. END DATE
                        # =================================================

                        end_date = (
                            today +
                            timedelta(
                                days=validity_days
                            )
                        )

                        # =================================================
                        # 11. PREVENT DUPLICATE SUBSCRIPTION
                        # =================================================

                        subscription = Subscription.objects.filter(
                            payment=payment,
                            agent=agent
                        ).first()

                        if subscription:

                            print(
                                "Subscription already exists:",
                                subscription.id
                            )

                        else:

                            # =================================================
                            # 12. CREATE SUBSCRIPTION
                            # =================================================

                            subscription = Subscription.objects.create(

                                payment=payment,

                                agent=agent,

                                plan_type=plan_type,

                                plan_name=plan_name,

                                property_limit=property_limit,

                                used_listings=0,

                                edit_limit=edit_limit,

                                edit_used=0,

                                featured_limit=featured_limit,

                                featured_used=0,

                                start_date=today,

                                end_date=end_date,

                                is_active=True
                            )


                        return Response(
                            {
                                "status": True,
                                "message": "Payment verified successfully",
                                "payment": {
                                    "payment_db_id": str(payment.id),

                                    # Use the newly created agent
                                    "paid_by": agent.username,
                                    "paid_email": agent.email,

                                    "plan_type": plan_type,
                                    "plan_name": plan_name,
                                    "plan_validity": validity_days,

                                    "plan_price": payment.amount,
                                    "amount_paid": str(payment.amount),

                                    "payment_status": payment.payment_status,
                                    "paid_at": payment.paid_at,
                                    "created_at": payment.created_at
                                },
                            },
                            status=status.HTTP_200_OK
                        )


                except Exception as exc:


                    return Response(
                        {
                            "status": False,
                            "message": str(exc)
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

            if payment.user and payment.user_plan:

                profile = UserProfile.objects.filter(
                    user=payment.user
                ).first()

                if profile:
                    expired_subscriptions = UserPlanSubscription.objects.filter(
                        user=payment.user,
                        is_active=True,
                        expiry_date__lt=timezone.now()
                    )

                    expired_subscriptions.update(
                        is_active=False
                    )

                    active_subscriptions = UserPlanSubscription.objects.filter(
                        user=payment.user,
                        is_active=True,
                        expiry_date__gt=timezone.now()
                    )

                    if active_subscriptions.count() >= 2:

                        return Response({
                            "status": False,
                            "message": "Maximum 2 active plans allowed"
                        }, status=400)

                    # ==========================================
                    # VALIDITY
                    # ==========================================

                    validity_days = self.get_validity_days(
                        payment.user_plan.validity
                    )

                    now = timezone.now()

                    expiry_date = (
                        now +
                        timedelta(days=validity_days)
                    )

                    # ==========================================
                    # CREATE SUBSCRIPTION
                    # ==========================================

                    subscription = UserPlanSubscription.objects.create(
                        user=payment.user,
                        plan=payment.user_plan,
                        is_active=True,
                        expiry_date=expiry_date
                    )

                    subscriptions = UserPlanSubscription.objects.filter(
                        user=payment.user,
                        is_active=True,
                        expiry_date__gt=timezone.now()
                    ).select_related("plan")

                    # ==========================================
                    # HIGHEST PLAN WINS
                    # ==========================================

                    highest_subscription = max(
                        subscriptions,
                        key=lambda x: (
                            int(
                                re.findall(
                                    r"\d+",
                                    str(x.plan.property_listing_limit)
                                )[0]
                            )
                            if re.findall(
                                r"\d+",
                                str(x.plan.property_listing_limit)
                            )
                            else 999999
                        )
                    )

                    UserPlanSubscription.objects.filter(
                        user=payment.user
                    ).update(
                        is_primary=False
                    )

                    highest_subscription.is_primary = True

                    highest_subscription.save(
                        update_fields=["is_primary"]
                    )

                    active_plan = highest_subscription.plan

                    # ==========================================
                    # PROFILE UPDATE
                    # ==========================================

                    profile.user_plan = active_plan

                    profile.is_paid_user = True

                    profile.user_role = "owner"

                    profile.plan_start_date = (
                        highest_subscription.purchased_at
                    )

                    profile.plan_expiry_date = (
                        highest_subscription.expiry_date
                    )

                    profile.save()

                    payment.user.role = "owner"

                    payment.user.last_plan_expiry = (
                        highest_subscription.expiry_date
                    )

                    payment.user.save()

                    if hasattr(payment.user, "user_plans"):

                        payment.user.user_plans.add(
                            payment.user_plan
                        )
            active_plan = None
            profile = None

            if payment.user:

                profile = UserProfile.objects.filter(
                    user=payment.user
                ).first()

                if profile:

                    profile.check_plan_expiry()

                    active_plan = profile.active_plan
            plan_details = self.get_plan_details(payment)

            return Response({
                "status": True,
                "message": "Payment verified successfully",
                "payment": {
                    "payment_db_id": str(payment.id),
                    "paid_by": payment.user.name if payment.user else payment.agent.username,
                    "paid_email": payment.user.email if payment.user else payment.agent.email,
                    "plan_type": payment.plan_type,
                    "plan_name": plan_details["name"],
                    "plan_validity": plan_details["validity"],
                    "plan_price": plan_details["price"],
                    "amount_paid": str(payment.amount),
                    "payment_status": payment.payment_status,
                    "paid_at": payment.paid_at,
                    "created_at": payment.created_at
                },
            })

        except Exception as e:
            return Response({
                "status": False,
                "message": "Payment verification failed",
                "error": str(e)
            }, status=400)


class AdvertisementRequestAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):

        plan_id = request.data.get("plan_id")

        if not plan_id:
            return Response({
                "status": False,
                "message": "plan_id is required"
            }, status=400)

        plan = AdvertisementPackage.objects.filter(
            id=plan_id
        ).first()

        if not plan:
            return Response({
                "status": False,
                "message": "Advertisement package not found"
            }, status=404)

        if plan.ad_format not in ["slider", "banner"]:
            return Response({
                "status": False,
                "message": "Invalid advertisement package."
            }, status=400)

        agent = request.user

        AdvertisementRequestNotification.objects.create(

            title="New Advertisement Request",

            message=(
                f"{agent.username} requested the "
                f"{plan.name}. Please contact the agent "
                f"to discuss the advertisement requirements."
            ),

            notification_type="advertisement_request",

            advertisement_package=plan,

            agent=agent
        )
        
        return Response({

            "status": True,

            "message": "Advertisement request sent successfully."

        }, status=201)

class AgentReelPurchaseNotificationAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        agent = request.user

        notifications = (
            ReelPurchaseNotification.objects.filter(
                agent=agent
            )
            .select_related(
                "payment",
                "payment__reel_package"
            )
            .order_by("-created_at")
        )

        serializer = ReelPurchaseNotificationSerializer(
            notifications,
            many=True
        )

        return Response({

            "status": True,

            "count": notifications.count(),

            "notifications": serializer.data

        })

class AgentPurchaseHistoryAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        agent = request.user
        purchase_history = []

        subscriptions = Subscription.objects.filter(
            agent=request.user
        ).order_by("-start_date")

        for subscription in subscriptions:
            payment = subscription.payment

            price = None

            if subscription.plan_type == "premium":
                plan = PremiumPlan.objects.filter(
                    name=subscription.plan_name
                ).first()

            elif subscription.plan_type == "elite":
                plan = ElitePlan.objects.filter(
                    name=subscription.plan_name
                ).first()

            else:
                plan = AgentPlan.objects.filter(
                    name=subscription.plan_name
                ).first()

            if plan:
                price = plan.price

            purchase_history.append({
                "plan_type": "Subscription",
                "plan_name": subscription.plan_name,
                "price": price,
                "purchase_date": subscription.start_date,
                "status": "Active" if subscription.is_active else "Expired",
                "order_id": payment.razorpay_order_id if payment else None,
                "payment_id": payment.razorpay_payment_id if payment else None,
            })
        reels = ReelPurchaseNotification.objects.filter(
                agent=request.user
            ).select_related(
                "payment",
                "payment__reel_package"
            )

        for reel in reels:

            package = reel.payment.reel_package

            purchase_history.append({

                "plan_type": "Reel",

                "plan_name": package.name,

                "price": package.price_per_day,

                "purchase_date": reel.created_at.date(),

                "status": reel.status.title(),
                "order_id": reel.payment.razorpay_order_id if reel.payment else None,
                "payment_id": reel.payment.razorpay_payment_id if reel.payment else None,

            })

        ads = AdvertisementRequestNotification.objects.filter(
                agent=request.user
            ).select_related(
                "advertisement_package"
            )

        for ad in ads:

            package = ad.advertisement_package

            purchase_history.append({

                "plan_type": "Advertisement",

                "plan_name": package.name,

                "price": package.price_per_day,

                "purchase_date": ad.created_at.date(),

                "status": ad.status.title(),
                # "order_id": ad.payment.razorpay_order_id if ad.payment else None,
                # "payment_id": ad.payment.razorpay_payment_id if ad.payment else None,

            })

        purchase_history.sort(
            key=lambda x: x["purchase_date"],
            reverse=True
        )

        serializer = PurchaseHistorySerializer(
            purchase_history,
            many=True
        )

        return Response({
            "status": True,
            "count": len(serializer.data),
            "plans": serializer.data
        })



class DebugDB(APIView):
    def get(self, request):
        return Response({
            "db_path": settings.DATABASES["default"]["NAME"],
            "exists": os.path.exists(settings.DATABASES["default"]["NAME"]),
            "size": os.path.getsize(settings.DATABASES["default"]["NAME"])
            if os.path.exists(settings.DATABASES["default"]["NAME"])
            else 0,
        })





class ToggleSecretUserAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):

        agent = request.user

        if not agent.is_company_agent:
            return Response(
                {
                    "error": "Only company agents can enable secret properties."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        enabled = request.data.get("secret_properties")

        if isinstance(enabled, str):
            enabled = enabled.strip().lower()

            if enabled == "true":
                enabled = True
            elif enabled == "false":
                enabled = False
            else:
                return Response(
                    {
                        "error": "secret_properties must be true or false."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

        elif not isinstance(enabled, bool):
            return Response(
                {
                    "error": "secret_properties must be true or false."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        agent.secret_properties = enabled
        agent.save(update_fields=["secret_properties"])

        return Response(
            {
                "message": "Secret property permission updated successfully.",
                "is_company_agent": agent.is_company_agent,
                "secret_properties": agent.secret_properties
            },
            status=status.HTTP_200_OK
        )


class SecretUserLoginAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response(
                {"error": "Username and password are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        secret_user = SecretUser.objects.filter(
            username=username.strip(),
            is_active=True
        ).select_related("agent").first()

        if not secret_user or not secret_user.check_password(password):
            return Response(
                {"error": "Invalid username or password."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        agent = secret_user.agent

        if (
            not agent.is_active
            or not agent.is_company_agent
            or not agent.secret_properties
        ):
            return Response(
                {"error": "Secret user access is disabled."},
                status=status.HTTP_403_FORBIDDEN
            )

        request.session.cycle_key()
        request.session["secret_user_id"] = str(secret_user.id)
        request.session["secret_user_agent_id"] = str(agent.id)
        request.session.set_expiry(60 * 60 * 8)  # 8 hours

        return Response(
            {
                "message": "Secret user login successful.",
                "login_as": "secret_user",
                "secret_user": {
                    "id": str(secret_user.id),
                    "username": secret_user.username,
                    "agent_id": str(agent.id)
                }
            },
            status=status.HTTP_200_OK
        )


class SecretUserManageAPIView(APIView):
    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]


    def check_agent_permission(self, agent):
        return agent.is_company_agent


    def post(self, request):
        agent = request.user

        if not self.check_agent_permission(agent):
            return Response(
                {"error": "You are not allowed to manage secret users."},
                status=status.HTTP_403_FORBIDDEN
            )

        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response(
                {"error": "Username and password are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        username = username.strip()

        if not username:
            return Response(
                {"error": "Username cannot be empty."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if len(password) < 8:
            return Response(
                {"error": "Password must contain at least 8 characters."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if SecretUser.objects.filter(username__iexact=username).exists():
            return Response(
                {"error": "Username already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )

        secret_user = SecretUser(
            agent=agent,
            username=username
        )
        secret_user.set_password(password)
        secret_user.save()

        return Response(
            {
                "message": "Secret user created successfully.",
                "id": str(secret_user.id),
                "username": secret_user.username,
                "is_active": secret_user.is_active
            },
            status=status.HTTP_201_CREATED
        )

    def put(self, request):
        agent = request.user

        if not self.check_agent_permission(agent):
            return Response(
                {"error": "You are not allowed to manage secret users."},
                status=status.HTTP_403_FORBIDDEN
            )

        secret_user_id = request.data.get("id")

        if not secret_user_id:
            return Response(
                {"error": "Secret user id is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        secret_user = SecretUser.objects.filter(
            id=secret_user_id,
            agent=agent
        ).first()

        if not secret_user:
            return Response(
                {"error": "Secret user not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        username = request.data.get("username")

        if username is not None:
            username = username.strip()

            if not username:
                return Response(
                    {"error": "Username cannot be empty."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if SecretUser.objects.filter(
                username__iexact=username
            ).exclude(id=secret_user.id).exists():
                return Response(
                    {"error": "Username already exists."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            secret_user.username = username

        password = request.data.get("password")

        if password is not None:
            if not password:
                return Response(
                    {"error": "Password cannot be empty."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if len(password) < 8:
                return Response(
                    {"error": "Password must contain at least 8 characters."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            secret_user.set_password(password)

        is_active = request.data.get("is_active")

        if is_active is not None:
            if not isinstance(is_active, bool):
                return Response(
                    {"error": "is_active must be true or false."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            secret_user.is_active = is_active

        secret_user.save()

        return Response(
            {
                "message": "Secret user updated successfully.",
                "id": str(secret_user.id),
                "username": secret_user.username,
                "is_active": secret_user.is_active
            },
            status=status.HTTP_200_OK
        )
    
    def delete(self, request):
        agent = request.user

        if not self.check_agent_permission(agent):
            return Response(
                {"error": "You are not allowed to manage secret users."},
                status=status.HTTP_403_FORBIDDEN
            )

        secret_user_id = request.data.get("id")

        if not secret_user_id:
            return Response(
                {"error": "Secret user id is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        secret_user = SecretUser.objects.filter(
            id=secret_user_id,
            agent=agent
        ).first()

        if not secret_user:
            return Response(
                {"error": "Secret user not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        secret_user.delete()

        return Response(
            {"message": "Secret user deleted successfully."},
            status=status.HTTP_200_OK
        )

class SecretUserListAPIView(APIView):
    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        agent = request.user

        if not agent.is_company_agent:
            return Response(
                {"error": "You are not allowed to view secret users."},
                status=status.HTTP_403_FORBIDDEN
            )

        secret_users = SecretUser.objects.filter(
            agent=agent
        ).order_by("-created_at")

        data = [
            {
                "id": str(user.id),
                "username": user.username,
                "is_active": user.is_active,
                "created_at": user.created_at
            }
            for user in secret_users
        ]

        return Response(
            {
                "count": len(data),
                "secret_users": data
            },
            status=status.HTTP_200_OK
        )


def get_secret_user_from_session(request):
    secret_user_id = request.session.get("secret_user_id")
    agent_id = request.session.get("secret_user_agent_id")

    if not secret_user_id or not agent_id:
        return None

    secret_user = SecretUser.objects.filter(
        id=secret_user_id,
        agent_id=agent_id,
        is_active=True,
        agent__is_active=True,
        agent__is_company_agent=True,
        agent__secret_properties=True
    ).select_related("agent").first()

    return secret_user


from django.db.models import Q

def get_secret_user_properties(request):

    secret_user = get_secret_user_from_session(request)

    if not secret_user:
        return AgentProperty.objects.none()

    return AgentProperty.objects.filter(
        agent_id=secret_user.agent_id,
        secret=True,
        deleted=False
    ).filter(
        Q(secret_users=secret_user) |
        Q(secret_users__isnull=True)
    ).select_related(
        "agent"
    ).prefetch_related(
        "images",
        "amenities",
        "secret_users"
    ).distinct().order_by("-created_at")

class SecretUserPropertyListAPIView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):

        secret_user_id = request.session.get("secret_user_id")
        agent_id = request.session.get("secret_user_agent_id")

        if not secret_user_id or not agent_id:
            return Response(
                {"error": "Please log in as a secret user."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        secret_user = get_secret_user_from_session(request)

        if not secret_user:
            request.session.pop("secret_user_id", None)
            request.session.pop("secret_user_agent_id", None)
            request.session.modified = True

            return Response(
                {"error": "Secret user access is disabled."},
                status=status.HTTP_403_FORBIDDEN
            )

        properties = get_secret_user_properties(request)

        serializer = CombinedPropertyListSerializer(
            properties,
            many=True,
            context={
                "request": request,
                "wishlist_ids": set()
            }
        )

        results = serializer.data

        for property_data in results:
            property_data.pop("is_wishlisted", None)

        return Response(
            {
                "message": "Secret properties retrieved successfully.",
                "count": len(results),
                "results": results
            },
            status=status.HTTP_200_OK
        )

class SecretUserPropertyDetailAPIView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    def get_secret_user(self, request):

        secret_user_id = request.session.get("secret_user_id")
        agent_id = request.session.get("secret_user_agent_id")

        if not secret_user_id or not agent_id:
            return None

        return SecretUser.objects.filter(
            id=secret_user_id,
            agent_id=agent_id,
            is_active=True,
            agent__is_active=True,
            agent__is_company_agent=True,
            agent__secret_properties=True
        ).select_related("agent").first()

    def get_profile_image(self, person, request):

        if not person:
            return None

        if getattr(person, "profile_image", None):

            try:
                return request.build_absolute_uri(
                    person.profile_image.url
                )
            except Exception:
                try:
                    return person.profile_image.url
                except Exception:
                    pass

        if getattr(person, "avatar_url", None):
            return person.avatar_url

        return None

    def get_owner_name(self, owner_text, agent_obj):

        if owner_text and str(owner_text).strip():
            return str(owner_text).strip()

        if agent_obj:

            linked_user = getattr(agent_obj, "user", None)

            if linked_user:
                for field in ("name", "full_name", "username", "email"):
                    value = getattr(linked_user, field, None)
                    if value:
                        return value

            for field in ("full_name", "username"):
                value = getattr(agent_obj, field, None)
                if value:
                    return value

        return ""

    def get(self, request, uuid_id):

        secret_user = self.get_secret_user(request)

        if not secret_user:

            if (
                request.session.get("secret_user_id")
                or request.session.get("secret_user_agent_id")
            ):
                request.session.pop("secret_user_id", None)
                request.session.pop("secret_user_agent_id", None)

                return Response(
                    {"error": "Secret user access is disabled."},
                    status=status.HTTP_403_FORBIDDEN
                )

            return Response(
                {"error": "Please log in as a secret user."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        try:
            uuid_obj = uuid.UUID(str(uuid_id))
        except (ValueError, TypeError, AttributeError):
            return Response(
                {"error": "Invalid UUID format."},
                status=status.HTTP_400_BAD_REQUEST
            )

        obj = AgentProperty.objects.filter(
            id=uuid_obj,
            agent_id=secret_user.agent_id,
            secret=True,
            deleted=False
        ).select_related(
            "agent",
            "category",
            "purpose"
        ).prefetch_related(
            "amenities",
            "images"
        ).first()

        if not obj:
            return Response(
                {"error": "Property not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = AgentPropertySerializer(
            obj,
            context={"request": request}
        )

        data = serializer.data
        agent_obj = obj.agent

        return Response(
            {
                "id": str(obj.id),

                "property_code": f"AG-{obj.id}",

                "label": data.get("label"),

                "images": data.get("images", []),

                "purpose": (
                    obj.purpose.name
                    if obj.purpose else None
                ),

                "category": {
                    "id": obj.category.id,
                    "name": obj.category.name,
                    "image": None
                } if obj.category else None,

                "description": obj.description,

                "city": obj.city,

                "state": obj.state,

                "location": obj.location,

                "land_mark": data.get("landmarks", []),

                "created_at": (
                    obj.created_at.strftime("%Y-%m-%d")
                    if obj.created_at else None
                ),

                "property_features": data.get("features", []),

                "price_details": {
                    "price": obj.price,
                    "sq_ft": (
                        str(obj.sq_ft)
                        if obj.sq_ft is not None else None
                    ),
                    "land_area": obj.land_area,
                    "perprice": obj.perprice
                },

                "contact_details": {
                    "owner": self.get_owner_name(
                        obj.owner,
                        agent_obj
                    ),

                    "property_owner": "agent",

                    "whatsapp": obj.whatsapp,

                    "phone": obj.phone,

                    "owner_profile_image": self.get_profile_image(
                        agent_obj,
                        request
                    )
                },

                "amenities": [
                    {
                        "name": amenity.name,

                        "icon": (
                            request.build_absolute_uri(amenity.icon.url)
                            if getattr(amenity, "icon", None)
                            else None
                        )
                    }
                    for amenity in obj.amenities.all()
                ],

                "key_selling_points": data.get(
                    "selling_points",
                    []
                ),

                "location_details": {
                    "village": obj.village,
                    "city": obj.city,
                    "state": obj.state,
                    "pincode": obj.pincode
                },
            },
            status=status.HTTP_200_OK
        )

# class TogglePropertySecretAPIView(APIView):

#     authentication_classes = [AgentJWTAuthentication]
#     permission_classes = [IsAuthenticated]

#     def post(self, request, property_id):

#         agent = request.user

#         if not agent.is_company_agent:
#             return Response(
#                 {
#                     "error": "Only company agents can manage secret properties."
#                 },
#                 status=status.HTTP_403_FORBIDDEN
#             )

#         property_obj = AgentProperty.objects.filter(
#             id=property_id,
#             agent=agent,
#             deleted=False
#         ).first()

#         if not property_obj:
#             return Response(
#                 {"error": "Property not found."},
#                 status=status.HTTP_404_NOT_FOUND
#             )

#         secret_value = request.data.get("secret")

#         if isinstance(secret_value, bool):
#             pass
#         elif isinstance(secret_value, str):
#             secret_value = secret_value.strip().lower()

#             if secret_value == "true":
#                 secret_value = True
#             elif secret_value == "false":
#                 secret_value = False
#             else:
#                 return Response(
#                     {"error": "The secret field must be true or false."},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )
#         else:
#             return Response(
#                 {"error": "The secret field must be true or false."},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         property_obj.secret = secret_value
#         property_obj.save(update_fields=["secret"])

#         return Response(
#             {
#                 "message": (
#                     "Property marked as secret."
#                     if property_obj.secret
#                     else "Property marked as public."
#                 ),
#                 "property_id": str(property_obj.id),
#                 "secret": property_obj.secret
#             },
#             status=status.HTTP_200_OK
#         )



import json

class TogglePropertySecretAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, property_id):

        agent = request.user

        if not agent.is_company_agent:
            return Response(
                {
                    "error": "Only company agents can manage secret properties."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        property_obj = AgentProperty.objects.filter(
            id=property_id,
            agent=agent,
            deleted=False
        ).first()

        if not property_obj:
            return Response(
                {"error": "Property not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Validate secret value
        secret_value = request.data.get("secret")

        if isinstance(secret_value, str):
            secret_value = secret_value.strip().lower()

            if secret_value == "true":
                secret_value = True
            elif secret_value == "false":
                secret_value = False
            else:
                return Response(
                    {"error": "The secret field must be true or false."},
                    status=status.HTTP_400_BAD_REQUEST
                )

        elif not isinstance(secret_value, bool):
            return Response(
                {"error": "The secret field must be true or false."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get selected secret usernames
        secret_usernames = request.data.get("secret_usernames", [])

        if secret_usernames is None or secret_usernames == "":
            secret_usernames = []

        # Convert JSON string into Python list
        if isinstance(secret_usernames, str):
            try:
                secret_usernames = json.loads(secret_usernames)
            except json.JSONDecodeError:
                return Response(
                    {
                        "error": "Invalid secret_usernames format."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Validate list
        if not isinstance(secret_usernames, list) or not all(
            isinstance(name, str) and name.strip()
            for name in secret_usernames
        ):
            return Response(
                {
                    "error": "secret_usernames must be a list of valid usernames."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not secret_value and secret_usernames:
            return Response(
                {
                    "error": "Secret usernames cannot be assigned when the property is public."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Fetch secret users belonging to this agent
        secret_users = SecretUser.objects.filter(
            agent=agent
        )

        if secret_value:

            if secret_usernames:

                selected_names = [name.strip() for name in secret_usernames]

                # Case-insensitive username matching
                from django.db.models import Q

                username_filter = Q()

                for username in selected_names:
                    username_filter |= Q(username__iexact=username)

                selected_users = secret_users.filter(username_filter)

                found_usernames = {
                    username.lower()
                    for username in selected_users.values_list(
                        "username", flat=True
                    )
                }

                missing_usernames = [
                    username for username in selected_names
                    if username.lower() not in found_usernames
                ]

                if missing_usernames:
                    return Response(
                        {
                            "error": "Some secret users were not found.",
                            "missing_usernames": missing_usernames
                        },
                        status=status.HTTP_404_NOT_FOUND
                    )

            else:
                # No usernames passed: assign all secret users
                selected_users = secret_users

        else:
            selected_users = SecretUser.objects.none()

        # Save property and secret-user assignments
        property_obj.secret = secret_value
        property_obj.save(update_fields=["secret"])

        # Update ManyToMany relationship
        property_obj.secret_users.set(selected_users)

        return Response(
            {
                "message": (
                    "Property marked as secret successfully."
                    if property_obj.secret
                    else "Property marked as public successfully."
                ),
                "property_id": str(property_obj.id),
                "secret": property_obj.secret,
                "secret_users": [
                    {
                        "id": str(user.id),
                        "username": user.username
                    }
                    for user in selected_users
                ]
            },
            status=status.HTTP_200_OK
        )



class AgentPropertySecretAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        properties = AgentProperty.objects.filter(
            agent=user,
            deleted=False
        ).select_related(
            "category",
            "subcategory",
            "purpose"
        ).prefetch_related(
            "images",
            "amenities",
            "selling_points",
            "landmarks",
            "field_values"
        ).order_by("-created_at")

        serializer = AgentPropertyListSimpleSerializer(
            properties,
            many=True,
            context={"request": request}
        )

        total_properties = properties.count()

        active_subscriptions = list(
            Subscription.objects.filter(
                agent=user,
                is_active=True
            )
        )

        total_limit = sum(
            sub.property_limit
            for sub in active_subscriptions
        )

        total_used = sum(
            sub.used_listings
            for sub in active_subscriptions
        )

        remaining_listings = max(
            total_limit - total_used,
            0
        )

        subscription_details = []

        for subscription in active_subscriptions:

            subscription_details.append({
                "subscription_id": str(subscription.id),
                "plan_name": subscription.plan_name,
                "property_limit": subscription.property_limit,
                "used_listings": subscription.used_listings,
                "remaining_listings": max(
                    subscription.property_limit -
                    subscription.used_listings,
                    0
                ),
                "start_date": subscription.start_date,
                "end_date": subscription.end_date,
                "is_active": subscription.is_active
            })

        total_edit_limit = 0

        for sub in active_subscriptions:

            edit_value = None

            if sub.plan_type == "premium":

                premium = PremiumPlan.objects.filter(
                    name=sub.plan_name
                ).first()

                if premium:
                    edit_value = premium.edit

            elif sub.plan_type == "elite":

                elite = ElitePlan.objects.filter(
                    name=sub.plan_name
                ).first()

                if elite:
                    edit_value = elite.edit

            if not edit_value:
                continue

            match = re.search(r"\d+", str(edit_value))

            if match:
                total_edit_limit += int(match.group())

        total_used_edits = sum(
            sub.edit_used
            for sub in active_subscriptions
        )

        remaining_edits = max(
            total_edit_limit - total_used_edits,
            0
        )

        return Response(
            {
                "status": True,
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )

class AllAgentOperatingCitiesAPIView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):

        agents = AgentUserProfile.objects.filter(
            is_agent=True
        ).values_list("operating_cities", flat=True)

        unique_cities = []
        seen_cities = set()

        for operating_cities in agents:

            if not isinstance(operating_cities, list):
                continue

            for city_name in operating_cities:

                if not isinstance(city_name, str):
                    continue

                city_name = city_name.strip()

                if not city_name:
                    continue

                city_key = city_name.casefold()

                if city_key not in seen_cities:
                    unique_cities.append(city_name)
                    seen_cities.add(city_key)

        unique_cities.sort(key=str.casefold)

        return Response(
            {
                "status": True,
                "message": "All agent operating cities retrieved successfully.",
                "count": len(unique_cities),
                "operating_cities": unique_cities
            },
            status=status.HTTP_200_OK
        )


class AgentPropertyMarkAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    # GET - Retrieve notes for one property
    def get(self, request, property_id):

        property_obj = AgentProperty.objects.filter(
            id=property_id,
            agent=request.user,
            deleted=False
        ).first()

        if not property_obj:
            return Response({
                "error": "Property not found or unauthorized."
            }, status=404)

        marks = AgentPropertyMark.objects.filter(
            property=property_obj,
            agent=request.user
        ).order_by("-created_at")

        serializer = AgentPropertyMarkSerializer(
            marks,
            many=True
        )

        visited_count = marks.filter(
            is_visited=True
        ).count()

        return Response({
            # "property_id": str(property_obj.id),
            # "property_code": property_obj.property_code,
            "visited_count": visited_count,
            # "total_entries": marks.count(),
            "notes": serializer.data
        }, status=200)

    
    def post(self, request, property_id):

        property_obj = AgentProperty.objects.filter(
            id=property_id,
            agent=request.user,
            deleted=False
        ).first()

        if not property_obj:
            return Response({
                "error": "Property not found or unauthorized."
            }, status=404)

        serializer = AgentPropertyMarkSerializer(
            data=request.data
        )

        if serializer.is_valid():

            mark = serializer.save(
                agent=request.user,
                property=property_obj
            )

            return Response({
                "message": "Property note added successfully.",
                "data": AgentPropertyMarkSerializer(mark).data
            }, status=201)

        return Response(
            serializer.errors,
            status=400
        )



class AgentPropertyMarkDetailAPIView(APIView):

    authentication_classes = [AgentJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, uuid_id):

        # ================= VALIDATE UUID =================

        try:
            property_uuid = UUID(str(uuid_id))

        except ValueError:
            return Response({
                "error": "Invalid property UUID"
            }, status=status.HTTP_400_BAD_REQUEST)

        # ================= GET PROPERTY =================

        obj = AgentProperty.objects.filter(
            id=property_uuid,
            deleted=False
        ).prefetch_related(
            "images",
            "property_marks"
        ).first()

        if not obj:
            return Response({
                "error": "Agent property not found"
            }, status=status.HTTP_404_NOT_FOUND)

        # ================= VISITED COUNT =================

        visited_count = AgentPropertyMark.objects.filter(
            property=obj,
            is_visited=True
        ).values(
            "agent_id"
        ).count()

        # ================= GET MESSAGES =================

        marks = AgentPropertyMark.objects.filter(
            property=obj
        ).exclude(
            notes__isnull=True
        ).exclude(
            notes__exact=""
        ).order_by("-created_at")

        messages = [
            mark.notes
            for mark in marks
        ]

        # ================= GET PROPERTY IMAGES =================

        images = []

        for item in obj.images.all():

            if item.image:

                try:
                    image_url = request.build_absolute_uri(
                        item.image.url
                    )
                except Exception:
                    image_url = item.image.url

                images.append(image_url)

        # ================= RESPONSE =================

        return Response({

            "status": True,

            "id": str(obj.id),

            "label": obj.label,

            "images": images,

            "city": obj.city,

            "district": obj.district,

            "state": obj.state,

            "visited_count": visited_count,

            "messages": messages

        }, status=status.HTTP_200_OK)

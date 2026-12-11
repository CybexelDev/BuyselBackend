from django.contrib.auth import authenticate, login
from uuid import UUID
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.cache import never_cache
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import AnonymousUser
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from agents.models import AgentProperty
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json
from datetime import datetime
from io import BytesIO
from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.utils import timezone
from django.utils.text import slugify
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from users.models import Property, PropertyFeature
from agents.models import (
    AgentProperty,
    AgentPropertyFieldValue,
    AgentPropertySellingPoint,
    AgentPropertyLandmark,
)
from django.core.files.uploadedfile import SimpleUploadedFile
from developer.models import (
    ExpiredProperty,
    PropertyImage,
    ExpiredPropertyFeature,
    Amenities,
    Category,
    Subcategory,
    Purpose,
    SubcategoryField,
)
import json
import openpyxl
from django.views.decorators.http import require_http_methods
from django.core.exceptions import ValidationError
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.utils import timezone
from django.http import JsonResponse, HttpResponse
import re
from django.contrib import messages
from itertools import chain
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.utils import timezone
from .forms import AgentPropertyForm
from agents.models import (
    AgentProperty,
    AgentPropertyImage,
    AgentPropertyFieldValue,
    AgentPropertySellingPoint,
    AgentPropertyLandmark,
    AgentUserProfile,
)
from django.shortcuts import get_object_or_404
from developer.models import (
    Category,
    Purpose,
    Amenities,
    SubcategoryField,
    AgentUserProfile,
)
import cloudinary.uploader
from django.views.decorators.csrf import csrf_exempt
from developer.models import (
    ExpiredProperty,
    PropertyImage,
    ExpiredPropertyFeature,
    Amenities,
    Category,
    Subcategory,
    Purpose,
    SubcategoryField,
)
from .forms import AgentPropertyForm
from developer.models import (
    ExpiredProperty,
    Property,
    PropertyFeature,
    PropertyImage,
)
from django.http import HttpResponse
import traceback
from .models import Category, Subcategory, SubcategoryField, Purpose, Amenities
from django.urls import reverse
from django.contrib.auth import logout
from .forms import SuperuserLoginForm
from django.contrib import messages
from .models import *
from agents.models import *
from django.shortcuts import render, redirect, get_object_or_404, redirect
from .forms import *
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from agents.models import AgentUserProfile
from decimal import Decimal
from .models import AdminNotification
from django.utils import timezone
from django.contrib.auth import get_user_model
from datetime import timedelta
from django.http import JsonResponse
from collections import defaultdict
from django.db.models import Count
from django.db.models import Q, CharField
from django.db.models.functions import Cast
from django.utils.timezone import make_aware
from datetime import datetime
from django.contrib.auth.hashers import check_password, make_password
from django.core.cache import cache
from users.models import *
from django.contrib import messages
from django.db import transaction
from agents.models import *
from users.image_compression import compress_image
import json
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.views.decorators.cache import never_cache
from django.contrib.auth.decorators import user_passes_test
from datetime import date, datetime
from decimal import Decimal
from io import BytesIO
from uuid import UUID
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse
from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from users.image_compression import compress_video

#added by mehreena
def create_admin_notification(title, message, notification_type="info"):
    AdminNotification.objects.create(
        title=title,
        message=message,
        notification_type=notification_type,
    )

def base(request):
    agenthouse = agenthouse.objects.all()

    context = {"agenthouse": agenthouse}
    return render(request, "base2.html", context)

def superuser_login_view(request):
    User = get_user_model()
    form = SuperuserLoginForm(request.POST or None)
    holder = User.objects.filter(is_superuser=True).first()

    if request.method == "POST":
        if (
            holder
            and holder.rate_limit >= 10
            and holder.last_failed_login
            and timezone.now() < holder.last_failed_login + timedelta(minutes=2)
        ):
            messages.error(request, "Too many failed attempts. Try again later.")
        else:
            if holder and holder.rate_limit >= 10:
                holder.rate_limit = 0
                holder.save(update_fields=["rate_limit"])

            if form.is_valid():
                user = authenticate(
                    request,
                    username=form.cleaned_data["username"],
                    password=form.cleaned_data["password"],
                )

                if user and user.is_superuser:
                    if holder:
                        holder.rate_limit = 0
                        holder.save(update_fields=["rate_limit"])
                    login(request, user)
                    return redirect("dashboard")

                if holder:
                    holder.rate_limit += 1
                    holder.last_failed_login = timezone.now()
                    holder.save(update_fields=["rate_limit", "last_failed_login"])
                messages.error(request, "Invalid credentials or not a superuser.")

    return render(request, "auth/login.html", {"form": form})

# def superuser_login_view(request):
#     User = get_user_model()
#     form = SuperuserLoginForm(request.POST or None)
#     holder = User.objects.filter(is_superuser=True).first()

#     if request.method == "POST":
#         if (
#             holder
#             and holder.rate_limit >= 10
#             and timezone.now() < holder.last_failed_login + timedelta(minutes=2)
#         ):
#             messages.error(request, "Too many failed attempts. Try again later.")
#         else:
#             if holder and holder.rate_limit >= 10:
#                 holder.rate_limit = 0
#                 holder.save()

#             if form.is_valid():
#                 username = form.cleaned_data["username"]
#                 password = form.cleaned_data["password"]
#                 user = authenticate(request, username=username, password=password)

#                 if user:
#                     print("Is active:", user.is_active)
#                     print("Is superuser:", user.is_superuser)

#                 if user and user.is_superuser:
#                     if holder:
#                         holder.rate_limit = 0
#                         holder.save()
#                     login(request, user)

#                     print("\n========== LOGIN SESSION DEBUG ==========")
#                     print("Login successful:", True)
#                     print("Session key:", request.session.session_key)
#                     print("Auth user ID:", request.session.get("_auth_user_id"))
#                     print("Auth backend:", request.session.get("_auth_user_backend"))
#                     print("User authenticated:", request.user.is_authenticated)
#                     print("User ID:", request.user.pk)
#                     print("=========================================\n")
                    
#                     return redirect(reverse("dashboard"))  
#                 else:
#                     if holder:
#                         holder.rate_limit += 1
#                         holder.last_failed_login = timezone.now()
#                         holder.save()
#                     messages.error(request, "Invalid credentials or not a superuser.")

#     return render(request, "auth/login.html", {"form": form})


def superuser_required(user):
    return user.is_authenticated and user.is_superuser

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def Dashboard(request):
    print("User:", request.user)
    print("Authenticated:", request.user.is_authenticated)
    print("Superuser:", request.user.is_superuser)
    print("User ID:", request.user.pk)

    total_active = Property.objects.filter(deleted=False).count()
    total_expired = ExpiredProperty.objects.filter(deleted=False).count()
    total_agent_active = AgentProperty.objects.filter(deleted=False).count()
    total_agent_expired = ExpiredAgentProperty.objects.filter(deleted=False).count()

    total_all = (
        total_active
        + total_expired
        + total_agent_active
        + total_agent_expired
    )

    active_by_purpose_map = defaultdict(int)

    for item in (
        Property.objects
        .filter(deleted=False)
        .values("purpose__name")
        .annotate(total=Count("id"))
    ):
        active_by_purpose_map[item["purpose__name"]] += item["total"]

    for item in (
        AgentProperty.objects
        .filter(deleted=False)
        .values("purpose__name")
        .annotate(total=Count("id"))
    ):
        active_by_purpose_map[item["purpose__name"]] += item["total"]

    active_by_purpose = [
        {
            "purpose__name": purpose,
            "total": total,
        }
        for purpose, total in sorted(active_by_purpose_map.items())
    ]

    all_purposes = list(
        AgentProperty.objects
        .filter(deleted=False)
        .values_list("purpose__name", flat=True)
        .distinct()
        .order_by("purpose__name")
    )

    premium_report = []

    agents = AgentUserProfile.objects.order_by("username")

    for index, agent in enumerate(agents, start=1):

        properties = AgentProperty.objects.filter(agent=agent,deleted=False)

        purpose_map = {}

        total_properties = properties.count()

        for purpose in all_purposes:
            purpose_map[purpose] = (
                properties
                .filter(purpose__name=purpose)
                .count()
            )

        premium_report.append(
            {
                "sl_no": index,
                "premium_name": agent.username,
                "agent_type": agent.agent_type.title(),
                "total_properties": total_properties,
                "purpose_map": purpose_map,
            }
        )

    advertisement_notifications = (
        AdvertisementRequestNotification.objects
        .select_related(
            "agent",
            "advertisement_package"
        )
        .order_by("-created_at")
    )

    reel_notifications = (
        ReelPurchaseNotification.objects
        .select_related(
            "agent",
            "payment",
            "payment__reel_package"
        )
        .order_by("-created_at")
    )

    admin_notifications = (
        AdminNotification.objects
        .order_by("-created_at")
    )

    notifications = []

    for item in advertisement_notifications:

        notifications.append(
            {
                "id": f"advertisement-{item.id}",
                "type": "advertisement",
                "title": item.title,
                "message": item.message,
                "is_read": item.is_read,
                "created_at": item.created_at,
            }
        )

    for item in reel_notifications:

        notifications.append(
            {
                "id": f"reel-{item.id}",
                "type": "reel",
                "title": item.title,
                "message": item.message,
                "is_read": item.is_read,
                "created_at": item.created_at,
            }
        )

    for item in admin_notifications:

        notifications.append(
            {
                "id": f"admin-{item.id}",
                "type": item.notification_type,
                "title": item.title,
                "message": item.message,
                "is_read": item.is_read,
                "created_at": item.created_at,
            }
        )

    notifications.sort(
        key=lambda x: x["created_at"],
        reverse=True
    )

    unread_count = sum(
        1
        for notification in notifications
        if not notification["is_read"]
    )

    context = {
        "total_active": total_active,
        "total_expired": total_expired,
        "total_agent_active": total_agent_active,
        "total_agent_expired": total_agent_expired,

        "total_all": total_all,
        "active_by_purpose": active_by_purpose,
        "all_purposes": all_purposes,
        "premium_report": premium_report,

        "notifications": notifications,
        "unread_count": unread_count,
    }

    return render(
        request,
        "dashboard/dashboard.html",
        context
    )

def superuser_logout_view(request):
    logout(request)
    return redirect("superuser_login_view")

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def categories(request):

    categories = Category.objects.all().order_by("-id")
    purposes = Purpose.objects.all().order_by("-id")
    subcategories = Subcategory.objects.select_related("category").all().order_by("-id")

    subcategory_fields = (
        SubcategoryField.objects.select_related("subcategory", "subcategory__category")
        .all()
        .order_by("-id")
    )
    field_options = (
        FieldOption.objects.select_related(
            "field", "field__subcategory", "field__subcategory__category"
        )
        .all()
        .order_by("-id")
    )

    amenities = Amenities.objects.all().order_by("-id")  # ✅ NEW
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add_category":
            name = request.POST.get("name")
            icon = request.FILES.get("icon")

            if name and icon:
                category = Category.objects.create(
                    name=name,
                    icon=icon
                )

                create_admin_notification(
                    "Category Added",
                    f"Category • {category.name} was added successfully.",
                    "success",
                )

        elif action == "edit_category":
            category = get_object_or_404(
                Category,
                id=request.POST.get("category_id")
            )

            category.name = request.POST.get("name")

            if request.FILES.get("icon"):
                category.icon = request.FILES.get("icon")

            category.save()

            create_admin_notification(
                "Category Updated",
                f"Category • {category.name} was updated successfully.",
                "info",
            )

        elif action == "delete_category":
            category = get_object_or_404(
                Category,
                id=request.POST.get("category_id")
            )

            category_id = category.id
            category_name = category.name

            category.delete()

            create_admin_notification(
                "Category Deleted",
                f"Category #{category_id} • {category_name} was deleted successfully.",
                "warning",
            )

        elif action == "add_purpose":
            name = request.POST.get("name")

            if name:
                purpose = Purpose.objects.create(name=name)

                create_admin_notification(
                    "Purpose Added",
                    f"Purpose • {purpose.name} was added successfully.",
                    "success",
                )

        elif action == "edit_purpose":
            purpose = get_object_or_404(
                Purpose,
                id=request.POST.get("purpose_id")
            )

            purpose.name = request.POST.get("name")
            purpose.save()

            create_admin_notification(
                "Purpose Updated",
                f"Purpose • {purpose.name} was updated successfully.",
                "info",
            )

        elif action == "delete_purpose":
            purpose = get_object_or_404(
                Purpose,
                id=request.POST.get("purpose_id")
            )

            purpose_id = purpose.id
            purpose_name = purpose.name

            purpose.delete()

            create_admin_notification(
                "Purpose Deleted",
                f"Purpose #{purpose_id} • {purpose_name} was deleted successfully.",
                "warning",
            )

        elif action == "add_subcategory":
            name = request.POST.get("name")
            category_id = request.POST.get("category_id")
            image = request.FILES.get("image")

            if name and category_id:
                subcategory = Subcategory.objects.create(
                    name=name,
                    category_id=category_id,
                    image=image
                )

                create_admin_notification(
                    "Subcategory Added",
                    f"Subcategory • {subcategory.name} was added successfully.",
                    "success",
                )

        elif action == "edit_subcategory":
                sub = get_object_or_404(
                    Subcategory,
                    id=request.POST.get("subcategory_id")
                )

                sub.name = request.POST.get("name")
                sub.category_id = request.POST.get("category_id")

                if request.FILES.get("image"):
                    sub.image = request.FILES.get("image")

                sub.save()

                create_admin_notification(
                    "Subcategory Updated",
                    f"Subcategory • {sub.name} was updated successfully.",
                    "info",
                )

        elif action == "delete_subcategory":
            sub = get_object_or_404(
                Subcategory,
                id=request.POST.get("subcategory_id")
            )

            subcategory_id = sub.id
            subcategory_name = sub.name

            sub.delete()

            create_admin_notification(
                "Subcategory Deleted",
                f"Subcategory #{subcategory_id} • {subcategory_name} was deleted successfully.",
                "warning",
            )
       
        elif action == "add_field":

            field = SubcategoryField.objects.create(
                subcategory_id=request.POST.get("subcategory_id"),
                field_name=request.POST.get("field_name"),
                field_type=request.POST.get("field_type"),
                field_ui=request.POST.get("field_ui") or None,
                required=request.POST.get("required") == "on",
                icon=request.FILES.get("icon"),
            )

            options = request.POST.getlist("options[]")

            icons = request.FILES.getlist("option_icons[]")

            for index, option in enumerate(options):

                if option.strip():

                    FieldOption.objects.create(
                        field=field,
                        name=option.strip(),
                        icon=icons[index] if index < len(icons) else None,
                    )

            create_admin_notification(
                "Subcategory Field Added",
                f"Subcategory Field • {field.field_name} was added successfully.",
                "success",
            )
    
        elif action == "edit_field":

            field = get_object_or_404(SubcategoryField, id=request.POST.get("field_id"))

            field.subcategory_id = request.POST.get("subcategory_id")
            field.field_name = request.POST.get("field_name")
            field.field_type = request.POST.get("field_type")
            field.field_ui = request.POST.get("field_ui") or None
            field.required = request.POST.get("required") == "on"

            if request.FILES.get("icon"):
                field.icon = request.FILES.get("icon")

            field.save()

            option_ids = request.POST.getlist("option_ids[]")
            option_names = request.POST.getlist("options[]")

            used_option_ids = []

            new_index = 0

            for index, name in enumerate(option_names):

                name = name.strip()

                if not name:
                    continue

                option_id = option_ids[index]
                if option_id:

                    option = get_object_or_404(FieldOption, id=option_id, field=field)

                    option.name = name

                    uploaded_icon = request.FILES.get(f"option_icon_{option.id}")

                    if uploaded_icon:
                        option.icon = uploaded_icon

                    option.save()

                    used_option_ids.append(option.id)
                else:

                    option = FieldOption.objects.create(field=field, name=name)

                    uploaded_icon = request.FILES.get(f"new_option_icon_{new_index}")

                    if uploaded_icon:

                        option.icon = uploaded_icon

                        option.save()

                    used_option_ids.append(option.id)

                    new_index += 1

            FieldOption.objects.filter(field=field).exclude(
                id__in=used_option_ids
            ).delete()

            create_admin_notification(
                "Subcategory Field Updated",
                f"Subcategory Field • {field.field_name} was updated successfully.",
                "info",
            )

        elif action == "delete_field":

            field = get_object_or_404(
                SubcategoryField,
                id=request.POST.get("field_id")
            )

            field_id = field.id
            field_name = field.field_name

            field.delete()

            create_admin_notification(
                "Subcategory Field Deleted",
                f"Subcategory Field #{field_id} • {field_name} was deleted successfully.",
                "warning",
            )
        elif action == "add_amenity":
            name = request.POST.get("name")
            icon = request.FILES.get("icon")

            if name:
                amenity = Amenities.objects.create(
                    name=name,
                    icon=icon
                )

                create_admin_notification(
                    "Amenity Added",
                    f"Amenity • {amenity.name} was added successfully.",
                    "success",
                )

        elif action == "edit_amenity":
            amenity = get_object_or_404(
                Amenities,
                id=request.POST.get("amenity_id")
            )

            amenity.name = request.POST.get("name")

            if request.FILES.get("icon"):
                amenity.icon = request.FILES.get("icon")

            amenity.save()

            create_admin_notification(
                "Amenity Updated",
                f"Amenity • {amenity.name} was updated successfully.",
                "info",
            )

        elif action == "delete_amenity":

            amenity = get_object_or_404(
                Amenities,
                id=request.POST.get("amenity_id")
            )

            amenity_id = amenity.id
            amenity_name = amenity.name

            amenity.delete()

            create_admin_notification(
                "Amenity Deleted",
                f"Amenity #{amenity_id} • {amenity_name} was deleted successfully.",
                "warning",
            )
        return redirect("categories")
    return render(
        request,
        "categories/categories.html",
        {
            "categories": categories,
            "purposes": purposes,
            "subcategories": subcategories,
            "subcategory_fields": subcategory_fields,
            "field_options": field_options,
            "amenities": amenities,  # ✅ IMPORTANT
        },
    )


def parse_listing(listing):
    if not listing:
        return {}
    if isinstance(listing, dict):
        return {k.lower(): int(v) for k, v in listing.items()}

    result = {}

    try:


        if ":" in listing:
            parts = listing.split(",")

            for part in parts:
                if ":" not in part:
                    continue

                key, value = part.split(":", 1)
                result[key.strip().lower()] = int(value.strip())

        else:
            parts = listing.split()

            for i in range(0, len(parts), 2):
                try:
                    count = int(parts[i])
                    category = parts[i + 1].lower()
                    result[category] = count
                except:
                    continue

    except Exception as e:
        print("PARSE ERROR:", e)

    return result

def can_add_property(owner, category, purpose, is_admin=False):
    if is_admin:
        return True, None

    category_name = category.name.lower()
    if owner.upgrade_plan:

        listing_data = parse_listing(owner.upgrade_plan.listing)

        allowed_count = 0

        for key, value in listing_data.items():
            if key in category_name:
                allowed_count = value
                break

        current_count = (
            Property.objects.filter(user=owner).filter(category=category).count()
        )

        if allowed_count <= 0:
            return False, f"No listing allowed for {category.name}"

        if current_count >= allowed_count:
            return False, f"{category.name} limit reached"

        return True, None

    if owner.user_plans.exists():

        plan = owner.user_plans.first()

        if "residential" in category_name:
            allowed_count = plan.residential_limit or 0
        elif "commercial" in category_name:
            allowed_count = plan.commercial_limit or 0
        else:
            allowed_count = 0

        current_count = Property.objects.filter(user=owner, category=category).count()

        if allowed_count <= 0:
            return False, f"No listing allowed for {category.name}"

        if current_count >= allowed_count:
            return False, f"{category.name} limit reached"

        return True, None
    now = timezone.now()

    if owner.last_plan_expiry and now > owner.last_plan_expiry:

        owner.paid_property_count = 0
        owner.last_plan_expiry = None

        owner.save(update_fields=["paid_property_count", "last_plan_expiry"])

    if owner.paid_property_count < 2:
        return True, None

    return False, "Choose a subscription plan."

@never_cache
@user_passes_test(lambda u: u.is_superuser, login_url="superuser_login_view")
def add_property(request):
    categories = Category.objects.all()
    purposes = Purpose.objects.all()
    amenities_list = Amenities.objects.all()
    users = UserCreate.objects.all()
    search = request.GET.get("search", "").strip()

    properties = Property.objects.filter(deleted=False).select_related(
        "category", "purpose", "subcategory", "user"
    ).order_by("-created_at")

    if search:

        properties = properties.filter(
            Q(property_code__icontains=search)
            | Q(category__name__icontains=search)
            | Q(subcategory__name__icontains=search)
            | Q(purpose__name__icontains=search)
            | Q(label__icontains=search)
            | Q(sq_ft__icontains=search)
            | Q(city__icontains=search)
            | Q(taluk__icontains=search)
            | Q(village__icontains=search)
            | Q(district__icontains=search)
            | Q(state__icontains=search)
            | Q(price__icontains=search)
            | Q(owner__icontains=search)
            | Q(phone__icontains=search)
            | Q(paid__icontains=search)
            | Q(added_by__icontains=search)
            | Q(market_staff__icontains=search)
            | Q(created_at__icontains=search)
            | Q(updated_at__icontains=search)
        )
    paginator = Paginator(properties, 15)
    page_number = request.GET.get("page")
    properties = paginator.get_page(page_number)
    if request.method == "POST":
        try:
            with transaction.atomic():
                category_id = request.POST.get("category")
                subcategory_id = request.POST.get("subcategory")
                purpose_id = request.POST.get("purpose")
                user_id = request.POST.get("user")
                if not category_id or not purpose_id:
                    messages.error(request, "Category and Purpose required")
                    return redirect("add_property")
                category = Category.objects.get(id=category_id)
                purpose = Purpose.objects.get(id=purpose_id)
                subcategory = None

                if subcategory_id:

                    subcategory = Subcategory.objects.get(id=subcategory_id)
                user = None

                if user_id:

                    user = UserCreate.objects.get(id=user_id)
                uploaded_images = request.FILES.getlist("images")
                uploaded_videos = request.FILES.getlist("videos")
                if not uploaded_images:
                    messages.error(request, "Upload minimum one image")
                    return redirect("add_property")

                try:
                    uploaded_images = [
                        compress_image(image)
                        for image in uploaded_images
                    ]

                except ValueError as e:
                    messages.error(request, str(e))
                    return redirect("add_property")

                # ================= VIDEO VALIDATION =================

                MAX_VIDEO_SIZE = 100 * 1024 * 1024  # 100 MB

                allowed_video_types = [
                    "video/mp4",
                    "video/webm",
                    "video/quicktime",
                ]
                compressed_videos = []

                for video in uploaded_videos:

                    if video.content_type not in allowed_video_types:

                        messages.error(
                            request,
                            "Only MP4, WEBM and MOV videos are allowed."
                        )

                        return redirect("add_property")

                    if video.size > MAX_VIDEO_SIZE:

                        messages.error(
                            request,
                            "Each video must be below 100 MB."
                        )

                        return redirect("add_property")

                    try:
                        # Compress video before saving
                        compressed_video = compress_video(video)
                        compressed_video.seek(0)
                        video_data = compressed_video.read()
                        if not video_data:
                            raise ValueError("Compressed video is empty.")

                        compressed_videos.append({
                            "name": compressed_video.name,
                            "content": video_data,
                            "content_type": compressed_video.content_type,
                        })
                    except ValueError as e:

                        messages.error(
                            request,
                            str(e)
                        )

                        return redirect("add_property")

                uploaded_videos = compressed_videos

                main_image = uploaded_images[0]
                dynamic_features = []
                if subcategory:
                    fields = SubcategoryField.objects.filter(
                        subcategory=subcategory
                    ).prefetch_related("options")

                    for field in fields:

                        key = f"field_{field.id}"

                        if field.field_type == "boolean":

                            value = "Yes" if key in request.POST else "No"
                       
                        elif field.field_type == "multi_select":

                            value = request.POST.get(key)

                        else:

                            value = request.POST.get(key)

                        if value not in [None, ""]:

                            dynamic_features.append({"field": field, "value": value})

                is_featured = "is_featured" in request.POST


                selling_points = [
                    x.strip()
                    for x in request.POST.getlist("selling_points")
                    if x.strip()
                ]

                if len(selling_points) > 6:

                    messages.error(request, "Maximum 6 selling points allowed")

                    return redirect("add_property")


                landmark_names = request.POST.getlist("landmark_name")

                landmark_distances = request.POST.getlist("landmark_distance")

                landmarks = []

                for name, distance in zip(landmark_names, landmark_distances):

                    if name and distance:

                        landmarks.append(
                            {"name": name.strip(), "distance": distance.strip()}
                        )

                if len(landmarks) > 3:

                    messages.error(request, "Maximum 3 landmarks allowed")

                    return redirect("add_property")
               
                property_obj = Property.objects.create(
                    category=category,
                    subcategory=subcategory,
                    purpose=purpose,
                    user=user,
                    owner=(user.name if user else request.POST.get("owner")),
                    label=request.POST.get("label"),
                    land_area=request.POST.get("land_area"),
                    sq_ft=request.POST.get("sq_ft"),
                    description=request.POST.get("description"),
                    image=main_image,
                    perprice=request.POST.get("perprice"),
                    price=request.POST.get("price"),
                    deposit=request.POST.get("deposit"),
                    duration_days=int(request.POST.get("duration_days", 30)),
                    whatsapp=request.POST.get("whatsapp"),
                    phone=request.POST.get("phone"),
                    location=request.POST.get("location"),
                    city=request.POST.get("city"),
                    village=request.POST.get("village"),
                    taluk=request.POST.get("taluk"),
                    district=request.POST.get("district"),
                    state=request.POST.get("state"),
                    pincode=request.POST.get("pincode"),
                    land_mark=landmarks,
                    selling_points=selling_points,
                    paid=request.POST.get("paid", "no"),
                    added_by=request.POST.get("added_by"),
                    market_staff=request.POST.get("market_staff"),
                    message=request.POST.get("message"),
                    note=request.POST.get("note"),
                    is_featured=is_featured,
                )
                
                import json

                for item in dynamic_features:

                    field = item["field"]
                    value = item["value"]

                   
                    if field.field_type == "multi_select":

                        try:
                            values = json.loads(value)
                        except Exception:
                            values = []

                        for feature in values:

                            option_name = feature.get("option", "")
                            count = feature.get("value", "")

                            option = FieldOption.objects.filter(
                                field=field, name=option_name
                            ).first()

                            PropertyFeature.objects.create(
                                property=property_obj,
                                field=field,
                                value=f"{option_name} ({count})",
                                icon=option.icon if option else None,
                            )

                   
                    elif field.field_type == "select":

                        option = FieldOption.objects.filter(
                            field=field, name=value
                        ).first()

                        PropertyFeature.objects.create(
                            property=property_obj,
                            field=field,
                            value=value,
                            icon=option.icon if option else None,
                        )
                    
                    else:
                        PropertyFeature.objects.create(
                            property=property_obj, field=field, value=value
                        )
                
                amenity_ids = request.POST.getlist("amenities")
                if amenity_ids:
                    property_obj.amenities.set(
                        Amenities.objects.filter(id__in=amenity_ids)
                    )
                
                for img in uploaded_images:
                    PropertyImage.objects.create(
                        property=property_obj,
                        image=img
                    )

                for video in uploaded_videos:
                    video_file = SimpleUploadedFile(
                        name=video["name"],
                        content=video["content"],
                        content_type=video["content_type"]
                    )
                    PropertyVideo.objects.create(
                        property=property_obj,
                        video=video_file
                    )

                create_admin_notification(
                    "Property Added",
                    f"Property #{property_obj.id} • {property_obj.label or 'Unnamed Property'} was added successfully.",
                    "success",
                )

                messages.success(request, "Property added successfully")
        except Exception as e:
            traceback.print_exc()
            messages.error(request, str(e))
        return redirect("add_property")
    return render(
        request,
        "properties/property_listings.html",
        {
            "categories": categories,
            "purposes": purposes,
            "amenities": amenities_list,
            "users": users,
            "properties": properties,
            "search": search,
        },
    )

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def get_property(request, property_id):

    property_obj = get_object_or_404(
        Property.objects.select_related(
            "category", "subcategory", "purpose", "user"
        ).prefetch_related(
            "amenities",
            # "propertyfeature_set__field",
            "images",
        ),
        id=property_id,
    )

    dynamic_fields = []

    for feature in PropertyFeature.objects.select_related("field").filter(
        property=property_obj
    ):

        dynamic_fields.append(
            {
                "field_id": feature.field.id,
                # "field_name": feature.field_name,
                "value": feature.value,
            }
        )

    return JsonResponse(
        {
            "id": str(property_obj.id),
            "category": property_obj.category.id if property_obj.category else "",
            "subcategory": (
                property_obj.subcategory.id if property_obj.subcategory else ""
            ),
            "purpose": property_obj.purpose.id if property_obj.purpose else "",
            "user": str(property_obj.user.id) if property_obj.user else "",
            "label": property_obj.label,
            "land_area": property_obj.land_area,
            "sq_ft": property_obj.sq_ft,
            "description": property_obj.description,
            "message": property_obj.message,
            "perprice": property_obj.perprice,
            "price": property_obj.price,
            "deposit": property_obj.deposit,
            "owner": property_obj.owner,
            "phone": property_obj.phone,
            "whatsapp": property_obj.whatsapp,
            "location": property_obj.location,
            "city": property_obj.city,
            "village": property_obj.village,
            "taluk": property_obj.taluk,
            "district": property_obj.district,
            "state": property_obj.state,
            "pincode": property_obj.pincode,
            "paid": property_obj.paid,
            "added_by": property_obj.added_by,
            "is_featured": property_obj.is_featured,
            "market_staff": property_obj.market_staff,
            "note": property_obj.note,
            "duration_days": property_obj.duration_days,
            "selling_points": property_obj.selling_points or [],
            "landmarks": property_obj.land_mark or [],
            "amenities": list(property_obj.amenities.values_list("id", flat=True)),
            "dynamic_fields": dynamic_fields,
            "images": [
                {"id": img.id, "url": img.image.url}
                for img in property_obj.images.all()
            ],
            "videos": [
                {
                    "id": video.id,
                    "url": video.video.url
                }
                for video in property_obj.videos.all()
            ],
        }
    )

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def get_subcategories(request, category_id):

    subcategories = Subcategory.objects.filter(category_id=category_id).order_by("name")

    data = []

    for sub in subcategories:
        

        data.append({"id": sub.id, "name": sub.name})

    return JsonResponse(data, safe=False)

def get_subcategory_fields(request, subcategory_id):

    fields = SubcategoryField.objects.filter(
        subcategory_id=subcategory_id
    ).prefetch_related("options")

    data = []

    for field in fields:

        data.append(
            {
                "id": field.id,
                "name": field.field_name,
                "type": field.field_type,
                "ui": field.field_ui,
                "required": field.required,
                "icon": field.icon.url if field.icon else "",
                "options": [
                    {
                        "id": option.id,
                        "name": option.name,
                        "icon": option.icon.url if option.icon else "",
                    }
                    for option in field.options.all()
                ],
            }
        )

    return JsonResponse(data, safe=False)


def get_user_details(request, user_id):

    try:

        user = UserCreate.objects.get(id=user_id)

        package = None

        validity = ""

        listing = ""

        expiry = ""

        if user.upgrade_plan:

            package = user.upgrade_plan

            validity = package.validity

            expiry = (
                user.last_plan_expiry.strftime("%d-%m-%Y")
                if user.last_plan_expiry
                else ""
            )

            listing = package.listing

        elif user.user_plans.exists():

            package = user.user_plans.first()

            validity = package.validity

            expiry = (
                user.last_plan_expiry.strftime("%d-%m-%Y")
                if user.last_plan_expiry
                else ""
            )

            listing = package.listing

        return JsonResponse(
            {
                "status": True,
                "phone": user.mobile,
                "plan_name": (package.name if package else ""),
                "validity": validity,
                "listing": listing,
                "expiry": expiry,
            }
        )

    except UserCreate.DoesNotExist:

        return JsonResponse({"status": False, "message": "User not found."})


def get_user_details(request, user_id):
    user = get_object_or_404(UserCreate, id=user_id)

    phone = user.mobile

    plan_name = ""
    validity = ""
    listing = ""
    expiry_date = ""

    if user.upgrade_plan:
        plan = user.upgrade_plan

        plan_name = plan.name
        validity = plan.validity
        listing = plan.listing  

        expiry_date = user.created + timedelta(days=validity)

    elif user.user_plans.exists():
        plan = user.user_plans.first()

        plan_name = plan.name
        validity = plan.validity
        listing = f"{plan.residential_limit or 0} Residential / {plan.commercial_limit or 0} Commercial"

        expiry_date = user.created + timedelta(days=validity)

    return JsonResponse(
        {
            "phone": phone,
            "plan_name": plan_name,
            "validity": validity,
            "listing": listing,
            "expiry": expiry_date.strftime("%Y-%m-%d") if expiry_date else "",
        }
    )

@never_cache
@user_passes_test(lambda u: u.is_superuser, login_url="superuser_login_view")
def edit_property(request, property_id):

    property_obj = get_object_or_404(Property, id=property_id)

    if request.method != "POST":
        return redirect("add_property")

    try:

        category = Category.objects.get(id=request.POST.get("category"))

        purpose = Purpose.objects.get(id=request.POST.get("purpose"))

        subcategory = None

        if request.POST.get("subcategory"):

            subcategory = Subcategory.objects.get(id=request.POST.get("subcategory"))

        user = None

        if request.POST.get("user"):

            user = UserCreate.objects.get(id=request.POST.get("user"))

        property_obj.category = category
        property_obj.subcategory = subcategory
        property_obj.purpose = purpose
        property_obj.user = user

        property_obj.owner = user.name if user else request.POST.get("owner")

        property_obj.label = request.POST.get("label")
        property_obj.land_area = request.POST.get("land_area")
        property_obj.sq_ft = request.POST.get("sq_ft")
        property_obj.description = request.POST.get("description")

        property_obj.perprice = request.POST.get("perprice")
        property_obj.price = request.POST.get("price")
        property_obj.deposit = request.POST.get("deposit")

        property_obj.phone = request.POST.get("phone")
        property_obj.whatsapp = request.POST.get("whatsapp")

        property_obj.location = request.POST.get("location")
        property_obj.is_featured = "is_featured" in request.POST
        property_obj.city = request.POST.get("city")
        property_obj.village = request.POST.get("village")
        property_obj.taluk = request.POST.get("taluk")
        property_obj.district = request.POST.get("district")
        property_obj.state = request.POST.get("state")
        property_obj.pincode = request.POST.get("pincode")

        property_obj.paid = request.POST.get("paid", "no")

        property_obj.added_by = request.POST.get("added_by")

        property_obj.market_staff = request.POST.get("market_staff")

        property_obj.message = request.POST.get("message")

        property_obj.note = request.POST.get("note")

        property_obj.duration_days = int(request.POST.get("duration_days", 30))

        property_obj.selling_points = [
            point.strip()
            for point in request.POST.getlist("selling_points")
            if point.strip()
        ]

        landmarks = []

        landmark_names = request.POST.getlist("landmark_name")

        landmark_distances = request.POST.getlist("landmark_distance")

        for name, distance in zip(landmark_names, landmark_distances):

            if name.strip() and distance.strip():

                landmarks.append({"name": name.strip(), "distance": distance.strip()})

        property_obj.land_mark = landmarks

        PropertyFeature.objects.filter(property=property_obj).delete()

        import json

        if subcategory:

            fields = SubcategoryField.objects.filter(
                subcategory=subcategory
            ).prefetch_related("options")

            for field in fields:

                key = f"field_{field.id}"
                if field.field_type == "boolean":

                    value = "Yes" if key in request.POST else "No"

                elif field.field_type == "multi_select":

                    value = request.POST.get(key)

                else:

                    value = request.POST.get(key)

                if value in [None, ""]:

                    continue

                if field.field_type == "multi_select":

                    try:

                        values = json.loads(value)

                    except Exception:

                        values = []

                    for feature in values:

                        option_name = feature.get("option", "")

                        count = feature.get("value", "")

                        option = FieldOption.objects.filter(
                            field=field, name=option_name
                        ).first()

                        PropertyFeature.objects.create(
                            property=property_obj,
                            field=field,
                            value=f"{option_name} ({count})",
                            icon=option.icon if option else None,
                        )

                elif field.field_type == "select":

                    option = FieldOption.objects.filter(field=field, name=value).first()

                    PropertyFeature.objects.create(
                        property=property_obj,
                        field=field,
                        value=value,
                        icon=option.icon if option else None,
                    )

                else:

                    PropertyFeature.objects.create(
                        property=property_obj, field=field, value=value
                    )

        amenity_ids = request.POST.getlist("amenities")

        property_obj.amenities.set(Amenities.objects.filter(id__in=amenity_ids))

        deleted_images = request.POST.get("deleted_images", "")

        if deleted_images:

            ids = [i.strip() for i in deleted_images.split(",") if i.strip()]

            PropertyImage.objects.filter(property=property_obj, id__in=ids).delete()

        uploaded_images = request.FILES.getlist("images")

        if uploaded_images:
            try:
                compressed_images = []

                for image in uploaded_images:
                    compressed_image = compress_image(image)
                    compressed_image.seek(0)
                    compressed_images.append(compressed_image)

                uploaded_images = compressed_images
                property_obj.image = uploaded_images[0]

            except ValueError as e:
                messages.error(request, str(e))
                return redirect("add_property")

        property_obj.save()

        for image in uploaded_images:
            image.seek(0)
            PropertyImage.objects.create(property=property_obj, image=image)

        deleted_videos = request.POST.get("deleted_videos", "")

        if deleted_videos:

            ids = [
                i.strip()
                for i in deleted_videos.split(",")
                if i.strip()
            ]

            videos_to_delete = PropertyVideo.objects.filter(
                property=property_obj,
                id__in=ids
            )

            import cloudinary.uploader

            for video_obj in videos_to_delete:

                if video_obj.video:

                    cloudinary.uploader.destroy(
                        video_obj.video.public_id,
                        resource_type="video"
                    )

                video_obj.delete()

        # ================= UPLOAD NEW VIDEOS =================

                # ================= VIDEO VALIDATION =================

        uploaded_videos = request.FILES.getlist("videos")

        MAX_VIDEO_SIZE = 100 * 1024 * 1024

        allowed_video_types = [
            "video/mp4",
            "video/webm",
            "video/quicktime",
        ]

        for video in uploaded_videos:

            if video.content_type not in allowed_video_types:
                messages.error(
                    request,
                    "Only MP4, WEBM and MOV videos are allowed."
                )
                return redirect("add_property")

            if video.size > MAX_VIDEO_SIZE:
                messages.error(
                    request,
                    "Each video must be below 100 MB."
                )
                return redirect("add_property")

        # ================= DELETE EXISTING VIDEOS =================

        deleted_videos = request.POST.get("deleted_videos", "")

        if deleted_videos:

            ids = [
                i.strip()
                for i in deleted_videos.split(",")
                if i.strip().isdigit()
            ]

            videos_to_delete = PropertyVideo.objects.filter(
                property=property_obj,
                id__in=ids
            )

            import cloudinary.uploader

            for video_obj in videos_to_delete:

                if video_obj.video and video_obj.video.public_id:

                    result = cloudinary.uploader.destroy(
                        video_obj.video.public_id,
                        resource_type="video"
                    )

                    if result.get("result") not in ["ok", "not found"]:
                        raise Exception(
                            f"Could not delete video {video_obj.id} from Cloudinary."
                        )

                video_obj.delete()

        # ================= UPLOAD NEW VIDEOS =================

        for video in uploaded_videos:

            video.seek(0)

            compressed_video = compress_video(video)

            compressed_video.seek(0)
            video_data = compressed_video.read()

            if not video_data:
                raise ValueError("Video compression failed. Empty video received.")

            # Create a fresh file object for Cloudinary
            video_file = SimpleUploadedFile(
                name=compressed_video.name,
                content=video_data,
                content_type=compressed_video.content_type
            )

            # Save compressed video
            video_obj = PropertyVideo.objects.create(
                property=property_obj,
                video=video_file
            )

        create_admin_notification(
            "Property Updated",
            f"Property #{property_obj.id} • {property_obj.label or 'Unnamed Property'} was updated successfully.",
            "info",
        )
        messages.success(request, "Property updated successfully.")

    except Exception as e:

        import traceback

        traceback.print_exc()

        messages.error(request, str(e))

    return redirect("add_property")


@never_cache
@user_passes_test(lambda u: u.is_superuser, login_url="superuser_login_view")
def delete_property(request, property_id):

    property_obj = get_object_or_404(Property, id=property_id)

    try:

        property_obj.soft_delete()

        messages.success(request, "Property deleted successfully.")

    except Exception as e:

        messages.error(request, str(e))

    return redirect("add_property")



@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def delete_property(request, property_id):

    property_obj = get_object_or_404(Property, id=property_id)

    property_id = property_obj.id
    property_label = property_obj.label or "Unnamed Property"

    property_obj.soft_delete()

    create_admin_notification(
        "Property Deleted",
        f"Property #{property_id} • {property_label} was deleted successfully.",
        "warning",
    )

    messages.success(request, "Property deleted successfully.")

    return redirect("add_property")



@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def admin_premiumagents(request):

    search_query = request.GET.get("search", "").strip()
    from_date = request.GET.get("from_date", "")
    to_date = request.GET.get("to_date", "")

    all_premium = Premium.objects.all()

    if search_query:
        all_premium = all_premium.annotate(
            created_str=Cast("created_at", output_field=CharField()),
            duration_str=Cast("duration_days", output_field=CharField()),
        ).filter(
            Q(name__icontains=search_query)
            | Q(speacialised__icontains=search_query)
            | Q(phone__icontains=search_query)
            | Q(whatsapp__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(location__icontains=search_query)
            | Q(city__icontains=search_query)
            | Q(pincode__icontains=search_query)
            | Q(username__icontains=search_query)
            | Q(created_str__icontains=search_query)
            | Q(duration_str__icontains=search_query)
        )

    if from_date:
        all_premium = all_premium.filter(created_at__date__gte=from_date)

    if to_date:
        all_premium = all_premium.filter(created_at__date__lte=to_date)

    all_premium = all_premium.order_by("-created_at")

    paginator = Paginator(all_premium, 20)
    premium = paginator.get_page(request.GET.get("page", 1))

    return render(
        request,
        "agents/premium_agents.html",
        {
            "premium": premium,
            "search_query": search_query,
            "from_date": from_date,
            "to_date": to_date,
        },
    )

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def admin_agents(request):

    search_query = request.GET.get("search", "").strip()
    from_date = request.GET.get("from_date", "")
    to_date = request.GET.get("to_date", "")

    agents = AgentUserProfile.objects.all()

    if search_query:

        agents = agents.filter(
            Q(username__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(phone_number__icontains=search_query)
            | Q(city__icontains=search_query)
            | Q(address__icontains=search_query)
            | Q(agent_type__icontains=search_query)
        )

    if from_date:

        agents = agents.filter(created_at__date__gte=from_date)

    if to_date:

        agents = agents.filter(created_at__date__lte=to_date)

    agents = agents.order_by("-created_at")

    paginator = Paginator(agents, 20)

    page_number = request.GET.get("agents_page")

    agents_page = paginator.get_page(page_number)

    return render(
        request,
        "agents/agents_list.html",
        {
            "agents": agents_page,
            "search_query": search_query,
            "from_date": from_date,
            "to_date": to_date,
        },
    )

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def toggle_company_agent(request, agent_id):

    agent = get_object_or_404(AgentUserProfile, id=agent_id)

    value = request.POST.get("is_company_agent")

    if value not in ["true", "false"]:
        return JsonResponse(
            {"success": False, "message": "Invalid company agent status."},
            status=400,
        )

    agent.is_company_agent = value == "true"
    agent.save(update_fields=["is_company_agent"])

    return redirect("admin_agents")

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def add_admin_agent(request):

    if request.method != "POST":
        return redirect("admin_agents")

    try:
        username = request.POST.get("username", "").strip()
        professional_title = request.POST.get("professional_title", "").strip()

        phone_number = request.POST.get("phone_number", "").strip()

        whatsapp_number = request.POST.get("whatsapp_number", "").strip()

        email = request.POST.get("email", "").strip()

        password = request.POST.get("password", "").strip()

        agent_type = request.POST.get("agent_type", "basic").strip()

        is_active = request.POST.get("is_active", "true")

        city = request.POST.get("city", "").strip()

        pin_code = request.POST.get("pin_code", "").strip()

        address = request.POST.get("address", "").strip()
        years_of_experience = request.POST.get(
            "years_of_experience", ""
        ).strip()

        deals_closed = request.POST.get(
            "deals_closed", "0"
        ).strip()

        # operating_cities = request.POST.getlist("operating_cities")
        operating_cities_input = request.POST.get(
            "operating_cities", ""
        ).strip()

        operating_cities = [
            item.strip()
            for item in operating_cities_input.split(",")
            if item.strip()
        ]

        image = request.FILES.get("image")

        if not username:
            messages.error(request, "Username is required.")
            return redirect("admin_agents")

        if not email:
            messages.error(request, "Email is required.")
            return redirect("admin_agents")

        if not phone_number:
            messages.error(request, "Phone number is required.")
            return redirect("admin_agents")

        if not password:
            messages.error(request, "Password is required.")
            return redirect("admin_agents")

        if not address:
            messages.error(request, "Address is required.")
            return redirect("admin_agents")

        if not pin_code:
            messages.error(request, "Pin code is required.")
            return redirect("admin_agents")

        if AgentUserProfile.objects.filter(username=username).exists():

            messages.error(request, "Username already exists.")
            return redirect("admin_agents")

        if AgentUserProfile.objects.filter(email=email).exists():

            messages.error(request, "Email already exists.")
            return redirect("admin_agents")

        try:
            pin_code_value = int(pin_code)
        except (TypeError, ValueError):

            messages.error(request, "Pin code must contain numbers only.")

            return redirect("admin_agents")
        try:
            years_value = (
                int(years_of_experience)
                if years_of_experience
                else None
            )

            deals_value = int(deals_closed or "0")

            if years_value is not None and years_value < 0:
                raise ValueError

            if deals_value < 0:
                raise ValueError

        except (TypeError, ValueError):
            messages.error(
                request,
                "Years of experience and deals closed must be valid non-negative numbers."
            )
            return redirect("admin_agents")
        active_value = True if is_active == "true" else False

        agent = AgentUserProfile(
            username=username,
            password=password,
            email=email,
            phone_number=phone_number,
            whatsapp_number=(whatsapp_number if whatsapp_number else None),
            address=address,
            city=city if city else None,
            pin_code=pin_code_value,
            professional_title=(professional_title if professional_title else None),
            agent_type=agent_type,
            is_active=active_value,
            is_agent=True,
            years_of_experience=years_value,
            deals_closed=deals_value,
            operating_cities=operating_cities or None,
        )

        if image: 
            try: 
                image = compress_image(image) 
                agent.profile_image = image
            except Exception as e: 
                messages.error( 
                    request, f"Unable to process profile image: {str(e)}" 
                ) 
                return redirect("admin_agents")


        agent.save()

        create_admin_notification(
            "Agent Added",
            f"Agent • {agent.username} was added successfully.",
            "success",
        )

        messages.success(request, f"Agent '{agent.username}' added successfully.")

        return redirect("admin_agents")

    except Exception as e:

        messages.error(request, f"Unable to add agent: {str(e)}")

        return redirect("admin_agents")

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def edit_agent(request, pk):

    agent = get_object_or_404(AgentUserProfile, pk=pk)

    if request.method == "POST":

        agent.username = request.POST.get("username", agent.username)

        agent.professional_title = request.POST.get(
            "professional_title", agent.professional_title
        )

        agent.phone_number = request.POST.get("phone_number", agent.phone_number)

        agent.whatsapp_number = request.POST.get(
            "whatsapp_number", agent.whatsapp_number
        )

        agent.email = request.POST.get("email", agent.email)

        agent.address = request.POST.get("address", agent.address)

        agent.city = request.POST.get("city", agent.city)

        agent.pin_code = request.POST.get("pin_code", agent.pin_code)

        agent.agent_type = request.POST.get("agent_type", agent.agent_type)

        years_of_experience = request.POST.get(
            "years_of_experience", ""
        ).strip()

        deals_closed = request.POST.get(
            "deals_closed", str(agent.deals_closed)
        ).strip()

        operating_cities_input = request.POST.get(
            "operating_cities", ""
        ).strip()

        operating_cities = [
            item.strip()
            for item in operating_cities_input.split(",")
            if item.strip()
        ]

        try:
            agent.years_of_experience = (
                int(years_of_experience)
                if years_of_experience
                else None
            )

            agent.deals_closed = int(deals_closed or "0")

            if (
                agent.years_of_experience is not None
                and agent.years_of_experience < 0
            ):
                raise ValueError

            if agent.deals_closed < 0:
                raise ValueError

        except (TypeError, ValueError):
            messages.error(
                request,
                "Years of experience and deals closed must be valid non-negative numbers."
            )
            return redirect("admin_agents")

        agent.operating_cities = operating_cities or None


        status = request.POST.get("is_active")

        if status:
            agent.is_active = True if status == "true" else False

        uploaded_image = request.FILES.get("image") 
        if uploaded_image: 
            try: 
                compressed_image = compress_image(uploaded_image) 
                agent.profile_image = compressed_image 
            except Exception as e: 
                messages.error( 
                    request, 
                    f"Unable to process profile image: {str(e)}" 
                ) 
                return redirect("admin_agents")

        agent.save()

        create_admin_notification(
            "Agent Updated",
            f"Agent • {agent.username} was updated successfully.",
            "info",
        )

        messages.success(request, "Agent updated successfully")
        return redirect("admin_agents")

    return redirect("admin_agents")


def delete_agent(request, pk):
    agent = get_object_or_404(AgentUserProfile, pk=pk)

    agent_id = agent.id
    agent_username = agent.username

    agent.delete()

    create_admin_notification(
        "Agent Deleted",
        f"Agent #{agent_id} • {agent_username} was deleted successfully.",
        "warning",
    )

    messages.success(request, "🗑️ Agent deleted successfully!")
    return redirect("admin_agents")



@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def edit_premium(request, pk):
    premium = get_object_or_404(Premium, pk=pk)

    if request.method == "POST":
        premium.name = request.POST.get("name", premium.name)
        premium.speacialised = request.POST.get("speacialised", premium.speacialised)
        premium.phone = request.POST.get("phone", premium.phone)
        premium.whatsapp = request.POST.get("whatsapp", premium.whatsapp)
        premium.email = request.POST.get("email", premium.email)
        premium.location = request.POST.get("location", premium.location)
        premium.city = request.POST.get("city", premium.city)

        premium.duration_days = int(
            request.POST.get("duration_days") or premium.duration_days
        )

        if "image" in request.FILES:
            premium.image = request.FILES["image"]

        premium.save()  

        return redirect("admin_premiumagents")

    return render(request, "admin_premiumagents.html", {"premium": premium})


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def delete_premium(request, pk):
    premium = get_object_or_404(Premium, pk=pk)
    premium.delete()
    messages.success(request, "🗑️ Premium Agent deleted successfully!")
    return redirect("admin_premiumagents")



@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def admin_contact(request):
    contact_list = Contact.objects.all().order_by("-created_at")  

    paginator = Paginator(contact_list, 20)
    page_number = request.GET.get("page")
    contacts = paginator.get_page(page_number)

    return render(request, "content/contacts.html", {"contacts": contacts})


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def delete_contact(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    contact.delete()
    messages.success(request, "🗑️ Contact deleted successfully!")
    return redirect("admin_contact")


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def admin_message(request):
    message_list = Inbox.objects.all().order_by("-created_at") 

    paginator = Paginator(message_list, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "content/messages.html", {"page_obj": page_obj})


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def delete_message(request, pk):
    message = get_object_or_404(Inbox, pk=pk)
    message.delete()
    messages.success(request, "🗑️ Message deleted successfully!")  
    return redirect("admin_message")


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def admin_agent_reg(request):

    search_query = request.GET.get("search", "").strip()
    from_date = request.GET.get("from_date", "")
    to_date = request.GET.get("to_date", "")

    agent_list = AgentForm.objects.all()

    if search_query:
        agent_list = agent_list.annotate(
            created_str=Cast("created_at", output_field=CharField())
        ).filter(
            Q(name__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(address__icontains=search_query)
            | Q(phone_number__icontains=search_query)
            | Q(Dealings__icontains=search_query)
            | Q(created_str__icontains=search_query)
        )

    if from_date:
        agent_list = agent_list.filter(created_at__date__gte=from_date)

    if to_date:
        agent_list = agent_list.filter(created_at__date__lte=to_date)

    agent_list = agent_list.order_by("-created_at")

    # Pagination
    paginator = Paginator(agent_list, 20)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "agents/agent_registrations.html",
        {
            "page_obj": page_obj,
            "search_query": search_query,
            "from_date": from_date,
            "to_date": to_date,
        },
    )


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def delete_agent_reg(request, pk):
    agent = get_object_or_404(AgentForm, pk=pk)
    agent.delete()
    messages.success(request, "🗑️ Agent deleted successfully!")
    return redirect("agent_reg")


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def admin_property_list(request):
    search_query = request.GET.get("search", "")
    from_date = request.GET.get("from_date", "")
    to_date = request.GET.get("to_date", "")

    properties = Propertylist.objects.all().order_by("-created_at")

    # Search filter
    if search_query:
        properties = properties.filter(
            Q(categories__icontains=search_query)
            | Q(purposes__icontains=search_query)
            | Q(label__icontains=search_query)
            | Q(owner__icontains=search_query)
            | Q(locations__icontains=search_query)
            | Q(city__icontains=search_query)
            | Q(District__icontains=search_query)
        )

    # Date filter
    if from_date:
        properties = properties.filter(created_at__date__gte=from_date)

    if to_date:
        properties = properties.filter(created_at__date__lte=to_date)

    # Pagination
    paginator = Paginator(properties, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "properties/property_registerations.html",
        {
            "page_obj": page_obj,
            "search_query": search_query,
            "from_date": from_date,
            "to_date": to_date,
        },
    )


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def delete_property_list(request, pk):
    property_list = get_object_or_404(Propertylist, pk=pk)
    property_list.delete()
    messages.success(request, "🗑️ Property deleted successfully!")
    return redirect("admin_property_list")


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def admin_request(request):
    requestforms = Request.objects.all().order_by("-created_at")  

    paginator = Paginator(requestforms, 20)  
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "content/request_forms.html", {"page_obj": page_obj})


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def delete_requestforms(request, pk):
    requestforms = get_object_or_404(Request, pk=pk)
    requestforms.delete()
    messages.success(request, "🗑️ Property deleted successfully!")
    return redirect("requestforms")


def _safe_int(value, default=0):
    try:
        return int(value or default)
    except (TypeError, ValueError):
        return default

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def expired_property(request):

    search = request.GET.get("search", "")
    start_date = request.GET.get("start_date", "")
    end_date = request.GET.get("end_date", "")

    expired_list = ExpiredProperty.objects.filter(deleted=False).order_by("-id")

    if search:
        expired_list = expired_list.filter(
            Q(property_code__icontains=search)  
            | Q(label__icontains=search)
            | Q(purpose__name__icontains=search)
            | Q(category__name__icontains=search)
            | Q(city__icontains=search)
            | Q(village__icontains=search)
            | Q(district__icontains=search)
            | Q(owner__icontains=search)
            | Q(phone__icontains=search)
            | Q(price__icontains=search)
        )

    if start_date:
        expired_list = expired_list.filter(created_at__date__gte=start_date)

    if end_date:
        expired_list = expired_list.filter(created_at__date__lte=end_date)

    paginator = Paginator(expired_list, 20)
    page_number = request.GET.get("page")
    expired = paginator.get_page(page_number)

    return render(
        request,
        "properties/expired_properties.html",
        {
            "property": expired,
            "search": search,
            "start_date": start_date,
            "end_date": end_date,
            "categories": Category.objects.all(),
            "purposes": Purpose.objects.all(),
            "amenities": Amenities.objects.all(),
        },
    )

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def expired_property_delete(request, pk):
    prop = get_object_or_404(ExpiredProperty, pk=pk)
    prop.soft_delete()
    return redirect("expired_property")

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def edit_expirepremium(request, pk):
    premium = get_object_or_404(ExpiredPremium, pk=pk)

    if request.method == "POST":
        premium.name = request.POST.get("name", premium.name)
        premium.speacialised = request.POST.get("speacialised", premium.speacialised)
        premium.phone = request.POST.get("phone", premium.phone)
        premium.whatsapp = request.POST.get("whatsapp", premium.whatsapp)
        premium.email = request.POST.get("email", premium.email)
        premium.location = request.POST.get("location", premium.location)
        premium.city = request.POST.get("city", premium.city)

        premium.duration_days = int(
            request.POST.get("duration_days") or premium.duration_days
        )

        if "image" in request.FILES:
            premium.image = request.FILES["image"]

        premium.save()  

        return redirect("expired_agent")

    return render(request, "agents/expired_agents.html", {"premium": premium})


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def expire_premium(request):

    agents_search = request.GET.get("agents_search", "")
    agents_from = request.GET.get("agents_from", "")
    agents_to = request.GET.get("agents_to", "")

    agents_list = ExpireAgents.objects.all().order_by("-id")

    if agents_search:
        agents_list = agents_list.filter(
            Q(agentsname__icontains=agents_search)
            | Q(agentsspeacialised__icontains=agents_search)
            | Q(agentsphone__icontains=agents_search)
            | Q(agentslocation__icontains=agents_search)
            | Q(agentscity__icontains=agents_search)
        )
    if agents_from:
        agents_list = agents_list.filter(created_at__date__gte=agents_from)
    if agents_to:
        agents_list = agents_list.filter(created_at__date__lte=agents_to)

    agents_paginator = Paginator(agents_list, 15)
    agents_page_number = request.GET.get("agents_page")
    agents = agents_paginator.get_page(agents_page_number)

    # ===== PREMIUM AGENTS SEARCH & FILTER =====
    premium_search = request.GET.get("premium_search", "")
    premium_from = request.GET.get("premium_from", "")
    premium_to = request.GET.get("premium_to", "")

    premium_list = ExpiredPremium.objects.all().order_by("-id")

    if premium_search:
        premium_list = premium_list.filter(
            Q(name__icontains=premium_search)
            | Q(speacialised__icontains=premium_search)
            | Q(phone__icontains=premium_search)
            | Q(location__icontains=premium_search)
            | Q(city__icontains=premium_search)
        )
    if premium_from:
        premium_list = premium_list.filter(created_at__date__gte=premium_from)
    if premium_to:
        premium_list = premium_list.filter(created_at__date__lte=premium_to)

    premium_paginator = Paginator(premium_list, 15)
    premium_page_number = request.GET.get("premium_page")
    premium = premium_paginator.get_page(premium_page_number)

    return render(
        request,
        "agents/expired_agents.html",
        {
            "premium": premium,
            "agents": agents,
            "agents_search": agents_search,
            "agents_from": agents_from,
            "agents_to": agents_to,
            "premium_search": premium_search,
            "premium_from": premium_from,
            "premium_to": premium_to,
        },
    )


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def delete_premium_expire(request, pk):
    premium = get_object_or_404(ExpiredPremium, pk=pk)
    premium.delete()
    messages.success(request, "🗑️ Premium Agent deleted successfully!")
    return redirect("expired_agent")


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def edit_expireagent(request, pk):
    agent = get_object_or_404(ExpireAgents, pk=pk)
    if request.method == "POST":
        agent.agentsname = request.POST.get("name")
        agent.agentsspeacialised = request.POST.get("specialised")
        agent.agentsphone = request.POST.get("phone")
        agent.agentswhatsapp = request.POST.get("whatsapp")
        agent.agentsemail = request.POST.get("email")
        agent.agentslocation = request.POST.get("location")
        agent.agentspincode = request.POST.get("pincode")
        agent.agentscity = request.POST.get("city")
        agent.duration_days = request.POST.get("duration_days")

        if request.FILES.get("image"):
            agent.agentsimage = request.FILES.get("image")

        agent.save()
        messages.success(request, "✅ Agent updated successfully!")
        return redirect("expired_agent")  

    return redirect("expired_agent")


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def delete_agents_expire(request, pk):
    premium = get_object_or_404(ExpireAgents, pk=pk)
    premium.delete()
    messages.success(request, "🗑️ Premium Agent deleted successfully!")
    return redirect("expired_agent")

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def property_live_search(request):
    query = request.GET.get("q", "").strip()
    results = []

    if query:
        active = Property.objects.filter(
            Q(property_code__icontains=query)
            | Q(label__icontains=query)
            | Q(city__icontains=query)
            | Q(owner__icontains=query)
            | Q(district__icontains=query)
        ).values("id", "property_code", "label", "city", "owner", "district")

        for p in active:
            results.append(
                {
                    "id": p["id"],
                    "property_code": p["property_code"],
                    "label": p["label"],
                    "city": p["city"],
                    "owner": p["owner"],
                    "district": p["district"],
                    "type": "active",
                }
            )

        expired = ExpiredProperty.objects.filter(
            Q(property_code__icontains=query)
            | Q(label__icontains=query)
            | Q(city__icontains=query)
            | Q(owner__icontains=query)
        ).values("id", "property_code", "label", "city")

        for e in expired:
            results.append(
                {
                    "id": e["id"],
                    "property_code": e["property_code"],
                    "label": e["label"],
                    "city": e["city"],
                    "type": "expired",
                }
            )

        premium = Premium.objects.filter(
            Q(name__icontains=query)
            | Q(city__icontains=query)
            | Q(speacialised__icontains=query)
            | Q(location__icontains=query)
            | Q(phone__icontains=query)
        ).values("id", "name", "city")

        for pr in premium:
            results.append(
                {
                    "id": pr["id"],
                    "label": pr["name"],
                    "city": pr["city"],
                    "type": "premium",
                }
            )

        expired_premium = ExpiredPremium.objects.filter(
            Q(name__icontains=query)
            | Q(phone__icontains=query)
            | Q(city__icontains=query)
            | Q(location__icontains=query)
        ).values("id", "name", "city")

        for exp in expired_premium:
            results.append(
                {
                    "id": exp["id"],
                    "label": exp["name"],
                    "city": exp["city"],
                    "type": "expired_premium",
                }
            )

        agents = Agents.objects.filter(
            Q(agentsname__icontains=query)
            | Q(agentscity__icontains=query)
            | Q(agentsphone__icontains=query)
            | Q(agentslocation__icontains=query)
        ).values("id", "agentsname", "agentscity")

        for agent in agents:
            results.append(
                {
                    "id": agent["id"],
                    "label": agent["agentsname"],
                    "city": agent["agentscity"],
                    "type": "agents",
                }
            )

        exp_agents = ExpireAgents.objects.filter(
            Q(agent__username__icontains=query)
            | Q(agent__phone_number__icontains=query)
            | Q(agent__city__icontains=query)
            | Q(agent__address__icontains=query)
        ).values("id", "agent__username", "agent__city")

        for ex_agent in exp_agents:
            results.append(
                {
                    "id": ex_agent["id"],
                    "label": ex_agent["agent__username"],
                    "city": ex_agent["agent__city"],
                    "type": "ex_agent",
                }
            )

    return JsonResponse({"results": results})

def AddUser(request):

    success = None
    error = None

    if request.method == "POST":

        action = request.POST.get("action")

        try:
            if action == "add":

                name = request.POST.get("name", "").strip()
                email = request.POST.get("email", "").strip().lower()
                mobile = request.POST.get("mobile", "").strip()

                plan_ids = request.POST.getlist("plan_id")

                allowed_domains = [
                    "gmail.com",
                    "yahoo.com",
                    "email.com",
                ]


                if not name or not email:

                    error = "Name and Email are required."

                elif UserCreate.objects.filter(email=email).exists():

                    error = "Email already exists."

                elif mobile and (not mobile.isdigit() or len(mobile) != 10):

                    error = "Mobile number must contain exactly 10 digits."

                else:

                    domain = email.split("@")[-1]

                    if domain not in allowed_domains:

                        error = "Only Gmail, Yahoo and Email.com addresses are allowed."

                if not error:

                    with transaction.atomic():

                        user = UserCreate.objects.create(
                            name=name,
                            email=email,
                            mobile=mobile if mobile else None,
                            password=make_password("123456"),
                            is_verified=True,
                        )

                        if plan_ids:

                            plans = Userplan.objects.filter(id__in=plan_ids)

                            user.user_plans.set(plans)

                        user.save()

                    create_admin_notification(
                        "User Added",
                        f"User #{user.id} • {user.name} was added successfully.",
                        "success",
                    )

                    success = "User created successfully."

            elif action == "edit":

                user_id = request.POST.get("user_id")

                try:

                    user = UserCreate.objects.get(id=user_id)

                except UserCreate.DoesNotExist:

                    user = None
                    error = "User not found."

                if user:

                    name = request.POST.get("name", "").strip()
                    email = request.POST.get("email", "").strip().lower()
                    mobile = request.POST.get("mobile", "").strip()

                    plan_ids = request.POST.getlist("plan_id")

                    if not name or not email:

                        error = "Name and Email are required."

                    elif (
                        UserCreate.objects.filter(email=email)
                        .exclude(id=user.id)
                        .exists()
                    ):

                        error = "Email already exists."

                    elif mobile and (not mobile.isdigit() or len(mobile) != 10):

                        error = "Mobile number must contain exactly 10 digits."

                    if not error:

                        with transaction.atomic():

                            user.name = name
                            user.email = email
                            user.mobile = mobile if mobile else None

                            if plan_ids:

                                plans = Userplan.objects.filter(id__in=plan_ids)

                                user.user_plans.set(plans)

                            else:

                                user.user_plans.clear()

                            user.save()

                        create_admin_notification(
                        "User Updated",
                        f"User #{user.id} • {user.name} was updated successfully.",
                        "info",
                    )

                    success = "User updated successfully."

            elif action == "delete":

                user_id = request.POST.get("user_id")

                try:

                    user = UserCreate.objects.get(id=user_id)

                    user_id = user.id
                    user_name = user.name

                    user.delete()

                    create_admin_notification(
                        "User Deleted",
                        f"User #{user_id} • {user_name} was deleted successfully.",
                        "warning",
                    )

                    success = "User deleted successfully."

                except UserCreate.DoesNotExist:

                    error = "User not found."

        except Exception as e:

            

            error = str(e)

    users = UserCreate.objects.prefetch_related("user_plans").order_by("-created_at")

    plans = Userplan.objects.all().order_by("name")

    return render(
        request,
        "users/users.html",
        {
            "users": users,
            "plans": plans,
            "success": success,
            "error": error,
        },
    )

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def plans(request):

    success = None
    error = None
    edit_plan = None

    delete_id = request.GET.get("delete_id")
    delete_type = request.GET.get("delete_type")

    if delete_id and delete_type:

        model_map = {
            "userplan": Userplan,
            "premiumplan": PremiumPlan,
            "eliteplan": ElitePlan,
            "agentplan": AgentPlan,
            "singlepropertypackage": SinglePropertyPackage,
        }

        model = model_map.get(delete_type)

        if model:

            model.objects.filter(id=delete_id).delete()

        return redirect("userplan")


    edit_id = request.GET.get("edit_id")
    edit_type = request.GET.get("type")

    if edit_id and edit_type == "userplan":

        edit_plan = get_object_or_404(Userplan, id=edit_id)

    if request.method == "POST":

        form_type = request.POST.get("form_type")

        if form_type == "userplan":

            plan_id = request.POST.get("plan_id")

            plan = get_object_or_404(Userplan, id=plan_id) if plan_id else Userplan()

            plan.name = request.POST.get("name", "")

            plan.validity = request.POST.get("validity", "")

            plan.price = request.POST.get("price") or 0

            plan.property_listing_limit = request.POST.get("property_listing_limit", "")

            plan.listing_type = request.POST.get("listing_type", "")

            plan.enquiry_limit = request.POST.get("enquiry_limit", "")

            plan.property_edit_option = request.POST.get("property_edit_option", "")

            plan.property_visibility = request.POST.get("property_visibility", "")

            plan.priority_search = request.POST.get("priority_search", "")

            plan.meta_ads_promotion = request.POST.get("meta_ads_promotion", "")

            plan.bulk_whatsapp_message = request.POST.get("bulk_whatsapp_message", "")

            plan.poster_creation = request.POST.get("poster_creation", "")

            plan.social_media_marketing = request.POST.get("social_media_marketing", "")

            plan.lead_follow_support = request.POST.get("lead_follow_support", "")

            plan.best_suited_for = request.POST.get("best_suited_for", "")

            plan.save()

            return redirect("userplan")

        elif form_type == "eliteplan":

            plan_id = request.POST.get("plan_id")

            plan = get_object_or_404(ElitePlan, id=plan_id) if plan_id else ElitePlan()

            plan.name = request.POST.get("name", "")

            plan.plan_validity_days = int(request.POST.get("validity") or 0)

            plan.total_property_listings = int(request.POST.get("total_listing") or 0)

            plan.featured_listings_limit = int(request.POST.get("sale") or 0)

            plan.priority_search = request.POST.get("priority_search")
            plan.edit = request.POST.get("edit") or "0"

            plan.meta_ads_promotion = request.POST.get("meta_ads")

            plan.bulk_whatsapp_messages = request.POST.get("bulk_whatsapp")

            plan.poster_creation = request.POST.get("poster")

            plan.social_media_marketing = request.POST.get("social_media")

            plan.lead_followup_support = request.POST.get("lead_follow")

            plan.lead_management = request.POST.get("lead_management")

            plan.price = int(request.POST.get("price") or 0)

            plan.save()

            return redirect("userplan")

        elif form_type == "premiumplan":

            plan_id = request.POST.get("plan_id")

            plan = (
                get_object_or_404(PremiumPlan, id=plan_id) if plan_id else PremiumPlan()
            )

            plan.name = request.POST.get("name", "")

            plan.validity = int(request.POST.get("validity") or 0)

            plan.total_listing = int(request.POST.get("total_listing") or 0)

            plan.residential_limit = int(request.POST.get("residential_limit") or 0)

            plan.commercial_limit = int(request.POST.get("commercial_limit") or 0)

            plan.edit = request.POST.get("edit", "")

            plan.enquiries = request.POST.get("enquiries", "")

            plan.priority_search = request.POST.get("priority_search", "")

            plan.meta_ads = request.POST.get("meta_ads", "")

            plan.bulk_whatsapp = request.POST.get("bulk_whatsapp", "")

            plan.poster = request.POST.get("poster", "")

            plan.social_media = request.POST.get("social_media", "")

            plan.lead_follow = request.POST.get("lead_follow", "")

            plan.lead_management = request.POST.get("lead_management", "")

            plan.price = int(request.POST.get("price") or 0)

            plan.save()

            return redirect("userplan")

        elif form_type == "agentplan":

            plan_id = request.POST.get("plan_id")

            plan = get_object_or_404(AgentPlan, id=plan_id) if plan_id else AgentPlan()

            plan.name = request.POST.get("name", "")

            plan.validity = int(request.POST.get("validity") or 0)

            plan.agent_badge = request.POST.get("agent_badge")

            plan.priority_search = request.POST.get("priority_search")

            plan.meta_ads = request.POST.get("meta_ads")

            plan.bulk_whatsapp = request.POST.get("bulk_whatsapp")

            plan.poster = request.POST.get("poster")

            plan.social_media = request.POST.get("social_media")

            plan.price = int(request.POST.get("price") or 0)

            plan.save()

            return redirect("userplan")

        elif form_type == "singlepropertypackage":

            package_id = request.POST.get("plan_id")

            package = (
                get_object_or_404(SinglePropertyPackage, id=package_id)
                if package_id
                else SinglePropertyPackage()
            )

            package.name = request.POST.get("name", "").strip()

            package.price = request.POST.get("price") or 0

            package.property_listing_limit = int(
                request.POST.get("property_listing_limit") or 1
            )

            package.residential_commercial_listing = (
                request.POST.get(
                    "residential_commercial_listing", "Any Property"
                ).strip()
                or "Any Property"
            )

            package.enquiry_limit = int(request.POST.get("enquiry_limit") or 0)

            package.edit_limit = int(request.POST.get("edit_limit") or 0)

            package.matching_clients = (
                request.POST.get("matching_clients", "All Verified Users").strip()
                or "All Verified Users"
            )

            package.property_visibility = (
                request.POST.get(
                    "property_visibility", "Middle Priority + Standard Visibility"
                ).strip()
                or "Middle Priority + Standard Visibility"
            )

            package.top_priority_search = (
                request.POST.get("top_priority_search") == "on"
            )

            package.meta_ads_days = int(request.POST.get("meta_ads_days") or 0)

            package.whatsapp_bulk_limit = int(
                request.POST.get("whatsapp_bulk_limit") or 0
            )

            package.offline_agent_share_limit = int(
                request.POST.get("offline_agent_share_limit") or 0
            )

            package.poster_creation_limit = int(
                request.POST.get("poster_creation_limit") or 0
            )

            package.social_media_marketing_weeks = int(
                request.POST.get("social_media_marketing_weeks") or 0
            )

            package.lead_followup_support = (
                request.POST.get("lead_followup_support") == "on"
            )

            package.best_suited_for = (
                request.POST.get(
                    "best_suited_for", "Single Property Rental Owners"
                ).strip()
                or "Single Property Rental Owners"
            )

            package.is_active = request.POST.get("is_active") == "on"

            package.full_clean()
            package.save()

            if package_id:
                messages.success(
                    request, "Single property package updated successfully."
                )
            else:
                messages.success(request, "Single property package added successfully.")

            return redirect("userplan")

    return render(
        request,
        "plans/plans.html",
        {
            "plans": Userplan.objects.all().order_by("-created"),
            "premium_plans": PremiumPlan.objects.all().order_by("-id"),
            "elite_plans": ElitePlan.objects.all().order_by("-id"),
            "agent_plans": AgentPlan.objects.all().order_by("-id"),
            "single_property_packages": (
                SinglePropertyPackage.objects.all().order_by("price")
            ),
            "edit_plan": edit_plan,
            "success": success,
            "error": error,
        },
    )


def export_users_excel(request):

    workbook = openpyxl.Workbook()

    sheet = workbook.active

    sheet.title = "Users"

    sheet.append(
        [
            "ID",
            "Name",
            "Email",
            "Mobile",
            "Role",
            "Plan Name",
            "Plan Amount",
            "Plan Validity",
            "Property Used",
            "Created",
        ]
    )

    users = UserCreate.objects.prefetch_related("user_plans").order_by("-created_at")

    for user in users:

        plans = user.user_plans.all()

        if plans.exists():

            plan_names = []

            plan_amounts = []

            plan_validities = []

            for plan in plans:

                plan_names.append(plan.name)

                if hasattr(plan, "amount"):

                    plan_amounts.append(str(plan.amount))

                else:

                    plan_amounts.append("-")

                if hasattr(plan, "validity"):

                    plan_validities.append(str(plan.validity))

                else:

                    plan_validities.append("-")

            plan_name = ", ".join(plan_names)

            amount = ", ".join(plan_amounts)

            validity = ", ".join(plan_validities)

        else:

            plan_name = "Free 2 Listings"

            amount = "-"

            validity = "-"

        sheet.append(
            [
                str(user.id),
                user.name,
                user.email,
                user.mobile or "-",
                user.role,
                plan_name,
                amount,
                validity,
                f"{user.paid_property_count}/2",
                user.created_at.strftime("%Y-%m-%d %H:%M"),
            ]
        )

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    response["Content-Disposition"] = 'attachment; filename="users.xlsx"'

    workbook.save(response)

    return response

@require_http_methods(["POST"])
def pending_agent_register_api(request):
    full_name = request.POST.get("full_name")
    email = request.POST.get("email")
    phone = request.POST.get("phone_number")
    password = request.POST.get("password")
    city = request.POST.get("city")
    pin_code = request.POST.get("pin_code")
    agent_type = request.POST.get("agent_type")
    plan_name = request.POST.get("plan_name")
    address = request.POST.get("address")

    if PendingAgentRegistration.objects.filter(email=email, status="pending").exists():
        return JsonResponse(
            {
                "status": False,
                "message": "You have already submitted a registration request.",
            },
            status=400,
        )

    PendingAgentRegistration.objects.create(
        full_name=full_name,
        email=email,
        phone_number=phone,
        password=password,
        city=city,
        pin_code=pin_code,
        agent_type=agent_type,
        plan_name=plan_name,
        address=address,
        status="pending",
    )

    return JsonResponse(
        {
            "status": True,
            "message": "Registration request submitted. Waiting for approval.",
        }
    )

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def pending_agents_list_view(request):
    pending_agents = PendingAgentRegistration.objects.filter(status="pending")
    return render(
        request,
        "agents/pending_agents.html",
        {"pending_agents": pending_agents}
    )

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def approve_agent(request, agent_id):
    pending = get_object_or_404(PendingAgentRegistration, id=agent_id)

    # Generate username
    base_username = pending.email.split("@")[0]
    username = base_username
    counter = 1

    while AgentUserProfile.objects.filter(username=username).exists():
        username = f"{base_username}{counter}"
        counter += 1

    # Create agent
    agent = AgentUserProfile.objects.create(
        username=username,
        email=pending.email,
        phone_number=pending.phone_number,
        whatsapp_number=pending.phone_number,
        city=pending.city,
        pin_code=int(pending.pin_code) if pending.pin_code else 0,
        address=pending.address,
        agent_type=pending.agent_type,
        is_agent=True,
        password=pending.password,
    )

    # Plan logic
    if pending.agent_type == "premium" and pending.premium_plan:
        agent.activate_premium_plan(pending.premium_plan)

    elif pending.agent_type == "elite" and pending.elite_plan:
        agent.activate_elite_plan(pending.elite_plan)

    create_admin_notification(
        "New Agent Registered",
        f"Agent • {agent.username} was registered successfully.",
        "success",
    )

    pending.delete()

    messages.success(request, f"{agent.username} approved successfully.")
    return redirect("pending_agents_list")

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view") 
@require_POST
def reject_agent(request, agent_id):
    agent_request = get_object_or_404(
        PendingAgentRegistration,
        id=agent_id
    )

    agent_request.status = "rejected"
    agent_request.save()

    create_admin_notification(
        "Agent Registration Rejected",
        f"Agent • {agent_request.full_name} registration was rejected.",
        "warning",
    )

    messages.info(
        request,
        f"{agent_request.full_name} has been rejected."
    )
    return redirect("pending_agents_list")


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def testimonial_admin_view(request):

    if request.method == "POST":
        uploaded_image = request.FILES.get("image")

        if uploaded_image:

            try: 
                uploaded_image = compress_image(uploaded_image) 
            except ValueError as error: 
                messages.error(request, str(error)) 
                return redirect("testimonial")
        Testimonial.objects.create(
            user_id=request.POST.get("user"),
            rating=request.POST.get("rating"),
            # image=request.FILES.get("image"),
            image=uploaded_image,
            opinion=request.POST.get("opinion"),
            description=request.POST.get("description"),
            designation=request.POST.get("designation"),
        )
        return redirect("testimonial")

    testimonials = Testimonial.objects.select_related("user", "user__profile").order_by(
        "-id"
    )
    users = UserCreate.objects.all()

    return render(
        request,
        "content/testimonials.html",
        {"testimonials": testimonials, "users": users},
    )


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def delete_testimonial(request, id):
    testimonial = get_object_or_404(Testimonial, id=id)
    testimonial.delete()
    return redirect("testimonial")

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def edit_testimonial(request, id):
    testimonial = get_object_or_404(Testimonial, id=id)
    users = UserCreate.objects.all()

    if request.method == "POST":
        uploaded_image = request.FILES.get("image")

        if uploaded_image:

            try: 
                uploaded_image = compress_image(uploaded_image) 
            except ValueError as error: 
                messages.error(request, str(error))
                return redirect("testimonial")
        testimonial.user_id = request.POST.get("user")
        testimonial.rating = request.POST.get("rating")
       
        testimonial.opinion = request.POST.get("opinion")
        testimonial.description = request.POST.get("description")
        testimonial.designation = request.POST.get("designation")

        if uploaded_image: 
            testimonial.image = uploaded_image

        testimonial.save()
        return redirect("testimonial")

    return render(request, "edit_testimonial.html", {"t": testimonial, "users": users})


def userprofile_list_view(request):
    if request.method == "POST" and request.POST.get("profile_id"):

        try:
            profile = get_object_or_404(UserProfile, id=request.POST.get("profile_id"))

            uploaded_image = request.FILES.get("image")

            if uploaded_image:
                try: 
                    compressed_image = compress_image(uploaded_image) 
                    profile.image = compressed_image 
                except Exception as error: 
                    messages.error( 
                        request, 
                        f"Unable to process profile image: {str(error)}" 
                    ) 
                    return redirect("userprofiles")

            profile.full_name = request.POST.get("full_name", "").strip()
            profile.username = request.POST.get("username", "").strip()
            profile.mobile = request.POST.get("mobile", "").strip()
            profile.alternate_mobile = request.POST.get("alternate_mobile", "").strip()
            profile.city = request.POST.get("city", "").strip()
            profile.auth_provider = request.POST.get("auth_provider", "mobile")

            profile.is_active = request.POST.get("is_active") == "True"

            profile.save()

            create_admin_notification(
                "User Profile Updated",
                f"User Profile #{profile.id} • {profile.full_name or profile.username or 'User'} was updated successfully.",
                "info",
            )

            messages.success(request, "User profile updated successfully.")

        except Exception as error:
            
            messages.error(
                request, "Unable to update the user profile. Please try again."
            )

        return redirect("userprofiles")
    profiles = UserProfile.objects.select_related("user").all().order_by("-id")
    
    profiles = UserProfile.objects.select_related("user").all().order_by("-id")

    return render(request, "users/user_profiles.html", {"profiles": profiles})

def delete_userprofile(request, id):

    try:
        profile = get_object_or_404(UserProfile, id=id)

        profile_name = profile.full_name or profile.username or "User profile"

        profile_id = profile.id

        profile.delete()

        create_admin_notification(
            "User Profile Deleted",
            f"User Profile #{profile_id} • {profile_name} was deleted successfully.",
            "warning",
        )

        messages.success(request, f"{profile_name} deleted successfully.")

    except Exception as error:
        

        messages.error(request, "Unable to delete the user profile. Please try again.")

    return redirect("userprofiles")

def edit_userprofile(request, id):

    profile = get_object_or_404(UserProfile, id=id)

    if request.method == "POST":

        try:
            uploaded_image = request.FILES.get("image")

            if uploaded_image:  
                try: 
                    compressed_image = compress_image(uploaded_image) 
                    profile.image = compressed_image 
                except Exception as error:  
                    messages.error( 
                        request, 
                        f"Unable to process profile image: {str(error)}" 
                    ) 
                    return redirect("userprofiles")
            
            profile.full_name = request.POST.get("full_name", "").strip()

            profile.username = request.POST.get("username", profile.username).strip()

            profile.mobile = request.POST.get("mobile", "").strip()

            profile.alternate_mobile = request.POST.get("alternate_mobile", "").strip()

            profile.city = request.POST.get("city", "").strip()

            profile.auth_provider = request.POST.get(
                "auth_provider", profile.auth_provider
            )

            profile.is_active = request.POST.get("is_active") == "True"

            profile.save()
            messages.success(request, "User profile updated successfully.")

        except Exception as error:
           

            messages.error(
                request, "Unable to update the user profile. Please try again."
            )

        return redirect("userprofiles")

    return render(request, "edit_userprofile.html", {"profile": profile})

def package_dashboard(request):

    if request.method == "POST":

        pkg_type = request.POST.get("main_type")
        pkg_id = request.POST.get("id")

        if pkg_type == "ad":

            if pkg_id:
                pkg = get_object_or_404(AdvertisementPackage, id=pkg_id)
            else:
                pkg = AdvertisementPackage()

            pkg.name = request.POST.get("name")
            pkg.ad_format = request.POST.get("ad_format")
            pkg.package_type = request.POST.get("package_type")

            pkg.price_per_day = request.POST.get("price") or 0

            pkg.ads_per_day = request.POST.get("ads_per_day") or 1

            pkg.display_seconds = request.POST.get("display_seconds") or 5

            # FEATURES
            features = request.POST.get("features", "")

            pkg.features = [f.strip() for f in features.split(",") if f.strip()]

            pkg.description = request.POST.get("description")

            pkg.save()

            if pkg_id:
                create_admin_notification(
                    "Advertisement Package Updated",
                    f"Advertisement Package #{pkg.id} • {pkg.name} was updated successfully.",
                    "info",
                )
            else:
                create_admin_notification(
                    "Advertisement Package Added",
                    f"Advertisement Package #{pkg.id} • {pkg.name} was added successfully.",
                    "success",
                )

        elif pkg_type == "reel":

            if pkg_id:
                pkg = get_object_or_404(ReelPackage, id=pkg_id)
            else:
                pkg = ReelPackage()

            pkg.name = request.POST.get("name")

            pkg.reel_type = request.POST.get("reel_type")

            pkg.price_per_day = request.POST.get("price") or 0

            pkg.duration = request.POST.get("duration")

            pkg.reel_format = request.POST.get("reel_format")

            # EDITED VIDEO
            pkg.edited_video = request.POST.get("edited_video") == "1"

            pkg.description = request.POST.get("description")

            pkg.save()

            if pkg_id:
                create_admin_notification(
                    "Reel Package Updated",
                    f"Reel Package #{pkg.id} • {pkg.name} was updated successfully.",
                    "info",
                )
            else:
                create_admin_notification(
                    "Reel Package Added",
                    f"Reel Package #{pkg.id} • {pkg.name} was added successfully.",
                    "success",
                )

            return redirect("package_dashboard")

    ads = AdvertisementPackage.objects.all().order_by("-id")

    reels = ReelPackage.objects.all().order_by("-id")

    return render(request, "plans/packages.html", {"ads": ads, "reels": reels})

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def delete_package(request, type, id):

    if type == "ad":
        package = get_object_or_404(AdvertisementPackage, id=id)

    elif type == "reel":
        package = get_object_or_404(ReelPackage, id=id)

    else:
        return redirect("package_dashboard")

    package_id = package.id
    package_name = package.name

    package.delete()

    create_admin_notification(
        "Advertisement Package Deleted" if type == "ad" else "Reel Package Deleted",
        f"{'Advertisement Package' if type == 'ad' else 'Reel Package'} #{package_id} • {package_name} was deleted successfully.",
        "warning",
    )

    return redirect("package_dashboard")

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def agent_registration(request):

    if request.method == "POST":

        form = PendingAgentRegistrationForm(request.POST)

        if form.is_valid():

            registration = form.save(commit=False)

            registration.submitted_by = None

            registration.save()

            if registration.status == "approved":
                messages.success(
                    request,
                    "Agent approved successfully. Agent profile has been created.",
                )

            elif registration.status == "pending":
                messages.success(request, "Agent registration saved as Pending.")

            elif registration.status == "rejected":
                messages.success(request, "Agent registration has been Rejected.")

            return redirect("agent_registration")

    else:

        form = PendingAgentRegistrationForm()

    registrations = PendingAgentRegistration.objects.order_by("-created_at")

    context = {
        "form": form,
        "registrations": registrations,
    }

    return render(
        request,
        "agents/admin_agentregistrations.html",
        context,
    )

def blog_dashboard(request):

    blogs = Blog.objects.select_related("category").order_by("-date")

    categories = Category.objects.all()

    form = BlogForm()

    edit_form = BlogForm()
    open_add_blog_modal = False

    if request.method == "POST":

        form = BlogForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_image = request.FILES.get("image") 
            if uploaded_image: 
                try: 
                    compressed_image = compress_image(uploaded_image) 
                    form.instance.image = compressed_image 
                except ValueError as error: 
                    form.add_error("image", str(error)) 
                    open_add_blog_modal = True 
                    context = { 
                        "blogs": blogs, 
                        "categories": categories, 
                        "form": form, 
                        "edit_form": edit_form, 
                        "open_add_blog_modal": open_add_blog_modal, 
                    } 
                    return render( request, "blogs/admin_blog.html", context, )
            blog = form.save()

            create_admin_notification(
                "Blog Added",
                f"Blog • {blog.blog_head or 'Untitled Blog'} was added successfully.",
                "success",
            )

            messages.success(request, "Blog added successfully.")

            return redirect("blog_dashboard")

        else:
            open_add_blog_modal = True

    context = {
        "blogs": blogs,
        "categories": categories,
        "form": form,
        "edit_form": edit_form,
        "open_add_blog_modal": open_add_blog_modal,
    }

    return render(request, "blogs/admin_blog.html", context)


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def edit_blog(request, id):

    blog = get_object_or_404(Blog, id=id)

    if request.method == "POST":

        edit_form = BlogForm(
            request.POST,
            request.FILES,
            instance=blog
        )
        uploaded_image = request.FILES.get("image") 
        if uploaded_image: 
            try: 
                compressed_image = compress_image(uploaded_image) 
                request.FILES["image"] = compressed_image 
            except ValueError as error: 
                edit_form.add_error("image", str(error))

        if edit_form.is_valid():

            blog = edit_form.save()

            create_admin_notification(
                "Blog Updated",
                f"Blog • {blog.blog_head or 'Untitled Blog'} was updated successfully.",
                "info",
            )

            messages.success(
                request,
                "Blog updated successfully."
            )

            return redirect("blog_dashboard")

        blogs = (
            Blog.objects
            .select_related("category")
            .order_by("-date")
        )

        categories = Category.objects.all()

        form = BlogForm()

        context = {
            "blogs": blogs,
            "categories": categories,
            "form": form,
            "edit_form": edit_form,
            "open_add_blog_modal": False,
            "open_edit_blog_modal": True,
            "edit_blog_id": blog.id,
        }

        return render(
            request,
            "blogs/admin_blog.html",
            context
        )

    messages.error(
        request,
        "Invalid request."
    )

    return redirect("blog_dashboard")

def delete_blog(request, id):
    blog = get_object_or_404(Blog, id=id)

    if request.method == "POST":
        blog_id = blog.id
        blog_label = blog.blog_head or "Untitled Blog"

        blog.delete()

        create_admin_notification(
            "Blog Deleted",
            f"Blog #{blog_id} • {blog_label} was deleted successfully.",
            "warning",
        )

        messages.success(request, "Blog deleted successfully.")

    return redirect("blog_dashboard")

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def ads_dashboard(request):

    context = {
        "banners": BannerAd.objects.order_by("-created_at"),
        "sliders": SliderAd.objects.order_by("-created_at"),
        "banner_form": BannerAdForm(),
        "slider_form": SliderAdForm(),
    }

    return render(request, "ads/ads_dashboard.html", context)


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def add_banner(request):

    if request.method == "POST":

        form = BannerAdForm(request.POST, request.FILES)

        if form.is_valid():

            banner = form.save()

            messages.success(
                request,
                "Banner added successfully."
            )

            create_admin_notification(
                "Banner Added",
                "A new banner was added successfully.",
                "success",
            )

        else:

            messages.error(
                request,
                form.errors
            )

            create_admin_notification(
                "Banner Add Failed",
                "Banner could not be added. Please check the entered details.",
                "error",
            )

    return redirect("ads_dashboard")



@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def edit_banner(request, id):

    banner = get_object_or_404(BannerAd, id=id)

    if request.method == "POST":
        form = BannerAdForm(request.POST, request.FILES, instance=banner)

        if form.is_valid():
            banner = form.save()

            create_admin_notification(
                "Banner Updated",
                f"Banner #{banner.id} was updated successfully.",
                "info",
            )

            messages.success(request, "Banner updated.")

        else:
            messages.error(request, form.errors)

    return redirect("ads_dashboard")


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def delete_banner(request, id):

    banner = get_object_or_404(BannerAd, id=id)

    banner_id = banner.id

    banner.delete()

    create_admin_notification(
        "Banner Deleted",
        f"Banner #{banner_id} was deleted successfully.",
        "warning",
    )

    messages.success(request, "Banner deleted.")

    return redirect("ads_dashboard")


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def add_slider(request):

    if request.method == "POST":
        form = SliderAdForm(request.POST, request.FILES)

        if form.is_valid():
            slider = form.save(commit=False)
            uploaded_image = request.FILES.get("image")
            if uploaded_image:
                try:
                    compressed_image = compress_image(uploaded_image)
                    slider.image = compressed_image
                except Exception as error:
                    messages.error(
                        request,
                        f"Unable to compress slider image: {str(error)}"
                    )
                    return redirect("ads_dashboard")

            slider.save()
            form.save_m2m()

            create_admin_notification(
                "Slider Added",
                f"Slider #{slider.id} was added successfully.",
                "success",
            )

            messages.success(request, "Slider image added.")

        else:
            messages.error(request, form.errors)

    return redirect("ads_dashboard")


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def edit_slider(request, id):

    slider = get_object_or_404(SliderAd, id=id)

    if request.method == "POST":
        form = SliderAdForm(
            request.POST,
            request.FILES,
            instance=slider
        )

        if form.is_valid():
            uploaded_image = request.FILES.get("image")

            if uploaded_image:
                try:
                    compressed_image = compress_image(uploaded_image)
                    form.instance.image = compressed_image

                except Exception as error:
                    messages.error(
                        request,
                        f"Unable to compress slider image: {str(error)}"
                    )
                    return redirect("ads_dashboard")
            slider = form.save()

            create_admin_notification(
                "Slider Updated",
                f"Slider #{slider.id} was updated successfully.",
                "info",
            )

            messages.success(request, "Slider updated.")

        else:
            messages.error(request, form.errors)

    return redirect("ads_dashboard")


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def delete_slider(request, id):

    slider = get_object_or_404(SliderAd, id=id)

    slider_id = slider.id

    slider.delete()

    create_admin_notification(
        "Slider Deleted",
        f"Slider #{slider_id} was deleted successfully.",
        "warning",
    )

    messages.success(request, "Slider deleted.")

    return redirect("ads_dashboard")

# @login_required
@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def advertisement_notifications(request):

    advertisement_requests = AdvertisementRequestNotification.objects.select_related(
        "agent", "advertisement_package"
    ).order_by("-created_at")

    reel_requests = ReelPurchaseNotification.objects.select_related(
        "agent", "payment", "payment__reel_package"
    ).order_by("-created_at")

    search = request.GET.get("search", "").strip()

    if search:

        advertisement_requests = advertisement_requests.filter(
            Q(agent__username__icontains=search)
            | Q(agent__phone_number__icontains=search)
            | Q(title__icontains=search)
        )

        reel_requests = reel_requests.filter(
            Q(agent__username__icontains=search)
            | Q(agent__phone_number__icontains=search)
            | Q(title__icontains=search)
        )

    request_type = request.GET.get("type", "")

    if request_type == "advertisement":

        reel_requests = ReelPurchaseNotification.objects.none()

    elif request_type == "reel":

        advertisement_requests = AdvertisementRequestNotification.objects.none()

    status = request.GET.get("status", "")

    if status:

        advertisement_requests = advertisement_requests.filter(status=status)

        reel_requests = reel_requests.filter(status=status)

    notifications = []

    for ad in advertisement_requests:

        notifications.append(
            {
                "id": ad.id,
                "request_type": "advertisement",
                "title": ad.title,
                "message": ad.message,
                "agent": ad.agent,
                "package_name": (
                    ad.advertisement_package.name if ad.advertisement_package else "-"
                ),
                "status": ad.status,
                "is_read": ad.is_read,
                "created_at": ad.created_at,
                "object": ad,
            }
        )

    for reel in reel_requests:

        package_name = "-"

        if reel.payment and reel.payment.reel_package:

            package_name = reel.payment.reel_package.name

        notifications.append(
            {
                "id": reel.id,
                "request_type": "reel",
                "title": reel.title,
                "message": reel.message,
                "agent": reel.agent,
                "package_name": package_name,
                "status": reel.status,
                "is_read": reel.is_read,
                "created_at": reel.created_at,
                "object": reel,
            }
        )

    notifications = sorted(notifications, key=lambda x: x["created_at"], reverse=True)

    advertisement_count = AdvertisementRequestNotification.objects.count()

    reel_count = ReelPurchaseNotification.objects.count()

    total_requests = advertisement_count + reel_count

    requested_count = AdvertisementRequestNotification.objects.filter(
        status="requested"
    ).count()

    in_progress_count = (
        AdvertisementRequestNotification.objects.filter(status="in_progress").count()
        + ReelPurchaseNotification.objects.filter(status="in_progress").count()
    )

    completed_count = (
        AdvertisementRequestNotification.objects.filter(status="completed").count()
        + ReelPurchaseNotification.objects.filter(status="completed").count()
    )

    contacted_count = ReelPurchaseNotification.objects.filter(
        status="contacted"
    ).count()

    unread_count = (
        AdvertisementRequestNotification.objects.filter(is_read=False).count()
        + ReelPurchaseNotification.objects.filter(is_read=False).count()
    )

    context = {
        "notifications": notifications,
        "advertisement_count": advertisement_count,
        "reel_count": reel_count,
        "total_requests": total_requests,
        "requested_count": requested_count,
        "in_progress_count": in_progress_count,
        "completed_count": completed_count,
        "contacted_count": contacted_count,
        "unread_count": unread_count,
        "search": search,
        "current_type": request_type,
        "current_status": status,
    }

    return render(
        request,
        "ads_reels_package/advertisement_notifications.html",
        context,
    )

# @login_required
@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def mark_notification_read(request, request_type, id):

    if request_type == "advertisement":

        notification = get_object_or_404(AdvertisementRequestNotification, id=id)

    elif request_type == "reel":

        notification = get_object_or_404(ReelPurchaseNotification, id=id)

    else:

        messages.error(request, "Invalid notification type.")

        return redirect("advertisement_notifications")

    notification.is_read = True

    notification.save(update_fields=["is_read"])

    messages.success(request, "Notification marked as read.")

    return redirect("advertisement_notifications")

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def mark_dashboard_notification_read(request):

    notification_id = request.POST.get("notification_id")

    if not notification_id:
        return JsonResponse(
            {
                "success": False,
                "message": "Notification ID required."
            },
            status=400
        )

    try:
        source, pk = notification_id.split("-", 1)

        if source == "admin":

            updated = AdminNotification.objects.filter(
                id=pk
            ).update(
                is_read=True
            )

        elif source == "advertisement":

            updated = AdvertisementRequestNotification.objects.filter(
                id=pk
            ).update(
                is_read=True
            )

        elif source == "reel":

            updated = ReelPurchaseNotification.objects.filter(
                id=pk
            ).update(
                is_read=True
            )

        else:
            return JsonResponse(
                {
                    "success": False,
                    "message": "Invalid notification type."
                },
                status=400
            )

        return JsonResponse(
            {
                "success": True,
                "updated": updated
            }
        )

    except Exception as error:

        return JsonResponse(
            {
                "success": False,
                "message": str(error)
            },
            status=400
        )
    
@never_cache
@user_passes_test(
    superuser_required,
    login_url="superuser_login_view"
)
@require_POST
def mark_all_dashboard_notifications_read(request):

    try:

        admin_updated = AdminNotification.objects.filter(
            is_read=False
        ).update(
            is_read=True
        )

        advertisement_updated = (
            AdvertisementRequestNotification.objects
            .filter(
                is_read=False
            )
            .update(
                is_read=True
            )
        )

        reel_updated = (
            ReelPurchaseNotification.objects
            .filter(
                is_read=False
            )
            .update(
                is_read=True
            )
        )

        total_updated = (
            admin_updated
            + advertisement_updated
            + reel_updated
        )

        return JsonResponse({

            "success": True,

            "message":
                "All notifications marked as read.",

            "updated":
                total_updated,

            "admin_updated":
                admin_updated,

            "advertisement_updated":
                advertisement_updated,

            "reel_updated":
                reel_updated

        })

    except Exception as error:

        return JsonResponse({

            "success": False,

            "message":
                str(error)

        }, status=400)


# @login_required
# @require_POST
@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def update_status(request, request_type, id):

    status = request.POST.get("status")

    if request_type == "advertisement":

        notification = get_object_or_404(AdvertisementRequestNotification, id=id)

        allowed_status = [
            "requested",
            "in_progress",
            "completed",
        ]

    elif request_type == "reel":

        notification = get_object_or_404(ReelPurchaseNotification, id=id)

        allowed_status = [
            "in_progress",
            "contacted",
            "completed",
        ]

    else:

        messages.error(request, "Invalid request type.")

        return redirect("advertisement_notifications")

    if status not in allowed_status:

        messages.error(request, "Invalid status selected.")

        return redirect("advertisement_notifications")

    notification.status = status

    notification.is_read = True

    notification.save(update_fields=["status", "is_read"])

    messages.success(request, "Status updated successfully.")

    return redirect("advertisement_notifications")


# @login_required
@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def notification_detail(request, request_type, id):

    if request_type == "advertisement":

        notification = get_object_or_404(AdvertisementRequestNotification, id=id)

    elif request_type == "reel":

        notification = get_object_or_404(ReelPurchaseNotification, id=id)

    else:

        messages.error(request, "Invalid request.")

        return redirect("advertisement_notifications")

    if not notification.is_read:

        notification.is_read = True

        notification.save(update_fields=["is_read"])

    return render(
        request,
        "ads_reels_package/notification_detail.html",
        {
            "notification": notification,
            "request_type": request_type,
        },
    )

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def subscription_dashboard(request):

    payments = (
        Payment.objects.select_related(
            "user_plan",
            "premium_plan",
            "elite_plan",
            "agent_plan",
        )
        .filter(payment_status="success")
        .order_by("-created_at")
    )

    user_subscriptions = (
        UserPlanSubscription.objects.select_related("user", "plan")
        .filter(is_active=True)
        .distinct()
        .order_by("-purchased_at")
    )
    agent_subscriptions = (
        Subscription.objects.select_related("agent", "payment")
        .filter(is_active=True)
        .order_by("-start_date")
    )

    context = {
        "payments": payments,
        "user_subscriptions": user_subscriptions,
        "agent_subscriptions": agent_subscriptions,
    }

    return render(
        request,
        "subscription_management/subscription_dashboard.html",
        context,
    )


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def expired_agents_dashboard(request):

    expired_agents = (
        ExpireAgents.objects
        .filter(agent__isnull=False)
        .select_related("agent", "subscription")
        .order_by("-expired_on")
    )

    context = {
        "expired_agents": expired_agents,
        "total_expired": expired_agents.count(),
    }

    return render(
        request,
        "agents/expired_agents.html",
        context,
    )


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def agent_property_dashboard(request):

    search = request.GET.get("search", "")

    properties = (
        AgentProperty.objects.filter(
            deleted=False,
            secret=False
        ).select_related(
            "agent",
            "category",
            "subcategory",
            "purpose",
            "subscription",
        )
        .prefetch_related(
            "amenities",
            "images",
            "field_values",
            "selling_points",
            "landmarks",
        )
        .order_by("-created_at")
    )

    if search:

        properties = properties.filter(
            Q(label__icontains=search)
            | Q(city__icontains=search)
            | Q(district__icontains=search)
            | Q(state__icontains=search)
            | Q(agent__username__icontains=search)
            | Q(property_code__icontains=search)
        )

    paginator = Paginator(properties, 10)

    page_number = request.GET.get("page")

    page_obj = paginator.get_page(page_number)


    total_count = AgentProperty.objects.filter(deleted=False,secret=False).count()

    active_count = 0

    today = timezone.now().date()

    for property in AgentProperty.objects.filter(deleted=False,secret=False).select_related("agent"):

        if property.has_active_subscription():

            active_count += 1

        elif property.duration_days > 0:

            active_count += 1

    expired_count = ExpiredAgentProperty.objects.filter(deleted=False).count()

    context = {
        "page_obj": page_obj,
        "properties": page_obj,
        "agents": AgentUserProfile.objects.all().order_by("username"),
        "categories": Category.objects.all().order_by("name"),
        "purposes": Purpose.objects.all().order_by("name"),
        "amenities": Amenities.objects.all().order_by("name"),
        "total_count": total_count,
        "active_count": active_count,
        "expired_count": expired_count,
        "featured_properties": AgentProperty.objects.filter(
            is_featured=True,
            deleted=False
        ).count(),

        "paid_properties": AgentProperty.objects.filter(
            paid=True,
            deleted=False
        ).count(),

        "search": search,
    }

    return render(
        request,
        "agent_property/agent_property_dashboard.html",
        context,
    )

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def agent_property_detail(request, id):

    property_obj = get_object_or_404(
        AgentProperty.objects.select_related(
            "agent", "category", "subcategory", "purpose", "subscription"
        ).prefetch_related(
            "amenities", "images", "field_values__field", "selling_points", "landmarks"
        ),
        id=id,
    )

    context = {
        "property": property_obj,
        "images": property_obj.images.all(),
        "amenities": property_obj.amenities.all(),
        "dynamic_fields": property_obj.field_values.all(),
        "selling_points": property_obj.selling_points.all(),
        "landmarks": property_obj.landmarks.all(),
    }

    return render(request, "agent_property/agent_property_detail.html", context)


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def delete_agent_property(request, id):

    property_obj = get_object_or_404(AgentProperty, id=id)

    property_obj.soft_delete()

    messages.success(request, "Property deleted successfully.")

    return redirect("agent_property/agent_property_dashboard")

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
@transaction.atomic
def add_agent_property(request):

    for key in request.POST:
        print(key, "=", request.POST.getlist(key))

    print("FILES =", request.FILES)

    
    form = AgentPropertyForm(
        request.POST,
        request.FILES
    )

    if not form.is_valid():

        messages.error(
            request,
            "Please correct the property details."
        )

        return redirect("agent_property_dashboard")

    try:


        agent_id = request.POST.get("agent")

        agent = None

        if agent_id:

            try:

                agent = AgentUserProfile.objects.get(
                    id=agent_id
                )

            except AgentUserProfile.DoesNotExist:

                messages.error(
                    request,
                    "Selected agent was not found."
                )

                return redirect(
                    "agent_property_dashboard"
                )


        property_obj = form.save(
            commit=False
        )

        property_obj.agent = agent

        if not agent:
            messages.error(
                request,
                "Please select a valid agent. Property was not added."
            )

            return redirect("agent_property_dashboard")

        property_obj.subscription = None

        property_obj.paid = (
            request.POST.get("paid") == "on"
        )

        property_obj.is_featured = (
            request.POST.get("is_featured") == "on"
        )

        property_obj.notes = request.POST.get(
            "notes",
            ""
        ).strip()

        property_obj.added_by = request.POST.get(
            "added_by",
            ""
        ).strip()

        property_obj.market_staff = request.POST.get(
            "market_staff",
            ""
        ).strip()

        duration_days = request.POST.get("duration_days")

        if duration_days:
            property_obj.duration_days = int(duration_days)

        # ================= VALIDATE VIDEOS =================

        videos = request.FILES.getlist("videos")

        MAX_VIDEO_SIZE = 100 * 1024 * 1024  # 100 MB

        allowed_video_types = [
            "video/mp4",
            "video/webm",
            "video/quicktime",
        ]

        for video in videos:

            if video.content_type not in allowed_video_types:

                messages.error(
                    request,
                    "Only MP4, WEBM and MOV videos are allowed."
                )

                return redirect("agent_property_dashboard")

            if video.size > MAX_VIDEO_SIZE:

                messages.error(
                    request,
                    f"Video '{video.name}' exceeds the 100 MB limit."
                )

                return redirect("agent_property_dashboard")

        compressed_videos = []

        for video in videos:

            video.seek(0)

            compressed_video = compress_video(video)

            compressed_video.seek(0)
            video_data = compressed_video.read()

            if not video_data:
                raise ValueError(
                    f"Video '{video.name}' compression failed."
                )

            compressed_videos.append({
                "name": compressed_video.name,
                "content": video_data,
                "content_type": compressed_video.content_type,
            })

        property_obj.full_clean()

        property_obj.save()

        amenity_ids = request.POST.getlist(
            "amenities"
        )

        if amenity_ids:

            property_obj.amenities.set(
                Amenities.objects.filter(
                    id__in=amenity_ids
                )
            )

        images = request.FILES.getlist(
            "images"
        )

        compressed_images = []

        try:
            for image in images:
                compressed = compress_image(image)

                # Verify the compressed file size.
                if compressed.size > 120 * 1024:
                    raise ValueError(
                        f"Image '{image.name}' exceeds the "
                        "120 KB limit after compression."
                    )

                compressed_images.append(compressed)

        except ValueError as e:
            messages.error(request, str(e))
            return redirect("agent_property_dashboard")

        for image in compressed_images:
            image.seek(0)

        # for image in images:

            AgentPropertyImage.objects.create(
                property=property_obj,
                image=image
            )

        for video in compressed_videos:

            video_file = SimpleUploadedFile(
                name=video["name"],
                content=video["content"],
                content_type=video["content_type"]
            )

            video_obj = AgentPropertyVideo.objects.create(
                property=property_obj,
                video=video_file
            )

        if property_obj.subcategory:

            fields = SubcategoryField.objects.filter(
                subcategory=property_obj.subcategory
            )

            for field in fields:

                field_name = f"field_{field.id}"

                if field.field_type == "multi_select":

                    raw = request.POST.get(
                        field_name
                    )

                    if not raw:
                        continue

                    try:

                        values = json.loads(raw)

                    except (TypeError, ValueError):

                        values = []

                    if values:

                        AgentPropertyFieldValue.objects.create(
                            property=property_obj,
                            field=field,
                            value=json.dumps(values)
                        )

                elif field.field_type == "boolean":

                    value = (
                        "1"
                        if request.POST.get(
                            field_name
                        ) == "on"
                        else "0"
                    )

                    AgentPropertyFieldValue.objects.create(
                        property=property_obj,
                        field=field,
                        value=value
                    )

                else:

                    value = request.POST.get(
                        field_name
                    )

                    if value is None:
                        continue

                    value = value.strip()

                    if not value:
                        continue

                    AgentPropertyFieldValue.objects.create(
                        property=property_obj,
                        field=field,
                        value=value
                    )

        selling_points = request.POST.getlist(
            "selling_points"
        )

        for point in selling_points:

            point = point.strip()

            if not point:
                continue

            AgentPropertySellingPoint.objects.create(
                property=property_obj,
                point=point
            )

        names = request.POST.getlist(
            "landmark_name"
        )

        distances = request.POST.getlist(
            "landmark_distance"
        )

        for index, name in enumerate(names):

            name = name.strip()

            if not name:
                continue

            distance = ""

            if index < len(distances):
                distance = distances[index].strip()

            AgentPropertyLandmark.objects.create(
                property=property_obj,
                name=name,
                distance=distance
            )

        messages.success(
            request,
            "Agent property added successfully."
        )

        return redirect(
            "agent_property_dashboard"
        )

    except Exception as e:

        traceback.print_exc()

        messages.error(
            request,
            f"Unable to add property: {str(e)}"
        )

        return redirect(
            "agent_property_dashboard"
        )



@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_http_methods(["GET"])
def get_agent_property(request, id):

    property = get_object_or_404(AgentProperty, id=id)
    images = []
    for image in property.images.all():
        try:
            url = image.image.url
        except:
            url = str(image.image)
        images.append({"id": str(image.id), "url": url})

    # ================= GET PROPERTY VIDEOS =================

    videos = []

    video_objects = AgentPropertyVideo.objects.filter(
        property_id=property.id
    ).order_by("created_at")

    for video in video_objects:

        if not video.video:
            continue

        try:
            video_url = video.video.url

            videos.append({
                "id": str(video.id),
                "url": video_url
            })

        except Exception as e:
            print(f"Video URL Error: {e}")

    amenities = []
    for amenity in property.amenities.all():
        amenities.append({"id": str(amenity.id), "name": amenity.name})
   
    dynamic_fields = {}
    for item in property.field_values.all():
        dynamic_fields[f"field_{item.field.id}"] = item.value

    selling_points = []
    for point in property.selling_points.all():
        selling_points.append(point.point)
    
    landmarks = []
    for landmark in property.landmarks.all():
        landmarks.append({"name": landmark.name, "distance": landmark.distance or ""})
    return JsonResponse(
        {
            "id": str(property.id),
            "category": property.category.id if property.category else "",
            "subcategory": property.subcategory.id if property.subcategory else "",
            "purpose": property.purpose.id if property.purpose else "",
            "label": property.label or "",
            "land_area": property.land_area or "",
            "sq_ft": property.sq_ft or "",
            "duration_days": (
                property.duration_days if property.duration_days is not None else 30
            ),
            "price": property.price or "",
            "perprice": property.perprice or "",
            "deposit": property.deposit or "",
            "description": property.description or "",
            "owner": property.owner or "",
            "phone": property.phone or "",
            "whatsapp": property.whatsapp or "",
            "city": property.city or "",
            "district": property.district or "",
            "state": property.state or "",
            "taluk": property.taluk or "",
            "village": property.village or "",
            "pincode": property.pincode or "",
            "location": property.location or "",
            "notes": property.notes or "",
            "added_by": property.added_by or "",
            "market_staff": property.market_staff or "",
            "paid": property.paid,
            "is_featured": property.is_featured,
            "agent": str(property.agent.id) if property.agent else "",
            # FIXED DYNAMIC VALUES
            "dynamic_fields": dynamic_fields,
            "amenities": amenities,
            "selling_points": selling_points,
            "landmarks": landmarks,
            "images": images,
            "videos": videos,
        }
    )


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def edit_agent_property(request, id):
    property = get_object_or_404(AgentProperty, id=id)

    try:

        with transaction.atomic():

            property.category_id = request.POST.get("category") or None

            # ================= VALIDATE VIDEOS =================
            videos = request.FILES.getlist("videos")

            MAX_VIDEO_SIZE = 100 * 1024 * 1024  # 100 MB

            allowed_video_types = [
                "video/mp4",
                "video/webm",
                "video/quicktime",
            ]

            for video in videos:

                if video.content_type not in allowed_video_types:
                    raise ValueError(
                        f"Invalid video format: {video.name}. "
                        "Only MP4, WEBM and MOV videos are allowed."
                    )

                if video.size > MAX_VIDEO_SIZE:
                    raise ValueError(
                        f"Video '{video.name}' exceeds the 100 MB limit."
                    )

            property.subcategory_id = request.POST.get("subcategory") or None

            property.purpose_id = request.POST.get("purpose") or None
            property.label = request.POST.get("label", "")

            land_area = request.POST.get("land_area")

            if land_area is not None and land_area.strip() != "":
                property.land_area = land_area.strip()


            sq_ft = request.POST.get("sq_ft")

            if sq_ft is not None and sq_ft.strip() != "":
                property.sq_ft = sq_ft.strip()

            duration_raw = request.POST.get("duration_days")

            if duration_raw is None or duration_raw.strip() == "":
                duration_days = 30

            else:

                try:
                    duration_days = int(duration_raw.strip())

                except (TypeError, ValueError):

                    messages.error(
                        request,
                        "Duration days must be a valid number."
                    )

                    return redirect("agent_property_dashboard")

            # Prevent negative duration

            if duration_days < 0:

                messages.error(
                    request,
                    "Duration days cannot be negative."
                )

                return redirect("agent_property_dashboard")

            property.duration_days = duration_days

            price = request.POST.get("price")

            if price is not None and price.strip() != "":
                property.price = price.strip()

            perprice = request.POST.get("perprice")

            if perprice is not None and perprice.strip() != "":
                property.perprice = perprice.strip()

            deposit = request.POST.get("deposit")

            if deposit is not None and deposit.strip() != "":
                property.deposit = deposit.strip()

            property.description = request.POST.get("description")

            property.owner = request.POST.get("owner")

            property.phone = request.POST.get("phone")

            property.whatsapp = request.POST.get("whatsapp")

            property.city = request.POST.get("city")

            property.district = request.POST.get("district")

            property.state = request.POST.get("state")

            property.taluk = request.POST.get("taluk")

            property.village = request.POST.get("village")

            pincode = request.POST.get("pincode")

            if pincode is not None and pincode.strip() != "":
                property.pincode = pincode.strip()

            property.location = request.POST.get("location")

            property.notes = request.POST.get("notes", "")

            property.added_by = (
                request.POST.get(
                    "added_by",
                    ""
                ).strip()
                or None
            )

            property.market_staff = (
                request.POST.get(
                    "market_staff",
                    ""
                ).strip()
                or None
            )

            property.is_featured = "is_featured" in request.POST

            property.paid = "paid" in request.POST

            property.agent_id = request.POST.get("agent") or None

            property.save()

            property.field_values.all().delete()

            for key, value in request.POST.items():

                if not key.startswith("field_"):
                    continue

                if value is None or value.strip() == "":
                    continue

                field_id = key.replace("field_", "")

                try:

                    field = SubcategoryField.objects.get(
                        id=field_id
                    )

                    AgentPropertyFieldValue.objects.create(
                        property=property,
                        field=field,
                        value=value.strip()
                    )

                except SubcategoryField.DoesNotExist:

                    continue

            property.amenities.clear()

            amenities = request.POST.getlist("amenities")

            if amenities:
                property.amenities.add(*amenities)

            property.selling_points.all().delete()

            selling_points = request.POST.getlist(
                "selling_points"
            )

            for point in selling_points:

                point = point.strip()

                if not point:
                    continue

                AgentPropertySellingPoint.objects.create(
                    property=property,
                    point=point
                )

            property.landmarks.all().delete()

            names = request.POST.getlist(
                "landmark_name"
            )

            distances = request.POST.getlist(
                "landmark_distance"
            )

            for index, name in enumerate(names):

                name = name.strip()

                if not name:
                    continue

                distance = ""

                if index < len(distances):

                    distance = distances[index].strip()

                AgentPropertyLandmark.objects.create(
                    property=property,
                    name=name,
                    distance=distance
                )

            existing = request.POST.getlist(
                "old_images"
            )

            for image in property.images.all():

                if str(image.id) not in existing:
                    image.delete()

            images = request.FILES.getlist("images")
            compressed_images = []

            for image in images:
                compressed = compress_image(image)

                if compressed.size > 120 * 1024:
                    raise ValueError(
                        f"Image '{image.name}' exceeds "
                        "the 120 KB limit after compression."
                    )

                compressed_images.append(compressed)

            for image in compressed_images:
                image.seek(0)

                AgentPropertyImage.objects.create(
                    property=property,
                    image=image
                )

            deleted_videos = request.POST.get(
                "deleted_videos", ""
            )

            if deleted_videos:

                deleted_video_ids = [
                    video_id.strip()
                    for video_id in deleted_videos.split(",")
                    if video_id.strip()
                ]

                video_objects = AgentPropertyVideo.objects.filter(
                    property=property,
                    id__in=deleted_video_ids
                )

                for video_obj in video_objects:

                    if video_obj.video:

                        public_id = video_obj.video.public_id

                        # Delete Cloudinary asset only after DB commit
                        transaction.on_commit(
                            lambda public_id=public_id: cloudinary.uploader.destroy(
                                public_id,
                                resource_type="video"
                            ),
                            robust=True
                        )

                    video_obj.delete()

            # ================= UPLOAD NEW VIDEOS =================

            for video in videos:

                video.seek(0)

                compressed_video = compress_video(video)

                compressed_video.seek(0)

                video_data = compressed_video.read()

                if not video_data:
                    raise ValueError(
                        f"Video '{video.name}' compression failed."
                    )

                # Create a fresh file object for Cloudinary
                video_file = SimpleUploadedFile(
                    name=compressed_video.name,
                    content=video_data,
                    content_type=compressed_video.content_type
                )

                # Save compressed video
                video_obj = AgentPropertyVideo.objects.create(
                    property=property,
                    video=video_file
                )
        messages.success(
            request,
            (
                f"Property updated successfully. "
                f"Duration: {duration_days} days."
            ),
        )

    except Exception as error:

        messages.error(
            request,
            f"Unable to update property: {error}"
        )

    return redirect("agent_property_dashboard")




@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_http_methods(["GET", "POST", "DELETE"])
def expired_property_edit_delete(request, id):
    property_obj = get_object_or_404(ExpiredProperty, id=id)
    
    if request.method == "GET":

        images = []

        for img in property_obj.images.all():

            images.append({"id": img.id, "image": img.image.url})

        # ================= EXISTING VIDEOS =================

        videos = []

        video_objects = PropertyVideo.objects.filter(
            expired_property_id=property_obj.id
        ).exclude(
            video=""
        )

        for video_obj in video_objects:

            try:
                videos.append({
                    "id": video_obj.id,
                    "url": video_obj.video.url
                })

            except Exception as e:
                print(f"Expired Property Video Error: {e}")

        amenities = list(property_obj.amenities.values_list("id", flat=True))

        from collections import defaultdict

        dynamic_fields = []

        features = defaultdict(list)

        for feature in property_obj.property_features.select_related("field"):

            features[feature.field_id].append(feature)

        if property_obj.subcategory:

            fields = (
                SubcategoryField.objects.filter(subcategory=property_obj.subcategory)
                .prefetch_related("options")
                .order_by("id")
            )

            for field in fields:

                field_features = features.get(field.id, [])

                dynamic_fields.append(
                    {
                        "id": field.id,
                        "field_name": field.field_name,
                        "field_type": field.field_type,
                        "field_ui": field.field_ui,
                        "required": field.required,
                        "icon": field.icon.url if field.icon else "",
                        "value": (
                            ",".join(f.value for f in field_features)
                            if field_features
                            else ""
                        ),
                        "options": [
                            {
                                "id": option.id,
                                "name": option.name,
                                "icon": option.icon.url if option.icon else "",
                            }
                            for option in field.options.all()
                        ],
                    }
                )

        data = {
            "status": True,
            "property": {
                "id": str(property_obj.id),
                "category": property_obj.category_id,
                "subcategory": property_obj.subcategory_id,
                "purpose": property_obj.purpose_id,
                "property_code": property_obj.property_code,
                "label": property_obj.label,
                "land_area": property_obj.land_area,
                "sq_ft": property_obj.sq_ft,
                "description": property_obj.description,
                "perprice": property_obj.perprice,
                "price": property_obj.price,
                "deposit": property_obj.deposit,
                "owner": property_obj.owner,
                "phone": property_obj.phone,
                "whatsapp": property_obj.whatsapp,
                "city": property_obj.city,
                "district": property_obj.district,
                "taluk": property_obj.taluk,
                "village": property_obj.village,
                "state": property_obj.state,
                "pincode": property_obj.pincode,
                "location": property_obj.location,
                "message": property_obj.message,
                "note": property_obj.note,
                "paid": property_obj.paid,
                "added_by": property_obj.added_by,
                "market_staff": property_obj.market_staff,
                "duration_days": property_obj.duration_days,
                "expiry_date": (
                    property_obj.expiry_date.isoformat()
                    if property_obj.expiry_date
                    else None
                ),
                "is_featured": property_obj.is_featured,
                "selling_points": property_obj.selling_points or [],
                "land_mark": property_obj.land_mark or [],
                "amenities": amenities,
                "images": images,
                "videos": videos,
                "dynamic_fields": dynamic_fields,
                "user": (property_obj.user.id if property_obj.user else None),
                "package": (property_obj.package.id if property_obj.package else None),
                "subscription": (
                    property_obj.subscription.id if property_obj.subscription else None
                ),
            },
        }

        return JsonResponse(data)

    elif request.method == "POST":


        # ================= VALIDATE NEW VIDEOS =================

        uploaded_videos = request.FILES.getlist("videos")

        allowed_types = [
            "video/mp4",
            "video/webm",
            "video/quicktime",
        ]

        MAX_VIDEO_SIZE = 100 * 1024 * 1024

        for video in uploaded_videos:

            if video.content_type not in allowed_types:
                return JsonResponse({
                    "status": False,
                    "message": "Only MP4, WEBM and MOV videos are allowed."
                }, status=400)

            if video.size > MAX_VIDEO_SIZE:
                return JsonResponse({
                    "status": False,
                    "message": f"{video.name} exceeds the 100 MB limit."
                }, status=400)

        property_obj.category_id = request.POST.get("category")

        property_obj.subcategory_id = request.POST.get("subcategory") or None

        property_obj.purpose_id = request.POST.get("purpose")

        property_obj.label = request.POST.get("label")

        property_obj.land_area = request.POST.get("land_area") or None

        property_obj.sq_ft = request.POST.get("sq_ft") or None

        property_obj.description = request.POST.get("description")

        property_obj.perprice = request.POST.get("perprice") or None

        property_obj.price = request.POST.get("price") 

        property_obj.deposit = request.POST.get("deposit") or None

        property_obj.owner = request.POST.get("owner")

        property_obj.phone = request.POST.get("phone")

        property_obj.whatsapp = request.POST.get("whatsapp")

        property_obj.city = request.POST.get("city")

        property_obj.district = request.POST.get("district")

        property_obj.taluk = request.POST.get("taluk")

        property_obj.village = request.POST.get("village")

        property_obj.state = request.POST.get("state")

        property_obj.pincode = request.POST.get("pincode")

        property_obj.location = request.POST.get("location")

        property_obj.note = request.POST.get("note")

        property_obj.message = request.POST.get("message")

        property_obj.market_staff = request.POST.get("market_staff")

        property_obj.added_by = request.POST.get("added_by")

        property_obj.paid = request.POST.get("paid")

        property_obj.duration_days = request.POST.get("duration_days") or 0

        property_obj.is_featured = request.POST.get("is_featured") == "on"

        property_obj.save()

        amenity_ids = request.POST.getlist("amenities")

        property_obj.amenities.set(amenity_ids)

        deleted = request.POST.get("deleted_images")

        deleted = request.POST.get("deleted_images", "")

        if deleted:

            ids = [int(i) for i in deleted.split(",") if i.strip()]

            PropertyImage.objects.filter(
                id__in=ids, expired_property=property_obj
            ).delete()

        for image in request.FILES.getlist("images"):

            PropertyImage.objects.create(expired_property=property_obj, image=image)

        
        # ================= DELETE EXISTING VIDEOS =================

        import json

        deleted_videos = request.POST.get("deleted_videos", "[]")

        try:
            video_ids = json.loads(deleted_videos)

            if not isinstance(video_ids, list):
                video_ids = []

        except (json.JSONDecodeError, TypeError):
            video_ids = []

        video_objects = PropertyVideo.objects.filter(
            id__in=video_ids,
            expired_property=property_obj
        )

        for video_obj in video_objects:

            if video_obj.video:

                try:
                    cloudinary.uploader.destroy(
                        video_obj.video.public_id,
                        resource_type="video"
                    )

                except Exception as e:
                    print(f"Cloudinary Video Delete Error: {e}")

            video_obj.delete()

        # ================= UPLOAD NEW VIDEOS =================

        for video in uploaded_videos:

            # PropertyVideo.objects.create(
            #     expired_property=property_obj,
            #     video=video
            # )
            video.seek(0)

            try:

                # Compress uploaded video
                compressed_video = compress_video(video)

                compressed_video.seek(0)

                video_data = compressed_video.read()

                if not video_data:
                    raise ValueError(
                        f"Video '{video.name}' compression failed."
                    )

                # Create a fresh file object for Cloudinary
                video_file = SimpleUploadedFile(
                    name=compressed_video.name,
                    content=video_data,
                    content_type=compressed_video.content_type
                )

                # Save compressed video
                video_obj = PropertyVideo.objects.create(
                    expired_property=property_obj,
                    video=video_file
                )

            except Exception as e:
                raise ValueError(
                    f"Unable to compress or upload video '{video.name}': {str(e)}"
                )



        property_obj.selling_points = [
            point.strip()
            for point in request.POST.getlist("selling_points")
            if point.strip()
        ]

        landmarks = []

        landmark_names = request.POST.getlist("landmark_name")
        landmark_distances = request.POST.getlist("landmark_distance")

        for name, distance in zip(landmark_names, landmark_distances):

            if name.strip() and distance.strip():

                landmarks.append({"name": name.strip(), "distance": distance.strip()})

        property_obj.land_mark = landmarks
      
        subcategory_id = request.POST.get("subcategory")

        if subcategory_id:

            ExpiredPropertyFeature.objects.filter(
                expired_property=property_obj
            ).delete()

            fields = SubcategoryField.objects.filter(
                subcategory_id=subcategory_id
            ).prefetch_related("options")

            for field in fields:

                if field.field_type == "select":

                    value = request.POST.get(f"dynamic_{field.id}")

                    if value:

                        option = FieldOption.objects.filter(
                            field=field, name=value
                        ).first()

                        ExpiredPropertyFeature.objects.create(
                            expired_property=property_obj,
                            field=field,
                            value=value,
                            icon=option.icon if option else None,
                        )

                elif field.field_type == "multi_select":

                    for option in field.options.all():

                        key = f"dynamic_{field.id}_{option.id}"

                        value = request.POST.get(key)

                        if value in [None, ""]:
                            continue

                        ExpiredPropertyFeature.objects.create(
                            expired_property=property_obj,
                            field=field,
                            value=f"{option.name} ({value})",
                            icon=option.icon,
                        )

                elif field.field_type == "boolean":

                    value = request.POST.get(f"dynamic_{field.id}", "No")

                    ExpiredPropertyFeature.objects.create(
                        expired_property=property_obj, field=field, value=value
                    )

                else:

                    value = request.POST.get(f"dynamic_{field.id}")

                    if value in [None, ""]:
                        continue

                    ExpiredPropertyFeature.objects.create(
                        expired_property=property_obj, field=field, value=value
                    )

        property_obj.save()

        create_admin_notification(
            "Expired Property Updated",
            f"Expired Property #{property_obj.id} • {property_obj.label or 'Unnamed Property'} was updated successfully.",
            "info",
        )

        return JsonResponse(
            {"status": True, "message": "Expired Property Updated Successfully."}
        )

    # property_obj.soft_delete()

    
    elif request.method == "DELETE":

        property_obj.deleted = True
        property_obj.save(update_fields=["deleted"])

        return JsonResponse({
            "status": True,
            "message": "Expired Property Deleted Successfully."
        })


    return JsonResponse(
        {"status": True, "message": "Expired Property Deleted Successfully."}
    )

@login_required
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def restore_expired_property(request, id):
    

    try:
        with transaction.atomic():

            expired = get_object_or_404(
                ExpiredProperty.objects.select_for_update()
                .select_related(
                    "category",
                    "subcategory",
                    "purpose",
                    "user",
                    "package",
                    "subscription",
                    "single_property_package",
                )
                .prefetch_related(
                    "amenities",
                    "property_features__field",
                    "images",
                    "videos",
                ),
                id=id,
            )

           
            if (
                expired.property_code
                and Property.objects.filter(
                    property_code=expired.property_code
                ).exists()
            ):
                return JsonResponse(
                    {
                        "status": False,
                        "message": (
                            "A live property with this property code " "already exists."
                        ),
                    },
                    status=400,
                )

            try:
                duration_days = int(
                    request.POST.get("duration_days") or expired.duration_days or 30
                )
            except (TypeError, ValueError):
                duration_days = 30

            if duration_days <= 0:
                duration_days = 30

            restored_at = timezone.now()
            restored_expiry_date = restored_at + timedelta(days=duration_days)

            amenities = list(expired.amenities.all())
            expired_features = list(expired.property_features.all())
            expired_images = list(expired.images.all())

            restored_property = Property.objects.create(
                category=expired.category,
                subcategory=expired.subcategory,
                purpose=expired.purpose,
                property_code=expired.property_code,
                label=expired.label,
                land_area=expired.land_area,
                sq_ft=expired.sq_ft,
                description=expired.description,
                image=expired.image,
                screenshot=expired.screenshot,
                perprice=expired.perprice,
                price=expired.price,
                deposit=expired.deposit,
                user=expired.user,
                owner=expired.owner,
                package=expired.package,
                subscription=expired.subscription,
                single_property_package=(expired.single_property_package),
                single_property_edit_limit=(expired.single_property_edit_limit),
                single_property_edit_used=(expired.single_property_edit_used),
                whatsapp=expired.whatsapp,
                phone=expired.phone,
                location=expired.location,
                city=expired.city,
                pincode=expired.pincode,
                district=expired.district,
                taluk=expired.taluk,
                village=expired.village,
                state=expired.state,
                land_mark=expired.land_mark or [],
                selling_points=expired.selling_points or [],
                paid=expired.paid,
                added_by=expired.added_by,
                market_staff=expired.market_staff,
                message=expired.message,
                note=expired.note,
                is_featured=expired.is_featured,
                # Start a new active listing period.
                created_at=restored_at,
                duration_days=duration_days,
                expiry_date=restored_expiry_date,
            )

            Property.objects.filter(pk=restored_property.pk).update(
                created_at=restored_at,
                duration_days=duration_days,
                expiry_date=restored_expiry_date,
            )

            restored_property.created_at = restored_at
            restored_property.duration_days = duration_days
            restored_property.expiry_date = restored_expiry_date

            restored_property.amenities.set(amenities)

            for expired_feature in expired_features:

                PropertyFeature.objects.create(
                    property=restored_property,
                    field=expired_feature.field,
                    value=expired_feature.value,
                    icon=expired_feature.icon,
                )

            for expired_image in expired_images:

                PropertyImage.objects.create(
                    property=restored_property,
                    image=expired_image.image,
                    created_at=expired_image.created_at,
                )
            PropertyVideo.objects.filter(
                expired_property=expired
            ).update(
                property=restored_property,
                expired_property=None,
            )

            expired.delete()

            return JsonResponse(
                {
                    "status": True,
                    "message": "Property restored successfully.",
                    "property_id": str(restored_property.id),
                    "property_code": restored_property.property_code,
                }
            )

    except ValidationError as error:

        if hasattr(error, "message_dict"):
            errors = error.message_dict
        else:
            errors = error.messages

        return JsonResponse(
            {
                "status": False,
                "message": "Validation failed.",
                "errors": errors,
            },
            status=400,
        )

    except IntegrityError as error:

        return JsonResponse(
            {
                "status": False,
                "message": (
                    "The property could not be restored because "
                    "a duplicate or invalid database value exists."
                ),
                "error": str(error),
            },
            status=400,
        )

    except Exception as error:

        return JsonResponse(
            {
                "status": False,
                "message": "Unable to restore the property.",
                "error": str(error),
            },
            status=500,
        )

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def expired_agent_properties(request):

    properties = (
        ExpiredAgentProperty.objects.filter(
            deleted=False
        ).select_related(
            "agent",
            "category",
            "subcategory",
            "purpose",
            "subscription",
        )
        .prefetch_related(
            "amenities",
            "field_values",
            "images",
            "selling_points",
            "landmarks",
        )
        .order_by("-created_at")
    )

    agents = AgentUserProfile.objects.filter(
        is_agent=True,
        is_active=True,
    ).order_by("username")

    return render(
        request,
        "agent_expired_properties/expired_agent_properties.html",
        {
            "properties": properties,
            "categories": Category.objects.all().order_by("name"),
            "purposes": Purpose.objects.all().order_by("name"),
            "amenities": Amenities.objects.all().order_by("name"),
            "agents": agents,
        },
    )

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def expired_agent_property_detail(request, property_id):

    property_obj = get_object_or_404(
        ExpiredAgentProperty.objects.select_related(
            "agent",
            "category",
            "subcategory",
            "purpose",
        ).prefetch_related(
            "amenities",
            "field_values__field",
            "images",
            "selling_points",
            "landmarks",
        ),
        pk=property_id,
    )

    videos = []

    for video_obj in property_obj.videos.all():

        if not video_obj.video:
            continue

        try:
            videos.append({
                "id": video_obj.id,
                "url": video_obj.video.url,
            })

        except Exception as e:
            print(f"Error loading expired agent property video: {e}")

    data = {
        "id": str(property_obj.id),
        "property_hash_id": property_obj.property_hash_id,
        "agent_id": (str(property_obj.agent_id) if property_obj.agent_id else None),
        "category_id": (property_obj.category_id if property_obj.category_id else None),
        "subcategory_id": (
            property_obj.subcategory_id if property_obj.subcategory_id else None
        ),
        "purpose_id": (property_obj.purpose_id if property_obj.purpose_id else None),
        "label": property_obj.label,
        "land_area": property_obj.land_area,
        "sq_ft": property_obj.sq_ft,
        "description": property_obj.description,
        "perprice": property_obj.perprice,
        "price": property_obj.price,
        "deposit": property_obj.deposit,
        "whatsapp": property_obj.whatsapp,
        "phone": property_obj.phone,
        "location": property_obj.location,
        "city": property_obj.city,
        "pincode": property_obj.pincode,
        "district": property_obj.district,
        "land_mark": property_obj.land_mark,
        "owner": property_obj.owner,
        "taluk": property_obj.taluk,
        "village": property_obj.village,
        "state": property_obj.state,
        "paid": property_obj.paid,
        "secret": property_obj.secret,
        "is_featured": property_obj.is_featured,
        "notes": property_obj.notes,
        "added_by": property_obj.added_by or "",
        "market_staff": property_obj.market_staff or "",
        "duration_days": property_obj.duration_days,
        "image": (property_obj.image.url if property_obj.image else None),
        "videos": videos,
        "screenshot": (
            property_obj.screenshot.url if property_obj.screenshot else None
        ),
        "amenities": [amenity.id for amenity in property_obj.amenities.all()],
        "dynamic_fields": [
            {
                "field_id": item.field_id,
                "value": item.value,
            }
            for item in property_obj.field_values.all()
        ],
        "images": [
            {
                "id": image.id,
                "url": image.image.url if image.image else None,
            }
            for image in property_obj.images.all()
        ],
        "selling_points": [
            {
                "id": item.id,
                "point": item.point,
            }
            for item in property_obj.selling_points.all()
        ],
        "landmarks": [
            {
                "id": item.id,
                "name": item.name,
                "distance": item.distance,
            }
            for item in property_obj.landmarks.all()
        ],
    }

    return JsonResponse(data)


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
@transaction.atomic
def edit_expired_agent_property(request, property_id):

    property_obj = get_object_or_404(
        ExpiredAgentProperty.objects.select_related(
            "agent",
            "category",
            "subcategory",
            "purpose",
            "subscription",
        ),
        pk=property_id,
    )

    secret_value = property_obj.secret

    if request.method != "POST":
        return JsonResponse(
            {"success": False, "message": "POST request required."}, status=405
        )

    content_type = request.content_type or ""

    uploaded_images = []
    uploaded_videos = []

    if "multipart/form-data" in content_type:

        data = {}

        for key in request.POST.keys():

            values = request.POST.getlist(key)

            if len(values) > 1:
                data[key] = values
            else:
                data[key] = request.POST.get(key)

        json_fields = [
            "amenities",
            "dynamic_fields",
            "selling_points",
            "landmarks",
            "deleted_images",
            "deleted_videos",
        ]

        for field_name in json_fields:

            value = request.POST.get(field_name)

            if value in (None, ""):
                continue

            try:
                data[field_name] = json.loads(value)

            except (TypeError, json.JSONDecodeError):

                data[field_name] = []

        uploaded_images = request.FILES.getlist("new_images")
        uploaded_videos = request.FILES.getlist("new_videos")

    else:

        try:
            data = json.loads(request.body.decode("utf-8"))

        except (
            json.JSONDecodeError,
            UnicodeDecodeError,
            TypeError,
        ):

            return JsonResponse(
                {"success": False, "message": "Invalid JSON."}, status=400
            )

    def is_empty(value):

        return value is None or value == ""

    def clean_string(value, current_value=""):

        if is_empty(value):

            return current_value

        return str(value).strip()

    def clean_integer(value, current_value=None):

        if is_empty(value):

            return current_value

        try:

            return int(value)

        except (
            TypeError,
            ValueError,
        ):

            return current_value

    def clean_boolean(value):

        if isinstance(value, bool):
            return value

        if isinstance(value, str):

            return value.strip().lower() in (
                "true",
                "1",
                "yes",
                "on",
            )

        if isinstance(value, int):

            return value == 1

        return bool(value)

    string_fields = [
        "label",
        "land_area",
        "description",
        "perprice",
        "price",
        "deposit",
        "whatsapp",
        "phone",
        "location",
        "city",
        "district",
        "land_mark",
        "owner",
        "taluk",
        "village",
        "state",
        "notes",
        "added_by",
        "market_staff",
    ]

    for field_name in string_fields:

        if field_name in data:

            current_value = getattr(property_obj, field_name, "")

            setattr(
                property_obj, field_name, clean_string(data[field_name], current_value)
            )

    if "sq_ft" in data:

        value = data.get("sq_ft")

        if is_empty(value):

            property_obj.sq_ft = None

        else:

            try:

                property_obj.sq_ft = float(value)

            except (
                TypeError,
                ValueError,
            ):

                return JsonResponse(
                    {"success": False, "message": "Invalid square feet value."},
                    status=400,
                )


    if "pincode" in data:

        if not is_empty(data["pincode"]):

            property_obj.pincode = str(data["pincode"]).strip()

    if "paid" in data:

        property_obj.paid = clean_boolean(data["paid"])

    if "is_featured" in data:

        property_obj.is_featured = clean_boolean(data["is_featured"])

    if "duration_days" in data:

        value = data.get("duration_days")

        if not is_empty(value):

            try:

                property_obj.duration_days = max(int(value), 0)

            except (
                TypeError,
                ValueError,
            ):

                return JsonResponse(
                    {"success": False, "message": "Invalid duration."}, status=400
                )

    if "category_id" in data:

        category_id = data.get("category_id")

        if is_empty(category_id):

            return JsonResponse(
                {"success": False, "message": "Category is required."}, status=400
            )

        property_obj.category_id = category_id

    if "subcategory_id" in data:

        subcategory_id = data.get("subcategory_id")

        if is_empty(subcategory_id):

            property_obj.subcategory_id = None

        else:

            property_obj.subcategory_id = subcategory_id

    if "purpose_id" in data:

        purpose_id = data.get("purpose_id")

        if is_empty(purpose_id):

            return JsonResponse(
                {"success": False, "message": "Purpose is required."}, status=400
            )

        property_obj.purpose_id = purpose_id

    if "agent_id" in data:

        agent_id = data.get("agent_id")

        if agent_id is None or str(agent_id).strip() == "":

            return JsonResponse(
                {"success": False, "message": "Agent is required."}, status=400
            )

        try:

            agent = AgentUserProfile.objects.get(pk=agent_id)

        except AgentUserProfile.DoesNotExist:

            return JsonResponse(
                {"success": False, "message": "Selected agent does not exist."},
                status=400,
            )

        property_obj.agent = agent

    property_obj.secret = secret_value

    property_obj.save()

    if "amenities" in data:

        amenities = data.get("amenities")

        if amenities is None:
            amenities = []

        if not isinstance(amenities, list):

            amenities = [amenities]

        valid_amenity_ids = []

        for amenity_id in amenities:

            if amenity_id in (
                None,
                "",
            ):
                continue

            try:

                valid_amenity_ids.append(int(amenity_id))

            except (
                TypeError,
                ValueError,
            ):

                continue

        property_obj.amenities.set(valid_amenity_ids)

    if "dynamic_fields" in data:

        dynamic_fields = data.get("dynamic_fields")

        if dynamic_fields is None:
            dynamic_fields = []

        if isinstance(dynamic_fields, dict):

            converted = []

            for key, value in dynamic_fields.items():

                if not str(key).startswith("field_"):
                    continue

                try:

                    field_id = int(str(key).replace("field_", "", 1))

                except (
                    TypeError,
                    ValueError,
                ):

                    continue

                converted.append(
                    {
                        "field_id": field_id,
                        "value": value,
                    }
                )

            dynamic_fields = converted

        if not isinstance(dynamic_fields, list):

            dynamic_fields = []

        property_obj.field_values.all().delete()

        for item in dynamic_fields:

            if not isinstance(item, dict):
                continue

            field_id = item.get("field_id") or item.get("fieldId") or item.get("id")

            value = item.get("value")

            if not field_id:
                continue

            if value in (
                None,
                "",
            ):
                continue

            if isinstance(value, (list, dict)):

                value = json.dumps(value, ensure_ascii=False)

            value = str(value)

            if len(value) > 255:

                value = value[:255]

            ExpiredAgentPropertyFieldValue.objects.create(
                property=property_obj,
                field_id=field_id,
                value=value,
            )

    if "selling_points" in data:

        selling_points = data.get("selling_points")

        if selling_points is None:
            selling_points = []

        property_obj.selling_points.all().delete()

        if isinstance(selling_points, list):

            for point in selling_points:

                if isinstance(point, dict):

                    point = (
                        point.get("point")
                        or point.get("name")
                        or point.get("value")
                        or ""
                    )

                if point is None:
                    continue

                point = str(point).strip()

                if not point:
                    continue

                ExpiredAgentPropertySellingPoint.objects.create(
                    property=property_obj, point=point
                )

    if "landmarks" in data:

        landmarks = data.get("landmarks")

        if landmarks is None:
            landmarks = []

        property_obj.landmarks.all().delete()

        if isinstance(landmarks, list):

            for landmark in landmarks:

                if not isinstance(landmark, dict):
                    continue

                name = landmark.get("name")

                if name is None:
                    continue

                name = str(name).strip()

                if not name:
                    continue

                distance = landmark.get("distance")

                if distance in (
                    "",
                    None,
                ):

                    distance = None

                else:

                    distance = str(distance).strip()

                ExpiredAgentPropertyLandmark.objects.create(
                    property=property_obj,
                    name=name,
                    distance=distance,
                )

    deleted_images = data.get("deleted_images", [])

    if deleted_images is None:
        deleted_images = []

    if not isinstance(deleted_images, list):

        deleted_images = [deleted_images]

    for image_id in deleted_images:

        if image_id in (
            None,
            "",
        ):
            continue

        image_obj = ExpiredAgentPropertyImage.objects.filter(
            pk=image_id, property=property_obj
        ).first()

        if not image_obj:
            continue

        try:

            if image_obj.image:

                image_obj.image.delete(save=False)

        except Exception:
            pass

        image_obj.delete()


    for uploaded_image in uploaded_images:

        if not uploaded_image:
            continue

        ExpiredAgentPropertyImage.objects.create(
            property=property_obj, image=uploaded_image
        )

    
    # ========================================================
    # DELETE EXISTING VIDEOS
    # ========================================================

    deleted_videos = data.get("deleted_videos", [])

    if deleted_videos is None:
        deleted_videos = []

    if not isinstance(deleted_videos, list):
        deleted_videos = [deleted_videos]

    for video_id in deleted_videos:

        if video_id in (None, ""):
            continue

        video_obj = AgentPropertyVideo.objects.filter(
            pk=video_id,
            expired_property=property_obj
        ).first()

        if not video_obj:
            continue

        try:
            if video_obj.video and video_obj.video.public_id:

                cloudinary.uploader.destroy(
                    video_obj.video.public_id,
                    resource_type="video",
                    invalidate=True
                )

        except Exception as e:
            print(f"Error deleting expired agent property video: {e}")

        video_obj.delete()

    # ========================================================
    # UPLOAD NEW VIDEOS
    # ========================================================

    for uploaded_video in uploaded_videos:

        if not uploaded_video:
            continue

        if not uploaded_video.content_type.startswith("video/"):

            return JsonResponse(
                {
                    "success": False,
                    "message": "Please upload valid video files."
                },
                status=400
            )

        # AgentPropertyVideo.objects.create(
        #     expired_property=property_obj,
        #     video=uploaded_video
        # )
        try:

            # Compress uploaded video
            compressed_video = compress_video(uploaded_video)

            if not compressed_video:
                raise ValueError("Video compression failed.")

            # Read compressed video content
            compressed_video.seek(0)
            video_data = compressed_video.read()

            if not video_data:
                raise ValueError("Compressed video is empty.")

            # Reconstruct uploaded file
            video_file = SimpleUploadedFile(
                name=compressed_video.name,
                content=video_data,
                content_type=compressed_video.content_type or "video/mp4"
            )

            # Save compressed video
            AgentPropertyVideo.objects.create(
                expired_property=property_obj,
                video=video_file
            )

        except Exception as e:

            print(
                f"Expired agent property video compression error: {e}"
            )

            return JsonResponse(
                {
                    "success": False,
                    "message": f"Video compression failed: {str(e)}"
                },
                status=400
            )


    return JsonResponse(
        {
            "success": True,
            "message": "Expired property updated successfully.",
            "property_id": str(property_obj.pk),
            "agent_id": str(property_obj.agent_id) if property_obj.agent_id else None,
            "new_images": len(uploaded_images),
            "deleted_images": len(deleted_images),
            "new_videos": len(uploaded_videos),
            "deleted_videos": len(deleted_videos),
        }
    )

@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
@transaction.atomic
def restore_expired_agent_property(request, property_id):

    if request.method != "POST":

        return JsonResponse(
            {"success": False, "message": "POST request required."}, status=405
        )

    expired = get_object_or_404(
        ExpiredAgentProperty.objects.select_related(
            "agent",
            "category",
            "subcategory",
            "purpose",
            "subscription",
        ).prefetch_related(
            "amenities",
            "field_values",
            "images",
            "videos",
            "selling_points",
            "landmarks",
        ),
        pk=property_id,
    )

    if AgentProperty.objects.filter(pk=expired.pk).exists():

        return JsonResponse(
            {
                "success": False,
                "message": ("This property already exists " "in active properties."),
            },
            status=400,
        )

    active_property = AgentProperty.objects.create(
        id=expired.id,
        agent=expired.agent,
        property_hash_id=expired.property_hash_id,
        category=expired.category,
        subcategory=expired.subcategory,
        purpose=expired.purpose,
        label=expired.label,
        land_area=expired.land_area,
        sq_ft=expired.sq_ft,
        description=expired.description,
        image=expired.image,
        screenshot=expired.screenshot,
        perprice=expired.perprice,
        price=expired.price,
        deposit=expired.deposit,
        whatsapp=expired.whatsapp,
        phone=expired.phone,
        location=expired.location,
        city=expired.city,
        pincode=expired.pincode,
        district=expired.district,
        land_mark=expired.land_mark,
        owner=expired.owner,
        taluk=expired.taluk,
        village=expired.village,
        state=expired.state,
        paid=expired.paid,
        secret=expired.secret,
        is_featured=expired.is_featured,
        notes=expired.notes,
        added_by=expired.added_by,
        market_staff=expired.market_staff,
        subscription=expired.subscription,
        duration_days=30,
    )

    active_property.amenities.set(expired.amenities.all())

    for item in expired.field_values.all():

        AgentPropertyFieldValue.objects.create(
            property=active_property, field=item.field, value=item.value
        )

    for item in expired.images.all():

        AgentPropertyImage.objects.create(property=active_property, image=item.image)

    for item in expired.selling_points.all():

        AgentPropertySellingPoint.objects.create(
            property=active_property, point=item.point
        )

    for item in expired.landmarks.all():

        AgentPropertyLandmark.objects.create(
            property=active_property, name=item.name, distance=item.distance
        )
    # ========================================================
    # RESTORE PROPERTY VIDEOS
    # ========================================================

    AgentPropertyVideo.objects.filter(
        expired_property=expired
    ).update(
        property=active_property,
        expired_property=None
    )
    expired.delete()

    return JsonResponse(
        {
            "success": True,
            "message": ("Property restored successfully."),
            "property_id": str(active_property.id),
        }
    )


@transaction.atomic
def delete_expired_agent_property(request, property_id):

    if request.method != "POST":

        return JsonResponse(
            {"success": False, "message": "POST request required."}, status=405
        )

    property_obj = get_object_or_404(ExpiredAgentProperty, pk=property_id)

    property_obj.soft_delete()

    return JsonResponse(
        {"success": True, "message": "Expired property deleted successfully."}
    )


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def agent_contact_messages(request):
    contact_messages = AgentContactMessage.objects.select_related(
        "agent"
    ).order_by("-created_at")

    return render(
        request,
        "content/agent_contact_messages.html",
        {
            "contact_messages": contact_messages,
        }
    )


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
@require_POST
def update_agent_contact_message_status(request, message_id):

    contact_message = get_object_or_404(
        AgentContactMessage,
        id=message_id
    )

    status = request.POST.get("status")

    if status not in ["pending", "replied"]:
        messages.error(
            request,
            "Invalid status."
        )
        return redirect("agent_contact_messages")

    contact_message.status = status

    if status == "replied":
        contact_message.replied_at = timezone.now()
    else:
        contact_message.replied_at = None

    contact_message.save(
        update_fields=[
            "status",
            "replied_at",
            "updated_at",
        ]
    )

    messages.success(
        request,
        f"Message status changed to {status.title()}."
    )

    return redirect("agent_contact_messages")



def get_related_name(obj, relation_name):
    related_obj = getattr(obj, relation_name, None)

    if not related_obj:
        return ""

    for field_name in ("name", "full_name", "username", "email", "agent_code"):
        value = getattr(related_obj, field_name, None)
        if value:
            return str(value)

    return str(related_obj)


def get_property_image(obj):
    image = getattr(obj, "image", None)

    if image:
        try:
            return image.url
        except (ValueError, AttributeError):
            pass

    return ""


def get_property_source(obj, property_type):
   
    added_by = str(getattr(obj, "added_by", "") or "").strip().lower()
    is_user = property_type in ("user", "expired_user")

    if is_user:
        if getattr(obj, "subscription_id", None):
            return "User Subscription"

        if getattr(obj, "single_property_package_id", None):
            return "Single Property Package"

        if "master" in added_by or "admin" in added_by:
            return "Master Admin Added"

        if not getattr(obj, "user_id", None):
            return "Master Admin Added"

        return "No Subscription Recorded"

    if getattr(obj, "subscription_id", None):
        return "Agent Subscription"

    if "master" in added_by or "admin" in added_by:
        return "Master Admin Added"

    if not getattr(obj, "agent_id", None):
        return "Master Admin Added"

    return "No Subscription Recorded"

def get_property_row(obj, property_type):

    is_user = property_type in ("user", "expired_user")
    is_expired = property_type in ("expired_user", "expired_agent")

    if is_user:
        owner_name = (
            get_related_name(obj, "user")
            or getattr(obj, "owner", "")
            or "N/A"
        )

        subscription_name = (
            get_related_name(obj, "subscription")
            or get_related_name(obj, "single_property_package")
            or get_related_name(obj, "package")
            or "N/A"
        )
    else:
        owner_name = (
            get_related_name(obj, "agent")
            or getattr(obj, "owner", "")
            or "N/A"
        )

        subscription_name = (
            get_related_name(obj, "subscription")
            or "N/A"
        )
    main_image = get_property_image(obj)
    images = []
    images_manager = getattr(obj, "images", None)

    if images_manager is not None:
        for image_obj in images_manager.all():
            try:
                image_url = image_obj.image.url
            except (ValueError, AttributeError):
                image_url = ""

            if image_url and image_url not in images:
                images.append(image_url)

    display_image = main_image or (images[0] if images else "")

    kind_labels = {
        "user": "User Property",
        "agent": "Agent Property",
        "expired_user": "Expired User Property",
        "expired_agent": "Expired Agent Property",
    }

    return {
        "id": str(obj.pk),
        "kind": property_type,
        "kind_label": kind_labels.get(
            property_type, "Property"
        ),
        "property_code": (
            getattr(obj, "property_code", None)
            or str(obj.pk)
        ),
        "label": getattr(obj, "label", "") or "Untitled Property",
        "image": display_image,
        "images": images,
        "price": getattr(obj, "price", "") or "N/A",
        "city": getattr(obj, "city", "") or "N/A",
        "district": getattr(obj, "district", "") or "N/A",
        "state": getattr(obj, "state", "") or "N/A",
        "owner_name": str(owner_name),
        "source": get_property_source(obj, property_type),
        "subscription_name": subscription_name,
        "added_by": getattr(obj, "added_by", "") or "N/A",
        "created_at": getattr(obj, "created_at", None),
        "updated_at": getattr(obj, "updated_at", None),
        "object": obj,
    }


def get_deleted_property_rows(request):

    user_qs = Property.objects.filter(
        deleted=True
    ).select_related(
        "user", "category", "subcategory", "purpose",
        "package", "subscription", "single_property_package"
    ).prefetch_related("amenities")

    agent_qs = AgentProperty.objects.filter(
        deleted=True
    ).select_related(
        "agent", "category", "subcategory", "purpose", "subscription"
    ).prefetch_related("amenities")

    expired_user_qs = ExpiredProperty.objects.filter(
        deleted=True
    ).select_related(
        "user", "category", "subcategory", "purpose",
        "package", "subscription", "single_property_package"
    ).prefetch_related("amenities")

    expired_agent_qs = ExpiredAgentProperty.objects.filter(
        deleted=True
    ).select_related(
        "agent", "category", "subcategory", "purpose", "subscription"
    ).prefetch_related("amenities")

    search = request.GET.get("q", "").strip()
    property_kind = request.GET.get(
        "kind", "all"
    ).strip().lower()
    source_filter = request.GET.get("source", "").strip()

    if search:
        user_search = (
            Q(label__icontains=search)
            | Q(property_code__icontains=search)
            | Q(city__icontains=search)
            | Q(district__icontains=search)
            | Q(state__icontains=search)
            | Q(owner__icontains=search)
            | Q(added_by__icontains=search)
            | Q(user__username__icontains=search)
            | Q(user__email__icontains=search)
        )

        agent_search = (
            Q(label__icontains=search)
            | Q(property_code__icontains=search)
            | Q(city__icontains=search)
            | Q(district__icontains=search)
            | Q(state__icontains=search)
            | Q(owner__icontains=search)
            | Q(added_by__icontains=search)
            | Q(agent__agent_code__icontains=search)
        )

        user_qs = user_qs.filter(user_search)
        expired_user_qs = expired_user_qs.filter(user_search)

        agent_qs = agent_qs.filter(agent_search)
        expired_agent_qs = expired_agent_qs.filter(agent_search)

    rows = []

    if property_kind in ("all", "user"):
        rows.extend(
            get_property_row(obj, "user")
            for obj in user_qs
        )

    if property_kind in ("all", "agent"):
        rows.extend(
            get_property_row(obj, "agent")
            for obj in agent_qs
        )

    if property_kind in ("all", "expired_user"):
        rows.extend(
            get_property_row(obj, "expired_user")
            for obj in expired_user_qs
        )

    if property_kind in ("all", "expired_agent"):
        rows.extend(
            get_property_row(obj, "expired_agent")
            for obj in expired_agent_qs
        )

    if source_filter:
        rows = [
            row for row in rows
            if row["source"] == source_filter
        ]

    rows.sort(
        key=lambda row: (
            row["updated_at"]
            or row["created_at"]
            or timezone.make_aware(datetime.min)
        ),
        reverse=True
    )

    return rows



@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def master_deleted_properties(request):
    rows = get_deleted_property_rows(request)

    user_count = sum(1 for row in rows if row["kind"] in ("user", "expired_user"))
    agent_count = sum(1 for row in rows if row["kind"] in ("agent", "expired_agent"))
    expired_user_count = sum(
        1 for row in rows
        if row["kind"] == "expired_user"
    )

    expired_agent_count = sum(
        1 for row in rows
        if row["kind"] == "expired_agent"
    )
    subscription_count = sum(
        1 for row in rows
        if row["source"] in ("User Subscription", "Agent Subscription")
    )
    master_added_count = sum(
        1 for row in rows if row["source"] == "Master Admin Added"
    )

    paginator = Paginator(rows, 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "rows": page_obj.object_list,
        "total_count": len(rows),
        "user_count": user_count,
        "agent_count": agent_count,
        "expired_user_count": expired_user_count,
        "expired_agent_count": expired_agent_count,
        "subscription_count": subscription_count,
        "master_added_count": master_added_count,
        "search_query": request.GET.get("q", ""),
        "selected_kind": request.GET.get("kind", "all"),
        "selected_source": request.GET.get("source", ""),
        "source_options": [
            ("User Subscription", "User Subscription"),
            ("Single Property Package", "Single Property Package"),
            ("Agent Subscription", "Agent Subscription"),
            ("Master Admin Added", "Master Admin Added"),
            ("No Subscription Recorded", "No Subscription Recorded"),
        ],
    }

    return render(
        request,
        "deleted_properties/deleted_property.html",
        context
    )


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def master_deleted_property_detail(request, kind, property_id):
    if kind == "user":
        obj = Property.objects.filter(
            pk=property_id,
            deleted=True
        ).select_related(
            "user", "category", "subcategory", "purpose",
            "package", "subscription", "single_property_package"
        ).prefetch_related(
            "amenities", "property_features__field", "images"
        ).first()

    elif kind == "agent":
        obj = AgentProperty.objects.filter(
            pk=property_id,
            deleted=True
        ).select_related(
            "agent", "category", "subcategory", "purpose", "subscription"
        ).prefetch_related(
            "amenities", "field_values__field", "images",
            "selling_points", "landmarks"
        ).first()

    elif kind == "expired_user":
        obj = ExpiredProperty.objects.filter(
            pk=property_id,
            deleted=True
        ).select_related(
            "user",
            "category",
            "subcategory",
            "purpose",
            "package",
            "subscription",
            "single_property_package"
        ).prefetch_related(
            "amenities",
            "property_features__field",
            "images"
        ).first()

    elif kind == "expired_agent":
      
        obj = ExpiredAgentProperty.objects.filter(
            pk=property_id,
            deleted=True
        ).select_related(
            "agent",
            "category",
            "subcategory",
            "purpose",
            "subscription"
        ).prefetch_related(
            "amenities"
        ).first()

    else:
        raise Http404("Invalid property type.")

    if not obj:
        raise Http404("Deleted property not found.")

    row = get_property_row(obj, kind)

    if kind in ("user", "expired_user"):
        features = [
            {
                "field": feature.field.field_name,
                "value": feature.value,
            }
            for feature in obj.property_features.all()
        ]
        selling_points = getattr(obj, "selling_points", []) or []
        landmarks = getattr(obj, "land_mark", []) or []
    else:
        features = [
            {
                "field": item.field.field_name,
                "value": item.value,
            }
            for item in obj.field_values.all()
        ]
        selling_points = list(obj.selling_points.all())
        landmarks = list(obj.landmarks.all())

    images = []
    for image_obj in obj.images.all():
        try:
            image_url = image_obj.image.url
        except (ValueError, AttributeError):
            image_url = ""

        if image_url:
            images.append(image_url)

    # ========================================================
    # PROPERTY VIDEOS
    # ========================================================

    videos = []

    if kind in ("agent", "expired_agent"):

        for video_obj in obj.videos.all():

            try:
                video_url = video_obj.video.url

            except (ValueError, AttributeError):
                video_url = ""

            if video_url:

                videos.append({
                    "id": video_obj.id,
                    "url": video_url,
                })

    context = {
        "row": row,
        "property": obj,
        "kind": kind,
        "features": features,
        "selling_points": selling_points,
        "landmarks": landmarks,
        "images": images,
        "videos": videos,
        "amenities": obj.amenities.all(),
    }

    return render(
        request,
        "deleted_properties/deleted_property_detail.html",
        context
    )


def _excel_value(value):
    if value is None:
        return ""
    if hasattr(value, "isoformat"):
        return value.isoformat()
    if isinstance(value, (list, dict, tuple)):
        return json.dumps(value, ensure_ascii=False, default=str)
    return str(value)



def excel_safe_value(value):
    if isinstance(value, (list, dict, tuple, set)):
        return json.dumps(
            value,
            ensure_ascii=False,
            default=str
        )

    if isinstance(value, datetime):
        if timezone.is_aware(value):
            value = timezone.make_naive(
                value,
                timezone.get_current_timezone()
            )
        return value

    if isinstance(value, (UUID, Decimal)):
        return str(value) if isinstance(value, UUID) else value

    if value is None:
        return ""

    return value


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def export_master_deleted_properties_excel(request):
    rows = get_deleted_property_rows(request)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Deleted Properties"

    headers = [
        "Property Type",
        "Property Code",
        "Property UUID",
        "Property Label",
        "Price",
        "Per Price",
        "Land Area",
        "Square Feet",
        "Category",
        "Subcategory",
        "Purpose",
        "Property Owner / Agent",
        "Owner Field",
        "Phone",
        "WhatsApp",
        "Email",
        "Source",
        "Subscription / Package",
        "Added By",
        "City",
        "District",
        "Taluk",
        "Village",
        "State",
        "Pincode",
        "Address / Location URL",
        "Description",
        "Deposit",
        "Paid",
        "Featured",
        "Created At",
        "Updated At",
        "Deleted",
        "Duration Days",
        "Expiry Date",
        "Amenities",
        "Property Features",
        "Selling Points",
        "Landmarks",
        "Video Count",
        "Main Video URL",
        "Additional Video URLs",
        "Main Image URL",
        "Additional Image URLs",
        "Notes",
    ]

    sheet.append(headers)

    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            fill_type="solid",
            fgColor="659D28"
        )
        cell.alignment = Alignment(
            vertical="center",
            wrap_text=True
        )

    for row in rows:
        obj = row["object"]
        kind = row["kind"]

        is_user = kind in ("user", "expired_user")
        is_agent = kind in ("agent", "expired_agent")

        if is_user:
            owner_obj = getattr(obj, "user", None)

            email = getattr(owner_obj, "email", "") if owner_obj else ""

            package_name = (
                get_related_name(obj, "subscription")
                or get_related_name(obj, "single_property_package")
                or get_related_name(obj, "package")
            )

            notes = (
                getattr(obj, "note", "")
                or getattr(obj, "notes", "")
                or ""
            )

            expiry_date = getattr(obj, "expiry_date", None)

        else:
            owner_obj = getattr(obj, "agent", None)

            email = getattr(owner_obj, "email", "") if owner_obj else ""

            package_name = get_related_name(
                obj,
                "subscription"
            )

            notes = (
                getattr(obj, "notes", "")
                or getattr(obj, "note", "")
                or ""
            )

            expiry_date = getattr(obj, "expiry_date", None)

        sq_ft = getattr(obj, "sq_ft", "") or ""

        paid = getattr(obj, "paid", "")

        features = []

        feature_manager_name = (
            "property_features" if is_user else "field_values"
        )

        feature_manager = getattr(
            obj,
            feature_manager_name,
            None
        )

        if feature_manager is not None:
            for feature in feature_manager.all():
                field_obj = getattr(feature, "field", None)

                features.append({
                    "field": getattr(
                        field_obj,
                        "field_name",
                        ""
                    ),
                    "value": getattr(feature, "value", ""),
                })

        selling_points = []

        selling_manager = getattr(
            obj,
            "selling_points",
            None
        )

        if selling_manager is not None:
            if hasattr(selling_manager, "all"):
                for point_obj in selling_manager.all():
                    point_value = getattr(
                        point_obj,
                        "point",
                        None
                    )

                    selling_points.append(
                        point_value
                        if point_value is not None
                        else str(point_obj)
                    )

            elif isinstance(selling_manager, (list, tuple)):
                selling_points = list(selling_manager)

        landmarks = []

        landmarks_manager = getattr(
            obj,
            "landmarks",
            None
        )

        if landmarks_manager is not None and hasattr(
            landmarks_manager, "all"
        ):
            for landmark_obj in landmarks_manager.all():
                landmarks.append({
                    "name": getattr(
                        landmark_obj,
                        "name",
                        str(landmark_obj)
                    ),
                    "distance": getattr(
                        landmark_obj,
                        "distance",
                        ""
                    ),
                })

        if not landmarks:
            land_mark_value = getattr(
                obj,
                "land_mark",
                None
            )

            if land_mark_value:
                if isinstance(land_mark_value, (list, tuple, dict)):
                    landmarks = land_mark_value
                else:
                    landmarks = [land_mark_value]

        amenities = []

        amenities_manager = getattr(
            obj,
            "amenities",
            None
        )

        if amenities_manager is not None:
            try:
                amenities = list(
                    amenities_manager.values_list(
                        "name",
                        flat=True
                    )
                )
            except (AttributeError, TypeError, ValueError):
                amenities = [
                    str(item)
                    for item in amenities_manager.all()
                ]

        main_image_url = get_property_image(obj)
        image_urls = []

        images_manager = getattr(obj, "images", None)

        if images_manager is not None:
            for image_obj in images_manager.all():
                try:
                    image_url = image_obj.image.url
                except (ValueError, AttributeError):
                    image_url = ""

                if image_url and image_url not in image_urls:
                    image_urls.append(image_url)

        if not main_image_url and image_urls:
            main_image_url = image_urls[0]

        additional_image_urls = [
            url for url in image_urls
            if url != main_image_url
        ]

                # ================= PROPERTY VIDEOS =================

        video_urls = []

        if is_agent:
            videos_manager = getattr(obj, "videos", None)

            if videos_manager is not None:
                for video_obj in videos_manager.all():
                    try:
                        video_url = video_obj.video.url
                    except (ValueError, AttributeError):
                        video_url = ""

                    if video_url and video_url not in video_urls:
                        video_urls.append(video_url)

        video_count = len(video_urls)

        main_video_url = (
            video_urls[0]
            if video_urls
            else ""
        )

        additional_video_urls = video_urls[1:]

        category_name = get_related_name(obj, "category")
        subcategory_name = get_related_name(obj, "subcategory")
        purpose_name = get_related_name(obj, "purpose")

        excel_row = [
            row.get("kind_label", ""),
            row.get("property_code", ""),
            row.get("id", ""),
            row.get("label", ""),
            getattr(obj, "price", ""),
            getattr(obj, "perprice", ""),
            getattr(obj, "land_area", ""),
            sq_ft,
            category_name,
            subcategory_name,
            purpose_name,
            row.get("owner_name", ""),
            getattr(obj, "owner", ""),
            getattr(obj, "phone", ""),
            getattr(obj, "whatsapp", ""),
            email,
            row.get("source", ""),
            package_name,
            row.get("added_by", ""),
            getattr(obj, "city", ""),
            getattr(obj, "district", ""),
            getattr(obj, "taluk", ""),
            getattr(obj, "village", ""),
            getattr(obj, "state", ""),
            getattr(obj, "pincode", ""),
            getattr(obj, "location", ""),
            getattr(obj, "description", ""),
            getattr(obj, "deposit", ""),
            paid,
            getattr(obj, "is_featured", False),
            getattr(obj, "created_at", None),
            getattr(obj, "updated_at", None),
            getattr(obj, "deleted", False),
            getattr(obj, "duration_days", ""),
            expiry_date,
            amenities,
            features,
            selling_points,
            landmarks,
            main_image_url,
            additional_image_urls,
            video_count,
            main_video_url,
            additional_video_urls,
            notes,
        ]

        sheet.append([
            excel_safe_value(value)
            for value in excel_row
        ])

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.row_dimensions[1].height = 35

    for column_cells in sheet.columns:
        column_letter = get_column_letter(
            column_cells[0].column
        )

        max_length = 0

        for cell in column_cells:
            cell.alignment = Alignment(
                vertical="top",
                wrap_text=True
            )

            cell_length = len(str(cell.value or ""))
            max_length = max(max_length, cell_length)

        sheet.column_dimensions[column_letter].width = min(
            max(max_length + 2, 14),
            42
        )

    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    filename = (
        "buysel_deleted_properties_"
        f"{timezone.localdate().strftime('%Y%m%d')}.xlsx"
    )

    response = HttpResponse(
        output.getvalue(),
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
    )

    response["Content-Disposition"] = (
        f'attachment; filename="{filename}"'
    )

    return response



def get_secret_property_queryset(request):
    """
    Return only secret, non-deleted agent properties
    with the dashboard filters applied.
    """

    properties = (
        AgentProperty.objects
        .filter(secret=True, deleted=False)
        .select_related(
            "agent",
            "category",
            "subcategory",
            "purpose",
            "subscription",
        )
        .prefetch_related(
            "images",
            "amenities",
            "field_values__field",
            "selling_points",
            "landmarks",
        )
        .order_by("-created_at")
    )

    search = request.GET.get("search", "").strip()

    if search:
        properties = properties.filter(
            Q(property_code__icontains=search)
            | Q(property_hash_id__icontains=search)
            | Q(label__icontains=search)
            | Q(price__icontains=search)
            | Q(city__icontains=search)
            | Q(district__icontains=search)
            | Q(state__icontains=search)
            | Q(location__icontains=search)
            | Q(owner__icontains=search)
            | Q(agent__username__icontains=search)
            | Q(agent__email__icontains=search)
        )

    category_id = request.GET.get("category", "").strip()

    if category_id.isdigit():
        properties = properties.filter(category_id=category_id)
    else:
        category_id = ""

    purpose_id = request.GET.get("purpose", "").strip()

    if purpose_id.isdigit():
        properties = properties.filter(purpose_id=purpose_id)
    else:
        purpose_id = ""

    city = request.GET.get("city", "").strip()

    if city:
        properties = properties.filter(city__icontains=city)

    featured = request.GET.get("featured", "").strip()

    if featured in ("yes", "no"):
        properties = properties.filter(
            is_featured=(featured == "yes")
        )
    else:
        featured = ""

    paid = request.GET.get("paid", "").strip()

    if paid in ("yes", "no"):
        properties = properties.filter(
            paid=(paid == "yes")
        )
    else:
        paid = ""

    filters = {
        "search": search,
        "category": category_id,
        "purpose": purpose_id,
        "city": city,
        "featured": featured,
        "paid": paid,
    }

    return properties, filters


def safe_excel_value(value):

    if value is None:
        return ""

    value = str(value)

    if value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value

    return value


@never_cache
@user_passes_test(superuser_required, login_url="superuser_login_view")
def secret_properties_dashboard(request):

    properties, filters = get_secret_property_queryset(request)

    total_secret = AgentProperty.objects.filter(
        secret=True,
        deleted=False,
    ).count()

    featured_count = AgentProperty.objects.filter(
        secret=True,
        deleted=False,
        is_featured=True,
    ).count()

    paid_count = AgentProperty.objects.filter(
        secret=True,
        deleted=False,
        paid=True,
    ).count()

    filtered_total = properties.count()

    if request.GET.get("export") == "excel":

        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "Secret Properties"

        headers = [
            "Property Code",
            "Property ID",
            "Property Name",
            "Agent Username",
            "Agent Email",
            "Category",
            "Subcategory",
            "Purpose",
            "Price",
            "Per Price",
            "Deposit",
            "Land Area",
            "Square Feet",
            "Description",
            "Owner",
            "Phone",
            "WhatsApp",
            "Location",
            "City",
            "District",
            "State",
            "Pincode",
            "Taluk",
            "Village",
            "Landmark",
            "Amenities",
            "Custom Fields",
            "Selling Points",
            "Nearby Landmarks",
            "Main Image URL",
            "Additional Image URLs",
            "Screenshot URL",
            "Featured",
            "Paid",
            "Secret",
            "Added By",
            "Market Staff",
            "Notes",
            "Subscription",
            "Duration Days",
            "Created At",
            "Updated At",
        ]

        worksheet.append(headers)

        for cell in worksheet[1]:
            cell.font = Font(
                bold=True,
                color="FFFFFF",
            )
            cell.fill = PatternFill(
                fill_type="solid",
                fgColor="659D28",
            )
            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
            )

        for prop in properties.iterator(chunk_size=200):

            agent = prop.agent

            amenities = ", ".join(
                str(item) for item in prop.amenities.all()
            )

            custom_fields = "; ".join(
                f"{item.field.field_name}: {item.value}"
                for item in prop.field_values.all()
            )

            selling_points = "; ".join(
                item.point for item in prop.selling_points.all()
            )

            landmarks = "; ".join(
                (
                    f"{item.name}"
                    + (
                        f" ({item.distance})"
                        if item.distance else ""
                    )
                )
                for item in prop.landmarks.all()
            )

            additional_images = ", ".join(
                image.image.url
                for image in prop.images.all()
                if image.image
            )

            main_image_url = (
                prop.image.url if prop.image else ""
            )

            screenshot_url = (
                prop.screenshot.url if prop.screenshot else ""
            )

            row = [
                prop.property_code,
                str(prop.pk),
                prop.label,
                agent.username if agent else "",
                agent.email if agent else "",
                str(prop.category) if prop.category else "",
                str(prop.subcategory) if prop.subcategory else "",
                str(prop.purpose) if prop.purpose else "",
                prop.price,
                prop.perprice,
                prop.deposit,
                prop.land_area,
                prop.sq_ft,
                prop.description,
                prop.owner,
                prop.phone,
                prop.whatsapp,
                prop.location,
                prop.city,
                prop.district,
                prop.state,
                prop.pincode,
                prop.taluk,
                prop.village,
                prop.land_mark,
                amenities,
                custom_fields,
                selling_points,
                landmarks,
                main_image_url,
                additional_images,
                screenshot_url,
                "Yes" if prop.is_featured else "No",
                "Yes" if prop.paid else "No",
                "Yes" if prop.secret else "No",
                prop.added_by,
                prop.market_staff,
                prop.notes,
                str(prop.subscription) if prop.subscription else "",
                prop.duration_days,
                timezone.localtime(prop.created_at).replace(tzinfo=None)
                if prop.created_at else None,
                timezone.localtime(prop.updated_at).replace(tzinfo=None)
                if prop.updated_at else None,
            ]

            worksheet.append([
                safe_excel_value(value)
                if not hasattr(value, "strftime")
                else value
                for value in row
            ])

        # Format dates and widths
        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions
        worksheet.row_dimensions[1].height = 30

        for column_cells in worksheet.columns:
            column_letter = get_column_letter(
                column_cells[0].column
            )

            max_length = max(
                (
                    len(str(cell.value))
                    for cell in column_cells
                    if cell.value is not None
                ),
                default=12,
            )

            worksheet.column_dimensions[column_letter].width = min(
                max(max_length + 2, 14),
                40,
            )

        for row in worksheet.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(
                    vertical="top",
                    wrap_text=True,
                )

        response = HttpResponse(
            content_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )
        )

        response["Content-Disposition"] = (
            'attachment; filename="secret_properties.xlsx"'
        )

        workbook.save(response)
        return response

    paginator = Paginator(properties, 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "properties": page_obj,
        "page_obj": page_obj,
        "filters": filters,
        "categories": Category.objects.all(),
        "purposes": Purpose.objects.all(),
        "total_secret": total_secret,
        "filtered_total": filtered_total,
        "featured_count": featured_count,
        "paid_count": paid_count,
    }

    return render(
        request,
        "secret_properties/secret_properties.html",
        context,
    )

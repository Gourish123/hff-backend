# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth import authenticate, login , logout
from django.http import HttpResponse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from user_profile.serializer import * 
from custom_classes import  CustomizeError
from cache_configuration.views import cache_set_with_namespace , generate_cache_key , cache , cache_delete_namespace
from django.conf import settings
from .models import RoleConfig , Menus
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import authenticate 
from rest_framework.decorators import authentication_classes, permission_classes
from rest_framework_simplejwt.authentication import JWTAuthentication
from hff_mis.paginations import CustomPagination
from django.contrib.auth.models import User 
from django.contrib.contenttypes.models import ContentType
from django.contrib.auth.models import Group 
from django.db.models import Q
from django.core.exceptions import ValidationError
from .models import *
from django.contrib.auth.decorators import login_required
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator

def get_role_based_menus_cache(role_id: object) -> object:
    cache_key = generate_cache_key(f'menus_{role_id}')
    cache.clear()
    menus = cache.get(cache_key)
    # menus = None
    if menus is None:
        perm_dict = {}
        rcf = RoleConfig.objects.filter(group=role_id,view=True,menu__active=2)
        menu_ids = rcf.values_list('menu')
        perm = [perm_dict.update({i.get('menu__slug'):i})for i in rcf.values("menu__slug",'add','edit','view','delete')]
        main_menus = Menus.objects.filter(parent=None,id__in=menu_ids).order_by('order')
        serializer = MenusSerializer(main_menus, many=True, context={'menu_ids': menu_ids,'perm':perm_dict})
        menus = serializer.data
        cache_set_with_namespace("Menus",cache_key,menus , settings.CACHES.get("default")['DEFAULT_SHORT_DURATION'])
    return menus

def get_pagination(request,users, pg_size):
    paginator = Paginator(users, pg_size) 
    page = request.GET.get('page',1)
    try:
        users = paginator.page(page)
    except PageNotAnInteger:
        users = paginator.page(1)
    except EmptyPage:
        users = paginator.page(paginator.num_pages)
    return users

# To send all the menus based of user Group / Role

class MenuAPIView(CustomizeError,APIView):
    # permission_classes = [IsAuthenticated]
    def post(self, request, *args, **kwargs):
        # Your custom logic here
        role_id = request.data.get('role_id')
        if not role_id:
            return Response({"status": 0, 'error': 'role_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
        
        menu_res = get_role_based_menus_cache(role_id)
        if menu_res:
            response_data = { 'status': 2, 'menus': menu_res, }
        else:
            response_data = { 'status': 0, 'error': 'No Menus configure for this Role,Please Contact Admin', }
        api_status = status.HTTP_200_OK
        return Response(response_data, status=api_status)

def WebLogin(request):
    error_message = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            role_ids = user.groups.values_list('id', flat=True)
            if role_ids:
                request.session['role'] = role_ids[0]
            return redirect('web-dashboard')
        else:
            error_message = "Invalid Credentials"
    return render(request, 'login/login.html', {'error_message': error_message})


# for demo
def Login(request):
    if request.method == 'POST':
        role , profile  = None,None
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            try:
                role = user.groups.latest('id')
                profile = user.user_profile
            except:
                pass
            if role:
                request.session['role'] = role.id
                request.session['role_name'] = role.name
                if profile:
                    response = redirect('web-dashboard')
                    return response
                else:
                    error_message = "User Profile is not mapped,please contact administrator"
            # response.set_cookie('refresh_token', refresh.access_token, httponly=True, secure=True)

            else:
                error_message = "Role is not mapped,please contact administrator"

        else:
            error_message = "Invalid Credentials"
    return render(request, 'login/login.html',locals())


def WebLogout(request):
    logout(request)
    return redirect('web-login')

@login_required
def Dashboard(request):
    return render(request, 'dashboard/dashboard.html')

class UserListing(View):
    def get(self, request, *args, **kwargs):
        context = {'message': 'Hello from a class-based view!'}
        return render(request, 'admin/userlist.html', context)

    def post(self, request, *args, **kwargs):
        # Handle POST request data (e.g., form submission)
        # ...
        return redirect('some_other_url')  # Redirect after processing

class AddUser(View):
    def get(self, request, *args, **kwargs):
        context = {'message': 'Hello from a class-based view!'}
        return render(request, 'admin/userlist.html', context)

    def post(self, request, *args, **kwargs):
        # Handle POST request data (e.g., form submission)
        # ...
        return redirect('some_other_url')  # Redirect after processing


class PartnerListing(View):
    def get(self, request, *args, **kwargs):
        context = {'message': 'Hello from a class-based view!'}
        return render(request, 'admin/partnerlist.html', context)

    def post(self, request, *args, **kwargs):
        # Handle POST request data (e.g., form submission)
        # ...
        return redirect('some_other_url')  # Redirect after processing

class AddPartner(View):
    def get(self, request, *args, **kwargs):
        context = {'message': 'Hello from a class-based view!'}
        return render(request, 'admin/userlist.html', context)

    def post(self, request, *args, **kwargs):
        return redirect('some_other_url')  # Redirect after processing
    

##### USER CRUD API ########
class UserListView(APIView):
    pagination_class = CustomPagination

    def post(self, request, *args, **kwargs):
        user_id = request.data.get('u_id')
        search = request.data.get('search')
        response_data = {}
        response_status = status.HTTP_200_OK
        try:
            user_query = User.objects.all().prefetch_related('groups').exclude(is_superuser=True ).exclude(groups__name='Admin').order_by('-id')
            content_type = ContentType.objects.get_for_model(User).model

            if user_id:
                user_query = user_query.filter(id=user_id)
                if user_query.exists():
                    serializer = UserSerializer(user_query, many=True)
                    response_data = {'status': 2, "content_type": content_type, "data": serializer.data}
                else:
                    response_data = {'status': 0, 'msg': 'Invalid ID'}
            elif search:
                user_query = user_query.filter(Q(username__icontains=search) | Q(first_name__icontains=search) | Q(last_name__icontains=search))
                if user_query.exists():
                    serializer = UserListSerializer(user_query, many=True)
                    response_data = {'status': 2, "data": serializer.data}
                else:
                    response_data = {'status': 0, 'msg': 'No Search Results'}

            else:
                paginator = self.pagination_class()
                page = paginator.paginate_queryset(user_query, request)
                if page is not None:
                    serializer = UserListSerializer(page, many=True)
                    return paginator.get_paginated_response({"status": 2, "content_type": content_type, 'data': serializer.data})
                else:
                    response_data = {'status': 2, 'content_type': content_type, 'data': []}
        except Exception as e:
            response_data = {'status': 0, "msg": str(e)}
        return Response(response_data, status=response_status)
# class UserListView(APIView):
#     pagination_class = CustomPagination
#     def post(self, request, *args, **kwargs):
#         user_id = request.data.get('u_id')
#         response_data = {}
#         response_status = status.HTTP_200_OK
#         try:
#             user_data = User.objects.all()
#             for i in user_data:
#                 group = Group.objects.get()
#             content_type=ContentType.objects.get_for_model(User).model
#             if user_id:
#                 user_data = user_data.filter(id=user_id)
#                 if user_data.exists():
#                     serializer = UserSerializer(user_data, many=True)
#                     response_data = {'status': 2, "data": serializer.data}
#                 else:
#                     response_data = {'status': 0, 'msg': 'Invalid ID'}
#                     # response_status = status.HTTP_404_NOT_FOUND
#             else:
#                 paginator = self.pagination_class()
#                 page = paginator.paginate_queryset(user_data, request)
#                 if page is not None:
#                     serializer = UserSerializer(page, many=True)
#                     # response_data = {"status": 2, 'content_type' : content_type, 'data': serializer.data}
#                     return paginator.get_paginated_response({"status": 2, 'content_type' : content_type, 'data': serializer.data})

#                 else:
#                     response_data = {'status': 2, 'data': []}
#         except Exception as e:
#             response_data = {'status': 0, "msg": str(e)}
#         return Response(response_data, status=response_status)

class UserCreateUpdateView(APIView):
    def post(self, request):
        user_id = request.data.get('id', None)
        response_data = {}
        response_status = status.HTTP_200_OK
        
        if user_id:
            # Update existing user
            user_instance = get_object_or_404(User, id=user_id)
            serializer = UserFormsSerializer(user_instance, data=request.data, partial=True)
            if serializer.is_valid():
                user = serializer.save()
                user_serializer = UserFormsSerializer(user)
                response_data = {
                    'status': 2,
                    'user': user_serializer.data,
                }
            else:
                response_data = {'status': 0, 'msg': serializer.errors}
        else:
            # Create new user
            serializer = UserFormsSerializer(data=request.data)
            if serializer.is_valid():
                user = serializer.save()
                user_serializer = UserFormsSerializer(user)
                response_data = {
                    'status': 2,
                    'user': user_serializer.data,
                }
            else:
                response_data = {'status': 0, 'msg': serializer.errors}

        return Response(response_data, status=response_status)

class PasswordResetView(APIView):
    def post(self, request, *args, **kwargs):
        user_id = request.data.get('user_id')
        password = request.data.get('password')
        confirm_pwd = request.data.get('confirm_password')
        response_data = {}

        if not user_id or not password or not confirm_pwd:
            response_data = {'status': 0, 'msg': 'User id, password and confirm password fields are required'}
            return Response(response_data, status=status.HTTP_400_BAD_REQUEST)
        
        if password != confirm_pwd:
            response_data = {'status': 0, 'msg': 'Passwords do not match'}
            return Response(response_data, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = get_object_or_404(User, id=user_id)
            user.set_password(password)
            user.save()
            response_data = {'status': 2, 'msg': 'Password reset successfully'}
            return Response(response_data, status=status.HTTP_200_OK)
        
        except Exception as e:
            response_data = {'status': 0, 'msg': str(e)}
            return Response(response_data, status=status.HTTP_400_BAD_REQUEST)
    
    
class RoleListView(APIView):
    pagination_class = CustomPagination

    def post(self, request, *args, **kwargs):
        role_id = request.data.get('id')
        search = request.data.get('name')
        response_data = {}
        response_status = status.HTTP_200_OK
        
        try:
            role_query = Group.objects.all()

            if role_id:
                role_query = role_query.filter(id=role_id)
                if role_query.exists():
                    serializer = GroupSerializer(role_query, many=True)
                    response_data = {'status': 2, "data": serializer.data}
                else:
                    response_data = {'status': 0, 'msg': 'Invalid ID'}
            elif search:
                role_query = role_query.filter(name__icontains=search)
                if role_query.exists():
                    serializer = GroupSerializer(role_query, many=True)
                    response_data = {'status': 2, "data": serializer.data}
                else:
                    response_data = {'status': 0, 'msg': 'No Search Results'}
            else:
                paginator = self.pagination_class()
                page = paginator.paginate_queryset(role_query, request)
                if page is not None:
                    serializer = GroupSerializer(page, many=True)
                    return paginator.get_paginated_response({"status": 2, 'data': serializer.data})
                else:
                    response_data = {'status': 2, 'data': []}
        except Exception as e:
            response_data = {'status': 0, "msg": str(e)}
        
        return Response(response_data, status=response_status)
    

# Role list : This is for dropdown
class RoleDropdownView(APIView):
    def post(self, request, *args, **kwargs):
        try:
            role_query = Group.objects.all()
            serializer = GroupSerializer(role_query, many=True)
            response_data = {'status': 2, 'data': serializer.data}
        except Exception as e:
            response_data = {'status': 0, "msg": str(e)}
        
        return Response(response_data, status=status.HTTP_200_OK)


# User Role list : This is for dropdown
# This return User list based on Role

class UserRoleListView(APIView):
    def post(self, request, *args, **kwargs):
        role_code = request.data.get('role')
        try:
            group_id = GroupProfile.objects.get(role_code = role_code ).group.id
            user_list = User.objects.filter(groups__id = group_id)
            serializer = UserRolelistSerializer(user_list, many=True)
            response_data = {'status': 2, 'data': serializer.data}
        except Exception as e:
            response_data = {'status': 0, "msg": str(e)}
        
        return Response(response_data, status=status.HTTP_200_OK)
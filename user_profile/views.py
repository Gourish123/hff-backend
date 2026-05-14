from django.shortcuts import render

# Create your views here.

import re
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import authenticate 
from django.contrib.auth.models import User , Group
from django.contrib.auth.hashers import make_password
from user_profile.models import  Menus , UserProfile,RoleConfig
from user_profile.serializer import MenusSerializer 
from custom_classes import  CustomizeError
from cache_configuration.views import cache_set_with_namespace , generate_cache_key , cache , cache_delete_namespace
from django.conf import settings
from .models import *
from datetime import datetime
from django.contrib.auth import logout
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from django.utils import timezone
from common_methods import generate_otp

class LoginAPIView(APIView):
    def post(self, request, *args, **kwargs):
        username = request.data.get('username').lower()
        password = request.data.get('password')

        # convert username to lower case befor authenticate
        # if username:
        #     username_lower = username.lower()
        # Perform authentication (you may use Django's built-in authentication here)
        role_id = None
        user_obj = User.objects.filter(username__iexact = username)
        if user_obj.count() > 1:
            res= {"status":0,'error': 'Multiple usernames exist. Please contact the administrator for further assistance.'}
            stat= status.HTTP_401_UNAUTHORIZED
        else:
            if user_obj and user_obj.first().is_active:
                # user authentication logic
                user = authenticate(request, username=username, password=password)
                # validate :  User location mapping and boundary are active or not
                if user:
                        user.last_login = timezone.now()
                        user.save()

                        refresh = RefreshToken.for_user(user)
                        role_name = ""
                        role_code= ""
                        if not user.is_superuser:
                            user_groups = user.groups.all()
                            role_id = user_groups.first().id if user_groups.exists() else None
                            group_obj = GroupProfile.objects.filter(group = role_id).first()
                            role_code = group_obj.role_code
                            role_name = group_obj.group.name
                        # state_ids = []
                        # dist_ids = []
                        # if role_id == 6: # Role : Partner
                        #     partner_state = Partner.objects.select_related('state').filter(id = user.id)
                        #     state_ids = partner_state.values_list('state' , flat= True)
                        # elif role_id == 9: # Role : IE State
                        #     user_loc_map = UserLocationMapping.objects.select_related('boundary','user').filter(user = user).values_list('boundary' , flat= True)
                        #     state_ids = user_loc_map
                        # elif role_id == 10: # Role : IE District
                        #     user_loc_map = UserLocationMapping.objects.select_related('boundary','user').filter(user = user).values_list('boundary' , flat= True)
                        #     dist_ids = user_loc_map

                        username = user.username
                        email = user.email
                        full_name = f"{user.first_name} {user.last_name}"

                        # Tracking User Login/logout activity
                        login_activity =UserLoginLogoutActivity(
                                user=user,
                                activity=2,
                                modelname=request.POST.get("mn"),
                                act_time=datetime.now(),
                            )
                        login_activity.save()

                        res={ 'msg':"Login Successfully", 'userid':user.id,'username':username,'full_name':full_name,'email':email, 'role_id':role_id,'role_code':role_code,'role_name':role_name ,'status':2, 'access_token': str(refresh.access_token), 'refresh_token': str(refresh)}
                        stat = status.HTTP_200_OK
                            # res = {"status":0,'error': "We couldn't find any locations associated with your account. To get access, please contact your administrator"}
                            # stat = status.HTTP_404_NOT_FOUND
                else:
                    res= {"status":0,'error': 'Invalid credentials'}
                    stat= status.HTTP_401_UNAUTHORIZED
            else:
                res = {"status":0,'error': 'User is not active or Not register'}
                stat = status.HTTP_401_UNAUTHORIZED
        
        return Response(res , status=stat)



class RefreshTokenView(APIView):
    def post(self, request, *args, **kwargs):
        refresh_token = request.data.get('refresh_token')

        if not refresh_token:
            return Response({"status":0,'error': 'Refresh token is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            refresh = RefreshToken(refresh_token)
            access_token = str(refresh.access_token)
            return Response({'status':2,'access_token': access_token}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"status":3,'error': str(e)}, status=status.HTTP_401_UNAUTHORIZED)




class LogoutView(APIView):
    # permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = request.data.get('uID')
        user = get_object_or_404(User, id=user_id)
        if user:
            login_activity =UserLoginLogoutActivity(
                                modified_by = user,
                                    user=user,
                                    activity=2,
                                    modelname=request.POST.get("mn"),
                                    act_time=datetime.now(),
                                )
            login_activity.save() 
            sts, msg = 2,'Successfully logged out.'
        else:
            sts, msg = 0,'logged failed. User not found.'

        return Response({'status':sts,'msg': msg})


# need to move in md api
class VersionReleaseNote(APIView):
    def post(self , request):
        user_id = request.POST.get('userid')
        interface = int(request.POST.get('interface'))
        version = request.POST.get('version')
        version_notes = []
        version_name = ''
        data = {"version":'',"releasenotes":'',"releasedate":""}
        if user_id:
            status=2
            if interface == 1: #Web
                version_notes = VersionUpdate.objects.filter(active=2,interface=interface)
                if version_notes:
                    version_notes = version_notes.latest('release_date')
                    data = {"version":version_notes.version_name if version_notes.version_name else '' ,"releasenotes":version_notes.releasenotes if version_notes.releasenotes else '',"releasedate":version_notes.release_date if version_notes.release_date else ''}
            elif interface == 2: #App
                version_notes = VersionUpdate.objects.filter(interface=interface,version_name=version)
                if version_notes:
                    version_notes = version_notes.latest('id')
                    if version_notes.version_name and version_notes.version_code:
                        version_name = version_notes.version_name + " ({0})".format(version_notes.version_code)
                    elif version_notes.version_name:
                        version_name = version_notes.version_name
                    data = {"version": version_name,"releasenotes":version_notes.releasenotes if version_notes.releasenotes else '',"releasedate":version_notes.release_date if version_notes.release_date else ''}
                
        else:
            status = 0
            data = {"version":'',"releasenotes":'','releasedate':""}
        return Response({'status':status , 'data' :data})
    

@csrf_exempt
def syncdevicedetails(request):
    status, message = False, "Error while pushing the database"
    if request.method == "POST":
        user_id = request.POST.get("uId")
        versioncode = request.POST.get("vc")
        app_version = request.POST.get("av")
        imei = request.POST.get("imei")
        osversion = request.POST.get("ov")
        modelname = request.POST.get("mn")
        primary_space = request.POST.get("ps")
        secondary_space = request.POST.get("ss")
        app_size = request.POST.get("as")
        freespace = request.POST.get("fs")
        user_obj = User.objects.get(id=int(user_id))
        data = {
            "app_size": app_size,
            "freespace": freespace,
            "modelname": modelname,
            "user": user_obj,
            "version_code": versioncode,
            "app_version": app_version,
            "imei": imei,
            "osversion": osversion,
            "ss": secondary_space,
            "ps": primary_space,
        }
        det, created = UserDeviceDetails.objects.get_or_create(**data)
        det.save()
        status = True
        message = "Data Base saved successfully"
    res = {"status": status, "msg": message}
    return JsonResponse(res)

class AppRoles(APIView):
    def post(self,request):
        data = list(GroupProfile.objects.filter(access_type__in=[2,3],active=2).values('group__name','login_type','group_id')) #App/Both
        res = {"status": 2, "data": data}
        return JsonResponse(res)


# Generate OTP and send SMS
def generate_otp_view(request):
    mobile_number = request.POST.get('mobile_number')
    user = User.objects.filter(username=mobile_number)
    otp = ''
    if user.exists():
        # Generate OTP
        otp = generate_otp()

        # Store OTP in the database (or update if exists)
        otp_entry, created = OTP.objects.update_or_create(
            mobile_number=mobile_number,
            defaults={'otp_code': otp, 'created_at': timezone.now(),'verified':False}
        )

        # Send OTP via SMS
        # send_otp(mobile_number, otp)
        status =2
        msg = "'OTP sent successfully'"
    else:
        status = 0
        msg = "Mobile Number is not registered ,Please Contact Admin"


    return JsonResponse({"status":status,'message': msg,"otp":otp})


# Verify OTP
def verify_otp_view(request):
    mobile_number = request.POST.get('mobile_number')
    otp_code = request.POST.get('otp')
    details = {}
    role = ''

    user = User.objects.filter(username=mobile_number)
    if user.exists():
        user = user.latest('id')
        group = user.groups.latest('id')
        try:
            otp_entry = OTP.objects.get(mobile_number=mobile_number,verified=False)
            # Check if OTP is valid and not expired
            if otp_entry.is_valid() and otp_entry.otp_code == otp_code:
                otp_entry.verified = True
                otp_entry.save()
                status = 2
                msg  = "OTP verified successfully"
                st = 200
                details = {"user_id":user.id,"name":user.get_full_name(),"role":group.id}
            else:
                status = 0
                msg = "Invalid or expired OTP"
                st = 400
        except OTP.DoesNotExist:
            status = 0
            msg = 'Invalid or expired OTP'
            st = 404
    else:
        status = 404
        msg = "Mobile Number is not registered ,Please Contact Admin"
        st = 404
    return JsonResponse({'status':status,'message': msg,"details":details}, status=st)


class GoogleSignInView(APIView):

    def post(self,request):
        response = {}
        try:
            # import ipdb;ipdb.set_trace()
            email_obj = StaffGoogleEmail.objects.get(email=request.data.get('email'),active=2)
            user = User.objects.filter(email=request.data.get('email'))
            if user.exists():
                user_obj = user.first()
                # user_obj.username = request.data.get('google_id')
                # if request.data.get('username'):
                    # user_obj.first_name = request.data.get('username')
                profile_obj,created = UserProfile.objects.get_or_create(user=user_obj)
                user_obj.email = request.data.get('email')
                # user_obj.groups.add(email_obj.roles)
                # user_obj.save()
            else:
                user_obj = User.objects.create(username=request.data.get('email'),email=request.data.get('email'),first_name = request.data.get('username'),password='default@2024')
                user_obj.set_password('default@2024')
                user_obj.groups.add(email_obj.roles)
                user_obj.save()
                profile_obj= UserProfile.objects.create(user=user_obj)
            response['status']  = 2
            response['message'] = "Login successful"
            response['user_id']  = user_obj.id
            response['google_id']  = user_obj.username
            response['email']   = user_obj.email
            response['name']   = user_obj.first_name
            response['role']   = email_obj.roles.id
            # response['rolesId']   = profile_obj.roles.id if profile_obj.roles else ''
        except StaffGoogleEmail.DoesNotExist:
            response['status'] = 0
            response['message'] = "User email not verified. Please contact administration"
        return Response(response)
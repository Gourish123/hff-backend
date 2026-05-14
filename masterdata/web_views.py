from .serializers import *
from .models import *
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated 
from rest_framework_simplejwt.authentication import JWTAuthentication
from custom_classes import CustomizeError
from hff_mis.paginations import CustomPagination


class BoundaryApiView(APIView):
    # permission_classes = [IsAuthenticated]
    # ---------- Boundary List api ----------------
    # Based on Boundary level , and parent id it will send all the locations
    # For state : only boundary level is required as 1
    def post(self, request, level, parent_id = None):
        data = Boundary.objects.filter(active=2,boundary_level_id=level, parent_id=parent_id).order_by('name').only('id', 'name')
        if data.exists():
            serializer = BoundarySerializer(data, many=True)
            responce , sts = {"status": 2, 'data': serializer.data}, status.HTTP_200_OK
        else:
            responce , sts ={"status": 0, 'msg': 'No data'}, status.HTTP_200_OK
        
        return Response(responce, status=sts)


# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
class DistrictApiView(APIView):
    # permission_classes = [IsAuthenticated]
    def post(self, request):
        state_id = request.data.get('state_id')
        if not state_id:
            return Response({"status": 0, 'error': 'State_id is required.'}, status=status.HTTP_400_BAD_REQUEST)

        districts = Boundary.objects.filter(boundary_level_id=2, active=2, parent_id=state_id).order_by('name')
        if districts.exists():
            serializer = DistrictSerializer(districts, many=True)
            return Response({"status": 2, 'data': serializer.data}, status=status.HTTP_200_OK)
        else:
            return Response({"status": 0, 'msg': 'No data in this state'}, status=status.HTTP_200_OK)



class BlockApiView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        district_id = request.data.get('district_id')
        if not district_id:
            return Response({"status": 0, 'error': 'district_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
        
        block = Boundary.objects.filter(boundary_level_id=3, active=2, parent_id=district_id).order_by('name')
        if block.exists():
            serializer = BlockSerializer(block, many=True)
            # reponse = serializer.data
            return Response({"status": 2, 'data': serializer.data}, status=status.HTTP_200_OK)
        else:
            return Response({"status": 0, 'msg': 'No data in this Block'}, status=status.HTTP_200_OK)

# This lookup api : this api is used for dropdown
class MAsterlookupAPIView(CustomizeError, APIView):
    # permission_classes = [IsAuthenticated] # JWT authentication
    def post(self, request, *args, **kwargs):
        slug = request.POST.get('slug')
        try:
            if slug:
                master_lookup = MasterLookUp.objects.filter(active = 2 , parent__slug = slug)
                serializer = MasterLookUpSerializer(master_lookup, many=True)
            responce , sts= {'status':2 ,"data": serializer.data} , status.HTTP_200_OK
        except Exception as e:
            responce , sts= {'status':0 ,"msg": str(e)} , status.HTTP_200_OK
        return Response(responce , status = sts)

# This choice lookup api : this api is used for dropdown 
class ChoiceLookupAPIView(CustomizeError, APIView):
    # permission_classes = [IsAuthenticated] # JWT authentication
    def post(self, request, *args, **kwargs):
        slug = request.POST.get('slug')
        try:
            if slug:
                data = []
                for key,value in eval(slug.upper()):
                    data.append({"name": value, "value": key})
            responce , sts= {'status':2 ,"data": data} , status.HTTP_200_OK
        except Exception as e:
            responce , sts= {'status':0 ,"msg": str(e)} , status.HTTP_200_OK
        return Response(responce , status = sts)
    

from django.apps import apps
from django.shortcuts import get_object_or_404
from django.contrib.contenttypes.models import ContentType

class ModelActivationView(APIView):
    def post(self, request, model_name, pk):
        # Retrieve the model class based on app_label and model_name
        try:
            # model_class = apps.get_model(app_label=app_label, model_name=model_name)
            content_type = ContentType.objects.get(model=model_name)
        except LookupError:
            return Response({'status':0,'msg': f'Model {model_name} not found'}, status=status.HTTP_200_OK)
        
        model = content_type.model_class()
        obj = model.objects.get(id=pk)
        # Activate or deactivate based on request data
        action = request.data.get('action')
        # print(model_name , obj)
        if action == 'activate':
            if model_name == "user":
                obj.is_active = True
            else:
                obj.active = 2  # Adjust based on your model's field for activation
        elif action == 'deactivate':
            if model_name == "user":
                obj.is_active = False
            else:
                obj.active = 0 
        else:
            return Response({'status':0,'msg': 'Invalid action'}, status=status.HTTP_200_OK)
        obj.save()
        return Response({'status':2, 'msg': f'Content {action}d successfully'})
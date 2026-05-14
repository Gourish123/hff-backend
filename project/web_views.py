from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework import status
from .models import *
from .serializers import *
from custom_classes import CustomizeError
from hff_mis.paginations import CustomPagination
from rest_framework.permissions import IsAuthenticated
from django.apps import apps
import importlib
from django.shortcuts import get_object_or_404
from django.contrib.contenttypes.models import ContentType
import logging
# Create your views here.

# -------------------------------
# Common Api for Project List and Details api:
#  If p_id we not get then we send list of Project else we send Project details
# -------------------------------
class ProjectListAPIView(CustomizeError, APIView):
    # permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination  # Specify the pagination class
    def post(self, request, *args, **kwargs):
        project_id = request.POST.get('p_id')
        search = request.data.get('search')
        print(search , "---------------")
        try:
            projects = Project.objects.filter().order_by('-id')
            content_type = ContentType.objects.get_for_model(Project).model
            if project_id:
                projects = projects.filter(id = project_id)
                serializer = ProjectDetailSerializer(projects, many=True) # show all details

            else:
                if search:
                    projects = projects.filter(name__icontains=search)
                paginator = self.pagination_class()
                page = paginator.paginate_queryset(projects, request)
                if page is not None:
                    serializer = ProjectSerializer(page, many=True)
                    return paginator.get_paginated_response({"status": 2,'content_type':content_type, 'data': serializer.data})
            responce , sts= {'status':2 ,"data": serializer.data} , status.HTTP_200_OK
        except Exception as e:
            responce , sts= {'status':0 ,"msg": str(e)} , status.HTTP_200_OK
        return Response(responce , status = sts)
    

# class ComponentListAPIView(CustomizeError, APIView):
#     permission_classes = [IsAuthenticated]
#     def post(self, request, *args, **kwargs):
#         component = Component.objects.filter(active = 2)
#         serializer = ComponentSerializer(component, many=True)
#         responce , sts= {'status':2 ,"data": serializer.data} , status.HTTP_200_OK
#         return Response(responce , status = sts)
    
# class DonorListAPIView(CustomizeError, APIView):
#     permission_classes = [IsAuthenticated]
#     def post(self, request, *args, **kwargs):
#         component = Donor.objects.filter(active = 2)
#         serializer = DonorSerializer(component, many=True)
#         responce , sts= {'status':2 ,"data": serializer.data} , status.HTTP_200_OK
#         return Response(responce , status = sts)



class DynamicListAPIView(APIView):
    # permission_classes = [IsAuthenticated]

    def get_model_and_serializer(self, model_name):
        try:
            model = apps.get_model('project', model_name)
        except LookupError:
            return None, None
        
        try:
            serializers_module = importlib.import_module('project.serializers')
            serializer_class = getattr(serializers_module, f'{model_name}Serializer')
        except (ModuleNotFoundError, AttributeError):
            return model, None
        
        return model, serializer_class

    def post(self, request, model_name, *args, **kwargs):
        model, serializer_class = self.get_model_and_serializer(model_name)
        
        if model is None:
            return Response({'status': 1, 'msg': 'Invalid model name'}, status=status.HTTP_203_NON_AUTHORITATIVE_INFORMATION)
        if serializer_class is None:
            return Response({'status': 1, 'msg': 'Serializer not found for the model'}, status=status.HTTP_203_NON_AUTHORITATIVE_INFORMATION)
        
        instances = model.objects.filter(active=2)
        serializer = serializer_class(instances, many=True)
        response_data = {'status': 2, 'data': serializer.data}
        return Response(response_data, status=status.HTTP_200_OK)


# Project Component list apis : Dropdown for batch add
class ProjectBatchComponentListView(APIView):
    def post(self, request, id=None,b_id=None, *args, **kwargs):
        # Retrieve the project with the given id and active status
        project = Project.objects.filter(active=2, id=id).first()
        batch = []
        if b_id:
            batch = Batch.objects.filter(id = b_id)
            if batch.exists() :
                batch = [batch.first().component.id]
       
        if project:
            # Check if the project has any components associated with it
            if project.component.exists():
                component = project.component.all()
                # serializer = ComponentSerializer(component ,many=True)
                serializer = ProjectComponentSerializer(component, context ={"select": batch } ,many=True)
                response, sts = {'status': 2, "data": serializer.data}, status.HTTP_200_OK
            else:
                response, sts = {'status': 0, "msg": "No components associated with this project"}, status.HTTP_200_OK
        else:
            response, sts = {'status': 0, "msg": "Project ID does not exist"}, status.HTTP_200_OK

        return Response(response, status=sts)
    
# Project Component list apis : Dropdown for Project add / edit page (Multiselect)
class ProjectComponentListView(APIView):
    def post(self, request, id=None, *args, **kwargs):
        # Retrieve the project with the given id and active status
        component = Component.objects.filter(active=2)
        project = Project.objects.filter(id = id)
        if project:
            project = project.first().component.values_list('id',flat=True)
        if component:
            # Check if the project has any components associated with it
                serializer = ProjectComponentSerializer(component,context={"select":project}, many=True)
                response, sts = {'status': 2, "data": serializer.data}, status.HTTP_200_OK
        else:
            response, sts = {'status': 0, "msg": "Project ID does not exist"}, status.HTTP_200_OK

        return Response(response, status=sts)




from django.shortcuts import get_object_or_404
class ProjectCreateUpdateApiViews(APIView):
    # permission_classes = [IsAuthenticated] # Uncomment if using JWT authentication

    def post(self, request):
        id = request.data.get('id', None)
        data = request.data.copy()
        if 'component' in data:
            component_data = data.get('component')
            try:
                component_data = [int(x) for x in component_data.split(",")]
            except:
                component_data = []
            data.setlist('component', component_data)

        if id:
            # Update existing content
            content_instance = get_object_or_404(Project, id=id)
            serializer = ProjectFormsSerializer(content_instance, data=data, partial=True)
            if serializer.is_valid():
                serializer.save()
                response , sts = {'status': 2, 'data': serializer.data},status.HTTP_200_OK
            else:
                response , sts = {'status': 0, 'msg': serializer.errors}, status.HTTP_203_NON_AUTHORITATIVE_INFORMATION
        else:
            # Create new content

            serializer = ProjectFormsSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                response , sts = {'status': 2, 'data': serializer.data} , status.HTTP_201_CREATED
            else:
                response, sts = {'status': 0, 'msg': serializer.errors} , status.HTTP_203_NON_AUTHORITATIVE_INFORMATION
            
        return Response(response, status=sts)

##### Donor API #####
class DonorListAPIView(APIView):
    # permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination
    def post(self, request, *args, **kwargs):
        donor_id = request.data.get('donor_id')
        search = request.data.get('search')
        response_data = {}
        response_status = status.HTTP_200_OK
        try:
            donor_data = Donor.objects.filter().order_by('-id')
            content_type=ContentType.objects.get_for_model(Donor).model
            if donor_id:
                donor_data = donor_data.filter(id=donor_id)
                if donor_data.exists():
                    serializer = DonorAPISerializer(donor_data, many=True)
                    response_data = {'status': 2, "data": serializer.data}
                else:
                    response_data = {'status': 0, 'msg': 'Invalid ID'}
                    # response_status = status.HTTP_404_NOT_FOUND
            elif search:
                donor_data = donor_data.filter(name__icontains=search)
                if donor_data.exists():
                    serializer = DonorAPISerializer(donor_data, many=True)
                    response_data = {'status': 2, "data": serializer.data}
                else:
                    response_data = {'status': 0, 'msg': 'No Serach Results'}
                    # response_status = status.HTTP_404_NOT_FOUND
            else:
                paginator = self.pagination_class()
                page = paginator.paginate_queryset(donor_data, request)
                if page is not None:
                    serializer = DonorAPISerializer(page, many=True)
                    return paginator.get_paginated_response({"status": 2, 'content_type':content_type, 'data': serializer.data})
                    # response_data = {"status": 2, 'data': serializer.data}
                else:
                    response_data = {'status': 2, 'data': []}
        except Exception as e:
            response_data = {'status': 0, "msg": str(e)}
        return Response(response_data, status=response_status)
    
class DonorCreateUpdateAPIView(APIView):
    # permission_classes = [IsAuthenticated] # Uncomment if using JWT authentication
    def post(self, request):
        donor_id = request.data.get('id', None)
        response_data = {}
        response_status = status.HTTP_200_OK
        if donor_id:
            # Update existing content
            donor_instance = get_object_or_404(Donor, id=donor_id)
            serializer = DonorAPISerializer(donor_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                response_data = {'status': 2, 'data': serializer.data}
            else:
                response_data = {'status': 0, 'msg': serializer.errors}
                # response_status = status.HTTP_400_BAD_REQUEST
        else:
            # Create new content
            serializer = DonorAPISerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                response_data = {'status': 2, 'data': serializer.data}
                # response_status = status.HTTP_201_CREATED
            else:
                response_data = {'status': 0, 'msg': serializer.errors}
                # response_status = status.HTTP_400_BAD_REQUEST
        return Response(response_data, status=response_status)
    
##### Component API #####
class ComponentListAPIView(APIView):
    # permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination
    def post(self, request, *args, **kwargs):
        component_id = request.data.get('component_id')
        search = request.data.get('search')
        response_data = {}
        response_status = status.HTTP_200_OK
        try:
            component_data = Component.objects.filter().order_by('id')
            content_type=ContentType.objects.get_for_model(Component).model
            if component_id:
                component_data = component_data.filter(id=component_id)
                if component_data.exists():
                    serializer = ComponentAPISerializer(component_data, many=True)
                    response_data = {'status': 2, "data": serializer.data}
                else:
                    response_data = {'status': 0, 'msg': 'Invalid ID'}
            elif search:
                component_data = component_data.filter(name__icontains = search)
                if component_data.exists():
                    serializer = ComponentListSerializer(component_data, many=True)
                    response_data = {'status': 2, "data": serializer.data}
                else:
                    response_data = {'status': 0, 'msg': 'No search result'}
                    # response_status = status.HTTP_404_NOT_FOUND
            else:
                paginator = self.pagination_class()
                page = paginator.paginate_queryset(component_data, request)
                if page is not None:
                    serializer = ComponentListSerializer(page, many=True)
                    return paginator.get_paginated_response({"status": 2, 'content_type' : content_type, 'data': serializer.data})
                    # response_data = {"status": 2, 'data': serializer.data}
                else:
                    response_data = {'status': 2, 'data': []}
        except Exception as e:
            response_data = {'status': 0, "msg": str(e)}
        return Response(response_data, status=response_status)
    
class ComponentCreateUpdateAPIView(APIView):
    # permission_classes = [IsAuthenticated] # Uncomment if using JWT authentication
    def post(self, request):
        component_id = request.data.get('id', None)
        response_data = {}
        response_status = status.HTTP_200_OK
        if component_id:
            # Update existing content
            component_instance = get_object_or_404(Component, id=component_id)
            serializer = ComponentAPISerializer(component_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                response_data = {'status': 2, 'data': serializer.data}
            else:
                response_data = {'status': 0, 'msg': serializer.errors}
                # response_status = status.HTTP_400_BAD_REQUEST
        else:
            # Create new content
            serializer = ComponentAPISerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                response_data = {'status': 2, 'data': serializer.data}
                # response_status = status.HTTP_201_CREATED
            else:
                response_data = {'status': 0, 'msg': serializer.errors}
                # response_status = status.HTTP_400_BAD_REQUEST
        return Response(response_data, status=response_status)

# Projectdonor list 
class ProjectDonorListView(APIView):
    pagination_class = CustomPagination

    def post(self, request, *args, **kwargs):
        project_id = request.data.get('project_id')
        search = request.data.get('search')
        response_data = {}
        response_status = status.HTTP_200_OK

        try:
            if project_id:
                project = Project.objects.filter(id=project_id).first()
                if project:
                    donors = project.donor.all()
                    serializer = ProjDonorAPISerializer(donors, many=True)
                    response_data = {'status': 2,'project_id': project_id,'donors': serializer.data}
                else:
                    response_data = {'status': 0, 'msg': 'Invalid project ID'}
            elif search:
                projects = Project.objects.filter(name__icontains=search)
                project_donor_data = []
                for project in projects:
                    donors = project.donor.all()
                    serializer = ProjDonorAPISerializer(donors, many=True)
                    project_donor_data.append({'project_id': project.id,'donors': serializer.data})
                
                paginator = self.pagination_class()
                page = paginator.paginate_queryset(project_donor_data, request)
                if page is not None:
                    return paginator.get_paginated_response({'status': 2,'data': page})

                response_data = {'status': 2, 'data': project_donor_data}
            else:
                projects = Project.objects.all()
                project_donor_data = []
                for project in projects:
                    donors = project.donor.all()
                    serializer = ProjDonorAPISerializer(donors, many=True)
                    project_donor_data.append({'project_id': project.id,'donors': serializer.data})
                
                paginator = self.pagination_class()
                page = paginator.paginate_queryset(project_donor_data, request)
                if page is not None:
                    return paginator.get_paginated_response({'status': 2,'data': page})

                response_data = {'status': 2, 'data': project_donor_data}
                
        except Exception as e:
            response_data = {'status': 0, 'msg': str(e)}
            response_status = status.HTTP_500_INTERNAL_SERVER_ERROR

        return Response(response_data, status=response_status)


class ProjDonorMapAPIView(APIView):
    
    def post(self, request):
        project_id = request.data.get('project_id')
        donor_ids = request.data.get('donor_ids', [])
        print(donor_ids , "-+++++++++---")
        # donor_ids = [int(x) for x in donor_ids if x.isdigit()]
        try:
            donor_ids =  [int(x) for x in donor_ids.split(",")]
        except:
            donor_ids = []

        # print(donor_ids , "-----------")
        # if not donor_ids:
        #     return Response({'status': 0, 'msg': 'donor_ids are required.'}, status=status.HTTP_400_BAD_REQUEST)

        project = get_object_or_404(Project, id=project_id)

        donors = Donor.objects.filter(id__in=donor_ids)
        error_stack = f"{donor_ids} -- {donors}"
        logging.error(error_stack)
        # if not donors.count() == len(donor_ids):
        #     project.donor.clear()
        #     return Response({'status': 0, 'msg': 'Some donor IDs are invalid.'}, status=status.HTTP_203_NON_AUTHORITATIVE_INFORMATION)
            # response_data = {'status': 2, 'project_id': project_id, 'donors': donor_ids}
            # return Response(response_data, status=status.HTTP_200_OK)

        serializer = ProjDonorMapSerializer(project, data={'donors': donor_ids}, partial=True)
        if serializer.is_valid():
            serializer.save()
            response_data = {'status': 2, 'project_id': project_id, 'donors': donor_ids}
            return Response(response_data, status=status.HTTP_200_OK)
        else:
            return Response({'status': 0, 'msg': 'Invalid data.'}, status=status.HTTP_203_NON_AUTHORITATIVE_INFORMATION)
        # return Response({'status': 0, 'msg': 'Invalid data.'}, status=status.HTTP_400_BAD_REQUEST)


class ProjPmApmListView(APIView):
    pagination_class = CustomPagination

    def post(self, request, *args, **kwargs):
        project_id = request.data.get('project_id')
        search = request.data.get('search')
        response_data = {}
        response_status = status.HTTP_200_OK

        try:
            if project_id:
                project = get_object_or_404(Project, id=project_id)
                pm_users = project.pm.values_list('id', flat= True)
                apm_users = project.apm.values_list('id', flat= True)
                user = User.objects.filter(is_active = True)

                pm_serializer = PmApmAPISerializer(user.filter(groups = 6),context= {"pm":pm_users}, many=True)
                apm_serializer = PmApmAPISerializer(user.filter(groups = 7),context= {"apm":apm_users}, many=True)

                response_data = {'status': 2,'project_id': project_id,'pm_users': pm_serializer.data,'apm_users': apm_serializer.data}


        except Exception as e:
            response_data = {'status': 0, 'msg': str(e)}
            response_status = status.HTTP_500_INTERNAL_SERVER_ERROR

        return Response(response_data, status=response_status)
    

#Staff Mapping
class ProjPmApmMapAPIView(APIView):
    
    def post(self, request):
        project_id = request.data.get('project_id')
        pm_ids = request.data.get('pm_ids', [])
        apm_ids = request.data.get('apm_ids', [])

        try:
            pm_ids = [int(x) for x in pm_ids.split(",")]
        except:
            pm_ids = []

        try:
            apm_ids = [int(x) for x in apm_ids.split(",")]
        except:
            apm_ids = []

        project = get_object_or_404(Project, id=project_id)

        pm_users = User.objects.filter(id__in=pm_ids)
        apm_users = User.objects.filter(id__in=apm_ids)

        serializer = ProjPmApmMapSerializer(project, data={'pm': pm_ids, 'apm': apm_ids}, partial=True)

        if serializer.is_valid():
            serializer.save()
            response_data = {'status': 2, 'project_id': project_id, 'pm': pm_ids, 'apm': apm_ids}
            return Response(response_data, status=status.HTTP_200_OK)
        else:
            return Response({'status': 0, 'msg': 'Invalid data.'}, status=status.HTTP_400_BAD_REQUEST)

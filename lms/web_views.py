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
from django.db.models import Q
from django.views import View
from user_profile.web_views import *
from lms.forms import ContentForm, ContentAddForm, QuestionForm, ChoiceForm, DonorForm, ComponentForm, UserEditForm, TemplateForm, TrainerForm
from survey.models import *
from project.models import *
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.utils import timezone
from django.contrib.auth import update_session_auth_hash
# Create your views here.

pg_size = 10

# Common api for content list and contain details
class ContentListAPIView(CustomizeError, APIView):
    # permission_classes = [IsAuthenticated] # JWT authentication
    pagination_class = CustomPagination  # Specify the pagination class
    def post(self, request, *args, **kwargs):
        content_id = request.POST.get('c_id')
        search = request.data.get('search')
        try:
            contains = Content.objects.filter().order_by('-id')
            content_type=ContentType.objects.get_for_model(Content).model
            if content_id:
                contains = contains.filter( id = content_id)
                serializer = ContentSerializer(contains, many=True)
            else:
                if search:
                    contains = Content.objects.filter(Q(name__icontains=search) |  Q(tags__name__in=[search]))
                paginator = self.pagination_class()
                page = paginator.paginate_queryset(contains, request)
                if page is not None:
                    serializer = ContentListSerializer(page, many=True)
                    return paginator.get_paginated_response({"status": 2,'content_type': content_type ,'data': serializer.data,})
            responce , sts= {'status':2 ,"data": serializer.data} , status.HTTP_200_OK
        except Exception as e:
            responce , sts= {'status':0 ,"msg": str(e)} , status.HTTP_200_OK
        return Response(responce , status = sts)
    
class ContentCreateUpdateAPIView(APIView):
    # permission_classes = [IsAuthenticated] # Uncomment if using JWT authentication

    def post(self, request):
        content_id = request.data.get('id', None)
        
        if content_id:
            # Update existing content
            content_instance = get_object_or_404(Content, id=content_id)
            serializer = ContentSerializer(content_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                response = {'status': 2, 'data': serializer.data}
                return Response(response, status=status.HTTP_200_OK)
            else:
                response = {'status': 0, 'msg': serializer.errors}
                return Response(response, status=status.HTTP_400_BAD_REQUEST)
        else:
            # Create new content
            serializer = ContentSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                response = {'status': 2, 'data': serializer.data}
                return Response(response, status=status.HTTP_201_CREATED)
            else:
                response = {'status': 0, 'msg': serializer.errors}
                return Response(response, status=status.HTTP_400_BAD_REQUEST)


# Batch List 
class BatchListAPIView(CustomizeError, APIView):
    # permission_classes = [IsAuthenticated] # JWT authentication
    pagination_class = CustomPagination  # Specify the pagination class
    def post(self, request, *args, **kwargs):
        id = request.POST.get('batch_id')
        project_id = request.POST.get('project_id', None)
        component = ""
        try:
            batch_obj = Batch.objects.filter().order_by('-id')
            content_type = ContentType.objects.get_for_model(Batch).model
            if id:
                batch_obj = batch_obj.filter( id = id)
                # component = batch_obj.first().project.component.name
                serializer = BatchDetailSerializer(batch_obj, many=True)
                responce , sts= {'status':2 ,"content_type":content_type ,"data": serializer.data} , status.HTTP_200_OK
            elif project_id:
                batch_obj = batch_obj.filter( project_id = project_id)
                # if batch_obj:
                    # component = batch_obj.first().project.component.name
                serializer = BatchProjectSerializer(batch_obj, many=True)
                responce , sts= {'status':2 ,"content_type":content_type ,"data": serializer.data} , status.HTTP_200_OK
            else:
                paginator = self.pagination_class()
                page = paginator.paginate_queryset(batch_obj, request)
                if page is not None:
                    serializer = BatchListSerializer(page, many=True)
                    return paginator.get_paginated_response({"status": 2,"content_type":content_type ,'data': serializer.data})
            
        except Exception as e:
            responce , sts= {'status':0 ,"msg": str(e)} , status.HTTP_200_OK
        return Response(responce , status = sts)




# Batch Creation / Update api

class BatchCreateUpdateApiViews(APIView):
    # permission_classes = [IsAuthenticated] # Uncomment if using JWT authentication

    def post(self, request):
        id = request.data.get('id', None)
        data = request.data.copy()
        if 'boundary' in data:
            boundary_data = data.get('boundary')
            try:
                boundary_data = [int(x) for x in boundary_data.split(",")]
            except:
                boundary_data = []
            data.setlist('boundary', boundary_data)

        if 'tags' in data:
            tags_data = data.get('tags')
            try:
                tags_data = [str(x) for x in tags_data.split(",")]
            except:
                tags_data = []
            data.setlist('tags', tags_data)
        
        if id:
            # Update existing content
            content_instance = get_object_or_404(Batch, id=id)
            serializer = BatchFormsSerializer(content_instance, data=data, partial=True)
            if serializer.is_valid():
                serializer.save()
                response , sts = {'status': 2, 'data': serializer.data},status.HTTP_200_OK
            else:
                response , sts = {'status': 0, 'msg': serializer.errors}, status.HTTP_203_NON_AUTHORITATIVE_INFORMATION
        else:
            # Create new content
            serializer = BatchFormsSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                response , sts = {'status': 2, 'data': serializer.data} , status.HTTP_201_CREATED
            else:
                response, sts = {'status': 0, 'msg': serializer.errors} , status.HTTP_203_NON_AUTHORITATIVE_INFORMATION
            
        return Response(response, status=sts)


#Administration Config   
class ContentListing(View):
    def get(self, request, *args, **kwargs):
        search_query = request.GET.get('search', '').strip()
        form = ContentForm()  
        contents = Content.objects.order_by('-id')
        
        if search_query:
            contents = contents.filter(name__icontains=search_query)

        content_data = []
        for content in contents:
            content_data.append({
                'id': content.id,
                'name': content.name,
                'type': content.get_type_display(),
                'major_version': content.major_version,
                'minor_version': content.minor_version,
                'duration': content.duration,
                'tags': ', '.join([tag.name for tag in content.tags.all()]),
                'active': content.active
            })

        paginated_data = get_pagination(request, content_data, pg_size)  
        display_page_range = range(max(paginated_data.number - 2, 1), min(paginated_data.number + 3, paginated_data.paginator.num_pages + 1))

        context = {
            'data': paginated_data,
            'display_page_range': display_page_range,
            'form': form,
            'contents': contents,
            'heading': 'Content Master',
            'pageview': 'Content Master',
            'search_query': search_query,
        }
        return render(request, 'admin/contentlist.html', context)

class ContentAddView(View):
    def get(self, request, *args, **kwargs):
        form = ContentAddForm()
        context = {
            'form': form,
            'heading': 'Add Content',
            'pageview': 'Content List',
        }
        return render(request, 'admin/content_add.html', context)

    def post(self, request, *args, **kwargs):
        form = ContentAddForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('web-contentlist')  
        
        else:
            print(form.errors)
            context = {
                'form': form,
                'heading': 'Add Content',
                'pageview': 'Content List',
            }
            return render(request, 'admin/content_add.html', context)
        
class ContentEditView(View):
    def get(self, request, pk, *args, **kwargs):
        content = get_object_or_404(Content, pk=pk)
        form = ContentAddForm(instance=content)
        context = {
            'form': form,
            'heading': 'Edit Content',
            'pageview': 'Content List',
            'content': content
        }
        return render(request, 'admin/content_edit.html', context)

    def post(self, request, pk, *args, **kwargs):
        content = get_object_or_404(Content, pk=pk)
        form = ContentAddForm(request.POST, request.FILES, instance=content)
        if form.is_valid():
            instance = form.save(commit=False)
            if 'file' in request.FILES:
                instance.file = request.FILES['file']
            instance.save()
            return redirect('web-contentlist')
        else:
            print(form.errors)
            context = {
                'form': form,
                'heading': 'Edit Content',
                'pageview': 'Content List',
                'content': content
            }
            return render(request, 'admin/content_edit.html', context)
           
class ContentDetail(View):
    def get(self, request, id):
        con_detail = get_object_or_404(Content, id=id)
        context = {
            'heading': 'Content Detail',
            'con_detail': con_detail,
        }
        return render(request, 'admin/content_detail.html', context)
    
class DeleteContent(View):
    def get(self, request, pk):
        content = get_object_or_404(Content, pk=pk)
        if content.active == 2:
            content.active = 0  # Deactivate
        else:
            content.active = 2  # Activate
        content.save()
        return redirect('web-contentlist')
    
class QuestionListing(View):
    def get(self, request, *args, **kwargs):
        search_query = request.GET.get('search', '').strip()
        form = QuestionForm()  
        questions = MasterQuestion.objects.order_by('-id')
        
        if search_query:
            questions = questions.filter(text__icontains=search_query)

        question_data = []
        for question in questions:
            question_data.append({
                'id': question.id,
                'name': question.text,
                'type': question.get_qtype_display(),
                'score': question.score,
                'active': question.active
            })

        paginated_data = get_pagination(request, question_data, pg_size)  
        display_page_range = range(max(paginated_data.number - 2, 1), min(paginated_data.number + 3, paginated_data.paginator.num_pages + 1))

        context = {
            'data': paginated_data,
            'display_page_range': display_page_range,
            'form': form,
            'heading': 'Question Master',
            'pageview': 'Question Master',
            'search_query': search_query,
        }
        return render(request, 'admin/questionlist.html', context)
    
class QuestionAddEditView(View):
    def get(self, request, *args, **kwargs):
        pk = kwargs.get('pk')
        if pk:
            question = get_object_or_404(MasterQuestion, pk=pk)
            form = QuestionForm(instance=question)
            heading = 'Edit Question'
        else:
            form = QuestionForm()
            heading = 'Add Question'
        
        context = {
            'form': form,
            'heading': heading,
            'pageview': 'Question List',
            'qtype_choices': MasterQuestion._meta.get_field('qtype').choices,
            'validation_choices': MasterQuestion._meta.get_field('validation').choices,
            # 'active': MasterQuestion._meta.get_field('active').choices
        }
        return render(request, 'admin/question_add_edit.html', context)

    def post(self, request, *args, **kwargs):
        pk = kwargs.get('pk')
        if pk:
            question = get_object_or_404(MasterQuestion, pk=pk)
            form = QuestionForm(request.POST, instance=question)
        else:
            form = QuestionForm(request.POST)

        if form.is_valid():
            question = form.save(commit=False)
            question.active = 2  # Set 'active' field to active (custom logic)
            question.save()  # Save the question instance first

            form.save_m2m()  # Ensure many-to-many fields are saved, including tags

            return redirect('web-questionlist')
        else:
            print(form.errors)

        context = {
            'form': form,
            'heading': 'Edit Question' if pk else 'Add Question',
            'pageview': 'Question List',
            'qtype_choices': MasterQuestion._meta.get_field('qtype').choices,
            'validation_choices': MasterQuestion._meta.get_field('validation').choices,
        }
        return render(request, 'admin/question_add_edit.html', context)

class QuestionDetail(View):
    def get(self, request, id):
        question_detail = get_object_or_404(MasterQuestion, id=id)
        context = {
            'heading': 'Question Detail',
            'qstn_detail': question_detail,
        }
        return render(request, 'admin/question_detail.html', context)

class DeleteQuestion(View):
    def get(self, request, pk):
        question = get_object_or_404(MasterQuestion, pk=pk)
        if question.active == 2:  
            question.active = 0  
        else:
            question.active = 2  
        question.save()
        return redirect('web-questionlist')

class QuestionChoicesListView(View):
    def get(self, request, question_id):
        question = get_object_or_404(MasterQuestion, id=question_id)
        choices = MasterChoice.objects.filter(question=question).order_by('-id')

        context = {
            'question': question,
            'choices': choices,
            'heading': 'Add Choices',
            'pageview': 'Question List'
        }
        return render(request, 'admin/qstn_choice_list.html', context)

class ChoiceAddEditView(View):
    def get(self, request, question_id, choice_id=None):
        question = get_object_or_404(MasterQuestion, id=question_id)
        if choice_id:
            choice = get_object_or_404(MasterChoice, id=choice_id)
            form = ChoiceForm(instance=choice)
            heading = 'Edit Choice'
        else:
            form = ChoiceForm()
            heading = 'Add Choice'
        
        context = {
            'form': form,
            'question': question,
            'active': MasterChoice._meta.get_field('active').choices,
            'heading': heading,
        }
        return render(request, 'admin/add_choice.html', context)

    def post(self, request, question_id, choice_id=None):
        question = get_object_or_404(MasterQuestion, id=question_id)
        if choice_id:
            choice = get_object_or_404(MasterChoice, id=choice_id)
            form = ChoiceForm(request.POST, instance=choice)
        else:
            form = ChoiceForm(request.POST)
        
        if form.is_valid():
            choice = form.save(commit=False)
            choice.question = question
            choice.save()
            return redirect('web-qstn-choices', question_id=question_id)
        else:
            print(form.errors)
        
        context = {
            'form': form,
            'question': question,
            'active': MasterChoice._meta.get_field('active').choices,
            'heading': 'Edit Choice' if choice_id else 'Add Choice',
        }
        return render(request, 'admin/add_choice.html', context)

class DonorListingView(View):
    def get(self, request, *args, **kwargs):
        search_query = request.GET.get('search', '').strip()
        form = DonorForm()  
        donors = Donor.objects.prefetch_related('project_set').order_by('-id')  

        if search_query:
            donors = donors.filter(name__icontains=search_query)

        donor_data = []
        for donor in donors:
            projects = donor.project_set.all()  # Access related projects
            project_names = ', '.join([project.name for project in projects])
            donor_data.append({
                'id': donor.id,
                'name': donor.name,
                'contact_no': donor.contact_no,
                'contact_no2': donor.contact_no2,
                'contact_person_name': donor.contact_person_name,
                'email': donor.email,
                'projects': project_names,
                'active': donor.active
            })

        paginated_data = get_pagination(request, donor_data, pg_size)  
        display_page_range = range(max(paginated_data.number - 2, 1), min(paginated_data.number + 3, paginated_data.paginator.num_pages + 1))

        context = {
            'data': paginated_data,
            'display_page_range': display_page_range,
            'form': form,
            'donors': donors,
            'heading': 'Donor List',
            'pageview': 'Donor List',
            'search_query': search_query,
        }
        return render(request, 'admin/donorlist.html', context)

class DonorAddEditView(View):
    def get(self, request, *args, **kwargs):
        pk = kwargs.get('pk')
        if pk:
            donor = get_object_or_404(Donor, pk=pk)
            form = DonorForm(instance=donor)
            heading = 'Edit Donor'
        else:
            form = DonorForm()
            heading = 'Add Donor'
        
        context = {
            'form': form,
            'heading': heading,
            'pageview': 'Donor List'
        }
        return render(request, 'admin/donor_add_edit.html', context)

    def post(self, request, *args, **kwargs):
        pk = kwargs.get('pk')
        if pk:
            donor = get_object_or_404(Donor, pk=pk)
            form = DonorForm(request.POST, instance=donor)
        else:
            form = DonorForm(request.POST)
        
        if form.is_valid():
            donor = form.save(commit=False)  
            donor.active = 2  
            donor.modified_by = request.user  
            donor.save()  
            
            return redirect('web-donorlist')
        
        context = {
            'form': form,
            'heading': 'Edit Donor' if pk else 'Add Donor',
            'pageview': 'Donor List'
        }
        return render(request, 'admin/donor_add_edit.html', context)
    
class DeleteDonor(View):
    def get(self, request, pk):
        donor = get_object_or_404(Donor, pk=pk)
        if donor.active == 2:
            donor.active = 0
        else:
            donor.active = 2
        donor.save()
        return redirect('web-donorlist')

class UserListing(View):
    def get(self, request, *args, **kwargs):
        search_query = request.GET.get('search', '').strip()
        users = User.objects.all().order_by('-id').prefetch_related('groups')
        if search_query:
            users = users.filter(Q(username__icontains=search_query) | Q(groups__name__icontains=search_query))
        user_data = []
        for user in users:
            user_roles = user.groups.all() 
            roles = ', '.join([role.name for role in user_roles])  
            user_data.append({
                'id': user.id,
                'username': user.username,
                'name': user.first_name,
                'roles': roles,
                'last_login': user.last_login,
                'is_active': user.is_active
            })

        paginated_data = get_pagination(request, user_data, pg_size)
        display_page_range = range(max(paginated_data.number - 2, 1), min(paginated_data.number + 3, paginated_data.paginator.num_pages + 1))

        form = UserCreationForm() 
        roles = Group.objects.all()
        context = {
            'data': paginated_data,
            'display_page_range': display_page_range,
            'heading': 'User List',
            'pageview': 'User List',
            'form': form,
            'roles': roles,
            'search_query': search_query,
        }
        return render(request, 'admin/userlist.html', context)
    
class UserAddView(View):
    def get(self, request, *args, **kwargs):
        form = UserCreationForm()
        context = {
            'form': form,
            'users': User.objects.all(),  
            'heading': 'Add User',
            'pageview': 'User List',
            'roles': Group.objects.all(),
            'tot_exm_passed_choices': UserProfile._meta.get_field('tot_exm_passed').choices,
        }
        return render(request, 'admin/user_add.html', context)

    def post(self, request, *args, **kwargs):
        active = 2
        form = UserCreationForm(request.POST)
        if form.is_valid():
            username = request.POST.get('username') 
            first_name = request.POST.get('first_name')
            password1 = request.POST.get('password1')
            password2 = request.POST.get('password2')
            role_ids = request.POST.getlist('role')  
            contact_number = request.POST.get('contact_no')
            tot_exm_passed = request.POST.get('tot_exm_passed')

            user = form.save(commit=False)
            user.username = username
            user.email = username  
            user.first_name = first_name
            user.set_password(password1)
            user.last_login = timezone.now()  
            user.save()

            if role_ids:
                roles = Group.objects.filter(id__in=role_ids)
                user.groups.set(roles) 
    
            UserProfile.objects.create(user=user, contact_number=contact_number, modified_by=request.user, active=active, tot_exm_passed=tot_exm_passed)
    
            return redirect('web-user')  
        else:
            context = {
                'form': form,
                'users': User.objects.all(),  
                'heading': 'Add User',
                'pageview': 'User List',
                'roles': Group.objects.all(),
                'tot_exm_passed_choices': UserProfile._meta.get_field('tot_exm_passed').choices
            }
            return render(request, 'admin/user_add.html', context)

class UserEditView(View):
    def get(self, request, pk, *args, **kwargs):
        user = get_object_or_404(User, pk=pk)
        profile = get_object_or_404(UserProfile, user=user)
        form = UserEditForm(instance=user)
        context = {
            'form': form,
            'user': user,
            'profile': profile,
            'roles': Group.objects.all(),
            'tot_exm_passed_choices': UserProfile._meta.get_field('tot_exm_passed').choices,
            'selected_roles': user.groups.values_list('id', flat=True),
            'selected_tot_exm_passed': profile.tot_exm_passed
        }
        return render(request, 'admin/user_edit.html', context)

    def post(self, request, pk, *args, **kwargs):
        user = get_object_or_404(User, pk=pk)
        profile = get_object_or_404(UserProfile, user=user)
        form = UserEditForm(request.POST, instance=user)
        if form.is_valid():
            username = request.POST.get('username')
            first_name = request.POST.get('first_name')
            role_ids = request.POST.getlist('role')
            contact_number = request.POST.get('contact_no')
            print(contact_number, '++++++++++++')
            tot_exm_passed = request.POST.get('tot_exm_passed')

            user.username = username
            user.first_name = first_name
            user.save()

            if role_ids:
                roles = Group.objects.filter(id__in=role_ids)
                user.groups.set(roles)

            profile.contact_number = contact_number
            print(profile.contact_number, '===========')
            profile.tot_exm_passed = tot_exm_passed
            profile.save()

            return redirect('web-user')
        else:
            context = {
                'form': form,
                'user': user,
                'profile': profile,
                'roles': Group.objects.all(),
                'tot_exm_passed_choices': UserProfile._meta.get_field('tot_exm_passed').choices,
                'selected_roles': user.groups.values_list('id', flat=True),
                'selected_tot_exm_passed': profile.tot_exm_passed
            }
            return render(request, 'admin/user_edit.html', context)
        
class UserDetail(View):
    def get(self, request, id):
        user_detail = get_object_or_404(User, id=id)
        context = {
            'heading': 'User Detail',
            'user_detail': user_detail,
        }
        return render(request, 'admin/user_detail.html', context)
    
class UserPasswordChange(View):
    def get(self, request, id):
        user = get_object_or_404(User, id=id)
        form = PasswordChangeForm(user=user)
        context = {
            'heading': 'Change Password',
            'user': user,
            'form': form,
        }
        return render(request, 'admin/reset_password.html', context)

    def post(self, request, id):
        user = get_object_or_404(User, id=id)
        form = PasswordChangeForm(user=user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user) 
            return redirect('web-user')
        context = {
            'heading': 'Change Password',
            'user': user,
            'form': form,
        }
        return render(request, 'admin/reset_password.html', context)

class ActivateDeactivateUser(View):
    def get(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        
        if user.is_active:
            user.is_active = False
        else:
            user.is_active = True
        
        user.save()
        return redirect('web-user')
       
class ComponentListing(View):
    def get(self, request, *args, **kwargs):
        search_query = request.GET.get('search', '').strip()
        components = Component.objects.order_by('id')

        if search_query:
            components = components.filter(name__icontains=search_query)

        component_data = []
        for component in components:
            component_data.append({
                'id': component.id,
                'name': component.name,
                'trainee_type': component.trainee_type.name if component.trainee_type else '',
                'descriptions': component.descriptions,
                'active': component.active
            })

        paginated_data = get_pagination(request, component_data, pg_size)  
        display_page_range = range(max(paginated_data.number - 2, 1), min(paginated_data.number + 3, paginated_data.paginator.num_pages + 1))

        context = {
            'data': paginated_data,
            'display_page_range': display_page_range,
            'components': components,
            'heading': 'Component Master',
            'pageview': 'Component Master',
            'search_query': search_query,
        }
        return render(request, 'admin/componentlist.html', context)

class ComponentAddEditView(View):
    def get(self, request, *args, **kwargs):
        pk = kwargs.get('pk')
        if pk:
            component = get_object_or_404(Component, pk=pk)
            form = ComponentForm(instance=component)
            heading = 'Edit Component'
        else:
            form = ComponentForm()
            heading = 'Add Component'
        
        trainee_types = MasterLookUp.objects.filter(parent_id=4).values_list('id', 'name')

        context = {
            'form': form,
            'heading': heading,
            'pageview': 'Component List',
            'trainee_types': trainee_types
        }
        return render(request, 'admin/component_add_edit.html', context)

    def post(self, request, *args, **kwargs):
        pk = kwargs.get('pk')
        if pk:
            component = get_object_or_404(Component, pk=pk)
            form = ComponentForm(request.POST, instance=component)
        else:
            form = ComponentForm(request.POST)
        
        if form.is_valid():
            component = form.save(commit=False)
            component.active = 2
            component.modified_by = request.user
            component.save()
            return redirect('web-complist')   
        
        trainee_types = MasterLookUp.objects.filter(parent_id=4).values_list('id', 'name')

        context = {
            'form': form,
            'heading': 'Edit Component' if pk else 'Add Component',
            'pageview': 'Component List',
            'trainee_types': trainee_types
        }
        return render(request, 'admin/component_add_edit.html', context)

class ComponentDetail(View):
    def get(self, request, id):
        comp_detail = get_object_or_404(Component, id=id)
        context = {
            'heading': 'Component Detail',
            'comp_detail': comp_detail,
        }
        return render(request, 'admin/component_detail.html', context)
    
class DeleteComponent(View):
    def get(self, request, pk):
        component = get_object_or_404(Component, pk=pk)
        component.active = 0 if component.active == 2 else 2
        component.save()
        return redirect('web-complist')
    
class TemplateListingView(View):
    def get(self, request, *args, **kwargs):
        search_query = request.GET.get('search', '').strip()
        form = TemplateForm()  
        training_masters = TrainingMaster.objects.all().order_by('-id')  

        if search_query:
            training_masters = training_masters.filter(name__icontains=search_query)

        training_master_data = []
        for training_master in training_masters:
            training_master_data.append({
                'id': training_master.id,
                'template_name': training_master.name,
                'component': training_master.component.name if training_master.component else '',
                # 'action': training_master.id  
            })

        paginated_data = get_pagination(request, training_master_data, pg_size) 
        display_page_range = range(max(paginated_data.number - 2, 1), min(paginated_data.number + 3, paginated_data.paginator.num_pages + 1))

        context = {
            'data': paginated_data,
            'display_page_range': display_page_range,
            'form': form,
            'training_masters': training_masters,
            'search_query': search_query,
            'heading': 'Template Master',
            'active': training_master.active
        }
        return render(request, 'admin/templatelist.html', context)
    
class TemplateAddEditView(View):
    def get(self, request, *args, **kwargs):
        pk = kwargs.get('pk')
        if pk:
            template = get_object_or_404(TrainingMaster, pk=pk)
            form = TemplateForm(instance=template)
            heading = 'Edit Template'
        else:
            form = TemplateForm()
            heading = 'Add Template'

        components = Component.objects.all()
        context = {
            'form': form,
            'heading': heading,
            'components': components,
            'pageview': 'Template List',
        }
        return render(request, 'admin/template_add_edit.html', context)

    def post(self, request, *args, **kwargs):
        pk = kwargs.get('pk')
        if pk:
            template = get_object_or_404(TrainingMaster, pk=pk)
            form = TemplateForm(request.POST, instance=template)
        else:
            form = TemplateForm(request.POST)

        if form.is_valid():
            template = form.save(commit=False)
            template.modified_by = request.user
            template.active = 2
            template.save()
            return redirect('web-templatelist')  
        else:
            print(form.errors)  
        context = {
            'form': form,
            'heading': 'Edit Template' if pk else 'Add Template',
            'pageview': 'Template List',
        }
        return render(request, 'admin/template_add_edit.html', context)

class DeleteTemplate(View):
    def get(self, request, pk):
        template = get_object_or_404(TrainingMaster, pk=pk)
        template.active = 0 if template.active == 2 else 2
        template.save()
        return redirect('web-templatelist')
    
class TrainerListingView(View):
    def get(self, request, *args, **kwargs):
        search_query = request.GET.get('search', '').strip()
        form = TrainerForm()  
        trainers = Trainer.objects.all().order_by('-id')  

        if search_query:
            trainers = trainers.filter(name__icontains=search_query)

        trainer_data = []
        for trainer in trainers:
            trainer_data.append({
                'id': trainer.id,
                'name': trainer.name,
                'cont_no': trainer.contact_number,
                'topic': trainer.topic,
                'cv': trainer.cv,
                'active': trainer.active
            })

        paginated_data = get_pagination(request, trainer_data, pg_size) 
        display_page_range = range(max(paginated_data.number - 2, 1), min(paginated_data.number + 3, paginated_data.paginator.num_pages + 1))

        context = {
            'data': paginated_data,
            'display_page_range': display_page_range,
            'form': form,
            'trainers': trainers,
            'search_query': search_query,
            'heading': 'External Trainers'
        }
        return render(request, 'admin/trainerlist.html', context)
    
class TrainerAddEditView(View):
    def get(self, request, *args, **kwargs):
        pk = kwargs.get('pk')
        if pk:
            trainer = get_object_or_404(Trainer, pk=pk)
            form = TrainerForm(instance=trainer)
            heading = 'Edit Trainer'
            selected_topics = trainer.topic.values_list('id', flat=True)
        else:
            form = TrainerForm()
            heading = 'Add Trainer'
            selected_topics = []
        
        context = {
            'form': form,
            'heading': heading,
            'pageview': 'Trainer List',
            'topics': Topic.objects.all(),
            'selected_topics': selected_topics,
        }
        return render(request, 'admin/trainer_add_edit.html', context)

    def post(self, request, *args, **kwargs):
        pk = kwargs.get('pk')
        if pk:
            trainer = get_object_or_404(Trainer, pk=pk)
            form = TrainerForm(request.POST, request.FILES, instance=trainer)
        else:
            form = TrainerForm(request.POST, request.FILES)
        
        if form.is_valid():
            trainer = form.save(commit=False)
            trainer.modified_by = request.user
            trainer.trainer_type = 2  
            trainer.pm_approved = 0
            trainer.save()

            topic_ids = request.POST.getlist('topic')
            if topic_ids:
                topics = Topic.objects.filter(id__in=topic_ids)
                trainer.topic.set(topics)
            
            return redirect('web-trainer')
        
        context = {
            'form': form,
            'heading': 'Edit Trainer' if pk else 'Add Trainer',
            'pageview': 'Trainer List',
            'topics': Topic.objects.all(),
        }
        return render(request, 'admin/trainer_add_edit.html', context)
    
class DeleteTrainer(View):
    def get(self, request, pk):
        trainer = get_object_or_404(Trainer, pk=pk)
        if trainer.active == 2:
            trainer.active = 0
        else:
            trainer.active = 2
        trainer.save()
        return redirect('web-trainer')
    
#PM Approval for Ext Trainers
class TrainerApprovalView(View):
    def get(self, request, *args, **kwargs):
        search_query = request.GET.get('search', '').strip()
        trainers = Trainer.objects.all().order_by('-id')  

        if search_query:
            trainers = trainers.filter(name__icontains=search_query)

        paginated_data = get_pagination(request, trainers, pg_size) 
        display_page_range = range(max(paginated_data.number - 2, 1), min(paginated_data.number + 3, paginated_data.paginator.num_pages + 1))

        context = {
            'data': paginated_data,
            'display_page_range': display_page_range,
            'search_query': search_query,
            'heading': 'Ext Trainers Recommendation List',
        }
        return render(request, 'admin/approvelist.html', context)

    def post(self, request, *args, **kwargs):
        approved_trainers = request.POST.getlist('trainer_id')  
        for trainer_id in approved_trainers:
            pm_approved = 1 if request.POST.get(f'pm_approved_{trainer_id}') == 'on' else 0
            
            trainer = Trainer.objects.get(id=trainer_id)
            trainer.pm_approved = pm_approved
            trainer.approved_by = request.user
            trainer.save()

        return redirect('web-trainer-approval')
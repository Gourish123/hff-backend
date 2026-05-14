from django.shortcuts import render, redirect
from django.db import connection
from .models import Component, Project, Donor
from lms.models import Batch
from django.http import JsonResponse
from .models import Boundary
from django.urls import reverse
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import Group, User
from django.contrib import messages
from django.contrib.auth import get_user
from user_profile.models import UserProfile

def return_sql_results(sql):
    cursor = connection.cursor()
    cursor.execute(sql)
    descr = cursor.description
    rows = cursor.fetchall()
    data = [dict(zip([column[0] for column in descr], row)) for row in rows]
    return data

##### Project #####
def base_project_query(request, view=False, list=False, project_id=None):
    where = ""
    if view and project_id:
        where = f"where pp.id = {project_id} "
    query = f"""select pp.id, pp.name as project_name, coalesce(pp.descriptions, '-') as description, pp.start_date, pp.end_date, coalesce(string_agg(distinct pc.name, ', '), '-') as component, coalesce(string_agg(distinct pd.name, ', '), '-') as donor, coalesce(string_agg(distinct mml.name, ', '), '-') as trainee_type, coalesce((select string_agg(distinct mdb.name, ', ') from lms_batch lb left join lms_batch_boundary lbb on lb.id = lbb.batch_id left join masterdata_boundary mdb on mdb.id = lbb.boundary_id where lb.project_id = pp.id), '-') as location from project_project pp left join project_project_component ppc on ppc.project_id = pp.id left join project_component pc on pc.id = ppc.component_id left join project_project_donor ppd on ppd.project_id = pp.id left join project_donor pd on pd.id = ppd.donor_id left join masterdata_masterlookup mml on mml.id = pc.trainee_type_id {where} group by pp.id, pp.name, pp.start_date, pp.end_date order by pp.id desc;"""
    return query

def project_list(request):
    PM_role = False
    if request.session['role'] == 6: #PM
        PM_role = True
    if request.session['role'] == 6: #PM
        user = get_user(request)
        where = f"""WHERE pm_user.id = {user.id}"""
    else:
        where = """"""
    query = f"""SELECT pp.id, pp.status, pp.name AS project_name, COALESCE(pp.descriptions, '-') AS description, pp.start_date, pp.end_date, COALESCE(STRING_AGG(DISTINCT pc.name, ', '), '-') AS component, COALESCE(STRING_AGG(DISTINCT pd.name, ', '), '-') AS donor, COALESCE(STRING_AGG(DISTINCT mml.name, ', '), '-') AS trainee_type, COALESCE((SELECT STRING_AGG(DISTINCT mdb.name, ', ') FROM lms_batch lb left join lms_batch_boundary lbb ON lb.id = lbb.batch_id left join masterdata_boundary mdb ON mdb.id = lbb.boundary_id WHERE lb.project_id = pp.id), '-') AS location FROM project_project pp
    left join project_project_component ppc ON ppc.project_id = pp.id
    left join project_component pc ON pc.id = ppc.component_id
    left join project_project_donor ppd ON ppd.project_id = pp.id
    left join project_donor pd ON pd.id = ppd.donor_id
    left join masterdata_masterlookup mml ON mml.id = pc.trainee_type_id
    left join project_project_pm ppm ON ppm.project_id = pp.id
    left join auth_user pm_user ON pm_user.id = ppm.user_id
    {where}
    group by pp.id, pp.name, pp.start_date, pp.end_date
    order by pp.id DESC;"""
    data = return_sql_results(query)
    # return render(request, 'project/project-list.html', locals())
    return render(request, 'project/project_list.html', locals())

def project_view(request, project_id):
    view = True
    query = base_project_query(request, view=True, project_id=project_id)
    data = return_sql_results(query)[0]
    return render(request, 'project/project_view.html', locals())

def project_add(request):
    component_data = Component.objects.all().order_by('name')
    if request.method == 'POST':
        project_name = request.POST.get('project_name')
        component_ids = request.POST.getlist('component[]')
        project = Project.objects.create(
            name=project_name,
            start_date = request.POST.get('start_date'),
            end_date = request.POST.get('end_date'),
            descriptions = request.POST.get('description'),
            reporting_frequency = request.POST.get('donor_reporting_frequency'),
            staff_count = request.POST.get('staff_count')
            )
        project.component.set(component_ids)
        project.save()
        # return redirect(f'/project/project-add/{project.id}')
        return redirect(f"/project/batch-list/{project.id}/")
    # return render(request, 'project/add-project.html', locals())
    return render(request, 'project/add_project.html', locals())


def project_detail(request, project_id):
    project_detail = True
    project = get_object_or_404(Project, id=project_id)
    component_data = Component.objects.all()
    selected_component_ids = project.component.values_list('id', flat=True) if project else []
    if request.method == 'POST':
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        if end_date < start_date:
            messages.error(request, "End date cannot be earlier than the start date.")
            return redirect(request.path_info)
        project.name = request.POST.get('project_name')
        project.start_date = start_date
        project.end_date = end_date
        project.descriptions = request.POST.get('description')
        donor_reporting_frequency = request.POST.get('donor_reporting_frequency')
        project.reporting_frequency = int(donor_reporting_frequency) if donor_reporting_frequency else None
        project.reporting_frequency = donor_reporting_frequency if donor_reporting_frequency else None
        project.staff_count = request.POST.get('staff_count')
        selected_components = request.POST.getlist('component[]')
        project.component.set(selected_components)
        project.save()
        return redirect('project-list')
    return render(request, 'project/project_details.html', locals())

##### Batch #####
def get_districts(request):
    state_id = request.GET.get('state_id')
    districts = Boundary.objects.filter(parent_id=state_id, boundary_level__id=2)
    district_data = [{"id": dist.id, "name": dist.name} for dist in districts]
    return JsonResponse(district_data, safe=False)

def get_blocks(request):
    district_id = request.GET.get('district_id')
    blocks = Boundary.objects.filter(parent_id=district_id, boundary_level__id=3)
    block_data = [{"id": block.id, "name": block.name} for block in blocks]
    return JsonResponse(block_data, safe=False)

def batch_list(request, project_id):
    PM_role = False
    if request.session['role'] == 6: #PM
        PM_role = True
    project_id = project_id
    project_data = Project.objects.get(id = project_id)
    query = f"""select lb.id, lb.batch_name, coalesce(pc.name, '-') as component, coalesce(string_agg(mdb.name, ', '), '-') as location, coalesce(string_agg(au.username, ', '), '-') as fc, coalesce(string_agg(tau.username, ', '), '-') as tc, lb.staff_count as start_size, 0 as current_size, (case when lb.active = '2' then 'Yet to start' end) as status  from lms_batch lb left join project_component pc on lb.component_id = pc.id left join lms_batch_boundary lmb on lmb.batch_id = lb.id left join masterdata_boundary mdb on mdb.id = lmb.boundary_id left join lms_batch_fc fc on fc.batch_id = lb.id left join auth_user au on au.id = fc.user_id left join lms_batch_tc tc on tc.batch_id = lb.id left join auth_user tau on tau.id = tc.user_id where lb.project_id = {project_id} group by lb.id, lb.batch_name, pc.name, lb.active order by lb.id desc"""
    data = return_sql_results(query)
    return render(request, 'project/batch/batch_list.html', locals())

def batch_add(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    component_data = project.component.all().order_by('name')
    state_data = Boundary.objects.filter(boundary_level__id=1)
    block_ids = request.POST.getlist('block[]')
    
    if request.method == 'POST':
        component_instance = Component.objects.get(id=request.POST.get('component'))
        batch_data = Batch.objects.create(
            batch_name=request.POST.get('batch_name'),
            component=component_instance,
            proposed_start_date=request.POST.get('start_date'),
            staff_count=request.POST.get('batch_size'),
            description=request.POST.get('description'),
            project=project
        )
        batch_data.boundary.set(block_ids)
        batch_data.save()
        # return redirect(f"/project/donor-add/{project_id}/")
        return redirect(f"/project/batch-location-mapping/{project_id}/{batch_data.id}/")
    return render(request, 'project/batch/add_batch.html', locals())

def batch_detail(request, project_id, batch_id):
    PM_role = request.session.get('role') == 6  # Check if the role is PM
    batch_data = get_object_or_404(Batch, id=batch_id, project__id=project_id)
    project_data = get_object_or_404(Project, id=project_id)
    component_data = project_data.component.all().order_by('name')
    if request.method == 'POST' and not PM_role:
        batch_data.batch_name = request.POST.get('batch_name')
        batch_data.component_id = request.POST.get('component')
        batch_data.start_date = request.POST.get('start_date')
        batch_data.end_date = request.POST.get('end_date')
        batch_data.batch_size = request.POST.get('batch_size')
        batch_data.tags = request.POST.get('tags')
        batch_data.description = request.POST.get('description')
        batch_data.save()
        return redirect(f"/project/batch-list/{project_id}/")
    if PM_role and request.method == 'POST':
        return redirect(f"/project/batch-location-mapping/{project_id}/{batch_id}/")
    return render(request, 'project/batch/batch_detail.html', locals())


def batch_location_mapping(request, project_id, batch_id):
    PM_role = request.session.get('role') == 6  # Check if the role is PM
    state_data = Boundary.objects.filter(boundary_level__id=1)
    batch_data = get_object_or_404(Batch, id=batch_id, project__id=project_id)
    existing_blocks = batch_data.boundary.all()
    if existing_blocks:
        first_block = existing_blocks.first()
        district = first_block.parent
        state = district.parent
        selected_state_id = state.id
        selected_district_id = district.id
        selected_block_id = first_block.id
    else:
        selected_state_id = selected_district_id = selected_block_id = None
    if selected_state_id:
        district_data = Boundary.objects.filter(parent_id=selected_state_id, boundary_level__id=2)
    else:
        district_data = []
    if selected_district_id:
        block_data = Boundary.objects.filter(parent_id=selected_district_id, boundary_level__id=3).exclude(id__in=existing_blocks.values_list('id', flat=True))
    else:
        block_data = []
    if request.method == 'POST':
        state_id = request.POST.get('state')
        district_id = request.POST.get('district')
        block_id = request.POST.get('block')
        try:
            state = Boundary.objects.get(id=state_id) if state_id else None
            district = Boundary.objects.get(id=district_id) if district_id else None
            block = Boundary.objects.get(id=block_id) if block_id else None
            if state and district and block:
                if not batch_data.boundary.filter(id=block.id).exists() and not PM_role:
                    batch_data.boundary.add(block)
                    batch_data.save()
                    messages.success(request, 'Block added successfully.')
                    return redirect(f"/project/batch-list/{project_id}/")
                else:
                    return redirect(f"/project/batch-list/{project_id}/")
                    # messages.error(request, 'This block is already mapped to the batch.')
            else:
                messages.error(request, 'Please select valid location data.')
        except Boundary.DoesNotExist:
            messages.error(request, 'Invalid boundary data.')
    return render(request, 'project/batch/batch_location_mapping.html', locals())
# return redirect(f"/project/batch-list/{project_id}/")

##### Donor #####
def donor_add(request, project_id):
    donor_data = Donor.objects.filter(active=2).order_by('name')
    project_data = Project.objects.get(id=project_id)
    selected_donor_ids = project_data.donor.values_list('id', flat=True)
    is_edit = selected_donor_ids.exists() 
    if request.method == 'POST':
        donor_ids = request.POST.getlist('donor[]')
        if donor_ids:
            project_data.donor.set(donor_ids)
            project_data.save()
        else:
            print('No donors selected.')
        if is_edit:
            return redirect('project-list')
        else:
            return redirect(f"/project/staff-add/{project_id}")

    return render(request, 'project/donor/donor_mapping.html', locals())


##### Staff #####
def staff_add(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if request.method == 'POST':
        pm_group = Group.objects.get(name='PM')
        pm_users = User.objects.filter(groups=pm_group)
        apm_group = Group.objects.get(name='APM')
        apm_users = User.objects.filter(groups=apm_group)
        spoc_group = Group.objects.get(name='SPOC')
        spoc_users = User.objects.filter(groups=spoc_group)
        impact_team_group = Group.objects.get(name='Impact Team')
        impact_team_users = User.objects.filter(groups=impact_team_group)
        partnership_team_group = Group.objects.get(name='Partnership Team')
        partnership_team_users = User.objects.filter(groups=partnership_team_group)

        # Get selected users from POST data
        selected_pm_ids = request.POST.getlist('pm[]')
        selected_apm_ids = request.POST.getlist('apm[]')
        selected_spoc_id = request.POST.get('spoc')
        selected_impact_team_ids = request.POST.getlist('impact_team[]')
        selected_partnership_team_ids = request.POST.getlist('partnership_team[]')
        # Clear existing assignments only if there are any existing ones
        if project.pm.exists():
            project.pm.clear()
        if project.apm.exists():
            project.apm.clear()
        if project.spoc:  # ForeignKey, set to None instead of clearing
            project.spoc = None
        if project.impact_team.exists():
            project.impact_team.clear()
        if project.partnership_team.exists():
            project.partnership_team.clear()
        # Add selected users to the project
        project.pm.add(*User.objects.filter(id__in=selected_pm_ids))
        project.apm.add(*User.objects.filter(id__in=selected_apm_ids))
        if selected_spoc_id:
            project.spoc = User.objects.get(id=selected_spoc_id)  # Set ForeignKey
        project.impact_team.add(*User.objects.filter(id__in=selected_impact_team_ids))
        project.partnership_team.add(*User.objects.filter(id__in=selected_partnership_team_ids))
        project.save()
        return redirect(f"/project/project-list/")

    else:
        pm_users = User.objects.filter(groups=Group.objects.get(name='PM'))
        apm_users = User.objects.filter(groups=Group.objects.get(name='APM'))
        spoc_users = User.objects.filter(groups=Group.objects.get(name='SPOC'))
        impact_team_users = User.objects.filter(groups=Group.objects.get(name='Impact Team'))
        partnership_team_users = User.objects.filter(groups=Group.objects.get(name='Partnership Team'))
        selected_pm_ids = project.pm.values_list('id', flat=True)
        selected_apm_ids = project.apm.values_list('id', flat=True)
        selected_spoc_id = project.spoc.id if project.spoc else None  # Single select
        selected_impact_team_ids = project.impact_team.values_list('id', flat=True)
        selected_partnership_team_ids = project.partnership_team.values_list('id', flat=True)
        return render(request, 'project/staff/staff_mapping.html', locals())

##### batch Internal Staff #####
def internal_staff_mapping(request, project_id, batch_id):
    if request.method == 'POST':
        batch_data = Batch.objects.get(id=batch_id, project=project_id)
        fc_users = request.POST.getlist('fc_users')
        batch_data.fc.set(User.objects.filter(id__in=fc_users))
        tc_users = request.POST.getlist('tc_users')
        batch_data.tc.set(User.objects.filter(id__in=tc_users))
        atc_user = request.POST.get('atc')
        if atc_user:
            batch_data.atc = User.objects.get(id=atc_user)
        else:
            batch_data.atc = None
        other_users = request.POST.getlist('others')
        batch_data.others.set(User.objects.filter(id__in=other_users))
        
        batch_data.save()
        return redirect(f"/project/batch-list/{project_id}/")
    else:
        batch_data = Batch.objects.get(id=batch_id, project=project_id)
        fc_users = UserProfile.objects.filter(user__groups=5, tot_exm_passed=1).values('user', 'user_id', 'user__username')
        tc_users = UserProfile.objects.filter(user__groups=4, tot_exm_passed=1).values('user', 'user_id', 'user__username')
        atc_users = User.objects.filter(groups__id=8)
        other_users = User.objects.all()
        selected_fc_users = batch_data.fc.values_list('id', flat=True)
        selected_tc_users = batch_data.tc.values_list('id', flat=True)
        selected_atc_user = batch_data.atc.id if batch_data.atc else None
        selected_others = batch_data.others.values_list('id', flat=True)
        return render(request, 'project/batch/internal_staff_mapping.html', locals())
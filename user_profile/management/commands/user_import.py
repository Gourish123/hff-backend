import pandas as pd
from django.contrib.auth.models import User, Group
from django.db import IntegrityError
from user_profile.models import Partner, UserProfile , UserLocationMapping
from masterdata.models import Boundary
from django.core.management.base import BaseCommand, CommandError


# ((0, 'Inactive'), (2, 'Active'), (1, 'Migrated'), (3, "Archived"))
def create_user(id, email, password, first_name='', last_name='', group_id=None, partner_name=None, state_id=None,district_id = None ,partner_model_id=None , ie_access = None , status = None):
    try:
        B_obj = None
        # Create the user using Django's User model
        user = User.objects.create_user(
            id = int(id),
            username=email or (str(id) + '@gmail.com'),
            email=email,
            first_name=first_name,
            last_name=last_name
           
        )

        # Set the password for the user
        
        user.is_active = True if status == 1 else False 
        user.set_password(password)
        
        # Save the user to the database
        user.save()

        # Add the user to a group if group_id is provided
        if group_id and group_id != '7':
            try:
                group = Group.objects.get(id=int(group_id))
                user.groups.add(group)
            except Group.DoesNotExist:
                print(f"Group with ID {group_id} does not exist.")

        # Create and save a Partner object if group_id is 6
        partner_obj = None
        if group_id == '6': #partner
            try:
                B_obj = Boundary.objects.filter(boundary_level = 1 , code = int(state_id) ).first()
                partner_obj = Partner.objects.create(
                    id=user.id,  # Assuming id is the primary key for User and Partner models
                    name=partner_name or first_name,
                    partner_model_id=partner_model_id,
                    modified_by_id = 1
                )
                # print("loc id: " , B_obj.id , B_obj)
                partner_obj.state_id=B_obj.id if B_obj else None
                partner_obj.active = 2 if status == 1 else 0
                partner_obj.save()
                if B_obj:
                    userlocationmap = UserLocationMapping.objects.create(
                        user = user ,
                        boundary = B_obj,
                        modified_by_id = 1,
                        active = 2 if status == 1 else 0

                    )
                   
            except IntegrityError as e:
                print(f"Error creating Partner: {e} --> b_id: {B_obj}" )
        elif group_id == '9': # ie state
            B_obj = Boundary.objects.filter(boundary_level = 1 , code = int(state_id) ).first()
            if B_obj:
                userlocationmap = UserLocationMapping.objects.create(
                    user = user ,
                    boundary = B_obj,
                    modified_by_id = 1,
                    active = 2 if status == 1 else 0
                )
        elif group_id == '10' and district_id: #ie district
            B_obj = Boundary.objects.filter(boundary_level = 2 , code = int(district_id) ).first()
            if B_obj:
                userlocationmap = UserLocationMapping.objects.create(
                    user = user ,
                    boundary = B_obj,
                    modified_by_id = 1 ,
                    active = 2 if status == 1 else 0
                )


        # Create and save a UserProfile object
        if user and partner_obj:
            user_profile = UserProfile.objects.create(
                user=user,
                partner=partner_obj,
                ie_access = ie_access,
                active = 2 if status == 1 else 0,
                modified_by_id = 1
            )

        print(user.id)
        return True
    except IntegrityError as e:
        print(f"Error creating user: {e} --> {B_obj}")
        return None


def import_users_from_csv(file_path):
    df = pd.read_csv(file_path)
    df.replace('\\N', pd.NA, inplace=True)
    df = df.fillna('')


    for index, row in df.iterrows():
        id = row['id']
        email = row['email_id']
        # password = row['password']
        first_name = row.get('first_name', '')
        last_name = row.get('last_name', '')
        group_id = row.get('group_id')
        partner_name = row.get('partner_name')
        state_id = row.get('state_id')
        district_id = row.get('district_id')
        partner_model_id = row.get('partner_model_id')
        ie_access = row.get('ie_access')
        status = row.get('status')

        # print("state_id" , state_id)
            
        obj = create_user( id = id, email=email, password="Default@123", first_name=first_name, last_name=last_name, group_id=group_id, partner_name=partner_name, state_id=state_id, district_id = district_id, partner_model_id=partner_model_id, ie_access = ie_access , status = status )

    return obj



def update_user(id,status = None):
    try:
        # Create the user using Django's User model
        user = User.objects.get(
            id = int(id)
        )
        user.is_active = True if status == 1 else False 
        return True
    except IntegrityError as e:
        print(f"Error creating user: {e}")
        return None



def update_users_from_csv(file_path):
    df = pd.read_csv(file_path)
    df.replace('\\N', pd.NA, inplace=True)
    df = df.fillna('')

    for index, row in df.iterrows():
        id = row['id']
        status = row.get('status')
            
        obj = update_user( id = id, status = status )

    return obj




class Command(BaseCommand):
    help = 'Import or update users from a CSV file'

    def add_arguments(self, parser):
        parser.add_argument('--file_path', type=str, required=True, help='The path to the CSV file to import or update users from')
        parser.add_argument('--update', action='store_true', help='Update existing users')

    def handle(self, *args, **kwargs):
        file_path = kwargs['file_path']
        update = kwargs['update']
        try:
            if update:
                update_users_from_csv(file_path)
                self.stdout.write(self.style.SUCCESS('Successfully updated users from CSV file'))
            else:
                import_users_from_csv(file_path)
                self.stdout.write(self.style.SUCCESS('Successfully imported users from CSV file'))
        except Exception as e:
            raise CommandError(f"Error importing or updating users: {e}")



# -------------------------------------------
# import scripts uses :
'''
 for import : 
  python manage.py user_import --file_path F:\SocialBytes-3\SightSavers_mis\SS-Configuration-files\user\ss_user_data.csv

 for update : 
  python manage.py user_import --update --file_path F:\SocialBytes-3\SightSavers_mis\SS-Configuration-files\user\ss_user_data.csv

'''
# ------------------------------------------


# ----------------------------------------------
# Export client user data from ss_user table
''' 
SELECT ss_user_id AS id, ss_user_fname AS first_name, ss_user_lname AS last_name, ss_user_email_id AS email_id, ss_user_role AS group_id, ss_user_phone_no AS mobile_number, ss_user_stateid AS state_id, ss_user_districtid AS district_id, status, ie_access AS ie_access INTO OUTFILE 'F:/ss_user_data.csv' FIELDS TERMINATED BY ',' ENCLOSED BY '"' LINES TERMINATED BY '\n' FROM ss_user;

'''
# -------------------------------------------------


from django.core.management.base import BaseCommand
from activity.survey_export import *


# class Command(BaseCommand):

#     help = 'This will genrate survey meta data and survey data with skip Question:'

#     @staticmethod
#     def handle(*args, **options):
#         print("Running...")
        # generate_excel_output()
        # generate_survey_meta_data()
#         print("Survey data genrated successfully !")


class Command(BaseCommand):
    help = 'This will generate survey meta data and survey data with skip Question.'

    def add_arguments(self, parser):
        # Adding arguments --active and --all
        parser.add_argument(
            '--active',
            action='store_true',
            help='Generate survey data for active surveys only.',
        )
        parser.add_argument(
            '--all',
            action='store_true',
            help='Generate survey data for all surveys.',
        )
        # Adding argument -s
        parser.add_argument(
            '-s',
            type=int,
            help='Specify the survey number or ID to generate data for a specific survey.',
        )

    def handle(self, *args, **options):
        active = options['active']
        all_surveys = options['all']
        survey_id = options['s']

        if survey_id and active:
            print(f"Running for survey ID: {survey_id} for active records only...")
            generate_excel_output(survey_id=survey_id , active=active)
            generate_survey_meta_data(survey_id=survey_id , active=active)
        elif survey_id:
            print(f"Running for survey ID: {survey_id}...")
            generate_excel_output(survey_id=survey_id)
            generate_survey_meta_data(survey_id=survey_id )
        elif active:
            print("Running for active data...")
            generate_excel_output(active=2)
            generate_survey_meta_data(active=active)
        elif all_surveys:
            print("Running for all surveys...")
            generate_excel_output()
            generate_survey_meta_data()
        else:
            print("Running default...")
            generate_excel_output()
            generate_survey_meta_data()

        print("Survey data generated successfully!")

# Assume that generate_excel_output, generate_survey_meta_data, etc. are defined elsewhere
# options:
#   -h, --help            show this help message and exit
#   --active              Generate survey data for active surveys only.
#   --all                 Generate survey data for all surveys.
#   -s S                  Specify the survey number or ID to generate data for a specific survey.



# python manage.py export_survey_data --active
# python manage.py export_survey_data --all
# python manage.py export_survey_data -s 3
# python manage.py export_survey_data --active -s 3


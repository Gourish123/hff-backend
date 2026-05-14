from rest_framework import serializers
from masterdata.models import *


class BoundarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Boundary
        fields = ['id', 'name']

class DistrictSerializer(serializers.ModelSerializer):
    class Meta:
        model = Boundary
        fields = ['id', 'name' ]


class BlockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Boundary
        fields = ['id', 'name' ]

class MasterLookUpSerializer(serializers.ModelSerializer):
    class Meta:
        model = MasterLookUp
        fields = fields = ['id', 'name' ]
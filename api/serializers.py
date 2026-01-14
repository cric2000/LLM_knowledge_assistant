from rest_framework import serializers
from .models import Document, Interaction

class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ['id', 'file', 'filename', 'upload_date', 'processed']
        read_only_fields = ['id', 'filename', 'upload_date', 'processed']

class InteractionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interaction
        fields = ['id', 'question', 'answer', 'sources', 'timestamp']
        read_only_fields = ['id', 'question', 'answer', 'sources', 'timestamp']

class QuestionSerializer(serializers.Serializer):
    question = serializers.CharField(required=True)

class AnswerSerializer(serializers.Serializer):
    answer = serializers.CharField()
    sources = serializers.ListField(child=serializers.CharField())

class HealthCheckSerializer(serializers.Serializer):
    status = serializers.CharField()

class RootEndpointSerializer(serializers.Serializer):
    upload = serializers.CharField()
    ask_question = serializers.CharField()
    health_check = serializers.CharField()
    documentation = serializers.CharField()

class RootSerializer(serializers.Serializer):
    message = serializers.CharField()
    version = serializers.CharField()
    endpoints = RootEndpointSerializer()

class TokenRequestSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

class TokenResponseSerializer(serializers.Serializer):
    token = serializers.CharField()

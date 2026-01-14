from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, parsers, permissions
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiTypes
from .models import Document, Interaction
from .serializers import (
    DocumentSerializer, QuestionSerializer, AnswerSerializer, 
    HealthCheckSerializer, RootSerializer, InteractionSerializer
)
from .services.vector_store import VectorStoreService
from .services.llm import LLMService

class DocumentUploadView(APIView):
    parser_classes = (parsers.MultiPartParser, parsers.FormParser)

    @extend_schema(
        request={
            'multipart/form-data': {
                'type': 'object',
                'properties': {
                    'files': {
                        'type': 'array',
                        'items': {
                            'type': 'string',
                            'format': 'binary'
                        }
                    }
                }
            }
        },
        responses={201: DocumentSerializer(many=True)},
        description="Upload one or more documents (PDF, TXT, MD) to be processed and indexed."
    )
    def post(self, request, *args, **kwargs):
        files = request.FILES.getlist('files')
        if not files:
            # Fallback for single 'file' field if someone uses the old way
            file_obj = request.FILES.get('file')
            if file_obj:
                files = [file_obj]
            else:
                return Response({"error": "No files uploaded"}, status=status.HTTP_400_BAD_REQUEST)

        processed_docs = []
        errors = []
        vs_service = VectorStoreService()

        for file_obj in files:
            try:
                # Save document
                doc = Document.objects.create(file=file_obj, filename=file_obj.name)
                
                # Process document in vector store
                vs_service.process_document(doc.file.path)
                doc.processed = True
                doc.save()
                processed_docs.append(doc)
            except Exception as e:
                errors.append({"file": file_obj.name, "error": str(e)})

        if errors and not processed_docs:
            return Response({"errors": errors}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        response_data = {
            "processed": DocumentSerializer(processed_docs, many=True).data,
            "errors": errors
        }
        return Response(response_data, status=status.HTTP_201_CREATED)

class AskQuestionView(APIView):
    @extend_schema(
        request=QuestionSerializer,
        responses={200: AnswerSerializer},
        description="Ask a question based on the uploaded knowledge base."
    )
    def post(self, request, *args, **kwargs):
        serializer = QuestionSerializer(data=request.data)
        if serializer.is_valid():
            question = serializer.validated_data['question']
            
            try:
                # 1. Retrieve context
                vs_service = VectorStoreService()
                context_chunks = vs_service.search(question)
                
                # 2. Generate answer
                llm_service = LLMService()
                answer, sources = llm_service.generate_answer(question, context_chunks)
                
                # 3. Log interaction
                Interaction.objects.create(
                    question=question,
                    answer=answer,
                    sources=sources
                )
                
                response_data = {
                    "answer": answer,
                    "sources": sources
                }
                return Response(response_data, status=status.HTTP_200_OK)
            except Exception as e:
                return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class InteractionListView(APIView):
    @extend_schema(
        responses={200: InteractionSerializer(many=True)},
        description="List all question-answer interactions logged in the system."
    )
    def get(self, request):
        interactions = Interaction.objects.all().order_by('-timestamp')
        serializer = InteractionSerializer(interactions, many=True)
        return Response(serializer.data)

class HealthCheckView(APIView):
    permission_classes = [permissions.AllowAny]
    @extend_schema(
        responses={200: HealthCheckSerializer},
        description="Check if the API is healthy."
    )
    def get(self, request):
        return Response({"status": "healthy"}, status=status.HTTP_200_OK)

class RootView(APIView):
    permission_classes = [permissions.AllowAny]
    @extend_schema(
        responses={200: RootSerializer},
        description="API landing page with metadata and endpoint listing."
    )
    def get(self, request):
        return Response({
            "message": "Welcome to the LLM Knowledge Assistant API",
            "version": "1.0.0",
            "endpoints": {
                "upload": "/api/upload/",
                "ask_question": "/api/ask-question/",
                "interactions": "/api/interactions/",
                "health_check": "/health/",
                "documentation": "/docs/"
            }
        })

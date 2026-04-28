from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Job, Application
from .serializers import JobSerializer, ApplicationSerializer

class JobListView(APIView):
    def get(self, request):
        query = request.query_params.get('search', None)
        if query:
            jobs = Job.objects.filter(title__icontains=query) | \
                   Job.objects.filter(company__icontains=query)
        else:
            jobs = Job.objects.all()
        serializer = JobSerializer(jobs, many=True)
        return Response(serializer.data)

class JobCreateView(APIView):

    def post(self, request):
        serializer = JobSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class JobApplyView(APIView):
    def post(self, request, job_id):
        try:
            job = Job.objects.get(pk=job_id)
        except Job.DoesNotExist:
            return Response({'error': 'Job not found'}, status=status.HTTP_404_NOT_FOUND)
        data = request.data.copy()
        data['job'] = job.id
        serializer = ApplicationSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ApplicationListView(APIView):

    def get(self, request):
        email = request.query_params.get('email', None)
        if not email:
            return Response(
                {'error': 'Provide email as query param'},
                status=status.HTTP_400_BAD_REQUEST
            )
        applications = Application.objects.filter(applicant_email=email)
        serializer = ApplicationSerializer(applications, many=True)
        return Response(serializer.data)

class ApplicationDeleteView(APIView):

    def delete(self, request, app_id):
        try:
            application = Application.objects.get(pk=app_id)
        except Application.DoesNotExist:
            return Response({'error': 'Application not found'}, status=status.HTTP_404_NOT_FOUND)
        application.delete()
        return Response({'message': 'Application deleted successfully'}, status=status.HTTP_200_OK)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Q
from drf_spectacular.utils import extend_schema

from .pagination import TaskPagination
# /////////////////////////////////// serializers imports 
from ..serializers import TaskSerializer

class TaskListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]
    pagination_class = TaskPagination
    
    def get(self, request):

        data = request.user.tasks.all()
        
        # ////////////////// SEARCH FILTER FROM QUERY PARAMS /////////////////////
         
        task_status = request.query_params.get("status")
        task_priority = request.query_params.get('priority')
        search_query = request.query_params.get('search')  

        if task_status:
            data = data.filter(status=task_status)
        
        if task_priority:
            data = data.filter(priority=task_priority)

        if task_status and task_priority:
            data = data.filter(status=task_status,priority=task_priority)

        if search_query :
            data = data.filter(Q(title__icontains=search_query)|Q(description__icontains=search_query))


        # /////////////////////END SEARCH AND FILTERING ////////////////////////////
        
        # /////////////////// RESPONSE WITH PAGINATION ///////////////////////
        data = data.order_by("-created_at", "-id")
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(data,request,view=self)


        serializer = TaskSerializer(page, many=True)

        return paginator.get_paginated_response(serializer.data)
    
    @extend_schema(request=TaskSerializer, responses={201: TaskSerializer})        
    def post(self,request,*args,**kwargs):
        
        serializer = TaskSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)

        return Response(serializer.data,status= status.HTTP_201_CREATED)
    
    


class TaskDetailApiView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self,request,pk):
        data = get_object_or_404(request.user.tasks,pk=pk)
        serializer = TaskSerializer(data)
        return Response(serializer.data)
    
    @extend_schema(request=TaskSerializer, responses={200: TaskSerializer})
    def put(self,request,pk):    
        data = get_object_or_404(request.user.tasks,pk=pk)
        serializer = TaskSerializer(instance=data,data = request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
     
    @extend_schema(request=TaskSerializer(partial=True),responses={200: TaskSerializer},) 
    def patch(self,request,pk):    
        data = get_object_or_404(request.user.tasks,pk=pk)
        serializer = TaskSerializer(instance=data,data = request.data,partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})   
    def delete(self,request,pk):
        data = get_object_or_404(request.user.tasks,pk=pk)
        data.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)    





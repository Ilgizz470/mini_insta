from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status, generics
from django.shortcuts import get_object_or_404
from django.contrib.auth import authenticate, login

from django.contrib.auth.models import User
from .models import Profile
from .serializers import ProfileSerializer, RegisterSerializer, LoginSerializer


class MyProfileAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = ProfileSerializer(request.user.profile)
        return Response(serializer.data)

    def put(self, request):
        profile = request.user.profile
        serializer = ProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RegisterAPI(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer


class LoginAPI(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]

        user = authenticate(username=username, password=password)

        if user is not None:
            login(request, user)
            return Response({"message": "Login successful"}, status=status.HTTP_200_OK)

        return Response({"message": "Login failed"}, status=status.HTTP_400_BAD_REQUEST)


class UserProfileAPI(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProfileSerializer

    def get_object(self):
        username = self.kwargs["username"]
        user = get_object_or_404(User, username=username)
        return user.profile


class FollowToggleView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, username):
        target_user = get_object_or_404(User, username=username)

        if target_user == request.user:
            return Response({"message": "Нельзя подписываться на себя"}, status=status.HTTP_400_BAD_REQUEST)

        target_profile = target_user.profile
        current_profile = request.user.profile

        if current_profile.following.filter(pk=target_profile.pk).exists():
            current_profile.following.remove(target_profile)
            return Response({"message": "Вы отписались"})
        else:
            current_profile.following.add(target_profile)
            return Response({"message": "Вы подписались"})

class FollowersListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, username):
        user = get_object_or_404(User, username=username)
        profile = user.profile
        followers = profile.followers.all()  # кто подписан на него
        serializer = ProfileSerializer(followers, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
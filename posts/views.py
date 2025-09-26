from rest_framework import viewsets, generics, permissions
from rest_framework.response import Response
from django.db.models import Count
from .models import Post
from .serializers import PostSerializer
from users.models import Profile


class IsAuthorOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author == request.user


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().select_related("author").prefetch_related("likes")
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def get_queryset(self):
        qs = super().get_queryset()
        sort_by = self.request.query_params.get("sort")
        if sort_by == "popular":
            return qs.annotate(likes_count=Count("likes")).order_by("-likes_count", "-created_at")
        return qs.order_by("-created_at")


class FeedView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        profile, created = Profile.objects.get_or_create(user=user)  # ✅ создаём профиль если нет
        following_profiles = profile.following.all()
        return Post.objects.filter(author__profile__in=following_profiles)


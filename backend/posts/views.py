from rest_framework import status, permissions, generics, filters, serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Count, F, Q
from django.utils import timezone
from users import redis_store
from users.visitors import get_visitor_key
from .models import Post, PostLike, Tag
from .pagination import PostPagination
from .serializers import (
    PostListSerializer,
    PostDetailSerializer,
    PostCreateUpdateSerializer,
    PostLikeSerializer,
    TagSerializer,
)


class PostListView(generics.ListCreateAPIView):
    """Список и создание постов."""

    pagination_class = PostPagination

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticatedOrReadOnly()]

    def get_queryset(self):
        queryset = Post.objects.select_related(
            'author'
        ).prefetch_related('tags').annotate(
            comments_count=Count(
                'comments',
                filter=Q(comments__deleted_at__isnull=True),
            ),
        ).all()

        # Фильтрация по статусу
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        else:
            # По умолчанию показываем только опубликованные
            queryset = queryset.filter(status=Post.Status.PUBLISHED)

        # Фильтрация по тегу
        tag_id = self.request.query_params.get('tag')
        if tag_id:
            queryset = queryset.filter(tags__id=tag_id)

        # Поиск по содержанию
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(content__icontains=search)

        # Сортировка
        ordering = self.request.query_params.get('ordering', '-id')
        queryset = queryset.order_by(ordering)

        return queryset

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PostCreateUpdateSerializer
        return PostListSerializer

    def perform_create(self, serializer):
        serializer.save()


class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Детальный просмотр, обновление и удаление поста."""

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticatedOrReadOnly()]

    def get_queryset(self):
        return Post.objects.select_related(
            'author'
        ).prefetch_related('tags', 'likers').annotate(
            comments_count=Count(
                'comments',
                filter=Q(comments__deleted_at__isnull=True),
            ),
        ).all()

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return PostCreateUpdateSerializer
        return PostDetailSerializer

    def perform_destroy(self, instance):
        # Мягкое удаление
        instance.deleted_at = timezone.now()
        instance.status = Post.Status.DRAFT
        instance.save()


class PostViewCountView(APIView):
    """Засчитать просмотр поста (не чаще одного раза в POST_VIEW_TTL секунд)."""

    permission_classes = [permissions.AllowAny]

    def post(self, request, pk):
        try:
            post = Post.objects.get(pk=pk)
        except Post.DoesNotExist:
            return Response(
                {'error': 'Пост не найден'},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Просмотры черновиков и постов на модерации не считаем
        if post.status != Post.Status.PUBLISHED:
            return Response(
                {'counted': False, 'views': post.views},
                status=status.HTTP_200_OK,
            )

        try:
            counted = redis_store.register_post_view(pk, get_visitor_key(request))
        except Exception:
            return Response(
                {'error': 'Сервис просмотров недоступен'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        if counted:
            Post.objects.filter(pk=pk).update(views=F('views') + 1)
            post.refresh_from_db(fields=['views'])

        return Response(
            {'counted': counted, 'views': post.views},
            status=status.HTTP_200_OK,
        )


class PostLikeView(generics.GenericAPIView):
    """Лайк/отмена лайка поста."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            post = Post.objects.get(pk=pk)
        except Post.DoesNotExist:
            return Response(
                {'error': 'Пост не найден'},
                status=status.HTTP_404_NOT_FOUND,
            )

        like, created = PostLike.objects.get_or_create(
            user=request.user, post=post
        )

        if not created:
            # Удалить лайк (toggle)
            like.delete()
            post.likes_count = max(0, post.likes_count - 1)
            post.save(update_fields=['likes_count'])
            return Response(
                {'liked': False, 'likes_count': post.likes_count},
                status=status.HTTP_200_OK,
            )

        post.likes_count += 1
        post.save(update_fields=['likes_count'])
        return Response(
            {'liked': True, 'likes_count': post.likes_count},
            status=status.HTTP_201_CREATED,
        )


class LikedPostsListView(generics.ListAPIView):
    """Избранные посты текущего пользователя."""

    serializer_class = PostListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Post.objects.select_related(
            'author'
        ).prefetch_related('tags').annotate(
            comments_count=Count(
                'comments',
                filter=Q(comments__deleted_at__isnull=True),
            ),
        ).filter(
            likers__user=self.request.user
        ).order_by('-created_at').distinct()


class TagListView(generics.ListCreateAPIView):
    """Список и создание тегов."""

    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [permissions.AllowAny]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TagSerializer
        return TagSerializer

    def perform_create(self, serializer):
        name = serializer.validated_data['name'].strip()
        if Tag.objects.filter(name__iexact=name).exists():
            raise serializers.ValidationError('Тег с таким названием уже существует')
        serializer.save()
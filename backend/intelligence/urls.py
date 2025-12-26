
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from intelligence.views import AppLeaderboardViewSet, SweBenchListView

router = DefaultRouter()
router.register(r'leaderboard', AppLeaderboardViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('coding-ranking/', SweBenchListView.as_view(), name='coding-ranking'),
]

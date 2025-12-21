from django.urls import path, include
from rest_framework.routers import DefaultRouter
from intelligence.views import AppLeaderboardViewSet

router = DefaultRouter()
router.register(r'leaderboard', AppLeaderboardViewSet)

urlpatterns = [
    path('', include(router.urls)),
]

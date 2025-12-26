
from rest_framework import serializers
from intelligence.models import AppLeaderboard, SweBenchLeaderboard

class AppLeaderboardSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppLeaderboard
        fields = '__all__'

class SweBenchLeaderboardSerializer(serializers.ModelSerializer):
    class Meta:
        model = SweBenchLeaderboard
        fields = '__all__'

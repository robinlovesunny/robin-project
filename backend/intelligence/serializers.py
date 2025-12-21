from rest_framework import serializers
from intelligence.models import AppLeaderboard

class AppLeaderboardSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppLeaderboard
        fields = '__all__'

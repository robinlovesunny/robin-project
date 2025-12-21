from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.management import call_command
from intelligence.models import AppLeaderboard
from intelligence.serializers import AppLeaderboardSerializer

class AppLeaderboardViewSet(viewsets.ModelViewSet):
    queryset = AppLeaderboard.objects.all().order_by('rank')
    serializer_class = AppLeaderboardSerializer

    @action(detail=False, methods=['post'])
    def sync(self, request):
        try:
            call_command('sync_trustmrr')
            return Response({'status': 'success', 'message': 'Sync completed successfully'})
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=500)

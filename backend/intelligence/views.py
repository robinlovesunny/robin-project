from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.management import call_command
from intelligence.models import AppLeaderboard
from intelligence.serializers import AppLeaderboardSerializer


import requests
import json
from bs4 import BeautifulSoup
from rest_framework.views import APIView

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

class SweBenchListView(APIView):
    def get(self, request):
        url = "https://www.swebench.com/"
        try:
            response = requests.get(url, timeout=10)
            if response.status_code != 200:
                return Response({"error": "Failed to fetch SWE-bench"}, status=500)
            
            soup = BeautifulSoup(response.content, 'html.parser')
            # Find script containing "bash-only"
            script = soup.find('script', string=lambda t: t and '[{"name": "bash-only"' in t)
            
            if not script:
                # Fallback: try finding "Claude 4.5 Opus" if exact string format differs
                script = soup.find('script', string=lambda t: t and "Claude 4.5 Opus" in t)
            
            if not script:
                return Response({"error": "Data script not found"}, status=404)
            
            script_content = script.string
            # Look for the start of the main data array
            # The text found in previous step was top level array: [{"name": "bash-only", ...
            # We search for `[{` which starts the array
            start_index = script_content.find('[{"name": "bash-only"')
            if start_index == -1:
                 # Try a more generic start if specific key is missing/changed
                 start_index = script_content.find('[{"name":')
            
            if start_index == -1:
                 return Response({"error": "JSON start not found"}, status=404)
                 
            # Track brackets to find end
            bracket_count = 0
            end_index = -1
            for i in range(start_index, len(script_content)):
                if script_content[i] == '[':
                    bracket_count += 1
                elif script_content[i] == ']':
                    bracket_count -= 1
                    if bracket_count == 0:
                        end_index = i + 1
                        break
            
            if end_index != -1:
                json_str = script_content[start_index:end_index]
                try:
                    data = json.loads(json_str)
                    # Filter for "bash-only" as per request
                    bash_only_data = next((item for item in data if item["name"] == "bash-only"), None)
                    
                    if bash_only_data:
                        return Response(bash_only_data["results"])
                    else:
                        return Response(data) 
                except json.JSONDecodeError:
                    return Response({"error": "Failed to decode extracted JSON"}, status=500)
            else:
                 return Response({"error": "JSON end not found"}, status=500)

        except Exception as e:
            return Response({"error": str(e)}, status=500)

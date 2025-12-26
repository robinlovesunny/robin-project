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

from intelligence.models import AppLeaderboard, SweBenchLeaderboard
from intelligence.serializers import AppLeaderboardSerializer, SweBenchLeaderboardSerializer
from django.db import transaction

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
        sync_success = False
        error_msg = ""
        results = []

        try:
            url = "https://www.swebench.com/"
            response = requests.get(url, timeout=10)
            if response.status_code != 200:
                raise Exception(f"Failed to fetch content: {response.status_code}")
            
            soup = BeautifulSoup(response.content, 'html.parser')
            script = soup.find('script', string=lambda t: t and '[{"name": "bash-only"' in t)
            
            if not script:
                 # Fallback search
                 script = soup.find('script', string=lambda t: t and "Claude 4.5 Opus" in t)
            
            if not script:
                raise Exception("Data script not found")
            
            script_content = script.string
            start_index = script_content.find('[{"name": "bash-only"')
            if start_index == -1:
                 start_index = script_content.find('[{"name":')
            
            if start_index == -1:
                 raise Exception("JSON start not found")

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
            
            if end_index == -1:
                 raise Exception("JSON end not found")

            json_str = script_content[start_index:end_index]
            data = json.loads(json_str)
            
            # Find bash-only section
            bash_only_section = next((item for item in data if item["name"] == "bash-only"), None)
            
            if not bash_only_section or "results" not in bash_only_section:
                 raise Exception("Bash-only data not found")
            
            raw_items = bash_only_section["results"]
            
            # Process items
            new_objects = []
            
            # Helper to calculate resolved rate
            def get_rate(item):
                if 'pass_rate' in item:
                    return item['pass_rate'] * 100
                elif 'percent_resolved' in item:
                     return item['percent_resolved']
                elif 'resolved_rate' in item:
                     return item['resolved_rate']
                elif 'per_instance_details' in item:
                     details = item['per_instance_details']
                     if not details: return 0.0
                     resolved = sum(1 for v in details.values() if v.get('resolved'))
                     return (resolved / len(details)) * 100
                return 0.0

            # Sort by rate desc to assign rank
            # Note: The source might be sorted differently, but usually we want high rank = high rate
            # Let's map first then sort
            processed_items = []
            for item in raw_items:
                rate = get_rate(item)
                # 安全处理logo字段，可能为None或空列表
                logo_list = item.get('logo')
                logo_url = logo_list[0] if logo_list and len(logo_list) > 0 else None
                
                processed_items.append({
                    "name": item.get('name', 'Unknown'),
                    "rate": rate,
                    "cost": item.get('instance_cost', 0.0),
                    "date": item.get('date'),
                    "version": item.get('mini-swe-agent_version'),
                    "logo": logo_url,
                    "is_open_source": item.get('os_model', False)
                })
            
            # Sort descending by rate
            processed_items.sort(key=lambda x: x['rate'], reverse=True)
            
            with transaction.atomic():
                SweBenchLeaderboard.objects.all().delete()
                for idx, p_item in enumerate(processed_items):
                    obj = SweBenchLeaderboard(
                        rank=idx + 1,
                        name=p_item['name'],
                        resolved_rate=p_item['rate'],
                        instance_cost=p_item['cost'],
                        date=p_item['date'], # Assuming standard YYYY-MM-DD from source
                        release_version=p_item['version'],
                        logo_url=p_item['logo'],
                        is_open_source=p_item['is_open_source']
                    )
                    new_objects.append(obj)
                SweBenchLeaderboard.objects.bulk_create(new_objects)
            
            sync_success = True
            results = SweBenchLeaderboardSerializer(new_objects, many=True).data

        except Exception as e:
            sync_success = False
            error_msg = str(e)
            # Fallback
            qs = SweBenchLeaderboard.objects.all().order_by('rank')
            results = SweBenchLeaderboardSerializer(qs, many=True).data
        
        return Response({
            "results": results,
            "sync_success": sync_success,
            "error_message": error_msg
        })

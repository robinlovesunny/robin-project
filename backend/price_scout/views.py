from django.http import JsonResponse, FileResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q
import json
import logging
from datetime import datetime

from price_scout.models import PricingCache, Quotation, QueryHistory
from price_scout.services.scraper_service import ScraperService
from price_scout.services.quotation_service import QuotationService
from price_scout.services.export_service import ExportService

logger = logging.getLogger(__name__)


@csrf_exempt
@require_http_methods(["POST"])
def sync_pricing(request):
    try:
        start_time = datetime.now()
        
        user_id = request.user.id if hasattr(request, 'user') and request.user.is_authenticated else None
        
        history = QueryHistory.objects.create(
            user_id=user_id,
            query_type='sync_pricing',
            status='processing'
        )
        
        scraper = ScraperService()
        pricing_list = scraper.fetch_and_parse_pricing()
        
        PricingCache.objects.update(is_valid=False)
        
        categories = set()
        for pricing_data in pricing_list:
            PricingCache.objects.create(
                source='bailian_pricing',
                category=pricing_data['category'],
                model_name=pricing_data['model_name'],
                pricing_data=pricing_data
            )
            categories.add(pricing_data['category'])
        
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        history.status = 'completed'
        history.result_count = len(pricing_list)
        history.duration_ms = duration_ms
        history.save()
        
        return JsonResponse({
            'code': 200,
            'msg': '同步成功',
            'data': {
                'total_models': len(pricing_list),
                'categories': list(categories),
                'sync_time': datetime.now().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"同步定价数据失败: {e}")
        
        if 'history' in locals():
            history.status = 'failed'
            history.error_message = str(e)
            history.save()
        
        return JsonResponse({
            'code': 500,
            'msg': f'同步失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def get_models(request):
    try:
        region = request.GET.get('region', '')
        brand = request.GET.get('brand', '')
        capability = request.GET.get('capability', '')
        search = request.GET.get('search', '')
        
        queryset = PricingCache.objects.filter(is_valid=True)
        
        if region:
            queryset = queryset.filter(pricing_data__region=region)
        
        if brand:
            queryset = queryset.filter(pricing_data__brand=brand)
        
        if capability:
            queryset = queryset.filter(pricing_data__capability=capability)
        
        if search:
            queryset = queryset.filter(
                Q(model_name__icontains=search) | 
                Q(category__icontains=search)
            )
        
        items = []
        for cache in queryset:
            items.append({
                'id': cache.id,
                'model_name': cache.model_name,
                'category': cache.category,
                'region': cache.pricing_data.get('region', ''),
                'brand': cache.pricing_data.get('brand', ''),
                'capability': cache.pricing_data.get('capability', ''),
                'input_price': cache.pricing_data.get('input_price', ''),
                'output_price': cache.pricing_data.get('output_price', '')
            })
        
        return JsonResponse({
            'code': 200,
            'msg': '获取成功',
            'data': {
                'total': len(items),
                'items': items
            }
        })
        
    except Exception as e:
        logger.error(f"获取模型列表失败: {e}")
        return JsonResponse({
            'code': 500,
            'msg': f'获取失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def create_or_update_quotation(request):
    try:
        data = json.loads(request.body)
        
        user_id = request.user.id if hasattr(request, 'user') and request.user.is_authenticated else None
        data['user_id'] = user_id
        
        service = QuotationService()
        quotation = service.create_quotation(data)
        
        return JsonResponse({
            'code': 200,
            'msg': '保存成功',
            'data': {
                'id': quotation.id,
                'total_price': float(quotation.total_price),
                'final_price': float(quotation.final_price)
            }
        })
        
    except Exception as e:
        logger.error(f"创建报价单失败: {e}")
        return JsonResponse({
            'code': 500,
            'msg': f'保存失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def get_quotation_detail(request, quotation_id):
    try:
        service = QuotationService()
        data = service.get_quotation_detail(quotation_id)
        
        return JsonResponse({
            'code': 200,
            'msg': '获取成功',
            'data': data
        })
        
    except Quotation.DoesNotExist:
        return JsonResponse({
            'code': 404,
            'msg': '报价单不存在'
        }, status=404)
    except Exception as e:
        logger.error(f"获取报价单失败: {e}")
        return JsonResponse({
            'code': 500,
            'msg': f'获取失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def export_quotation(request, quotation_id):
    try:
        service = ExportService()
        excel_file = service.export_quotation_excel(quotation_id)
        
        quotation = Quotation.objects.get(id=quotation_id)
        filename = f"报价单_{quotation.customer_name}_{quotation.quote_date}.xlsx"
        
        response = FileResponse(
            excel_file,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
        
    except Quotation.DoesNotExist:
        return JsonResponse({
            'code': 404,
            'msg': '报价单不存在'
        }, status=404)
    except Exception as e:
        logger.error(f"导出报价单失败: {e}")
        return JsonResponse({
            'code': 500,
            'msg': f'导出失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def get_quotations(request):
    try:
        user_id = request.user.id if hasattr(request, 'user') and request.user.is_authenticated else None
        
        queryset = Quotation.objects.all()
        
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        items = []
        for quotation in queryset:
            items.append({
                'id': quotation.id,
                'customer_name': quotation.customer_name,
                'quote_date': quotation.quote_date.isoformat(),
                'valid_days': quotation.valid_days,
                'discount': float(quotation.discount),
                'total_price': float(quotation.total_price),
                'final_price': float(quotation.final_price),
                'status': quotation.status,
                'created_at': quotation.created_at.isoformat()
            })
        
        return JsonResponse({
            'code': 200,
            'msg': '获取成功',
            'data': {
                'total': len(items),
                'items': items
            }
        })
        
    except Exception as e:
        logger.error(f"获取报价单列表失败: {e}")
        return JsonResponse({
            'code': 500,
            'msg': f'获取失败: {str(e)}'
        }, status=500)

from typing import Dict, List
from decimal import Decimal
from django.db import transaction
from price_scout.models import Quotation, QuotationItem, PricingCache
import logging

logger = logging.getLogger(__name__)


class QuotationService:
    @transaction.atomic
    def create_quotation(self, data: Dict) -> Quotation:
        quotation_id = data.get('id')
        
        if quotation_id:
            quotation = Quotation.objects.get(id=quotation_id)
            quotation.customer_name = data.get('customer_name', quotation.customer_name)
            quotation.quote_date = data.get('quote_date', quotation.quote_date)
            quotation.valid_days = data.get('valid_days', quotation.valid_days)
            quotation.discount = data.get('discount', quotation.discount)
            quotation.items.all().delete()
        else:
            quotation = Quotation.objects.create(
                user_id=data.get('user_id'),
                customer_name=data['customer_name'],
                quote_date=data['quote_date'],
                valid_days=data.get('valid_days', 30),
                discount=data.get('discount', 100)
            )
        
        items = data.get('items', [])
        for item_data in items:
            pricing_id = item_data.get('pricing_id')
            pricing = PricingCache.objects.get(id=pricing_id)
            
            QuotationItem.objects.create(
                quotation=quotation,
                pricing=pricing,
                model_name=pricing.model_name,
                category=pricing.category,
                config_data=item_data.get('config_data', {}),
                input_price=pricing.pricing_data.get('input_price', ''),
                output_price=pricing.pricing_data.get('output_price', ''),
                subtotal=item_data.get('subtotal', 0)
            )
        
        pricing_result = self.calculate_total(quotation)
        quotation.total_price = pricing_result['total_price']
        quotation.final_price = pricing_result['final_price']
        quotation.save()
        
        return quotation

    def calculate_total(self, quotation: Quotation) -> Dict:
        total_price = sum(item.subtotal for item in quotation.items.all())
        discount_multiplier = quotation.discount / Decimal('100')
        final_price = total_price * discount_multiplier
        
        return {
            'total_price': total_price,
            'final_price': final_price
        }

    def get_quotation_detail(self, quotation_id: int) -> Dict:
        try:
            quotation = Quotation.objects.prefetch_related('items').get(id=quotation_id)
            
            items_data = []
            for item in quotation.items.all():
                items_data.append({
                    'id': item.id,
                    'model_name': item.model_name,
                    'category': item.category,
                    'config_data': item.config_data,
                    'input_price': item.input_price,
                    'output_price': item.output_price,
                    'subtotal': float(item.subtotal)
                })
            
            return {
                'id': quotation.id,
                'customer_name': quotation.customer_name,
                'quote_date': quotation.quote_date.isoformat(),
                'valid_days': quotation.valid_days,
                'discount': float(quotation.discount),
                'total_price': float(quotation.total_price),
                'final_price': float(quotation.final_price),
                'status': quotation.status,
                'items': items_data
            }
        except Quotation.DoesNotExist:
            logger.error(f"报价单不存在: {quotation_id}")
            raise
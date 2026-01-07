from django.urls import path
from . import views

urlpatterns = [
    path('sync-pricing', views.sync_pricing, name='sync_pricing'),
    path('models', views.get_models, name='get_models'),
    path('quotation', views.create_or_update_quotation, name='create_quotation'),
    path('quotation/<int:quotation_id>', views.get_quotation_detail, name='get_quotation_detail'),
    path('quotation/<int:quotation_id>/export', views.export_quotation, name='export_quotation'),
    path('quotations', views.get_quotations, name='get_quotations'),
]
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from price_scout.models import Quotation
import logging

logger = logging.getLogger(__name__)


class ExportService:
    def export_quotation_excel(self, quotation_id: int) -> BytesIO:
        try:
            quotation = Quotation.objects.prefetch_related('items').get(id=quotation_id)
            
            wb = Workbook()
            ws = wb.active
            ws.title = "报价单"
            
            header_font = Font(name='微软雅黑', size=14, bold=True)
            normal_font = Font(name='微软雅黑', size=11)
            title_font = Font(name='微软雅黑', size=16, bold=True)
            
            center_align = Alignment(horizontal='center', vertical='center')
            left_align = Alignment(horizontal='left', vertical='center')
            
            header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
            
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            ws.merge_cells('A1:E1')
            ws['A1'] = '阿里云大模型产品报价清单'
            ws['A1'].font = title_font
            ws['A1'].alignment = center_align
            
            ws['A3'] = '客户名称:'
            ws['B3'] = quotation.customer_name
            ws['A4'] = '报价日期:'
            ws['B4'] = quotation.quote_date.isoformat()
            ws['C4'] = f'有效期: {quotation.valid_days}天'
            
            for cell in ['A3', 'A4', 'C4']:
                ws[cell].font = normal_font
            
            ws['A6'] = '序号'
            ws['B6'] = '模型名称'
            ws['C6'] = '分类'
            ws['D6'] = '输入单价'
            ws['E6'] = '输出单价'
            ws['F6'] = '小计(元)'
            
            for col in ['A', 'B', 'C', 'D', 'E', 'F']:
                cell = ws[f'{col}6']
                cell.font = Font(name='微软雅黑', size=11, bold=True, color='FFFFFF')
                cell.fill = header_fill
                cell.alignment = center_align
                cell.border = thin_border
            
            row = 7
            for idx, item in enumerate(quotation.items.all(), start=1):
                ws[f'A{row}'] = idx
                ws[f'B{row}'] = item.model_name
                ws[f'C{row}'] = item.category
                ws[f'D{row}'] = item.input_price
                ws[f'E{row}'] = item.output_price
                ws[f'F{row}'] = float(item.subtotal)
                
                for col in ['A', 'B', 'C', 'D', 'E', 'F']:
                    cell = ws[f'{col}{row}']
                    cell.font = normal_font
                    cell.alignment = center_align
                    cell.border = thin_border
                
                row += 1
            
            ws[f'E{row}'] = '合计:'
            ws[f'F{row}'] = float(quotation.total_price)
            ws[f'E{row}'].font = header_font
            ws[f'F{row}'].font = header_font
            
            row += 1
            ws[f'E{row}'] = f'折扣({quotation.discount}%):'
            ws[f'F{row}'] = float(quotation.final_price)
            ws[f'E{row}'].font = header_font
            ws[f'F{row}'].font = header_font
            
            ws.column_dimensions['A'].width = 8
            ws.column_dimensions['B'].width = 25
            ws.column_dimensions['C'].width = 15
            ws.column_dimensions['D'].width = 18
            ws.column_dimensions['E'].width = 18
            ws.column_dimensions['F'].width = 15
            
            output = BytesIO()
            wb.save(output)
            output.seek(0)
            
            return output
            
        except Quotation.DoesNotExist:
            logger.error(f"报价单不存在: {quotation_id}")
            raise
        except Exception as e:
            logger.error(f"导出Excel失败: {e}")
            raise
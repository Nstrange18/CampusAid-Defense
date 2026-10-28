"""Formatted, formula-free export of the authoritative reporting snapshot."""
from datetime import datetime
from decimal import Decimal
from io import BytesIO


def workbook_bytes(report):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    book = Workbook()
    book.remove(book.active)
    money = '"₦"#,##0.00;[Red]("₦"#,##0.00)'

    def sheet(name, headers, rows):
        page = book.create_sheet(name)
        page.append(headers)
        for row in rows:
            page.append(row)
        for cell in page[1]:
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill('solid', fgColor='155E63')
        for row in page.iter_rows(min_row=2):
            for cell in row:
                if isinstance(cell.value, str):
                    # Explicit string cell types prevent =/+/-/@ input becoming formulas.
                    cell.data_type = 's'
                    cell.alignment = Alignment(vertical='top', wrap_text=True)
                elif isinstance(cell.value, Decimal):
                    cell.number_format = money
                elif isinstance(cell.value, datetime):
                    cell.number_format = 'yyyy-mm-dd hh:mm:ss'
        page.freeze_panes = 'A2'
        page.auto_filter.ref = page.dimensions
        for index, label in enumerate(headers, 1):
            page.column_dimensions[get_column_letter(index)].width = max(20, min(36, len(label)+4))
        return page

    summary = sheet('Summary', ['Metric', 'Value'],
        [(key.replace('_', ' ').title(), Decimal(value)) for key, value in report['totals'].items()])
    metadata = [('Currency',report['currency']),('Calculated at (UTC)',report['calculated_at']),
                ('Scope',report['scope']), *[(key,str(value) if value is not None else 'All') for key,value in report['filters'].items()],
                ('Important note', report['notice'])]
    for key,value in metadata:
        summary.append([key,value])
        summary.cell(summary.max_row,2).data_type='s'
        summary.cell(summary.max_row,2).alignment=Alignment(wrap_text=True,vertical='top')
    summary.column_dimensions['A'].width=32
    summary.column_dimensions['B'].width=85
    summary.row_dimensions[summary.max_row].height=65
    metrics=list(report['totals'])
    sheet('Campaigns',['Campaign ID','Application Status','Campaign Status','Target']+[key.replace('_',' ').title() for key in metrics],
          [(row['request_id'],row['application_status'],row['campaign_status'],Decimal(row['target']),*[Decimal(row[key]) for key in metrics]) for row in report['campaigns']])
    for name,kind in [('Donations','donation'),('Disbursements','disbursement')]:
        sheet(name,['Record ID','Campaign ID','Status','Amount','Recorded at (UTC)'],
              [(row['record_id'],row['request_id'],row['status'],Decimal(row['amount']),datetime.fromisoformat(row['recorded_at']) if row['recorded_at'] else None)
               for row in report['transactions'] if row['kind']==kind])
    output=BytesIO()
    book.save(output)
    return output.getvalue()

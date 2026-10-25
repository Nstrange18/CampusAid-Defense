"""Pure workbook checks: synthetic snapshot only; no configuration or DB imports."""
from copy import deepcopy
from decimal import Decimal
from io import BytesIO
import unittest
from openpyxl import load_workbook
from backend.excel_reporting import workbook_bytes


class ExcelReportingTests(unittest.TestCase):
    def report(self):
        totals=dict(verified='150.00',pending='25.00',rejected='10.00',recorded_disbursed='50.00',reserved='20.00',remaining_verified='100.00',available_verified='80.00')
        return dict(currency='NGN',calculated_at='2026-10-24T12:00:00',scope='period_record_activity',
                    filters=dict(campaign_id=7,start='2026-10-01',end='2026-10-24'),
                    notice='Recorded external payments are not independent bank-settlement confirmation.',
                    totals=totals,campaigns=[dict(request_id=7,application_status='approved',campaign_status='active',target='200.00',**totals)],
                    transactions=[dict(kind='donation',record_id=1,request_id=7,status='verified',amount='150.00',recorded_at='2026-10-02T10:00:00'),
                                  dict(kind='disbursement',record_id=2,request_id=7,status='disbursed',amount='50.00',recorded_at='2026-10-03T10:00:00')])

    def test_structure_money_dates_filters_and_snapshot_unchanged(self):
        report=self.report();before=deepcopy(report)
        book=load_workbook(BytesIO(workbook_bytes(report)))
        self.assertEqual(book.sheetnames,['Summary','Campaigns','Donations','Disbursements'])
        self.assertEqual(Decimal(str(book['Summary']['B2'].value)),Decimal('150.00'))
        self.assertEqual(book['Donations']['D2'].value,150)
        self.assertEqual(book['Disbursements']['D2'].value,50)
        self.assertEqual(book['Campaigns']['A2'].value,7)
        self.assertEqual(book['Donations']['E2'].value.day,2)
        self.assertIn('₦',book['Donations']['D2'].number_format)
        for page in book:
            self.assertEqual(page.freeze_panes,'A2')
            self.assertTrue(page.auto_filter.ref)
        values=[row[1].value for row in book['Summary'] if len(row)>1]
        self.assertIn('2026-10-01',values)
        self.assertIn('7',values)
        self.assertEqual(report,before)

    def test_untrusted_strings_never_become_formulas(self):
        report=self.report()
        report['campaigns'][0]['application_status']='=HYPERLINK("https://invalid")'
        report['transactions'][0]['status']='@SUM(1,2)'
        report['notice']='=1+1'
        book=load_workbook(BytesIO(workbook_bytes(report)))
        self.assertEqual(book['Campaigns']['B2'].data_type,'s')
        self.assertTrue(all(cell.data_type!='f' for page in book for row in page for cell in row))

    def test_empty_records_and_negative_remaining(self):
        report=self.report();report['campaigns']=[];report['transactions']=[]
        report['totals']['remaining_verified']='-0.01'
        book=load_workbook(BytesIO(workbook_bytes(report)))
        self.assertEqual(book['Donations'].max_row,1)
        self.assertEqual(book['Summary']['B7'].value,-0.01)

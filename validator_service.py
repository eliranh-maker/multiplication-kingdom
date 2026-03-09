"""
Validator Service for Tax Reports
Performs sanity checks, year-over-year comparisons, and anomaly detection
"""

from typing import Dict, List, Optional
from datetime import datetime
import statistics


class ReportValidator:
    """
    Validates tax reports and generates alerts
    """
    
    # Alert severity levels
    SEVERITY_LOW = 'נמוכה'
    SEVERITY_MEDIUM = 'בינונית'
    SEVERITY_HIGH = 'גבוהה'
    SEVERITY_CRITICAL = 'קריטית'
    
    # Alert types
    TYPE_MISSING = 'חסר'
    TYPE_DEVIATION = 'חריגה'
    TYPE_ERROR = 'שגיאה'
    TYPE_WARNING = 'אזהרה'
    
    def __init__(self, current_report: Dict, previous_report: Optional[Dict] = None):
        """
        Initialize validator
        
        Args:
            current_report: Current year report data
            previous_report: Previous year report data (optional)
        """
        self.current = current_report
        self.previous = previous_report
        self.alerts = []
    
    def run_all_checks(self) -> List[Dict]:
        """
        Run all validation checks
        
        Returns:
            List of alerts
        """
        self.alerts = []
        
        # Basic checks
        self.check_required_fields()
        self.check_internal_consistency()
        self.check_suspicious_amounts()
        self.check_document_completeness()
        
        # Year comparison (if previous year available)
        if self.previous:
            self.check_year_over_year_deviation()
            self.check_missing_income_sources()
        
        # Advanced checks
        self.check_tax_calculation()
        self.check_dates_validity()
        
        return self.alerts
    
    def check_required_fields(self):
        """Check for missing required fields"""
        required = {
            'name': 'שם',
            'id_number': 'ת"ז',
            'tax_year': 'שנת מס',
            'total_income': 'סה"כ הכנסה'
        }
        
        for field, label in required.items():
            if field not in self.current or not self.current[field]:
                self.add_alert(
                    type_=self.TYPE_MISSING,
                    severity=self.SEVERITY_CRITICAL,
                    message=f'שדה חובה חסר: {label}',
                    field=field
                )
    
    def check_internal_consistency(self):
        """Check if totals match sum of parts"""
        income_items = self.current.get('income_items', [])
        
        # Sum all income items
        calculated_total = sum(item.get('amount', 0) for item in income_items)
        declared_total = self.current.get('total_income', 0)
        
        # Allow 1% margin of error for rounding
        if calculated_total > 0:
            diff_pct = abs(calculated_total - declared_total) / calculated_total
            if diff_pct > 0.01:
                self.add_alert(
                    type_=self.TYPE_ERROR,
                    severity=self.SEVERITY_HIGH,
                    message=f'אי התאמה בין סה"כ הכנסה ({declared_total:,.0f} ₪) '
                            f'לבין סכום הפריטים ({calculated_total:,.0f} ₪). '
                            f'הפרש: {abs(declared_total - calculated_total):,.0f} ₪',
                    field='total_income'
                )
        
        # Check tax calculation (rough estimate)
        estimated_tax = self._estimate_tax(declared_total)
        declared_tax = self.current.get('total_tax', 0)
        
        if declared_tax > 0 and estimated_tax > 0:
            diff_pct = abs(estimated_tax - declared_tax) / estimated_tax
            if diff_pct > 0.15:  # 15% deviation
                self.add_alert(
                    type_=self.TYPE_WARNING,
                    severity=self.SEVERITY_MEDIUM,
                    message=f'מס משוער ({estimated_tax:,.0f} ₪) שונה ב-{diff_pct*100:.0f}% '
                            f'מהמס המדווח ({declared_tax:,.0f} ₪). יש לבדוק.',
                    field='total_tax'
                )
    
    def check_year_over_year_deviation(self):
        """Compare current year to previous year"""
        if not self.previous:
            return
        
        current_total = self.current.get('total_income', 0)
        previous_total = self.previous.get('total_income', 0)
        
        if previous_total == 0:
            return
        
        # Calculate change
        change_amount = current_total - previous_total
        change_pct = change_amount / previous_total
        
        # Alert on significant changes (>20% or >₪50,000)
        if abs(change_pct) > 0.20 or abs(change_amount) > 50000:
            direction = 'עלייה' if change_amount > 0 else 'ירידה'
            severity = self.SEVERITY_HIGH if abs(change_pct) > 0.30 else self.SEVERITY_MEDIUM
            
            self.add_alert(
                type_=self.TYPE_DEVIATION,
                severity=severity,
                message=f'{direction} משמעותית בהכנסה הכוללת: '
                        f'{abs(change_pct)*100:.1f}% ({abs(change_amount):,.0f} ₪) '
                        f'לעומת {self.previous["tax_year"]}. '
                        f'הסבר: {self._suggest_deviation_reason(change_pct)}',
                field='total_income',
                comparison={'current': current_total, 'previous': previous_total}
            )
        
        # Check per income type
        self._check_income_type_deviations()
    
    def _check_income_type_deviations(self):
        """Check deviations per income type (capital, rent, etc.)"""
        income_types = ['שוק הון', 'שכר דירה', 'טופס 106', 'הכנסות מחו"ל', 'רווח והפסד עסקי']
        
        for income_type in income_types:
            current_sum = sum(
                item['amount'] for item in self.current.get('income_items', [])
                if item.get('income_type') == income_type
            )
            previous_sum = sum(
                item['amount'] for item in self.previous.get('income_items', [])
                if item.get('income_type') == income_type
            )
            
            if previous_sum > 0:
                change_pct = (current_sum - previous_sum) / previous_sum
                
                # Alert on >30% change
                if abs(change_pct) > 0.30:
                    self.add_alert(
                        type_=self.TYPE_DEVIATION,
                        severity=self.SEVERITY_MEDIUM,
                        message=f'{income_type}: שינוי של {change_pct*100:+.0f}% '
                                f'({current_sum:,.0f} ₪ ← {previous_sum:,.0f} ₪)',
                        field=f'income_{income_type}'
                    )
            elif current_sum > 10000:  # New income source
                self.add_alert(
                    type_=self.TYPE_WARNING,
                    severity=self.SEVERITY_LOW,
                    message=f'{income_type}: מקור הכנסה חדש בסך {current_sum:,.0f} ₪',
                    field=f'income_{income_type}'
                )
    
    def check_missing_income_sources(self):
        """Check if income sources from previous year are missing"""
        if not self.previous:
            return
        
        prev_types = set(
            item.get('income_type') 
            for item in self.previous.get('income_items', [])
        )
        curr_types = set(
            item.get('income_type') 
            for item in self.current.get('income_items', [])
        )
        
        missing = prev_types - curr_types
        
        for income_type in missing:
            prev_amount = sum(
                item['amount'] for item in self.previous.get('income_items', [])
                if item.get('income_type') == income_type
            )
            
            if prev_amount > 5000:  # Only alert for significant amounts
                self.add_alert(
                    type_=self.TYPE_MISSING,
                    severity=self.SEVERITY_HIGH,
                    message=f'{income_type}: לא דווח השנה, אך דווח בשנה קודמת '
                            f'({prev_amount:,.0f} ₪). האם נכון?',
                    field=f'income_{income_type}'
                )
    
    def check_suspicious_amounts(self):
        """Detect suspiciously round or unusual numbers"""
        income_items = self.current.get('income_items', [])
        
        for item in income_items:
            amount = item.get('amount', 0)
            
            # Very round numbers (10000, 50000, 100000)
            if amount >= 10000 and amount % 10000 == 0:
                self.add_alert(
                    type_=self.TYPE_WARNING,
                    severity=self.SEVERITY_LOW,
                    message=f'סכום עגול חשוד: {amount:,.0f} ₪ - {item.get("description", "לא צוין")}. '
                            f'יש לוודא שהסכום מדויק.',
                    field='amount',
                    item_id=item.get('item_id')
                )
            
            # Unusually large amounts (outliers)
            if amount > 500000:
                self.add_alert(
                    type_=self.TYPE_WARNING,
                    severity=self.SEVERITY_MEDIUM,
                    message=f'סכום גבוה חריגית: {amount:,.0f} ₪ - {item.get("description", "לא צוין")}. '
                            f'יש לוודא נכונות.',
                    field='amount',
                    item_id=item.get('item_id')
                )
        
        # Check for statistical outliers
        amounts = [item.get('amount', 0) for item in income_items if item.get('amount', 0) > 0]
        if len(amounts) >= 3:
            self._check_statistical_outliers(amounts, income_items)
    
    def _check_statistical_outliers(self, amounts: List[float], items: List[Dict]):
        """Use statistical methods to find outliers"""
        if len(amounts) < 3:
            return
        
        mean = statistics.mean(amounts)
        stdev = statistics.stdev(amounts)
        
        # Z-score method: if |z| > 3, it's an outlier
        for i, amount in enumerate(amounts):
            z_score = abs((amount - mean) / stdev) if stdev > 0 else 0
            
            if z_score > 3:
                self.add_alert(
                    type_=self.TYPE_WARNING,
                    severity=self.SEVERITY_LOW,
                    message=f'סכום חריג סטטיסטית: {amount:,.0f} ₪ '
                            f'(חורג ב-{z_score:.1f} סטיות תקן מהממוצע). '
                            f'{items[i].get("description", "")}',
                    field='amount',
                    item_id=items[i].get('item_id')
                )
    
    def check_document_completeness(self):
        """Check if all required documents are present"""
        documents = self.current.get('documents', [])
        income_items = self.current.get('income_items', [])
        
        # Expected: 10-30 documents per report
        doc_count = len(documents)
        
        if doc_count < 5:
            self.add_alert(
                type_=self.TYPE_MISSING,
                severity=self.SEVERITY_HIGH,
                message=f'מספר מסמכים נמוך ({doc_count}). ממוצע צפוי: 10-30. '
                        f'האם כל המסמכים הועלו?',
                field='documents'
            )
        elif doc_count > 50:
            self.add_alert(
                type_=self.TYPE_WARNING,
                severity=self.SEVERITY_LOW,
                message=f'מספר מסמכים גבוה ({doc_count}). האם יש כפילויות?',
                field='documents'
            )
        
        # Check if each income item has a supporting document
        items_without_docs = [
            item for item in income_items
            if not item.get('document_id')
        ]
        
        if items_without_docs:
            self.add_alert(
                type_=self.TYPE_MISSING,
                severity=self.SEVERITY_MEDIUM,
                message=f'{len(items_without_docs)} פריטי הכנסה ללא מסמך תומך. '
                        f'יש לצרף תיעוד.',
                field='income_items'
            )
    
    def check_tax_calculation(self):
        """Verify tax calculation correctness"""
        total_income = self.current.get('total_income', 0)
        total_tax = self.current.get('total_tax', 0)
        
        if total_income == 0:
            return
        
        # Effective tax rate should be reasonable (10%-50%)
        effective_rate = total_tax / total_income
        
        if effective_rate < 0.05:
            self.add_alert(
                type_=self.TYPE_WARNING,
                severity=self.SEVERITY_MEDIUM,
                message=f'שיעור מס נמוך חריגית: {effective_rate*100:.1f}%. '
                        f'האם כל המס חושב נכון?',
                field='total_tax'
            )
        elif effective_rate > 0.55:
            self.add_alert(
                type_=self.TYPE_WARNING,
                severity=self.SEVERITY_MEDIUM,
                message=f'שיעור מס גבוה חריגית: {effective_rate*100:.1f}%. '
                        f'יש לבדוק את החישוב.',
                field='total_tax'
            )
    
    def check_dates_validity(self):
        """Check if all dates are in the correct tax year"""
        tax_year = self.current.get('tax_year')
        if not tax_year:
            return
        
        income_items = self.current.get('income_items', [])
        
        for item in income_items:
            date_str = item.get('date')
            if not date_str:
                continue
            
            try:
                date = datetime.strptime(date_str, '%Y-%m-%d')
                if date.year != tax_year:
                    self.add_alert(
                        type_=self.TYPE_ERROR,
                        severity=self.SEVERITY_MEDIUM,
                        message=f'תאריך לא תקין: {date_str} לא בשנת המס {tax_year}. '
                                f'{item.get("description", "")}',
                        field='date',
                        item_id=item.get('item_id')
                    )
            except ValueError:
                self.add_alert(
                    type_=self.TYPE_ERROR,
                    severity=self.SEVERITY_LOW,
                    message=f'תאריך בפורמט שגוי: {date_str}',
                    field='date',
                    item_id=item.get('item_id')
                )
    
    def add_alert(self, type_: str, severity: str, message: str, 
                  field: str = None, item_id: str = None, comparison: Dict = None):
        """Add an alert to the list"""
        alert = {
            'alert_type': type_,
            'severity': severity,
            'message': message,
            'field': field,
            'item_id': item_id,
            'comparison': comparison,
            'created_date': datetime.now().isoformat(),
            'resolved': False
        }
        self.alerts.append(alert)
    
    def _estimate_tax(self, income: float) -> float:
        """
        Rough tax estimation for Israeli tax brackets
        (This is simplified - real calculation is more complex)
        """
        # 2024 Israeli tax brackets (approximate)
        brackets = [
            (81480, 0.10),
            (116760, 0.14),
            (182520, 0.20),
            (239520, 0.31),
            (498360, 0.35),
            (641880, 0.47),
            (float('inf'), 0.50)
        ]
        
        tax = 0
        remaining = income
        prev_threshold = 0
        
        for threshold, rate in brackets:
            if remaining <= 0:
                break
            
            taxable_in_bracket = min(remaining, threshold - prev_threshold)
            tax += taxable_in_bracket * rate
            remaining -= taxable_in_bracket
            prev_threshold = threshold
        
        return tax
    
    def _suggest_deviation_reason(self, change_pct: float) -> str:
        """Suggest possible reasons for deviation"""
        if change_pct > 0.5:
            return 'שינוי משמעותי - אירוע חד-פעמי? מכירת נכס? ירושה?'
        elif change_pct > 0.2:
            return 'עלייה ניכרת - קידום בעבודה? הכנסה נוספת?'
        elif change_pct < -0.5:
            return 'ירידה חדה - פרישה? אובדן עבודה? מכירת נכס בשנה קודמת?'
        elif change_pct < -0.2:
            return 'ירידה ניכרת - שינוי תעסוקה? הפחתת שעות?'
        else:
            return 'שינוי מתון'
    
    def get_summary(self) -> Dict:
        """Get validation summary"""
        by_severity = {
            self.SEVERITY_CRITICAL: len([a for a in self.alerts if a['severity'] == self.SEVERITY_CRITICAL]),
            self.SEVERITY_HIGH: len([a for a in self.alerts if a['severity'] == self.SEVERITY_HIGH]),
            self.SEVERITY_MEDIUM: len([a for a in self.alerts if a['severity'] == self.SEVERITY_MEDIUM]),
            self.SEVERITY_LOW: len([a for a in self.alerts if a['severity'] == self.SEVERITY_LOW]),
        }
        
        return {
            'total_alerts': len(self.alerts),
            'by_severity': by_severity,
            'critical_count': by_severity[self.SEVERITY_CRITICAL],
            'ready_to_submit': by_severity[self.SEVERITY_CRITICAL] == 0,
            'alerts': self.alerts
        }


# Example usage
if __name__ == "__main__":
    import json
    
    # Current year report
    current = {
        'name': 'משה כהן',
        'id_number': '123456789',
        'tax_year': 2024,
        'total_income': 304500,
        'total_tax': 92500,
        'income_items': [
            {'income_type': 'טופס 106', 'amount': 150000, 'description': 'שכר', 'document_id': '1'},
            {'income_type': 'שוק הון', 'amount': 45000, 'description': 'דיבידנד', 'document_id': '2'},
            {'income_type': 'שכר דירה', 'amount': 72000, 'description': 'שכירות', 'document_id': '3'},
            {'income_type': 'הכנסות מחו"ל', 'amount': 37500, 'description': 'פריים', 'document_id': '4'}
        ],
        'documents': [
            {'document_id': '1', 'type': 'טופס 106'},
            {'document_id': '2', 'type': 'שוק הון'},
            {'document_id': '3', 'type': 'שכר דירה'},
            {'document_id': '4', 'type': 'הכנסות מחו"ל'}
        ]
    }
    
    # Previous year
    previous = {
        'tax_year': 2023,
        'total_income': 250000,
        'income_items': [
            {'income_type': 'טופס 106', 'amount': 145000},
            {'income_type': 'שוק הון', 'amount': 35000},
            {'income_type': 'שכר דירה', 'amount': 70000}
        ]
    }
    
    # Run validation
    validator = ReportValidator(current, previous)
    alerts = validator.run_all_checks()
    summary = validator.get_summary()
    
    print("📊 תוצאות בדיקה:")
    print(f"   סה\"כ התראות: {summary['total_alerts']}")
    print(f"   קריטיות: {summary['by_severity']['קריטית']}")
    print(f"   גבוהות: {summary['by_severity']['גבוהה']}")
    print(f"   בינוניות: {summary['by_severity']['בינונית']}")
    print(f"   נמוכות: {summary['by_severity']['נמוכה']}")
    print(f"   מוכן להגשה: {'✅ כן' if summary['ready_to_submit'] else '❌ לא'}")
    
    print("\n🔔 התראות:")
    for i, alert in enumerate(alerts, 1):
        print(f"\n{i}. [{alert['severity']}] {alert['alert_type']}")
        print(f"   {alert['message']}")

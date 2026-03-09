"""
Data Extractor for Tax Reports
Extracts structured financial data from Hebrew OCR text using regex patterns
"""

import re
from typing import Dict, List, Optional, Tuple


class DataExtractor:
    """
    Extracts financial data from classified Hebrew document text.
    Each extractor method returns a dict compatible with validator_service.py income_items.
    """

    def __init__(self):
        """Initialize with compiled regex patterns."""
        # Amount patterns: 1,234.56 ₪ or ₪ 1,234.56 or 1,234.56 ש"ח
        self._amount_pattern = re.compile(
            r'(?:'
            r'([\d]{1,3}(?:,\d{3})*(?:\.\d{1,2})?)\s*(?:₪|ש"ח|שקל|שקלים|ש\.ח\.)'
            r'|'
            r'(?:₪|ש"ח)\s*([\d]{1,3}(?:,\d{3})*(?:\.\d{1,2})?)'
            r')'
        )

        # Date patterns: DD/MM/YYYY, DD.MM.YYYY, DD-MM-YYYY, YYYY-MM-DD
        self._date_pattern = re.compile(
            r'(?:'
            r'(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{2,4})'
            r'|'
            r'(\d{4})[/.\-](\d{1,2})[/.\-](\d{1,2})'
            r')'
        )

        # Israeli ID number (9 digits)
        self._id_pattern = re.compile(r'\b(\d{9})\b')

        # Foreign currency amounts
        self._foreign_amount_pattern = re.compile(
            r'(?:'
            r'([\d]{1,3}(?:,\d{3})*(?:\.\d{1,2})?)\s*(?:\$|USD|EUR|€|GBP|£)'
            r'|'
            r'(?:\$|USD|EUR|€|GBP|£)\s*([\d]{1,3}(?:,\d{3})*(?:\.\d{1,2})?)'
            r')'
        )

        # Percentage pattern
        self._pct_pattern = re.compile(r'([\d]+(?:\.\d+)?)\s*%')

    # ----------------------------------------------------------------
    # Public extraction methods (called from main.py)
    # ----------------------------------------------------------------

    def extract_form_106(self, text: str) -> Dict:
        """
        Extract data from Form 106 (salary/employment).

        Returns:
            Dict with salary, tax, social security fields.
        """
        result = {
            'income_type': 'טופס 106',
            'employer_name': '',
            'gross_salary': 0.0,
            'net_salary': 0.0,
            'tax_deducted': 0.0,
            'social_security': 0.0,
            'pension_contribution': 0.0,
            'amount': 0.0,
            'description': 'הכנסת שכר'
        }

        # Extract employer name
        employer = self._extract_field_near_label(
            text, ['שם המעסיק', 'שם מעסיק', 'מעביד', 'שם המעביד', 'שם החברה'],
            extract_type='text'
        )
        if employer:
            result['employer_name'] = employer

        # Extract gross salary
        gross = self._extract_field_near_label(
            text, ['שכר ברוטו', 'ברוטו', 'הכנסה ברוטו', 'סה"כ הכנסה',
                   'סך הכנסה', 'סה"כ שכר']
        )
        if gross:
            result['gross_salary'] = gross
            result['amount'] = gross

        # Extract net salary
        net = self._extract_field_near_label(
            text, ['שכר נטו', 'נטו', 'הכנסה נטו']
        )
        if net:
            result['net_salary'] = net

        # Extract tax deducted
        tax = self._extract_field_near_label(
            text, ['מס הכנסה', 'מס שנוכה', 'ניכוי מס', 'מס במקור']
        )
        if tax:
            result['tax_deducted'] = tax

        # Extract social security
        ss = self._extract_field_near_label(
            text, ['ביטוח לאומי', 'בטוח לאומי', 'דמי ביטוח']
        )
        if ss:
            result['social_security'] = ss

        # Extract pension
        pension = self._extract_field_near_label(
            text, ['פנסיה', 'קרן פנסיה', 'הפרשה לפנסיה', 'קופת גמל']
        )
        if pension:
            result['pension_contribution'] = pension

        # If no gross found, try to find the largest amount as fallback
        if result['amount'] == 0:
            amounts = self._extract_all_amounts(text)
            if amounts:
                result['amount'] = max(amounts)
                result['gross_salary'] = max(amounts)

        result['description'] = f"הכנסת שכר - {result['employer_name']}" if result['employer_name'] else 'הכנסת שכר'

        return result

    def extract_capital_market(self, text: str) -> Dict:
        """
        Extract data from capital market / investment reports.

        Returns:
            Dict with capital gains, dividends, interest fields.
        """
        result = {
            'income_type': 'שוק הון',
            'capital_gains': 0.0,
            'dividends': 0.0,
            'interest_income': 0.0,
            'tax_deducted': 0.0,
            'amount': 0.0,
            'description': 'הכנסות שוק הון'
        }

        # Extract capital gains
        gains = self._extract_field_near_label(
            text, ['רווח הון', 'רווחי הון', 'רווח ממניות', 'רווח מני"ע']
        )
        if gains:
            result['capital_gains'] = gains

        # Extract dividends
        divs = self._extract_field_near_label(
            text, ['דיבידנד', 'דיבידנדים', 'הכנסות מדיבידנד']
        )
        if divs:
            result['dividends'] = divs

        # Extract interest
        interest = self._extract_field_near_label(
            text, ['ריבית', 'הכנסות ריבית', 'ריבית מני"ע']
        )
        if interest:
            result['interest_income'] = interest

        # Extract tax deducted
        tax = self._extract_field_near_label(
            text, ['מס שנוכה', 'ניכוי מס', 'מס במקור']
        )
        if tax:
            result['tax_deducted'] = tax

        # Total
        total = result['capital_gains'] + result['dividends'] + result['interest_income']
        if total > 0:
            result['amount'] = total
        else:
            # Try to find total field
            total_field = self._extract_field_near_label(
                text, ['סה"כ', 'סך הכל', 'סה"כ הכנסות', 'סכום כולל']
            )
            if total_field:
                result['amount'] = total_field
            else:
                amounts = self._extract_all_amounts(text)
                if amounts:
                    result['amount'] = max(amounts)

        return result

    def extract_rent(self, text: str) -> Dict:
        """
        Extract data from rent income documents.

        Returns:
            Dict with rent amounts, property address, tenant info.
        """
        result = {
            'income_type': 'שכר דירה',
            'monthly_rent': 0.0,
            'annual_rent': 0.0,
            'property_address': '',
            'tenant_name': '',
            'amount': 0.0,
            'description': 'הכנסה משכירות'
        }

        # Extract monthly rent
        monthly = self._extract_field_near_label(
            text, ['שכ"ד חודשי', 'דמי שכירות חודשיים', 'שכירות חודשית',
                   'שכר דירה חודשי', 'דמי שכירות']
        )
        if monthly:
            result['monthly_rent'] = monthly
            result['annual_rent'] = monthly * 12
            result['amount'] = monthly * 12

        # Extract annual rent
        annual = self._extract_field_near_label(
            text, ['שכ"ד שנתי', 'שכירות שנתית', 'סה"כ שכירות',
                   'הכנסה משכירות', 'סה"כ דמי שכירות']
        )
        if annual:
            result['annual_rent'] = annual
            result['amount'] = annual
            if result['monthly_rent'] == 0:
                result['monthly_rent'] = annual / 12

        # Extract address
        address = self._extract_field_near_label(
            text, ['כתובת', 'כתובת הנכס', 'מיקום הנכס', 'כתובת הדירה'],
            extract_type='text'
        )
        if address:
            result['property_address'] = address

        # Extract tenant name
        tenant = self._extract_field_near_label(
            text, ['שם השוכר', 'שוכר', 'שם הדייר'],
            extract_type='text'
        )
        if tenant:
            result['tenant_name'] = tenant

        # Fallback
        if result['amount'] == 0:
            amounts = self._extract_all_amounts(text)
            if amounts:
                result['amount'] = max(amounts)

        return result

    def extract_foreign_income(self, text: str) -> Dict:
        """
        Extract data from foreign income documents.

        Returns:
            Dict with foreign income, currency, ILS equivalent.
        """
        result = {
            'income_type': 'הכנסות מחו"ל',
            'foreign_income': 0.0,
            'currency': '',
            'income_in_ils': 0.0,
            'foreign_tax_paid': 0.0,
            'amount': 0.0,
            'description': 'הכנסה מחו"ל'
        }

        # Detect currency
        text_lower = text.lower()
        if '$' in text or 'usd' in text_lower or 'דולר' in text:
            result['currency'] = 'USD'
        elif '€' in text or 'eur' in text_lower or 'אירו' in text:
            result['currency'] = 'EUR'
        elif '£' in text or 'gbp' in text_lower:
            result['currency'] = 'GBP'

        # Extract foreign currency amount
        foreign_amounts = self._extract_all_foreign_amounts(text)
        if foreign_amounts:
            result['foreign_income'] = max(foreign_amounts)

        # Extract ILS equivalent
        ils = self._extract_field_near_label(
            text, ['בשקלים', 'שווי בשקלים', 'סכום בש"ח', 'שווה ערך',
                   'סה"כ בשקלים', 'הכנסה בשקלים']
        )
        if ils:
            result['income_in_ils'] = ils
            result['amount'] = ils
        else:
            # Use largest ILS amount as fallback
            amounts = self._extract_all_amounts(text)
            if amounts:
                result['income_in_ils'] = max(amounts)
                result['amount'] = max(amounts)

        # Extract foreign tax paid
        foreign_tax = self._extract_field_near_label(
            text, ['מס זר', 'מס ששולם בחו"ל', 'מס ששולם', 'זיכוי מס זר',
                   'מס במדינה', 'tax paid']
        )
        if foreign_tax:
            result['foreign_tax_paid'] = foreign_tax

        return result

    def extract_business_pl(self, text: str) -> Dict:
        """
        Extract data from business profit & loss reports.

        Returns:
            Dict with revenue, expenses, net profit, VAT.
        """
        result = {
            'income_type': 'רווח והפסד עסקי',
            'total_revenue': 0.0,
            'total_expenses': 0.0,
            'net_profit': 0.0,
            'vat_paid': 0.0,
            'amount': 0.0,
            'description': 'הכנסה עסקית'
        }

        # Extract total revenue
        revenue = self._extract_field_near_label(
            text, ['סה"כ הכנסות', 'הכנסות', 'מחזור', 'מחזור עסקי',
                   'סך הכנסות', 'הכנסות עסקיות']
        )
        if revenue:
            result['total_revenue'] = revenue

        # Extract total expenses
        expenses = self._extract_field_near_label(
            text, ['סה"כ הוצאות', 'הוצאות', 'סך הוצאות', 'הוצאות מוכרות']
        )
        if expenses:
            result['total_expenses'] = expenses

        # Extract net profit
        profit = self._extract_field_near_label(
            text, ['רווח נקי', 'רווח', 'רווח תפעולי', 'רווח לפני מס',
                   'רווח והפסד', 'עודף הכנסות']
        )
        if profit:
            result['net_profit'] = profit
            result['amount'] = profit
        elif result['total_revenue'] > 0 and result['total_expenses'] > 0:
            result['net_profit'] = result['total_revenue'] - result['total_expenses']
            result['amount'] = result['net_profit']

        # Extract VAT
        vat = self._extract_field_near_label(
            text, ['מע"מ', 'מעמ', 'מס ערך מוסף']
        )
        if vat:
            result['vat_paid'] = vat

        # Fallback
        if result['amount'] == 0:
            amounts = self._extract_all_amounts(text)
            if amounts:
                result['amount'] = max(amounts)

        return result

    # ----------------------------------------------------------------
    # Helper methods
    # ----------------------------------------------------------------

    def _extract_field_near_label(self, text: str, labels: List[str],
                                   max_distance: int = 100,
                                   extract_type: str = 'amount') -> Optional:
        """
        Find a value near a label in the text.

        Searches for each label, then looks for the nearest amount/text
        within max_distance characters after the label.

        Args:
            text: OCR text
            labels: List of label strings to search for
            max_distance: Maximum chars to look after the label
            extract_type: 'amount' for numbers, 'text' for text strings

        Returns:
            Extracted value or None
        """
        text_lower = text.lower()

        for label in labels:
            label_lower = label.lower()
            pos = text_lower.find(label_lower)

            if pos == -1:
                continue

            # Get text after the label
            start = pos + len(label)
            end = min(start + max_distance, len(text))
            context = text[start:end]

            if extract_type == 'amount':
                amount = self._find_first_amount(context)
                if amount is not None and amount > 0:
                    return amount
            elif extract_type == 'text':
                # Extract non-numeric text after the label
                cleaned = self._extract_text_value(context)
                if cleaned:
                    return cleaned

        return None

    def _find_first_amount(self, text: str) -> Optional[float]:
        """Find the first monetary amount in text."""
        match = self._amount_pattern.search(text)
        if match:
            # The amount could be in group 1 or group 2 depending on pattern
            raw = match.group(1) or match.group(2)
            return self._parse_amount(raw)

        # Also try plain numbers (without currency symbol)
        plain_match = re.search(r'[\d]{1,3}(?:,\d{3})*(?:\.\d{1,2})?', text)
        if plain_match:
            amount = self._parse_amount(plain_match.group())
            if amount >= 100:  # Likely a financial amount
                return amount

        return None

    def _extract_all_amounts(self, text: str) -> List[float]:
        """Extract all monetary amounts from text."""
        amounts = []
        for match in self._amount_pattern.finditer(text):
            raw = match.group(1) or match.group(2)
            amount = self._parse_amount(raw)
            if amount > 0:
                amounts.append(amount)
        return amounts

    def _extract_all_foreign_amounts(self, text: str) -> List[float]:
        """Extract all foreign currency amounts from text."""
        amounts = []
        for match in self._foreign_amount_pattern.finditer(text):
            raw = match.group(1) or match.group(2)
            amount = self._parse_amount(raw)
            if amount > 0:
                amounts.append(amount)
        return amounts

    def _parse_amount(self, raw: str) -> float:
        """Parse a raw amount string into float."""
        if not raw:
            return 0.0
        try:
            cleaned = raw.replace(',', '').strip()
            return float(cleaned)
        except (ValueError, TypeError):
            return 0.0

    def _extract_text_value(self, context: str) -> Optional[str]:
        """
        Extract a text value from context (e.g., employer name, address).
        Takes text until a newline or a number is encountered.
        """
        # Clean leading separators
        context = re.sub(r'^[\s:;\-–—]+', '', context)

        # Take until newline or digit-heavy content
        match = re.match(r'([^\n\r]{3,60})', context)
        if match:
            text = match.group(1).strip()
            # Remove trailing punctuation
            text = re.sub(r'[\s:;\-–—]+$', '', text)
            if len(text) >= 2:
                return text
        return None

    def _extract_dates(self, text: str) -> List[str]:
        """Extract all dates from text, return in YYYY-MM-DD format."""
        dates = []
        for match in self._date_pattern.finditer(text):
            if match.group(1):  # DD/MM/YYYY format
                day, month, year = match.group(1), match.group(2), match.group(3)
                if len(year) == 2:
                    year = '20' + year
                dates.append(f'{year}-{month.zfill(2)}-{day.zfill(2)}')
            elif match.group(4):  # YYYY-MM-DD format
                year, month, day = match.group(4), match.group(5), match.group(6)
                dates.append(f'{year}-{month.zfill(2)}-{day.zfill(2)}')
        return dates

    def _extract_id_number(self, text: str) -> Optional[str]:
        """Extract Israeli ID number (9 digits)."""
        for match in self._id_pattern.finditer(text):
            candidate = match.group(1)
            if self._validate_israeli_id(candidate):
                return candidate
        return None

    @staticmethod
    def _validate_israeli_id(id_str: str) -> bool:
        """Validate Israeli ID number using Luhn-like algorithm."""
        if len(id_str) != 9:
            return False
        try:
            total = 0
            for i, digit_char in enumerate(id_str):
                digit = int(digit_char)
                val = digit * (1 + (i % 2))
                if val > 9:
                    val -= 9
                total += val
            return total % 10 == 0
        except ValueError:
            return False


if __name__ == "__main__":
    extractor = DataExtractor()

    # Test Form 106
    test_106 = """
    טופס 106 - ריכוז שכר שנתי
    שם המעסיק: חברת הייטק בע"מ
    שכר ברוטו 185,000 ₪
    שכר נטו 142,500 ₪
    מס הכנסה 28,000 ₪
    ביטוח לאומי 8,500 ₪
    פנסיה 12,000 ₪
    """
    result_106 = extractor.extract_form_106(test_106)
    print("Form 106:", result_106)

    # Test Capital Market
    test_capital = """
    דוח שנתי ניירות ערך
    רווח הון 45,000 ₪
    דיבידנד 12,500 ₪
    ריבית 3,200 ₪
    מס שנוכה 7,500 ₪
    """
    result_capital = extractor.extract_capital_market(test_capital)
    print("\nCapital Market:", result_capital)

    # Test Rent
    test_rent = """
    הכנסה משכירות
    דמי שכירות חודשיים 5,500 ₪
    כתובת הנכס: רחוב הרצל 15 תל אביב
    שם השוכר: ישראל ישראלי
    """
    result_rent = extractor.extract_rent(test_rent)
    print("\nRent:", result_rent)

    # Test Foreign Income
    test_foreign = """
    הכנסה מחו"ל
    הכנסה $25,000
    שווי בשקלים 92,500 ₪
    מס זר 4,200 ₪
    """
    result_foreign = extractor.extract_foreign_income(test_foreign)
    print("\nForeign Income:", result_foreign)

    # Test Business P&L
    test_business = """
    דוח רווח והפסד - עוסק מורשה
    סה"כ הכנסות 320,000 ₪
    סה"כ הוצאות 180,000 ₪
    רווח נקי 140,000 ₪
    מע"מ 25,000 ₪
    """
    result_business = extractor.extract_business_pl(test_business)
    print("\nBusiness P&L:", result_business)

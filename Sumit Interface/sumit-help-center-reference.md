# Sumit (סאמיט) Help Center - Comprehensive Reference Guide

**Source:** https://help.sumit.co.il/he/
**Last Updated:** March 2026
**Total Articles:** ~562 across 6 main collections

---

## Table of Contents

1. [Platform Overview](#1-platform-overview)
2. [Business Entity Types](#2-business-entity-types)
3. [System Architecture & Core Concepts](#3-system-architecture--core-concepts)
4. [Modules Overview](#4-modules-overview)
5. [Income & Document Management](#5-income--document-management)
6. [Client/Customer Management](#6-clientcustomer-management)
7. [Expense & Supplier Management](#7-expense--supplier-management)
8. [Credit Card Processing](#8-credit-card-processing)
9. [Bank Direct Debit (Masav/MSB)](#9-bank-direct-debit-masavmsb)
10. [Standing Orders (Recurring Billing)](#10-standing-orders-recurring-billing)
11. [Payment Pages](#11-payment-pages)
12. [Reports & Analytics](#12-reports--analytics)
13. [Views Management](#13-views-management)
14. [Developer & API Documentation](#14-developer--api-documentation)
15. [Webhooks & Triggers](#15-webhooks--triggers)
16. [Automation & Integration Platforms](#16-automation--integration-platforms)
17. [WooCommerce Integration](#17-woocommerce-integration)
18. [PayPal Integration](#18-paypal-integration)
19. [BlueSnap Integration](#19-bluesnap-integration)
20. [Email Campaigns & SMS](#20-email-campaigns--sms)
21. [Accounting Portal](#21-accounting-portal)
22. [Additional Modules](#22-additional-modules)
23. [Data Import & Export](#23-data-import--export)
24. [Security & Compliance](#24-security--compliance)
25. [Pricing & Plans](#25-pricing--plans)
26. [System Limitations](#26-system-limitations)
27. [Help Center Structure & URLs](#27-help-center-structure--urls)

---

## 1. Platform Overview

Sumit is an Israeli cloud-based business management platform serving freelancers (exempt and authorized traders), companies, non-profit associations, and building committees. It provides invoicing, payment processing, CRM, accounting, and automation tools.

### Key Advantages
- **Modular**: Users choose only the modules they need
- **Integrative**: Single platform for all business management (eliminates redundant data entry)
- **Customizable**: Add/remove fields, modules, and functions per business needs
- **User Experience**: Clean, intuitive interface
- **Free Tier**: Up to 10 invoices/receipts per month at no cost
- **Tax Authority Approved**: Registration Number 240602, File Number 514937374

### System URLs
- Help Center: https://help.sumit.co.il/he/
- Application: https://app.sumit.co.il
- Registration: https://app.sumit.co.il/users/register/
- System Status: https://sumit.statusgator.app/
- API Documentation: https://app.sumit.co.il/developers/api/
- API Keys: https://app.sumit.co.il/developers/keys/
- Facebook Community: https://www.facebook.com/groups/thebusinesssumit/

---

## 2. Business Entity Types

Sumit supports multiple Israeli business classifications, each with specific document types and regulatory requirements:

### Exempt Trader (Osek Patur)
- Does not charge VAT
- Document types: Price Quotations, Payment Requests, Invoice/Receipts
- Suitable for small businesses below VAT threshold

### Authorized Trader (Osek Murshe)
- Charges VAT
- Document types: Price Quotes, Payment Requests, Tax Invoices, Tax Invoice/Receipts
- Automatic integration with Israel Tax Authority for allocation numbers
- Configurable payment terms (immediate, net+30, etc.)

### Company (Ltd.)
- Similar to Authorized Trader with corporate reporting requirements
- Full accounting portal integration

### Non-Profit Association (Amuta)
- Special document types for donations
- Digital donation system support
- Invoice/receipt generation

### Building Committee (Va'ad Bayit)
- Specialized for residential building management
- Recurring billing for maintenance fees

### Micro-Trader (Osek Za'ir)
- New classification with specific transitions supported

### Transitions Supported
- Exempt to Authorized Trader
- Authorized to Exempt Trader
- Authorized Trader to Limited Company
- Transition to Micro-Trader status

---

## 3. System Architecture & Core Concepts

### Glossary of Key Terms

| Term (Hebrew) | Term (English) | Description |
|---|---|---|
| חשבון משתמש | User Account | Login credentials, permissions for businesses |
| חשבון עסק | Business Account | Platform for managing business operations and accounting |
| מודול | Module | Set of services/tools for specific business needs |
| תיקייה | Folder | Hierarchical organizational structure within modules |
| כרטיס | Card | Individual record (e.g., customer card, product card) |
| שדה | Field | Data entry point within a card (name, ID, phone, etc.) |

### Core Architecture
- **Card-based system**: All data is organized as cards within folders
- **Each card has a unique identifier** (visible in browser URL after "C")
- **Views**: Customizable filtered displays of card data
- **Modules**: Independent feature sets that can be installed/uninstalled

### Transaction Hierarchy
1. **One-time charges**: Credit card processing OR direct debit
2. **Standing orders**: Recurring billing instructions (credit card or bank debit)
3. **Documents**: Generated from charges (invoices, receipts, etc.)

---

## 4. Modules Overview

Sumit offers 24+ modules. Here is the complete list:

| Module | Hebrew Name | Description | Article Count |
|---|---|---|---|
| Income/Revenue | הכנסות | Document generation, invoicing, Israeli invoice allocation | ~100+ |
| Customers | לקוחות | CRM, customer cards, client management | ~15 |
| Expenses | הוצאות | Expense tracking, supplier invoices, receipt scanning | ~25 |
| Suppliers | ספקים | Supplier management, payment terms | ~3 |
| Credit Card Processing | סליקת אשראי | Payment processing, terminals, 3DS, digital wallets | ~40 |
| Bank Direct Debit (MSB) | חיוב מס"ב | Bank-to-bank transfers, authorizations | ~22 |
| Standing Orders | הוראות קבע | Recurring billing, collection management | ~35 |
| Payment Pages | דפי תשלום | Online payment forms, coupons, shipping | ~45 |
| Email Campaigns | דיוור במייל | Newsletter design, open/click tracking | ~12 |
| Future Documents | מסמכים עתידיים | Scheduled document generation | ~3 |
| SMS Sending | שליחת סמסים | Text messaging to individuals and lists | ~6 |
| Attendance Clock | שעון נוכחות | Employee time tracking | ~3 |
| Work Hours | זמני עבודה | Time management | ~2 |
| Inventory | מלאי | Stock management, shipping documents | ~4 |
| Budget | תקציב | Budget tracking, project classification | ~2 |
| Checks & Cash | שיקים ומזומנים | Check and cash payment tracking | ~4 |
| Views Management | ניהול תצוגות | Custom views, reports, table configuration | ~8 |
| General Data/ERP | ניהול מידע כללי | CRM implementation, custom fields, folders | ~18 |
| Route Planning | תכנון מסלולים | Service/delivery route optimization | ~5 |
| Tasks | משימות | Task assignment and tracking | ~1 |
| Calendar | יומן | Scheduling, Google Calendar sync, Hebrew dates | ~5 |
| Technical Modules | מודולים טכניים | Email alerts, system automation | ~1 |
| Internal Accounting | הנהלת חשבונות פנימית | Full internal bookkeeping | ~4 |
| Cash Register | קופה רושמת | Point-of-sale functionality | ~1 |

---

## 5. Income & Document Management

### Available Document Types

**For Exempt Traders:**
- Invoice/Receipt (חשבונית/קבלה)
- Price Quotation (הצעת מחיר)
- Payment Request (דרישת תשלום)

**For Authorized Traders/Companies:**
- Tax Invoice (חשבונית מס)
- Tax Invoice/Receipt (חשבונית מס/קבלה)
- Receipt (קבלה)
- Price Quotation (הצעת מחיר)
- Payment Request (דרישת תשלום)
- Credit Note (זיכוי)

### Israeli Invoice Features
- **Allocation Numbers**: Automatic generation from Israel Tax Authority after tax invoice creation
- **Sequential Numbering**: Mandatory sequential document numbering per Israeli law
- **Digital Signatures**: Automatic digital signatures on all document types
- **Multi-language**: Hebrew and English document support
- **Automatic Workflow**: Quotation -> Payment Request -> Invoice/Receipt chain

### Document Generation Methods
- Manual creation through the UI
- Automatic after credit card charges
- Automatic after bank direct debit
- Automatic after payment page transactions
- Via API
- Via WooCommerce plugin
- Via PayPal IPN
- Via BlueSnap IPN

### Importing Documents from Other Systems
- 17 articles covering migration from other invoicing systems
- Support for importing historical documents when switching to Sumit

---

## 6. Client/Customer Management

### Features
- **Customer Cards**: Full contact details, business information, payment history
- **CRM Module**: Complete customer relationship management
- **Customer Information Sheet**: Detailed client profiles
- **File Attachments**: Attach files to customer cards
- **ID Completion**: Auto-complete customer ID information
- **English Support**: Send customer sheets in English
- **Import**: Bulk import customers from CSV/Excel
- **Merge**: Automatic customer merging to prevent duplicates
- **Birthday Tracking**: Customer birthday tracking system
- **Communication History**: Full log of interactions

### Customer Data Fields
- Name, address, phone, email
- Business number / ID number
- Payment terms (configurable per customer)
- Bank account details
- Credit card details (stored securely per PCI standards)
- Custom fields (configurable)
- Balance tracking (open documents, prior balances)

### CRM Implementation
- Custom folder structure
- Pre-selected values in customer forms
- Card ID system for linking records across folders
- Field IDs for programmatic access

---

## 7. Expense & Supplier Management

### Expense Module Features
- Upload expense documents (photos, PDFs, scans)
- Smart scanning with automatic detection (first 3 pages, up to 15MB)
- Categorization of expenses
- Supplier payment workflow management
- Expense reports by category, supplier, period
- VAT tracking on expenses

### Upload Methods
- WhatsApp transfer
- Email forwarding (with authorized addresses)
- Mobile photo upload
- Desktop file upload
- Bulk upload (up to 200 files/day)

### Supplier Management
- Supplier cards with payment terms
- Purchase order tracking
- Supplier invoice matching

---

## 8. Credit Card Processing

### Overview
- Commission rate: 1.1% per transaction (no setup fees on basic)
- Terminal setup fee: NIS 250
- PCI DSS Level 1 compliant

### Processing Methods
1. **Manual Charge**: Through customer card or processing module (phone/in-person)
2. **Payment Pages**: Online payment forms
3. **API Integration**: Direct charging from external systems
4. **WooCommerce Plugin**: E-commerce checkout
5. **Standing Orders**: Recurring automated charges

### Supported Payment Methods
- Visa, MasterCard, American Express
- Apple Pay
- Google Pay
- Bit (Israeli digital wallet, via Upay)
- PayPal (via integration)
- 3DS (Secure Authentication) - NIS 1/attempt

### Integration Options
1. **Simple Redirect**: Payment link to hosted page
2. **Redirect with Transaction ID**: Returns transaction ID for API follow-up
3. **JavaScript API (Payments.js)**: Secure client-side card capture
4. **Full REST API**: Server-to-server processing

### Terminal Types
- Credit aggregator terminals
- Direct processing terminals
- Test terminals (sandbox)
- Separate terminals for different sales channels (e.g., one for WooCommerce)

### Features
- Installment payments (up to 36)
- Hold/capture (J5) for deposits
- Refunds and credit notes
- Card replacement alerts
- Chargeback notifications
- Automatic document generation after charge
- Customer email notifications

---

## 9. Bank Direct Debit (Masav/MSB)

### Features
- Direct bank account debiting with customer authorization
- Batch creation and transmission (automatic or manual)
- Automatic document generation with email delivery
- Authorization management (2 articles)
- Adjustment handling (4 articles)
- Enrollment fee: NIS 600
- Per-authorization cost: NIS 2
- Per-reversal cost: NIS 2

### Process Flow
1. Customer provides bank authorization
2. System creates debit batches
3. Batches transmitted to banking system
4. Accounting documents generated automatically
5. Failure detection with auto-stop of recurring orders

---

## 10. Standing Orders (Recurring Billing)

### Collection Methods
1. **Direct Charge**: System automatically charges per schedule
2. **Debt Management**: Generates recurring documents for manual collection

### Configuration Options
- Billing frequency (monthly, bi-monthly, quarterly, annual)
- Start/end dates
- Total payment cycles
- Price updates for active standing orders
- Failed charge automatic retry logic (retries after failed attempt)

### Automation Features
- Automatic periodic billing via credit card or ACH
- Real-time status tracking
- Detailed collection reports
- Failed charge retry: System retries after 30 seconds, up to 5 attempts
- Debt management via recurring document generation

---

## 11. Payment Pages

### Features
- Custom payment page creation
- Shareable payment links
- Embeddable via IFRAME (e.g., into Wix sites)
- Support for one-time charges, recurring orders, and donations

### Configuration Options
- Coupons and discount codes (10 articles)
- Custom fields
- Shipping options
- Product/service catalogs
- Multi-currency support
- VAT configuration
- Mandatory ID/CVV fields
- Customer redirect URL after payment

### Post-Payment
- Automatic document generation
- Customer email notifications
- Standing order creation (if recurring)
- Customer profile creation/merge

---

## 12. Reports & Analytics

### Executive Dashboard
- Key performance graphs
- Real-time financial position
- Income, expenses, cash flow, collections overview

### Available Report Types

**Revenue Reports:**
- Revenue by client
- Revenue by receipt/invoice
- Sales quantity by product/service
- Revenue filtered by time period

**Credit Card Processing Reports:**
- Settlement summaries by credit card company
- Credit adjustments

**Payment Page Reports:**
- Monthly sales by catalog or coupon

**Accounting Reports (via Accounting Portal):**
- Profit & Loss Statement (P&L)
- Trial Balance
- VAT Payments Report
- Income Tax Advance Payments Report
- Accounting Ledger (Karteset)
- Bulk ledger viewing and printing

### Report Customization
- Create reports based on documents or rows
- Save custom reports ("My Reports")
- Document-based vs. row-based report formats
- Custom views as report sources
- Summary views for aggregated data

---

## 13. Views Management

### Features
- **Custom Views**: Filter and organize data by any criteria
- **Column Management**: Add/remove columns in table views
- **Summary Views**: Aggregate data displays
- **Saved Views**: Persistent view configurations
- **Temporary Views**: Ad-hoc filtering without saving
- **Report Generation**: Create reports from views

### View Types
- Table views (with customizable columns)
- Summary/aggregated views
- Trigger-ready views (for automation)
- Export-ready views (for data export)

---

## 14. Developer & API Documentation

### API Access
- **Base URL**: https://app.sumit.co.il/developers/api/ (full interactive documentation)
- **API Keys**: https://app.sumit.co.il/developers/keys/
- **Authentication**: API key-based (Public Key + Private Key + Company ID)
- **Format**: REST API with JSON
- **Rate Limit**: ~100 requests per minute (temporary blocking on excess)

### API Capabilities
- Create/read/update documents (invoices, receipts, etc.)
- Process credit card charges
- Manage standing orders (create, update, cancel)
- Customer/card CRUD operations
- Product/service management
- Retrieve transaction details
- Webhook configuration

### Payments JavaScript API (payments.js)

**Script Include:**
```html
<script src="https://app.sumit.co.il/scripts/payments.js"></script>
```

**Initialization:**
```javascript
jQuery(function() {
    OfficeGuy.Payments.BindFormSubmit({
        CompanyID: YourCompanyID,
        APIPublicKey: 'YourPublicAPIKey'
    });
});
```

**HTML Form Attributes:**
| Attribute | Purpose |
|---|---|
| `data-og="form"` | Form container |
| `data-og="cardnumber"` | Credit card number (max 20 chars) |
| `data-og="expirationmonth"` | Expiration month (max 2 chars) |
| `data-og="expirationyear"` | Expiration year (max 4 chars) |
| `data-og="cvv"` | Security code (max 4 chars) |
| `data-og="citizenid"` | ID verification field |
| `og-errors` | Error message container |

**Flow:**
1. User fills card details in form
2. Library sends details securely to Sumit
3. Sumit returns a single-use `og-token`
4. Your server sends the token to Sumit's Charge API endpoint
5. Sumit processes the charge and returns the result

### Credit Card Integration Methods
1. **Simple Redirect**: Payment link (no coding required)
2. **Redirect + Transaction ID**: Redirect with callback for API follow-up
3. **JavaScript API**: Client-side secure tokenization
4. **Full API**: Server-to-server REST API calls

### Test Environment
- Create a separate test organization (name must include "בדיקות")
- Connect to test terminal
- Obtain test API key
- 30-day free trial for test organizations

### Test Credit Cards

**MasterCard:**
- 5326-1053-0098-5853 (Exp: 04/2026, CVV: 934)
- 5326-1073-0002-0772 (Exp: 05/2031, CVV: 033)
- 5310-8403-0278-9139 (Exp: 05/2031, CVV: 111)
- 5310-8403-0278-9162 (Exp: 05/2031, CVV: 245)
- 5310-8403-0278-9154 (Exp: 05/2031, CVV: 749)

**Visa:**
- 4557-4304-0232-1333 (Exp: 05/2031, CVV: 098)
- 4557-4304-0282-1341 (Exp: 05/2031, CVV: 998)
- 4557-4404-1187-4982 (Exp: 05/2031, CVV: 467)

**American Express:**
- 3755-103905-07999 (Exp: 04/2026, CVV: 551)
- 3755-113919-31469 (Exp: 04/2026, CVV: 295)
- 3755-143912-78378 (Exp: 05/2031, CVV: 631)
- 3755-113901-12830 (Exp: 05/2031, CVV: 270)
- 3755-113901-12822 (Exp: 05/2031, CVV: 871)
- 3755-143912-78360 (Exp: 05/2031, CVV: 970)

**Fictional (Local Testing):**
- 1231-1231 (Exp: 12/2026, CVV: 123)
- 4580-4580-4580-4580 (Exp: 12/2026, CVV: 123)

### Developer Support
- API Documentation: Interactive docs at app.sumit.co.il/developers/api/ with Schema button per method
- Basic Support Hours: Purchasable for API and trigger module assistance
- Paid Consulting: Senior developer sessions available (contact: support@sumit.co.il)
- Support scope: Sumit-internal processes only (not external system integration)

### API Call Allowance
- Plans include 5x the included action count as API calls
- Overage cost: 25% of the action overage rate

---

## 15. Webhooks & Triggers

### What Are Triggers?
Automated actions executed when specific events occur on cards within the system. Available on Growth plan and above.

### Trigger Events
1. **Card Creation**: New card added to a folder
2. **Card Update**: Existing card modified
3. **Card Deletion**: Card removed
4. **Card Archival**: Card moved to archive

### Trigger Actions
1. **Send Email Alert**: Notification to specified email addresses
2. **Send SMS**: Text message to phone numbers
3. **Send Webhook**: HTTP POST to external URL
4. **Update Card**: Modify card fields automatically

### Webhook Configuration

**Required Modules:** Triggers, API, Views Management

**Webhook Payload:**
- Format: JSON or FORM data
- Content: All card fields visible in the selected view
- Sent in real-time when trigger event occurs
- Does NOT automatically include linked fields from other folders (requires separate API call)

**Retry Logic:**
- System waits 10 seconds for HTTP 200 response
- Retries after 30 seconds on failure
- Suspends after 5 consecutive failures
- Receiving servers should process asynchronously and return confirmation immediately

### Creating a Trigger (Step-by-Step)
1. Install required modules (Triggers, API, Views Management)
2. Create a view with desired data columns and filters
3. Go to Triggers module > Create Trigger
4. Configure: Description, Folder, View, Activation Event, Execution Steps, Status
5. For webhooks: Enter destination URL, select JSON format
6. Activate the trigger

### Pre-Built Automation View
- Credit Card Processing module includes a "Trigger Data" (נתונים לטריגר) view
- Shows only successful transactions
- Includes customer email and phone
- Ready-to-use with Make or Zapier

---

## 16. Automation & Integration Platforms

### Built-in Automations (No Configuration Needed)
- Automatic allocation number generation after tax invoice creation
- Receipt/invoice generation and email after payment
- Credit charge reversal handling
- Card replacement auto-updates
- NSF (returned check) handling with fee addition and re-billing
- Customer redirect after payment page transactions

### Make (formerly Integromat) Integration

**Available Triggers from Sumit:**
- Create, Update, Archive, Delete (card events)

**Available Actions in Sumit:**
- Add recipients to email distribution lists
- Create documents (invoices/receipts) with email delivery
- Send SMS messages
- Add recipients to SMS distribution lists
- Create cards in any folder

**Setup:**
1. Register with Make
2. Install Triggers module in Sumit
3. Install Sumit app in Make
4. Configure with Organization ID + API Key

### Zapier Integration

**Same trigger and action capabilities as Make.**

**Setup:**
1. Install Triggers module in Sumit
2. Install Sumit app in Zapier
3. Configure with Organization ID + Private API Key

### Common Integration Scenarios
- CRM customer sync post-payment
- Payment processing from external systems
- Bidirectional customer list sync
- Post-payment email/SMS automation
- Adding contacts to external mailing lists

---

## 17. WooCommerce Integration

### Plugin Features (19 articles)
- **Free** for Starter plan and above
- No setup fees or update charges
- Secure checkout without external redirects (or optional redirect mode)

### Capabilities
- Credit card processing directly on checkout page
- Automatic invoice/receipt generation
- Customer profile creation and merging
- Recurring billing (virtual products only, or via WooCommerce Subscriptions)
- Inventory synchronization (with Stock module)
- Bit payment integration
- Apple Pay, Google Pay (via redirect mode)
- 3DS security
- Installment payments (up to 36)
- Hold/capture (J5)
- VAT configuration (domestic vs. international)
- Marketplace support (multi-vendor)
- Test mode for development
- PayPal document generation
- BlueSnap document generation
- Checkout Block: NOT currently supported

### Configuration Areas
- API credentials (Organization ID, Private Key, Public Key)
- Payment page display and content
- Mandatory ID/CVV fields
- Document language
- Installment options
- Redirect vs. embedded mode
- Separate terminal assignment

### Redirect vs. Embedded Payment
- **Embedded**: Full featured (standing orders, card storage, hold/capture)
- **Redirect**: Supports Bit, Google Pay, Apple Pay, 3DS but NO standing orders, card storage, or hold/capture

---

## 18. PayPal Integration

### Features
- Automatic document generation after PayPal payments via IPN
- Payment page configuration with PayPal
- Document type selection (draft or final)
- Auto-delivery to customers
- VAT calculation for international customers
- English documents for non-Israeli customers

### Setup
1. Install PayPal module in Sumit
2. Enable IPN service in module settings
3. Configure PayPal account with Sumit's IPN notification URL
4. Set document type and delivery preferences

### Limitations
- Sandbox environments not supported for IPN
- IPN requires active PayPal accounts

---

## 19. BlueSnap Integration

### Features
- Automatic document generation after BlueSnap payments
- IPN-based or WooCommerce plugin-based integration
- VAT auto-calculation for international customers
- Sequential document numbering per business type

### Configuration Methods
1. **Via IPN**: Configure in BlueSnap module settings
2. **Via WooCommerce**: Enable in SUMIT payment plugin settings
3. **External (Outside System)**: Activate IPN service and connect BlueSnap account

---

## 20. Email Campaigns & SMS

### Email Campaign Module
- Newsletter design and distribution
- Open and click tracking analytics
- Message templates
- Distribution list management
- Bulk email pricing: NIS 0.01/email (NIS 0.0025 at 5,000+)
- Email attachment limit: 1.5MB per message

### SMS Module
- Individual and bulk SMS sending
- Distribution list management
- SMS pricing: NIS 0.1/message (NIS 0.05 at 5,000+)
- Post-service/delivery SMS automation
- Route planning SMS integration

### Email Deliverability
- Custom sender address configuration
- Spam prevention guidance
- Undelivered email troubleshooting
- Sent document and email log viewing

---

## 21. Accounting Portal

### Overview (26 articles)
Portal for accountants to access client materials, reports, and data.

### Material Transfer Methods
- WhatsApp transfer
- Email forwarding
- Mobile photo upload
- Desktop file upload
- Authorized email/phone configuration
- Status tracking for uploaded expense files
- Period completion notifications to accountant

### Data Export Formats
- **CheshbShevet (חשבשבת)**: Standard Israeli accounting format
- **Rivuchit**: Direct export support
- **Priority Zoom**: Direct export support
- **Standard Unified Format**: Income export format
- **CSV**: General data export

### Accounting Reports Available
- Profit & Loss Statement (P&L)
- Trial Balance
- Accounting Ledger (Karteset)
- Bulk ledger viewing/printing
- VAT Payments Report
- Income Tax Advance Payments Report
- Expense completion screen

### Bank/Credit Authorization
- Financial information service license integration
- Bank account and credit card data pull for accountants
- Customer consent-based data access

---

## 22. Additional Modules

### Inventory Management
- Stock tracking
- Shipping document generation (with or without prices)
- WooCommerce inventory sync

### Budget Management
- Budget tracking and monitoring
- Income and expense classification to projects

### Checks & Cash
- Check payment tracking
- Cash payment recording

### Attendance Clock
- Employee check-in/out tracking
- Configurable settings

### Work Hours
- Time management and tracking

### Route Planning
- Service/delivery route optimization
- Post-service SMS notifications
- Pricing: NIS 0.2/point (NIS 0.1 at bulk)

### Tasks
- Task creation and assignment
- Task pricing applies per creation

### Calendar
- External calendar display (sync out)
- Google Calendar sync (sync in)
- Hebrew calendar display
- View-based calendar creation

### Internal Accounting
- Full internal bookkeeping module
- Account key management
- Journal entry support

### Cash Register
- Point-of-sale functionality

---

## 23. Data Import & Export

### Simple Import
- **Format**: Excel/CSV files
- **Process**: Download template from view -> Fill data -> Upload -> Preview -> Confirm
- **Real-time limit**: Up to 50 records
- **Async limit**: Up to 20,000 records (email notification on completion)
- **Maximum**: 20,000 records per import (blocked above this)
- **Update existing records**: Export in Sumit format, edit, re-upload (do NOT modify ID field)

### Advanced Import
- For linked/related data across folders
- Uses card identifier numbers for cross-folder linking
- Template-based with ID matching

### Data Export
- **CSV Export**: From any folder view
- **Excel/XML Backup**: Via Module Management > Data Backup
- **Automatic Monthly Backups**: Configurable
- **Accounting Exports**: CheshbShevet, Rivuchit, Priority Zoom, Unified Format
- System automatically backs up all data continuously

---

## 24. Security & Compliance

### Certifications
- **PCI DSS Level 1**: Full compliance for credit card handling
- **Israeli Tax Authority**: Software Registration #240602

### Infrastructure
- Amazon AWS data centers (no physical access)
- CTO-only server access via encrypted connections
- Database firewalls (server-only access)

### Application Security
- Symantec Intrusion Prevention + Firewall
- Amazon Web Application Firewall (WAF)
- Protection against SQL Injection, XSS, CSRF
- Regular security updates
- One-way password hashing (no plaintext storage)

### Data Protection
- Credit card numbers stored per PCI standards
- No staff access to customer account data
- Support access: temporary (14-day auto-expiry, user-revocable)
- Optional organizational password policies

---

## 25. Pricing & Plans

### Model
Usage-based pricing with plan tiers. Pay per action beyond included allocation.

### Charged Actions
- Document creation (all types)
- Successful credit card processing
- Direct debit charging (MSB)
- Work hour creation
- Attendance reporting
- Task creation
- Credit chargeback reports
- Card replacement reports

### Example Tier
- **Growth Plan**: 400 included actions, NIS 0.25 per overage action

### Per-Action Costs
| Action | Cost | Bulk Rate |
|---|---|---|
| 3DS Secure Payment | NIS 1/attempt | - |
| Email Delivery | NIS 0.01/email | NIS 0.0025 (5,000+) |
| SMS Message | NIS 0.1/message | NIS 0.05 (5,000+) |
| MSB Authorization | NIS 2 each | - |
| MSB Reversal | NIS 2 each | - |
| Route Planning Point | NIS 0.2/point | NIS 0.1 (bulk) |

### Setup Fees
| Service | Cost |
|---|---|
| Credit Card Terminal | NIS 250 |
| Direct Debit Enrollment | NIS 600 |
| Various Integrations | NIS 250 each |

### API Allowance
- Plans include 5x included actions as API call quota
- API overage: 25% of action overage rate

---

## 26. System Limitations

### Record & Field Limits
| Limit | Value |
|---|---|
| Fields per folder | 50 maximum |
| Short text field | 500 characters |
| Duplicate card merge | 500 cards per operation |
| Reconciliation | 2,000 transactions/rows |

### Import Limits
| Operation | Limit |
|---|---|
| Real-time import | 50 records |
| Async import | 20,000 records |
| Over 20,000 | Blocked |
| Journal entries (real-time) | 2,000 records |
| Journal files | 50,000 accounts, 100,000 transactions |

### Upload & Download
| Operation | Limit |
|---|---|
| Expense file uploads | 200 files/day |
| Material downloads | 250 files (500 for single month) |
| Email attachments | 1.5MB per message |
| Monthly report emails | 10 sends/month |

### API Limits
| Metric | Value |
|---|---|
| Consecutive API calls | ~100 requests/minute |
| Excess rate | Temporary blocking |

### Expense Detection
- Automatic identification: First 3 pages of files up to 15MB

---

## 27. Help Center Structure & URLs

### Main Collections

| Collection | URL | Articles |
|---|---|---|
| Welcome | https://help.sumit.co.il/he/collections/3247675 | 69 |
| Our Modules | https://help.sumit.co.il/he/collections/4030441 | 389 |
| Accounting Portal | https://help.sumit.co.il/he/collections/3233254 | 26 |
| Developers & Integration | https://help.sumit.co.il/he/collections/3322426 | 39 |
| General & Misc | https://help.sumit.co.il/he/collections/3269522 | 28 |
| System Updates | https://help.sumit.co.il/he/collections/3277664 | 11 |

### Key Developer URLs

| Resource | URL |
|---|---|
| API Docs (Interactive) | https://app.sumit.co.il/developers/api/ |
| API Keys Management | https://app.sumit.co.il/developers/keys/ |
| Payments.js Script | https://app.sumit.co.il/scripts/payments.js |
| Data Backup Module | https://app.sumit.co.il/modules/backup/ |

### Developer Section Sub-Collections

| Section | URL | Articles |
|---|---|---|
| WooCommerce | https://help.sumit.co.il/he/collections/5890894 | 19 |
| Triggers | https://help.sumit.co.il/he/collections/3322427 | 8 |
| PayPal | https://help.sumit.co.il/he/collections/3486938 | 2 |
| BlueSnap | https://help.sumit.co.il/he/collections/3486939 | 1 |
| Developers (API) | https://help.sumit.co.il/he/collections/3333669 | 7 |
| Credit Card Integration | https://help.sumit.co.il/he/collections/9245480 | 5 |

---

## Key Article Quick Reference

### Getting Started
- First Steps: https://help.sumit.co.il/he/articles/5668203
- System Orientation Training: https://help.sumit.co.il/he/articles/12299817
- What Can You Do: https://help.sumit.co.il/he/articles/5833398
- Glossary: https://help.sumit.co.il/he/articles/5793143
- Navigation Bars: https://help.sumit.co.il/he/articles/11859669

### Developer Essentials
- General Developer Overview: https://help.sumit.co.il/he/articles/5840952
- Testing & Integration: https://help.sumit.co.il/he/articles/5840939
- Payments JavaScript API: https://help.sumit.co.il/he/articles/5893615
- Credit Card API: https://help.sumit.co.il/he/articles/5833033
- Credit Card Integration: https://help.sumit.co.il/he/articles/5832880
- Test Cards: https://help.sumit.co.il/he/articles/5832877
- Developer Support: https://help.sumit.co.il/he/articles/10501363

### Automation
- Automation Overview: https://help.sumit.co.il/he/articles/11582017
- Triggers Introduction: https://help.sumit.co.il/he/articles/6324125
- Creating Triggers: https://help.sumit.co.il/he/articles/11477015
- Sending Webhooks: https://help.sumit.co.il/he/articles/11577644
- Webhook to Make: https://help.sumit.co.il/he/articles/10442304
- Email Alerts: https://help.sumit.co.il/he/articles/11476911
- Make Integration: https://help.sumit.co.il/he/articles/5840257
- Zapier Integration: https://help.sumit.co.il/he/articles/5840259
- Post-Payment Automation View: https://help.sumit.co.il/he/articles/5846658

### Security & Compliance
- Data Security: https://help.sumit.co.il/he/articles/5840795
- Tax Authority Approval: https://help.sumit.co.il/he/articles/5835290
- System Limitations: https://help.sumit.co.il/he/articles/9394082
- Pricing: https://help.sumit.co.il/he/articles/5507895

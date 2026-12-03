"""Reads the vendor Excel (MarTech Buyer Guide 2027) and writes two files:

- vendor-excel.json (committed): public fields only, which build.mjs merges into the catalog.
  Tier, Matrix, the Expo file name and internal notes stay out, because the repo is public.
- data/excel-test.json (gitignored): tier, Matrix and raw categories for the local-only TEST box.

Run: python scripts/excel-test-data.py "path/to/All-Detail_...xlsx"   (needs openpyxl)
"""
import json, re, sys
import openpyxl

xlsx = sys.argv[1]
norm = lambda s: re.sub(r'[^a-z0-9฀-๿]', '', str(s or '').lower())
site_names = [n.strip() for n in open('vendors.txt', encoding='utf-8') if n.strip()]
by_name = {norm(n): n for n in site_names}

# Excel category (sheet Lists) -> site category slug; see docs/categories-2027-draft.md
CATEGORY = {
    'CRM (B2B/B2C)': 'crm', 'LINE OA / LINE CRM Tools': 'line-oa-crm', 'Marketing Automation': 'marketing-automation',
    'Customer Data Platform': 'customer-data-platform', 'Agentic AI for Marketing': 'agentic-ai-marketing',
    'Analytics & Attribution': 'marketing-analytics-tracking-attribution',
    'Social Listening & Management': 'social-listening-management', 'Social Listening': 'social-listening-management',
    'E-Commerce': 'commerce', 'Chat Technology': 'chat-technology', 'Advertising Technology': 'advertising-technology',
    'Loyalty & Rewards': 'loyalty-rewards', 'Influencer Platforms': 'influencer-platforms',
    'Content Management (CMS)': 'content-management-cms', 'SEO / AEO / GEO Technology': 'seo-aeo-geo',
    'Consent Management / PDPA Tech': 'consent-management',
    '[นอกหมวด] Agency': 'agency', '[นอกหมวด] SI / Service': 'si-service', '[นอกหมวด] Data Service': 'data-service',
    '[นอกหมวด] Media / Publisher': 'media-publisher', '[นอกหมวด] Market Research': 'market-research',
    '[นอกหมวด] SaaS อื่น (HR, ERP, Collaboration)': 'other-saas', '[นอกหมวด] SaaS อื่น': 'other-saas',
    '[นอกหมวด] Brand': 'brand', '[นอกหมวด] Non-MarTech': 'other',
}
FEATURED = {'Diamond Sponsor', 'Platinum Sponsor', 'Gold Sponsor', 'Custom package', 'Premium Booth + Custom package'}
YELLOW = 'FFFFF8DC'  # cells the team marked as filled in later and not yet checked

wb = openpyxl.load_workbook(xlsx, data_only=True)
public, test, unmatched, unknown = {}, {}, [], set()

def read(sheet, global_tool):
    rows = list(wb[sheet].iter_rows())[1:]
    for row in rows:
        cell = [str(c.value).strip() if c.value is not None else '' for c in row[:10]]
        if not cell[1]:
            continue
        if global_tool:
            key = cell[1]
        else:
            expo = cell[2].split('*')[0]  # the Expo name can carry an internal note after "*"
            key = by_name.get(norm(expo)) or by_name.get(norm(cell[1]))
            if not key:
                unmatched.append(cell[1])
                continue
        cats = []
        for c in cell[4:6]:
            if not c or c.startswith('ยังไม่แน่ใจ'):
                continue
            if c not in CATEGORY:
                unknown.add(c)
                continue
            if CATEGORY[c] not in cats:
                cats.append(CATEGORY[c])
        site = cell[6]
        if site and not site.startswith('http'):
            site = 'https://' + site
        public[key] = {
            'name': cell[1], 'categories': cats, 'website': site,
            'websiteUnverified': bool(site) and row[6].fill.fill_type is not None and row[6].fill.fgColor.rgb == YELLOW,
            'summaryTh': cell[7], 'descriptionTh': cell[8],
            'featured': cell[3] in FEATURED, 'global': global_tool,
        }
        test[cell[1]] = {'tier': cell[3], 'categories': [c for c in cell[4:6] if c], 'matrix': cell[9]}

read('เลือกหมวด', False)
read('เลือกหมวด global tools', True)

assert public, 'no rows read'
assert not unknown, f'Excel categories with no site slug: {sorted(unknown)}'
json.dump(public, open('vendor-excel.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(test, open('data/excel-test.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'{len(public)} vendors -> vendor-excel.json + data/excel-test.json; unmatched: {unmatched or "none"}')

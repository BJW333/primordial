import requests, time, json, os, pandas as pd
UA = {'User-Agent': 'primordial-research research-bot'}
os.makedirs('frames', exist_ok=True)
DUR = ['Revenues','RevenueFromContractWithCustomerExcludingAssessedTax','SalesRevenueNet','GrossProfit',
       'NetIncomeLoss','ResearchAndDevelopmentExpense','WeightedAverageNumberOfDilutedSharesOutstanding','CostOfRevenue']
INST = ['Assets','StockholdersEquity']
def get(url, path):
    if os.path.exists(path): return
    for k in range(4):
        r = requests.get(url, headers=UA, timeout=30)
        if r.status_code == 200: open(path,'w').write(r.text); break
        if r.status_code == 404: open(path,'w').write('{}'); break
        time.sleep(2 + 3*k)
    time.sleep(0.15)
n=0
for y in range(2008, 2027):
    for q in range(1,5):
        for c in DUR:
            unit = 'shares' if 'Shares' in c else 'USD'
            get(f'https://data.sec.gov/api/xbrl/frames/us-gaap/{c}/{unit}/CY{y}Q{q}.json', f'frames/{c}_{y}Q{q}.json'); n+=1
        for c in INST:
            get(f'https://data.sec.gov/api/xbrl/frames/us-gaap/{c}/USD/CY{y}Q{q}I.json', f'frames/{c}_{y}Q{q}I.json'); n+=1
get('https://www.sec.gov/files/company_tickers.json','frames/company_tickers.json')
print('requests', n, 'files', len(os.listdir('frames')))

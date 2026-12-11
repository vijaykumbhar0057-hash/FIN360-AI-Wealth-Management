"""FIN360 M7: deterministic, educational household planning; stdlib only."""
from pathlib import Path
from contextlib import closing
import csv,json,math,statistics as st,random,sqlite3,html,calendar,datetime
ROOT=Path(__file__).resolve().parent

def read(root,name):
    with (root/'data'/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def monthly(r):
    if not math.isfinite(r) or r<=-1:raise ValueError('Invalid annual return')
    return (1+r)**(1/12)-1
def annuity(r,n):return n if abs(r)<1e-12 else ((1+r)**n-1)/r
def fv(p,s,r,n):return p*(1+r)**n+s*annuity(r,n)
def pv_growing(first,r,g,n):return sum(first*(1+g)**i/(1+r)**(i+1) for i in range(n))
def qtile(x,p):
    y=sorted(x);i=(len(y)-1)*p;j=int(i);return y[j]+(y[min(j+1,len(y)-1)]-y[j])*(i-j)
def risk(c):
    vals=[c[k] for k in ('risk_tolerance','income_stability','loss_capacity','investment_horizon_score','risk_knowledge')]
    if any(v not in (1,2,3,4,5) for v in vals):raise ValueError('Risk answers 1–5 only')
    score=sum(vals);band='Conservative' if score<=11 else 'Balanced' if score<=18 else 'Growth'
    e={'Conservative':.25,'Balanced':.5,'Growth':.75}[band];e=min(e,.25 if min(c['income_stability'],c['loss_capacity'])<=2 else .75)
    return score,band,e

def tax_gain(stcg,ltcg,st_rate,lt_rate,exemption,cess):
    if min(stcg,ltcg,exemption,st_rate,lt_rate,cess)<0:raise ValueError('Positive gain-only example')
    base=stcg*st_rate+max(0,ltcg-exemption)*lt_rate
    return base*(1+cess)
def goal(name,cost,years,assets,sip,infl,ret):
    n=years*12;r=monthly(ret);target=cost*(1+infl)**years;projected=fv(assets,sip,r,n);required=max(0,(target-assets*(1+r)**n)/annuity(r,n))
    return dict(goal=name,years=years,current_cost=cost,inflation=infl,assumed_return=ret,opening_assets=assets,monthly_sip=sip,future_cost=target,projected=projected,required_sip=required,gap=target-projected,funded_ratio=projected/target)
def calculate(root=ROOT):
    root=Path(root);c=json.loads((root/'data/config.json').read_text());checks=[];t={}
    def ck(name,ok,detail=''):
        checks.append(dict(check_name=name,status='PASS' if ok else 'FAIL',detail=detail));
        if not ok:raise ValueError(name+': '+detail)
    ck('All config values finite',all(isinstance(v,(int,float)) and math.isfinite(v) for v in c.values()))
    ck('Age ordering',0<c['age']<c['retire_age']<c['end_age']<=110)
    ck('Whole schedule periods',all(isinstance(c[k],int) and c[k]>0 for k in ('age','retire_age','end_age','education_years','farm_equipment_years','swp_months','stp_months','family_support_years','simulation_paths')))
    ck('Simulation bounded',100<=c['simulation_paths']<=10000)
    ck('All monetary assumptions nonnegative',all(v>=0 for k,v in c.items() if 'return' not in k))
    ck('Rates valid',all(-1<c[k]<=1 for k in ('equity_return','debt_return','cash_return','retirement_return','inflation','retirement_inflation','insurance_discount','insurance_inflation','retirement_stepup')))
    ck('Tax and trading cost valid',all(0<=c[k]<=1 for k in ('tax_st','tax_lt','cess','rebalancing_cost')))
    ck('Positive goals',min(c['education_cost'],c['farm_equipment_cost'],c['retirement_expense_monthly'])>0)
    hist=read(root,'monthly_returns.csv');ck('28 source observations',len(hist)==28);months=[];market=[]
    for row in hist:
        d=datetime.date.fromisoformat(row['month_end']);months.append(d.year*12+d.month);ck('Source month '+row['month_end'],d.day==calendar.monthrange(d.year,d.month)[1] and row['source_url'].startswith(('https://www.niftyindices.com/','https://niftyindices.com/')))
        r=float(row['N50'])/100;ck('Finite return '+row['month_end'],math.isfinite(r) and r>-1);market.append(dict(month=row['month_end'],equity_return=r,source_url=row['source_url']))
    ck('Continuous history',months==list(range(months[0],months[0]+len(months))))
    ck('Historical boundaries',hist[0]['month_end']=='2024-03-31' and hist[-1]['month_end']=='2026-06-30')
    score,band,e=risk(c);cash=.1;d=1-e-cash;alloc=[dict(asset=a,target_weight=w,assumed_return=r) for a,w,r in [('Equity',e,c['equity_return']),('Debt',d,c['debt_return']),('Cash',cash,c['cash_return'])]]
    ret=sum(x['target_weight']*x['assumed_return'] for x in alloc);ck('Allocation sums to one',math.isclose(e+d+cash,1));ck('Income capacity cap',min(c['income_stability'],c['loss_capacity'])>2 or e<=.25)
    t['assumptions']=[dict(parameter=k,value=v,classification='ILLUSTRATIVE' if not k.startswith('tax_') and k!='cess' else 'HISTORICAL RULE EXAMPLE') for k,v in c.items()]
    t['risk_profile']=[dict(question=k,score=c[k]) for k in ('risk_tolerance','income_stability','loss_capacity','investment_horizon_score','risk_knowledge')]
    surplus=c['monthly_income']-sum(c[k] for k in ('monthly_essential','monthly_discretionary','monthly_emi'));emergency=(c['monthly_essential']+c['monthly_emi'])*c['emergency_months'];em_gap=max(0,emergency-c['liquid_savings']);sips=sum(c[k] for k in ('education_sip','farm_equipment_sip','retirement_monthly_sip'));assigned=sum(c[k] for k in ('education_assets','farm_equipment_assets','retirement_current_assets'))
    ck('No double-counted opening investments',assigned<=c['investable_assets']);ck('Emergency reserve separate',c['liquid_savings']>=0)
    t['cashflow']=[dict(item=k,amount=v) for k,v in [('Income',c['monthly_income']),('Essential expenses',-c['monthly_essential']),('Discretionary',-c['monthly_discretionary']),('EMI',-c['monthly_emi']),('Planned SIPs',-sips)]]
    t['seasonality']=[dict(scenario=label,monthly_income=c['monthly_income']*factor,surplus=c['monthly_income']*factor-c['monthly_essential']-c['monthly_discretionary']-c['monthly_emi'],after_sip=c['monthly_income']*factor-c['monthly_essential']-c['monthly_discretionary']-c['monthly_emi']-sips) for label,factor in [('Lean season',.65),('Normal',1),('Strong season',1.35)]]
    t['allocation']=alloc;t['goals']=[goal('Education',c['education_cost'],c['education_years'],c['education_assets'],c['education_sip'],c['inflation'],ret),goal('Farm equipment',c['farm_equipment_cost'],c['farm_equipment_years'],c['farm_equipment_assets'],c['farm_equipment_sip'],c['inflation'],c['debt_return'])]
    ck('Goal SIP identity',all(math.isclose(fv(g['opening_assets'],g['required_sip'],monthly(g['assumed_return']),g['years']*12),g['future_cost'],abs_tol=1e-6) or g['required_sip']==0 for g in t['goals']))
    years=c['retire_age']-c['age'];duration=c['end_age']-c['retire_age'];first=c['retirement_expense_monthly']*12*(1+c['inflation'])**years;corpus=pv_growing(first,c['retirement_return'],c['retirement_inflation'],duration)
    bal=c['retirement_current_assets'];contrib=0;path=[];r=monthly(ret)
    for yr in range(1,years+1):
        sip=c['retirement_monthly_sip']*(1+c['retirement_stepup'])**(yr-1);bal=fv(bal,sip,r,12);contrib+=12*sip;path.append(dict(year=yr,age=c['age']+yr,monthly_sip=sip,contributions=contrib,closing=bal))
    t['retirement_path']=path;factor=sum(annuity(r,12)*(1+r)**(12*(years-i))*(1+c['retirement_stepup'])**(i-1) for i in range(1,years+1));req=max(0,(corpus-c['retirement_current_assets']*(1+r)**(12*years))/factor)
    t['retirement_drawdown']=[];balance=corpus
    for yr in range(1,duration+1):
        opening=balance;growth=opening*c['retirement_return'];requested=first*(1+c['retirement_inflation'])**(yr-1);paid=min(opening+growth,requested);balance=max(0,opening+growth-paid);t['retirement_drawdown'].append(dict(year=yr,age=c['retire_age']+yr,opening=opening,growth=growth,requested=requested,paid=paid,closing=balance,shortfall=requested-paid))
    ck('Deterministic retirement payout identity',abs(balance)<1e-4 and sum(z['shortfall'] for z in t['retirement_drawdown'])<1e-4)
    t['retirement']=[dict(years_to_retirement=years,withdrawal_years=duration,first_year_expense=first,target_corpus=corpus,projected_corpus=bal,required_monthly_sip=req,planned_monthly_sip=c['retirement_monthly_sip'],gap=corpus-bal)]
    ck('Retirement SIP solve',math.isclose(c['retirement_current_assets']*(1+r)**(12*years)+req*factor,corpus,rel_tol=1e-9) or req==0)
    t['sip_scenarios']=[dict(scenario=label,assumed_return=rr,years=10,monthly_sip=10000,contribution=1200000,terminal=fv(0,10000,monthly(rr),120)) for label,rr in [('Low',.04),('Base',.08),('High',.12),('Zero',0)]]
    # Withdrawal capped by available assets; shortfall is not financed.
    balance=c['swp_initial'];swp=[]
    for n in range(1,c['swp_months']+1):
        opening=balance;growth=opening*monthly(c['retirement_return']);paid=min(c['swp_monthly'],max(0,opening+growth));balance=max(0,opening+growth-paid);swp.append(dict(month_no=n,opening=opening,growth=growth,requested=c['swp_monthly'],paid=paid,shortfall=c['swp_monthly']-paid,closing=balance))
    t['swp']=swp;ck('SWP cash identity',all(math.isclose(x['opening']+x['growth']-x['paid'],x['closing'],abs_tol=1e-7) for x in swp));ck('SWP never negative',all(x['closing']>=0 and x['shortfall']>=0 for x in swp))
    src=c['stp_initial'];dst=0;stp=[]
    for n in range(1,c['stp_months']+1):
        a,b=src,dst;sg=a*monthly(c['cash_return']);dg=b*monthly(c['equity_return']);transfer=min(c['stp_monthly'],a+sg);src=a+sg-transfer;dst=b+dg+transfer;stp.append(dict(month_no=n,source_open=a,destination_open=b,source_growth=sg,destination_growth=dg,transfer=transfer,source_close=src,destination_close=dst,total=src+dst))
    t['stp']=stp;ck('STP internal transfer conserves wealth',all(math.isclose(x['total'],x['source_open']+x['destination_open']+x['source_growth']+x['destination_growth'],abs_tol=1e-7) for x in stp))
    # Historical equity only; non-equity proxy fixed returns, monthly rebalancing, no tax.
    w=100000;peak=w;wealth=[];port=[]
    for x in market:
        rr=e*x['equity_return']+d*monthly(c['debt_return'])+cash*monthly(c['cash_return']);w*=1+rr;peak=max(peak,w);port.append(rr);wealth.append(dict(**x,portfolio_return=rr,wealth=w,drawdown=w/peak-1))
    t['market']=wealth;ck('Historical wealth compounds',math.isclose(w,100000*math.prod(1+x for x in port)))
    # Rebalance after equity +20%, debt +3%, cash flat. Sell-side turnover cost charged from cash.
    before=[c['investable_assets']*x['target_weight']*(1+shock) for x,shock in zip(alloc,[.20,.03,0])];total=sum(before);target=[total*x['target_weight'] for x in alloc];trades=[b-a for a,b in zip(before,target)];cost=sum(max(0,-x) for x in trades)*c['rebalancing_cost'];target[2]-=cost;ck('Rebalancing funded',target[2]>=0);ck('Trade balance before fees',math.isclose(sum(trades),0,abs_tol=1e-7));ck('Rebalance net of fees',math.isclose(sum(target),total-cost))
    t['rebalance']=[dict(asset=x['asset'],before=before[i],target_before_fees=total*x['target_weight'],trade=trades[i],fee=cost if i==2 else 0,after=target[i],after_weight=target[i]/(total-cost)) for i,x in enumerate(alloc)]
    funds=[]
    for x in read(root,'fund_factsheets.csv'):
        a,b=float(x['fund_annual_pct'])/100,float(x['benchmark_annual_pct'])/100;funds.append(dict(fund=x['fund'],plan=x['plan'],years=int(x['period_years']),as_of=x['as_of'],fund_return=a,benchmark_return=b,tracking_difference=a-b,ter=float(x['ter_pct'])/100,nav=float(x['nav_inr']),aum_cr=float(x['aum_cr']),source_url=x['source_url']))
    t['funds']=funds;ck('Fund observations',len(funds)==9 and all(x['ter']>=0 for x in funds));t['published_sip']=[dict(years=int(x['years']),investment_inr=float(x['investment_inr']),fund_value_inr=float(x['fund_value_inr']),benchmark_value_inr=float(x['benchmark_value_inr']),fund_yield=float(x['fund_yield']),benchmark_yield=float(x['benchmark_yield']),as_of=x['as_of'],source_url=x['source_url']) for x in read(root,'published_sip.csv')];ck('Published SIP amounts',all(x['investment_inr']==x['years']*120000 for x in t['published_sip']))
    t['tax_cases']=[]
    for name,short,long in [('Below LTCG threshold',0,100000),('Mixed gains',50000,200000),('Long-term only',0,300000)]:
        tax=tax_gain(short,long,c['tax_st'],c['tax_lt'],c['tax_lt_exemption'],c['cess']);t['tax_cases'].append(dict(scenario=name,short_gain=short,long_gain=long,tax=tax,net_gain=short+long-tax))
    ck('LTCG threshold example',t['tax_cases'][0]['tax']==0)
    support=pv_growing(c['monthly_essential']*12,c['insurance_discount'],c['insurance_inflation'],c['family_support_years']);need=support+c['debt_outstanding']+c['education_cost']+c['final_expenses'];covergap=max(0,need-c['existing_life_cover']);t['insurance']=[dict(support_pv=support,debt=c['debt_outstanding'],education=c['education_cost'],final_expenses=c['final_expenses'],gross_need=need,existing_cover=c['existing_life_cover'],additional_cover_gap=covergap)]
    # Independent bootstrap, no claim of forecast probability; same return path for paired contribution scenarios.
    rng=random.Random(c['seed']);base=[];step=[];fail=0;retire_end=[];retire_fail=0;eq=[x['equity_return'] for x in market];npath=c['simulation_paths'];rr_debt=d*monthly(c['debt_return'])+cash*monthly(c['cash_return']);rret=monthly(c['retirement_return'])
    for _ in range(npath):
        b=s=c['retirement_current_assets']
        for i in range(years*12):
            rr=e*rng.choice(eq)+rr_debt;b=b*(1+rr)+c['retirement_monthly_sip'];s=s*(1+rr)+c['retirement_monthly_sip']*(1+c['retirement_stepup'])**(i//12)
        base.append(b);step.append(s)
        # Starting from required corpus, independent annual withdrawal, stochastic equity/debt mix 25/65/10.
        b=corpus;shortfall=0
        for j in range(duration):
            for k in range(12):b*=1+.25*rng.choice(eq)+.65*monthly(c['debt_return'])+.1*monthly(c['cash_return'])
            need_j=first*(1+c['retirement_inflation'])**j;paid=min(b,need_j);shortfall+=need_j-paid;b-=paid
        retire_end.append(b);retire_fail+=shortfall>1e-6
    t['simulation']=[dict(scenario=label,paths=npath,p05=qtile(a,.05),median=qtile(a,.5),p95=qtile(a,.95),success_rate=sum(x>=corpus for x in a)/npath) for label,a in [('Flat SIP accumulation',base),('Step-up SIP accumulation',step)]]+[dict(scenario='Retirement drawdown from target',paths=npath,p05=qtile(retire_end,.05),median=qtile(retire_end,.5),p95=qtile(retire_end,.95),success_rate=1-retire_fail/npath)]
    ck('Paired step-up paths dominate',all(a<=b+1e-6 for a,b in zip(base,step)));ck('Simulation bounds',all(0<=x['success_rate']<=1 and x['p05']<=x['median']<=x['p95'] for x in t['simulation']))
    t['summary']=[dict(metric=k,value=v) for k,v in [('risk_score',score),('equity_weight',e),('monthly_surplus',surplus),('emergency_target',emergency),('emergency_gap',em_gap),('planned_sips',sips),('unallocated_monthly',surplus-sips),('assumed_portfolio_return',ret),('retirement_target',corpus),('retirement_projection',bal),('retirement_required_sip',req),('life_cover_gap',covergap),('historical_cagr',(w/100000)**(12/len(port))-1),('historical_volatility',st.stdev(port)*math.sqrt(12)),('historical_drawdown',min(x['drawdown'] for x in wealth)),('rebalance_cost',cost),('total_required_sips',sum(g['required_sip'] for g in t['goals'])+req),('required_sip_shortfall',max(0,sum(g['required_sip'] for g in t['goals'])+req-surplus))]]
    t['planning_actions']=[dict(action='Emergency reserve',status='GAP' if em_gap else 'MET',detail='Separate from goal assets; build reserve before increasing risk'),dict(action='Savings affordability',status='GAP' if sum(g['required_sip'] for g in t['goals'])+req>surplus else 'MET',detail='Required initial SIPs compared with current surplus; annual step-ups also need income growth'),dict(action='Income stability',status='REVIEW',detail='Seasonal income stress is illustrative; do not commit fixed SIPs against uncertain income'),dict(action='Insurance and estate',status='REVIEW',detail='Review dependents, policy exclusions, nominations, will, guardianship and beneficiary records with qualified professionals'),dict(action='Tax',status='REVIEW',detail='Historical gain-only example; switches and redemptions can trigger tax and exit loads')];
    t['sources']=[dict(source_id='NSE',scope='Inherited Module 3 monthly TRI; March 2024 spot checked anew; rounded data',url=hist[0]['source_url']),dict(source_id='UTI',scope='July 2026 factsheet returns and SIP',url=t['published_sip'][0]['source_url']),dict(source_id='CBDT',scope='Historical post July 2024 gain-only example; not current tax filing engine',url='https://www.pib.gov.in/Pressreleaseshare.aspx?PRID=2036604&lang=2&reg=48')]
    t['validation']=checks;return t

def run(root=ROOT):
    root=Path(root);t=calculate(root);out=root/'output';out.mkdir(exist_ok=True)
    with closing(sqlite3.connect(out/'fin360_m7.sqlite')) as db,db:
        for name,rows in t.items():
            keys=list(rows[0]);types=['REAL' if isinstance(rows[0][k],(int,float)) else 'TEXT' for k in keys];db.execute(f'DROP TABLE IF EXISTS "{name}"');db.execute(f'CREATE TABLE "{name}" ('+','.join(f'"{k}" {ty}' for k,ty in zip(keys,types))+')');db.executemany(f'INSERT INTO "{name}" VALUES ('+','.join('?' for _ in keys)+')',[[row[k] for k in keys] for row in rows]);
            with (out/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:wr=csv.DictWriter(f,fieldnames=keys);wr.writeheader();wr.writerows(rows)
    # Searchable offline report, chart-free but all data available, simple safe HTML.
    esc=lambda x:html.escape(f'{x:,.4f}' if isinstance(x,float) else str(x));sections=[]
    for name,rows in t.items():
        keys=list(rows[0]);sections.append(f'<details {"open" if name in ("summary","goals","retirement","simulation") else ""}><summary>{esc(name.replace("_"," ").title())} · {len(rows)} rows</summary><div class="table"><table><thead><tr>'+''.join('<th>'+esc(k)+'</th>' for k in keys)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(row[k])+'</td>' for k in keys)+'</tr>' for row in rows)+'</tbody></table></div></details>')
    metrics={row['metric']:row['value'] for row in t['summary']}
    def cards():
        items=[('Monthly surplus',metrics['monthly_surplus']),('Required monthly SIP',metrics['total_required_sips']),('Emergency gap',metrics['emergency_gap']),('Retirement target',metrics['retirement_target'])]
        return '<div class="cards">'+''.join(f'<article><small>{html.escape(label)}</small><strong>INR {value:,.0f}</strong></article>' for label,value in items)+'</div>'
    def bars(title,labels,values,fmt):
        scale=max(max(values),1e-12);parts=[]
        for i,(label,value) in enumerate(zip(labels,values)):
            y=28+i*38;parts.append(f'<text x="8" y="{y+12}" fill="#cbd5e1" font-size="12">{html.escape(label)}</text><rect x="170" y="{y}" width="{max(0,value)/scale*330:.3f}" height="19" rx="4" fill="#2dd4bf"/><text x="510" y="{y+14}" fill="#e2e8f0" font-size="12">{html.escape(fmt(value))}</text>')
        return f'<article><h3>{html.escape(title)}</h3><svg viewBox="0 0 650 {len(values)*38+34}" role="img" aria-label="{html.escape(title)}">'+''.join(parts)+'</svg></article>'
    charts='<div class="charts">'+bars('Initial monthly goal contributions',[r['goal'] for r in t['goals']]+['Retirement'],[r['required_sip'] for r in t['goals']]+[metrics['retirement_required_sip']],lambda v:f'INR {v:,.0f}')+bars('Retirement corpus comparison',['Target','Projected','Step-up median'],[metrics['retirement_target'],metrics['retirement_projection'],t['simulation'][1]['median']],lambda v:f'{v/10000000:.2f} cr')+bars('Historical blended proxy allocation',[r['asset'] for r in t['allocation']],[r['target_weight'] for r in t['allocation']],lambda v:f'{v:.0%}')+bars('Sampled success (not a forecast)',['Flat SIP','Step-up SIP','Target drawdown'],[r['success_rate'] for r in t['simulation']],lambda v:f'{v:.1%}')+'</div>'
    (out/'dashboard.html').write_text('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>FIN360 M7 Wealth Planning</title><style>body{font:15px system-ui;background:#0b1525;color:#e2e8f0;margin:32px}h1{color:#2dd4bf}details{background:#162438;padding:16px;margin:12px 0;border-radius:10px}summary{cursor:pointer;font-weight:bold}.table{overflow:auto;max-height:460px}table{border-collapse:collapse;width:100%}th,td{padding:9px;text-align:left;border-bottom:1px solid #334155}th{position:sticky;top:0;background:#22334a}input{padding:10px;width:320px;max-width:90%}.cards,.charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:14px;margin:18px 0}article{background:#162438;border-radius:12px;padding:18px}article strong{display:block;font-size:22px;margin-top:8px}article small{color:#a4b5c9}article h3{font-size:16px;margin:0}svg{width:100%;height:auto}</style><h1>FIN360 AI / Module 07</h1><h2>Wealth planning intelligence</h2><p>Fictional household · INR · returns as decimals · historical research, not advice. Expand tables to inspect full results.</p><input placeholder="Search workspaces" oninput="document.querySelectorAll(\'details\').forEach(d=>d.hidden=!d.querySelector(\'summary\').textContent.toLowerCase().includes(this.value.toLowerCase()))">'+cards()+charts+''.join(sections),encoding='utf-8')
    print(f'PASS: {len(t["validation"])} checks | {len(t)} tables');return t
if __name__=='__main__':run()

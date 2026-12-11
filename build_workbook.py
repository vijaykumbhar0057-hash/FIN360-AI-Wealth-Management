"""Authoring only; runtime requires just Python stdlib. Fixed schedule lengths in snapshot."""
from pathlib import Path
import json, math, sys, hashlib
from artifact_tool import Workbook, SpreadsheetFile
import pipeline
ROOT=Path(__file__).resolve().parent
c=json.loads((ROOT/'data/config.json').read_text());t=pipeline.calculate(ROOT);wb=Workbook.create();checks=[]
num='#,##0.00;[Red](#,##0.00);-';pct='0.00%;[Red](0.00%);-'
def sheet(name,headers,rows,title=None):
    sh=wb.worksheets.add(name);n=len(headers);end=len(rows)+3
    sh.get_range_by_indexes(0,0,1,n).merge();sh.get_cell(0,0).values=[[title or name+' | INR unless stated']];sh.get_range_by_indexes(0,0,1,n).format={'fill':'#17334D','font':{'bold':True,'color':'#FFFFFF','size':14},'row_height':30}
    sh.get_range_by_indexes(2,0,1,n).values=[headers];sh.get_range_by_indexes(2,0,1,n).format={'fill':'#167D87','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True,'row_height':32}
    if rows:sh.get_range_by_indexes(3,0,len(rows),n).values=rows
    sh.get_range_by_indexes(0,0,end,n).format.column_width=19;sh.get_range_by_indexes(0,0,end,1).format.column_width=33
    sh.get_range_by_indexes(3,0,max(1,len(rows)),n).format.row_height=19
    sh.freeze_panes.freeze_rows(3);return sh

def f(sh,cell,ex,val=None,fmt=num):
    r=sh.get_range(cell);r.formulas=[['='+ex]];r.set_number_format(fmt);r.format.font.color='#008000' if '!' in ex else '#000000'
    if val is not None:checks.append([sh.name,cell,float(val)])
def column(sh,col,rows,fmt=num):
    if not rows:return
    end=3+len(rows);r=sh.get_range(f'{col}4:{col}{end}');r.formulas=[['='+ex] for ex,val in rows];r.set_number_format(fmt)
    for i,(ex,val) in enumerate(rows,4):
        if val is not None:checks.append([sh.name,f'{col}{i}',float(val)])
def data_sheet(name,table,title=None):
    rows=t[table];keys=list(rows[0]);sh=sheet(name,keys,[[r[k] for k in keys] for r in rows],title)
    for j,k in enumerate(keys):
        if k in ('source_url','url','scope','detail','action','scenario','fund'):sh.get_range_by_indexes(0,j,len(rows)+3,1).format.column_width=45
        if isinstance(rows[0][k],(int,float)):sh.get_range_by_indexes(3,j,len(rows),1).set_number_format(pct if k in {'fund_return','benchmark_return','tracking_difference','ter','fund_yield','benchmark_yield','success_rate','drawdown','equity_return','portfolio_return'} else num)
    return sh
summary={x['metric']:x['value'] for x in t['summary']};dash=sheet('Dashboard',['Metric','Value','Scope'],[[k,None,'Fictional household / model'] for k in ('monthly_surplus','emergency_gap','equity_weight','total_required_sips','required_sip_shortfall','retirement_target','retirement_projection','retirement_required_sip','life_cover_gap','historical_cagr','historical_volatility','historical_drawdown')],'FIN360 AI | Module 07 • Wealth planning');dash.get_range('C:C').format.column_width=38
start=sheet('Start',['Stage','Scope'],[[i+1,s] for i,s in enumerate(['Historical data and fund provenance','Cash flow, seasonal income and reserve','Risk profiling and capacity cap','Goal planning and affordability','SIP and step-up contributions','SWP and STP schedules','Retirement accumulation and drawdown','Asset allocation and rebalancing','Mutual fund comparison','Historical tax examples and insurance needs','Bootstrap simulation and suitability controls','Dashboard, SQL and Power BI'])],'Research only | Not a personal recommendation');start.get_range('B:B').format.column_width=85
inp=sheet('Inputs',['Parameter','Value','Scope'],[[k,v,'HISTORICAL RULE' if k.startswith('tax_') or k=='cess' else 'ILLUSTRATIVE'] for k,v in c.items()]);ar={k:i+4 for i,k in enumerate(c)};inp.get_range('B4:B'+str(3+len(c))).format.fill='#FFF2CC';inp.get_range('B4:B'+str(3+len(c))).format.font.color='#0000FF'
for k in c:
    if 'return' in k or 'inflation' in k or k in ('retirement_stepup','rebalancing_cost','tax_st','tax_lt','cess','insurance_discount'):inp.get_range('B'+str(ar[k])).set_number_format(pct)
A=lambda k:f'Inputs!$B${ar[k]}'
# Risk: subjective band vs capacity override.
R=sheet('Risk',['Metric','Value'],[[k,None] for k in ('Questionnaire score','Uncapped equity weight','Capacity-capped equity weight','Debt weight','Cash weight','Assumed blend annual return')]);
f(R,'B4','+'.join(A(k) for k in ('risk_tolerance','income_stability','loss_capacity','investment_horizon_score','risk_knowledge')),summary['risk_score']);f(R,'B5','IF(B4<=11,0.25,IF(B4<=18,0.5,0.75))',.5,pct);f(R,'B6',f'MIN(B5,IF(MIN({A("income_stability")},{A("loss_capacity")})<=2,0.25,0.75))',summary['equity_weight'],pct);f(R,'B7','1-B6-B8',t['allocation'][1]['target_weight'],pct);f(R,'B8','0.1',.1,pct);f(R,'B9',f'B6*{A("equity_return")}+B7*{A("debt_return")}+B8*{A("cash_return")}',summary['assumed_portfolio_return'],pct)
C=sheet('Cashflow',['Metric','Amount'],[[k,None] for k in ('Monthly income','Essential expenses','Discretionary','EMI','Surplus','Emergency target','Emergency gap','Planned SIPs','Unallocated surplus','Total required initial SIPs','Initial SIP shortfall')]);forms=[(A('monthly_income'),c['monthly_income']),(A('monthly_essential'),c['monthly_essential']),(A('monthly_discretionary'),c['monthly_discretionary']),(A('monthly_emi'),c['monthly_emi']),('B4-SUM(B5:B7)',summary['monthly_surplus']),(f'(B5+B7)*{A("emergency_months")}',summary['emergency_target']),(f'MAX(0,B9-{A("liquid_savings")})',summary['emergency_gap']),('+'.join(A(k) for k in ('education_sip','farm_equipment_sip','retirement_monthly_sip')),summary['planned_sips']),('B8-B11',summary['unallocated_monthly']),('SUM(Goals!I4:I5)+Retirement!B9',summary['total_required_sips']),('MAX(0,B13-B8)',summary['required_sip_shortfall'])]
for i,(ex,val) in enumerate(forms,4):f(C,'B'+str(i),ex,val)
# 2 goal funding buckets. Formula driven; no double counting.
G=sheet('Goals',['Goal','Years','Current cost','Opening assets','Monthly SIP','Annual return','Future cost','Projected','Required SIP','Funding gap','Funded ratio'],[[g['goal']]+[None]*10 for g in t['goals']]);
for i,(g,pre) in enumerate(zip(t['goals'],('education','farm_equipment')),4):
    r=f'((1+F{i})^(1/12)-1)';af=f'FV({r},B{i}*12,-1,0,0)'
    for col,ex,k in [('B',A(pre+'_years'),'years'),('C',A(pre+'_cost'),'current_cost'),('D',A(pre+'_assets'),'opening_assets'),('E',A(pre+'_sip'),'monthly_sip'),('F','Risk!B9' if i==4 else A('debt_return'),'assumed_return'),('G',f'C{i}*(1+{A("inflation")})^B{i}','future_cost'),('H',f'D{i}*(1+F{i})^B{i}+E{i}*{af}','projected'),('I',f'MAX(0,(G{i}-D{i}*(1+F{i})^B{i})/{af})','required_sip'),('J',f'G{i}-H{i}','gap'),('K',f'H{i}/G{i}','funded_ratio')]:f(G,col+str(i),ex,g[k],pct if col in 'FK' else num)
ret=t['retirement'][0];P=sheet('Retirement',['Metric','Value'],[[x,None] for x in ('Years to retire','Years in retirement','First annual expense','Target corpus','Projected corpus','Required starting SIP','Gap','Planned starting SIP')]);years=ret['years_to_retirement'];duration=ret['withdrawal_years'];last=3+years;dl=3+duration
# Yearly present value of annual expenses is independently calculated on drawdown sheet.
for i,(ex,k) in enumerate([(f'{A("retire_age")}-{A("age")}','years_to_retirement'),(f'{A("end_age")}-{A("retire_age")}','withdrawal_years'),(f'{A("retirement_expense_monthly")}*12*(1+{A("inflation")})^B4','first_year_expense'),(f'SUM(RetirementDrawdown!I4:I{dl})','target_corpus'),(f'RetirementPath!E{last}','projected_corpus'),(f'MAX(0,(B7-{A("retirement_current_assets")}*(1+Risk!B9)^B4)/SUM(RetirementPath!F4:F{last}))','required_monthly_sip'),('B7-B8','gap'),(A('retirement_monthly_sip'),'planned_monthly_sip')],4):f(P,'B'+str(i),ex,ret[k])
RP=sheet('RetirementPath',['Year','Age','Monthly SIP','Cumulative contributions','Closing balance','SIP future-value factor'],[[r['year'],None,None,None,None,None] for r in t['retirement_path']]);m='((1+Risk!$B$9)^(1/12)-1)';ann=f'FV({m},12,-1,0,0)'
for col in 'BCDEF':
    rows=[]
    for i,r in enumerate(t['retirement_path'],4):
        ex={'B':f'{A("age")}+A{i}','C':f'{A("retirement_monthly_sip")}*(1+{A("retirement_stepup")})^(A{i}-1)','D':f'{"0" if i==4 else "D"+str(i-1)}+12*C{i}','E':f'{A("retirement_current_assets") if i==4 else "E"+str(i-1)}*(1+Risk!$B$9)+C{i}*{ann}','F':f'{ann}*(1+Risk!$B$9)^(Retirement!$B$4-A{i})*(1+{A("retirement_stepup")})^(A{i}-1)'}[col]
        k={'B':'age','C':'monthly_sip','D':'contributions','E':'closing'}.get(col);v=r[k] if k else pipeline.annuity(pipeline.monthly(summary['assumed_portfolio_return']),12)*(1+summary['assumed_portfolio_return'])**(years-r['year'])*(1+c['retirement_stepup'])**(r['year']-1);rows.append((ex,v))
    column(RP,col,rows)
RD=sheet('RetirementDrawdown',['Year','Age','Opening','Growth','Requested','Paid','Closing','Shortfall','PV of requested'],[[r['year']]+[None]*8 for r in t['retirement_drawdown']]);
for col in 'BCDEFGHI':
    rows=[]
    for i,r in enumerate(t['retirement_drawdown'],4):
        ex={'B':f'{A("retire_age")}+A{i}','C':'Retirement!$B$7' if i==4 else 'G'+str(i-1),'D':f'C{i}*{A("retirement_return")}','E':f'Retirement!$B$6*(1+{A("retirement_inflation")})^(A{i}-1)','F':f'MIN(C{i}+D{i},E{i})','G':f'MAX(0,C{i}+D{i}-F{i})','H':f'E{i}-F{i}','I':f'E{i}/(1+{A("retirement_return")})^A{i}'}[col];k={'B':'age','C':'opening','D':'growth','E':'requested','F':'paid','G':'closing','H':'shortfall'}.get(col);rows.append((ex,r[k] if k else r['requested']/(1+c['retirement_return'])**r['year']))
    column(RD,col,rows)
S=sheet('SIP',['Scenario','Assumed annual return','Years','Monthly SIP','Total contributions','Final value'],[[r['scenario'],r['assumed_return'],r['years'],r['monthly_sip'],None,None] for r in t['sip_scenarios']]);S.get_range('B4:B7').set_number_format(pct)
for i,r in enumerate(t['sip_scenarios'],4):
    f(S,'E'+str(i),f'C{i}*12*D{i}',r['contribution']);rm=f'((1+B{i})^(1/12)-1)';f(S,'F'+str(i),f'FV({rm},12*C{i},-D{i},0,0)',r['terminal'])
SW=sheet('SWP',['Month','Opening','Growth','Requested','Paid','Shortfall','Closing'],[[r['month_no']]+[None]*6 for r in t['swp']]);
for col,k in zip('BCDEFG',('opening','growth','requested','paid','shortfall','closing')):
    column(SW,col,[({'B':A('swp_initial') if i==4 else f'G{i-1}','C':f'B{i}*((1+{A("retirement_return")})^(1/12)-1)','D':A('swp_monthly'),'E':f'MIN(D{i},MAX(0,B{i}+C{i}))','F':f'D{i}-E{i}','G':f'MAX(0,B{i}+C{i}-E{i})'}[col],r[k]) for i,r in enumerate(t['swp'],4)])
ST=sheet('STP',['Month','Source open','Destination open','Source growth','Destination growth','Transfer','Source close','Destination close','Total'],[[r['month_no']]+[None]*8 for r in t['stp']]);
for col,k in zip('BCDEFGHI',('source_open','destination_open','source_growth','destination_growth','transfer','source_close','destination_close','total')):
    column(ST,col,[({'B':A('stp_initial') if i==4 else f'G{i-1}','C':'0' if i==4 else f'H{i-1}','D':f'B{i}*((1+{A("cash_return")})^(1/12)-1)','E':f'C{i}*((1+{A("equity_return")})^(1/12)-1)','F':f'MIN({A("stp_monthly")},B{i}+D{i})','G':f'B{i}+D{i}-F{i}','H':f'C{i}+E{i}+F{i}','I':f'G{i}+H{i}'}[col],r[k]) for i,r in enumerate(t['stp'],4)])
M=sheet('Market',['Month end','Equity TRI return','Blended proxy return','Wealth','Running peak','Drawdown','Source URL'],[[r['month'],r['equity_return'],None,None,None,None,r['source_url']] for r in t['market']]);M.get_range('B4:B31').set_number_format(pct);M.get_range('G:G').format.column_width=50
for col,k in [('C','portfolio_return'),('D','wealth'),('E',None),('F','drawdown')]:
    rows=[];peak=100000
    for i,r in enumerate(t['market'],4):
        peak=max(peak,r['wealth']);ex={'C':f'Risk!$B$6*B{i}+Risk!$B$7*((1+{A("debt_return")})^(1/12)-1)+Risk!$B$8*((1+{A("cash_return")})^(1/12)-1)','D':f'{100000 if i==4 else "D"+str(i-1)}*(1+C{i})','E':f'MAX({100000 if i==4 else "E"+str(i-1)},D{i})','F':f'D{i}/E{i}-1'}[col];rows.append((ex,r[k] if k else peak))
    column(M,col,rows,pct if col in 'CF' else num)
RE=sheet('Rebalance',['Asset','Shock','Target weight','Before','Target pre-fee','Trade','Fee','After','After weight'],[[r['asset'],z,None,None,None,None,None,None,None] for r,z in zip(t['rebalance'],(.2,.03,0))]);
for i,r in enumerate(t['rebalance'],4):
    for col,ex,k in [('C',f'Risk!B{i+2}',None),('D',f'{A("investable_assets")}*C{i}*(1+B{i})','before'),('E',f'SUM($D$4:$D$6)*C{i}','target_before_fees'),('F',f'E{i}-D{i}','trade'),('G',f'-(MIN(0,F4)+MIN(0,F5)+MIN(0,F6))*{A("rebalancing_cost")}' if i==6 else '0','fee'),('H',f'E{i}-G{i}','after'),('I',f'H{i}/SUM($H$4:$H$6)','after_weight')]:f(RE,col+str(i),ex,r[k] if k else t['allocation'][i-4]['target_weight'],pct if col in 'CI' else num)
RE.get_range('B4:B6').set_number_format(pct)
F=data_sheet('Funds','funds','Published mutual fund snapshot | July 2026');
for i,r in enumerate(t['funds'],4):f(F,'G'+str(i),f'E{i}-F{i}',r['tracking_difference'],pct)
data_sheet('PublishedSIP','published_sip');TX=sheet('Tax',['Scenario','Short gain','Long gain','Illustrative tax','After-tax gain'],[[r['scenario'],r['short_gain'],r['long_gain'],None,None] for r in t['tax_cases']],'Historical 2024 reform example | not tax filing advice')
for i,r in enumerate(t['tax_cases'],4):f(TX,'D'+str(i),f'(B{i}*{A("tax_st")}+MAX(0,C{i}-{A("tax_lt_exemption")})*{A("tax_lt")})*(1+{A("cess")})',r['tax']);f(TX,'E'+str(i),f'B{i}+C{i}-D{i}',r['net_gain'])
IN=sheet('Insurance',['Metric','Value'],[[k,None] for k in ('Family support PV','Debt','Education need','Final expenses','Gross need','Existing cover','Gap')]);ins=t['insurance'][0];SP=sheet('SupportPV',['Year','Family support','Present value'],[[i,None,None] for i in range(1,c['family_support_years']+1)]);column(SP,'B',[(f'{A("monthly_essential")}*12*(1+{A("insurance_inflation")})^(A{i}-1)',c['monthly_essential']*12*(1+c['insurance_inflation'])**(i-4)) for i in range(4,4+c['family_support_years'])]);column(SP,'C',[(f'B{i}/(1+{A("insurance_discount")})^A{i}',c['monthly_essential']*12*(1+c['insurance_inflation'])**(i-4)/(1+c['insurance_discount'])**(i-3)) for i in range(4,4+c['family_support_years'])]);
for i,(ex,k) in enumerate([(f'SUM(SupportPV!C4:C{3+c["family_support_years"]})','support_pv'),(A('debt_outstanding'),'debt'),(A('education_cost'),'education'),(A('final_expenses'),'final_expenses'),('SUM(B4:B7)','gross_need'),(A('existing_life_cover'),'existing_cover'),('MAX(0,B8-B9)','additional_cover_gap')],4):f(IN,'B'+str(i),ex,ins[k])
data_sheet('Simulation','simulation','Python bootstrap output snapshot | no Excel random simulation');data_sheet('Seasonality','seasonality');data_sheet('Actions','planning_actions');data_sheet('Sources','sources');data_sheet('Controls','validation')
for i,(k,ex) in enumerate(zip(('monthly_surplus','emergency_gap','equity_weight','total_required_sips','required_sip_shortfall','retirement_target','retirement_projection','retirement_required_sip','life_cover_gap','historical_cagr','historical_volatility','historical_drawdown'),('Cashflow!B8','Cashflow!B10','Risk!B6','Cashflow!B13','Cashflow!B14','Retirement!B7','Retirement!B8','Retirement!B9','Insurance!B10','(Market!D31/100000)^(12/28)-1','STDEV(Market!C4:C31)*SQRT(12)','MIN(Market!F4:F31)')),4):f(dash,'B'+str(i),ex,summary[k],pct if k in ('equity_weight','historical_cagr','historical_volatility','historical_drawdown') else num)
# Snapshot validation register and formulas; Python expectation values are frozen defaults.
V=sheet('Reconciliation',['Worksheet','Cell','Python expected','Excel actual','Difference'],[[n,a,v,None,None] for n,a,v in checks]);
# Formula references across all checked cells; avoids expensive volatile INDIRECT.
V.get_range(f'D4:D{3+len(checks)}').formulas=[[f"='{n}'!{a}"] for n,a,v in checks];V.get_range(f'E4:E{3+len(checks)}').formulas=[[f'=D{i}-C{i}'] for i in range(4,4+len(checks))];V.get_range(f'C4:E{3+len(checks)}').set_number_format('#,##0.000000;[Red](#,##0.000000);-')
# one clear chart; no misleading simulated probabilities on deterministic worksheets.
try:
    chart=RP.charts.add('line',RP.get_range(f'A3:A{last}'));series=chart.series.add('Retirement corpus');series.category_formula=f'RetirementPath!$A$4:$A${last}';series.formula=f'RetirementPath!$E$4:$E${last}';chart.title_text='Projected retirement corpus (INR)';chart.set_position('H3','O18')
except Exception as e:print('Chart optional:',e)
print(wb.inspect({'kind':'table','range':'Dashboard!A3:C15','include':'values,formulas','table_max_rows':13,'table_max_cols':3}).ndjson)
try:wb.render({'sheet_name':'Dashboard','range':'A1:C15','scale':1.5}).save(str(ROOT/'output/workbook_preview.png'))
except Exception as e:print('Render:',e)
(ROOT/'data/workbook_input_hashes.json').write_text(json.dumps({n:hashlib.sha256((ROOT/'data'/n).read_bytes()).hexdigest() for n in ('config.json','monthly_returns.csv','fund_factsheets.csv','published_sip.csv')},indent=2),encoding='utf-8');(ROOT/'data/workbook_checks.json').write_text(json.dumps(checks),encoding='utf-8');SpreadsheetFile.export_xlsx(wb).save(str(ROOT/'FIN360_Module7_Final_Master.xlsx'));print('Workbook exported',len(checks),'checks')

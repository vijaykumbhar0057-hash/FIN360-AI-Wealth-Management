"""Generate a native PBIP using the same PBIR / model.bim structure as Module 5.
Native rendering and DAX refresh must be checked in Power BI Desktop on Windows.
"""
from pathlib import Path, PureWindowsPath
import json,uuid,copy,math,sys
import pipeline
ROOT=Path(__file__).resolve().parent
NAME='FIN360_Module7_Wealth_Planning'
def build(root=ROOT,target=None,windows_root=None):
    root=Path(root);target=Path(target or root/'powerbi/native_project');templates=root/'powerbi/templates';tables=pipeline.calculate(root)
    def load(n):return json.loads((templates/n).read_text(encoding='utf-8'))
    def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
    def uid(key):return uuid.uuid5(uuid.NAMESPACE_URL,'fin360-m7/'+key).hex[:20]
    def tag(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'fin360-m7/'+key))
    def fmt(k):
        return '0.00%' if k in {'target_weight','assumed_return','equity_return','portfolio_return','drawdown','inflation','funded_ratio','fund_return','benchmark_return','tracking_difference','ter','fund_yield','benchmark_yield','after_weight','success_rate'} else '#,##0.00;(#,##0.00);-'
    model=load('model.json');model['name']=NAME;model['model']['tables']=[];byname={}
    for name,rows in tables.items():
        keys=list(rows[0]);cols=[];mtypes=[];quoted=[];numeric=[]
        for k in keys:
            values=[r[k] for r in rows if r[k] is not None];numeric_col=bool(values) and all(isinstance(v,(int,float)) for v in values) or k in {'irr','moic','ev_ebitda','value'}
            dtype='double' if numeric_col else 'string';typ='type number' if numeric_col else 'type text'
            if k in {'month'} and not numeric_col:dtype='dateTime';typ='type date'
            cc=dict(name=k,dataType=dtype,sourceColumn=k,summarizeBy='none',lineageTag=tag(name+'/'+k))
            if dtype=='double':cc['formatString']=fmt(k)
            if dtype=='dateTime':cc['formatString']='yyyy-MM-dd'
            cols.append(cc);mtypes.append('{"'+k+'", '+typ+'}');quoted.append('"'+k+'"');
            if dtype!='string':numeric.append('"'+k+'"')
        path=str(PureWindowsPath(windows_root)/'output'/(name+'.csv')) if windows_root else str((root/'output'/(name+'.csv')).resolve())
        path=path.replace('"','""')
        expr=['let',f'    Source = Csv.Document(File.Contents("{path}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),','    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {'+', '.join(numeric)+'}),','    Typed = Table.TransformColumnTypes(Nulls, {'+', '.join(mtypes)+'}, "en-US"),','    Selected = Table.SelectColumns(Typed, {'+', '.join(quoted)+'})','in','    Selected']
        td=dict(name=name,lineageTag=tag(name),columns=cols,measures=[],partitions=[dict(name=name,mode='import',source=dict(type='m',expression=expr))]);model['model']['tables'].append(td);byname[name]=td
    def measure(t,n,e,fs):
        n='M7 '+n
        if n not in [m['name'] for m in byname[t]['measures']]:byname[t]['measures'].append(dict(name=n,expression=e,formatString=fs,lineageTag=tag(t+'/'+n)))
        return (t,n,'Measure')
    model['model']['annotations'][0]['value']=json.dumps(list(tables))
    def metric(k,title,fs='#,##0.00'):
        return measure('summary',title,f'CALCULATE(MAX(\'summary\'[value]), \'summary\'[metric] = "{k}")',fs)
    def m(t,k,title=None):return measure(t,title or k.replace('_',' ').title(),f'SELECTEDVALUE(\'{t}\'[{k}])',fmt(k))
    def field(t,k):return (t,k,'Column')
    def project(q):
        t,k,kind=q;return dict(field={kind:dict(Expression=dict(SourceRef=dict(Entity=t)),Property=k)},queryRef=t+'.'+k,nativeQueryRef=k)
    rep=target/(NAME+'.Report');sem=target/(NAME+'.SemanticModel');pages=rep/'definition/pages';order=[];vis_count=0
    def page(num,title,cards,graphs,tab):
        nonlocal vis_count
        pid=uid('page'+str(num));order.append(pid);d=load('page.json');d.update(name=pid,displayName=f'{num:02} | {title}');write(pages/pid/'page.json',d)
        def add(kind,title,state,x,y,w,h,sort=None):
            nonlocal vis_count
            vis_count+=1;vid=uid('visual'+str(vis_count));v=load(kind+'.json');v['name']=vid;v['position']=dict(x=x,y=y,z=vis_count*1000,width=w,height=h,tabOrder=vis_count*1000);query={'queryState':{role:{'projections':[project(q) for q in fields]} for role,fields in state.items()}}
            if sort:query['sortDefinition']={'sort':[{'field':project(sort)['field'],'direction':'Ascending'}]}
            v['visual']['query']=query;v['visual']['visualContainerObjects']['title'][0]['properties']['text']['expr']['Literal']['Value']="'"+title.replace("'","''")+"'";write(pages/pid/'visuals'/vid/'visual.json',v)
        for i,(title,q) in enumerate(cards):
            w=1240/len(cards);add('card',title,{'Values':[q]},20+i*w,12,w-8,100)
        top=125 if cards else 12
        for i,(kind,title,category,ys) in enumerate(graphs):
            w=1240/len(graphs);add(kind,title,{'Category':[category],'Y':ys},20+i*w,top,w-12,325,category)
        start=top+340 if graphs else top
        for i,(title,t,keys) in enumerate(tab):
            w=1240/len(tab);add('tableEx',title,{'Values':[field(t,k) for k in keys]},20+i*w,start,w-12,700-start)
    chk=measure('validation','Checks',"COUNTROWS('validation')",'0');passed=measure('validation','Passed checks','CALCULATE(COUNTROWS(\'validation\'), \'validation\'[status] = "PASS")','0');failed=measure('validation','Failed checks','[M7 Checks] - [M7 Passed checks]','0')
    page(1,'Household cash flow and readiness',[('Monthly surplus | INR',metric('monthly_surplus','Monthly surplus')),('Emergency reserve gap | INR',metric('emergency_gap','Reserve gap')),('Initial SIP affordability shortfall | INR',metric('required_sip_shortfall','SIP shortfall'))],[('clusteredBarChart','Cash flows | INR',field('cashflow','item'),[m('cashflow','amount','Cash flow amount')])],[('Seasonal income stress | hypothetical','seasonality',['scenario','monthly_income','surplus','after_sip'])])
    page(2,'Risk profile and asset allocation',[('Risk score / 25',metric('risk_score','Risk score','0')),('Capacity-capped equity weight',metric('equity_weight','Equity weight','0.00%'))],[('clusteredColumnChart','Illustrative allocation',field('allocation','asset'),[m('allocation','target_weight','Target allocation')])],[('Risk questionnaire','risk_profile',['question','score']),('Model weights and return assumptions','allocation',['asset','target_weight','assumed_return'])])
    page(3,'Goal based financial planning',[('Total initial required SIP | INR',metric('total_required_sips','Required SIP total')),('Existing planned SIP | INR',metric('planned_sips','Planned SIP total'))],[('clusteredColumnChart','Goal target and projected value | INR',field('goals','goal'),[m('goals','future_cost','Goal cost'),m('goals','projected','Goal projection')])],[('Distinct goal assets; INR','goals',['goal','years','future_cost','projected','required_sip','gap','funded_ratio'])])
    page(4,'Retirement accumulation',[('Target at retirement | INR',metric('retirement_target','Retirement target')),('Projected at retirement | INR',metric('retirement_projection','Retirement projection')),('Required starting monthly SIP | INR',metric('retirement_required_sip','Retirement SIP'))],[('lineChart','Deterministic accumulated corpus | INR',field('retirement_path','year'),[m('retirement_path','closing','Corpus path'),m('retirement_path','contributions','Cumulative contributions')])],[('Annual end-of-year withdrawals from target corpus','retirement_drawdown',['year','age','requested','paid','closing','shortfall'])])
    page(5,'SIP and published fund SIP performance',[],[('clusteredColumnChart','10-year illustrative SIP terminal value | INR',field('sip_scenarios','scenario'),[m('sip_scenarios','terminal','SIP terminal'),m('sip_scenarios','contribution','SIP capital')]),('clusteredColumnChart','Published UTI SIP values | INR',field('published_sip','years'),[m('published_sip','fund_value_inr','Published fund SIP'),m('published_sip','benchmark_value_inr','Published benchmark SIP')])],[('Published SIP study as of 31 July 2026','published_sip',['years','investment_inr','fund_value_inr','benchmark_value_inr','fund_yield','benchmark_yield'])])
    page(6,'SWP and STP mechanics',[],[('lineChart','SWP remaining balance | INR',field('swp','month_no'),[m('swp','closing','SWP balance')]),('lineChart','STP internal transfer | INR',field('stp','month_no'),[m('stp','source_close','STP source'),m('stp','destination_close','STP destination')])],[('SWP cash flow','swp',['month_no','requested','paid','closing','shortfall']),('STP cash flow','stp',['month_no','transfer','source_close','destination_close','total'])])
    page(7,'Asset allocation and rebalancing',[('Historical blended proxy CAGR',metric('historical_cagr','Historical CAGR','0.00%')),('Historical blended proxy volatility',metric('historical_volatility','Historical volatility','0.00%'))],[('lineChart','Illustrative blended proxy wealth | INR',field('market','month'),[m('market','wealth','Historical wealth')]),('clusteredColumnChart','Rebalancing after assumed shocks | INR',field('rebalance','asset'),[m('rebalance','before','Before rebalance'),m('rebalance','after','After rebalance')])],[('Monthly sample: equity observed; debt and cash assumed','market',['month','equity_return','portfolio_return','wealth','drawdown'])])
    page(8,'Mutual fund and ETF analytics',[],[],[('Published fund observations; returns and TER as percentages','funds',['fund','plan','years','fund_return','benchmark_return','tracking_difference','ter','nav','aum_cr'])])
    page(9,'Tax and insurance needs',[('Illustrative additional life cover need | INR',metric('life_cover_gap','Life cover gap'))],[('clusteredColumnChart','Historical tax-rule examples | INR',field('tax_cases','scenario'),[m('tax_cases','tax','Illustrative tax'),m('tax_cases','net_gain','Net gain')])],[('Simplified gain-only tax examples','tax_cases',['scenario','short_gain','long_gain','tax','net_gain']),('Needs-based life cover estimate','insurance',['support_pv','gross_need','existing_cover','additional_cover_gap'])])
    page(10,'Monte Carlo and suitability',[('Paths per scenario',measure('simulation','Paths per scenario',"MAX('simulation'[paths])",'0'))],[('clusteredColumnChart','Bootstrap success rates; not probability forecasts',field('simulation','scenario'),[m('simulation','success_rate','Simulated success')])],[('Terminal quantiles | INR','simulation',['scenario','p05','median','p95','success_rate']),('Planning gaps and review items','planning_actions',['action','status','detail'])])
    page(11,'Controls and sources',[('Checks',chk),('Passed',passed),('Failed',failed)],[],[('Financial controls','validation',['check_name','status','detail']),('Source register','sources',['source_id','scope','url'])])
    d=load('project.json');d['artifacts'][0]['report']['path']=NAME+'.Report';write(target/(NAME+'.pbip'),d)
    d=load('definition.pbir');d['datasetReference']['byPath']['path']='../'+NAME+'.SemanticModel';write(rep/'definition.pbir',d)
    write(rep/'definition/report.json',load('report.json'));write(rep/'definition/version.json',load('version.json'));d=load('pages.json');d.update(pageOrder=order,activePageName=order[0]);write(pages/'pages.json',d);write(sem/'definition.pbism',load('definition.pbism'));write(sem/'model.bim',model)
    # Case-insensitive namespace test: protect against the Module 5 column/measure collision.
    colnames={c['name'].casefold() for t in byname.values() for c in t['columns']}
    measures=[m['name'].casefold() for t in byname.values() for m in t['measures']]
    assert len(measures)==len(set(measures)), 'Duplicate measure names'
    assert not colnames.intersection(measures), 'Column/measure collision'
    # field and position structural verification
    for path in pages.glob('*/visuals/*/visual.json'):
        v=json.loads(path.read_text());pos=v['position'];assert pos['x']+pos['width']<=1280 and pos['y']+pos['height']<=720
        for role in v['visual']['query']['queryState'].values():
            for pr in role['projections']:
                kind,obj=next(iter(pr['field'].items()));t=obj['Expression']['SourceRef']['Entity'];assert obj['Property'] in [a['name'] for a in byname[t]['measures' if kind=='Measure' else 'columns']]
    total=sum(len(t['measures']) for t in byname.values());print(f'PASS: PBIP structural checks | {len(order)} pages | {vis_count} visuals | {len(byname)} tables | {total} measures');return dict(pages=len(order),visuals=vis_count,tables=len(byname),measures=total)
if __name__=='__main__':build(windows_root=r'C:\FIN360_AI\FIN360_Module7_Final')

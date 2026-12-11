import unittest,tempfile,shutil,json,math,sqlite3,sys
from pathlib import Path
from contextlib import closing
import pipeline,build_powerbi,install,verify_workbook,run_sql
ROOT=Path(__file__).resolve().parents[1]
class Models(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=pipeline.calculate(ROOT);cls.c=json.loads((ROOT/'data/config.json').read_text());cls.s={r['metric']:r['value'] for r in cls.t['summary']}
    def test_monthly_rate(self):self.assertAlmostEqual((1+pipeline.monthly(.08))**12,1.08)
    def test_invalid_rate(self):
        for r in (-1,float('nan'),float('inf')):
            with self.assertRaises(ValueError):pipeline.monthly(r)
    def test_zero_rate(self):self.assertEqual(pipeline.fv(500,100,0,12),1700)
    def test_fv_recurrence(self):
        b=1234;r=.005
        for _ in range(24):b=b*(1+r)+99
        self.assertAlmostEqual(b,pipeline.fv(1234,99,r,24))
    def test_growing_annuity_equal_rates(self):self.assertAlmostEqual(pipeline.pv_growing(100,.06,.06,30),3000/1.06)
    def test_risk_cap(self):self.assertEqual(pipeline.risk(self.c),(16,'Balanced',.25))
    def test_high_capacity(self):
        c={**self.c,'risk_tolerance':5,'income_stability':5,'loss_capacity':5,'investment_horizon_score':5,'risk_knowledge':5};self.assertEqual(pipeline.risk(c),(25,'Growth',.75))
    def test_invalid_risk(self):
        with self.assertRaises(ValueError):pipeline.risk({**self.c,'risk_knowledge':6})
    def test_monthly_surplus(self):self.assertEqual(self.s['monthly_surplus'],30000)
    def test_reserve_separate(self):self.assertEqual(self.s['emergency_gap'],180000)
    def test_goal_zero_rate(self):
        g=pipeline.goal('test',1000,1,100,50,0,0);self.assertAlmostEqual(g['required_sip'],75);self.assertEqual(g['projected'],700)
    def test_goal_required_sip(self):
        for g in self.t['goals']:self.assertAlmostEqual(pipeline.fv(g['opening_assets'],g['required_sip'],pipeline.monthly(g['assumed_return']),g['years']*12),g['future_cost'],places=5)
    def test_infeasible_budget(self):self.assertGreater(self.s['total_required_sips'],self.s['monthly_surplus'])
    def test_seasonality(self):self.assertEqual(self.t['seasonality'][0]['after_sip'],-33000)
    def test_retirement_projection(self):self.assertAlmostEqual(self.t['retirement_path'][-1]['closing'],self.s['retirement_projection'])
    def test_retirement_drawdown(self):self.assertAlmostEqual(self.t['retirement_drawdown'][-1]['closing'],0,places=4)
    def test_swp(self):
        for r in self.t['swp']:self.assertAlmostEqual(r['opening']+r['growth']-r['paid'],r['closing']);self.assertGreaterEqual(r['closing'],0)
    def test_stp(self):
        for r in self.t['stp']:self.assertAlmostEqual(r['source_open']+r['destination_open']+r['source_growth']+r['destination_growth'],r['total'])
    def test_rebalance(self):self.assertAlmostEqual(sum(r['trade'] for r in self.t['rebalance']),0);self.assertAlmostEqual(sum(r['after_weight'] for r in self.t['rebalance']),1)
    def test_tax(self):self.assertEqual(pipeline.tax_gain(50000,200000,.2,.125,125000,.04),20150);self.assertEqual(pipeline.tax_gain(0,125000,.2,.125,125000,.04),0)
    def test_tax_invalid(self):
        with self.assertRaises(ValueError):pipeline.tax_gain(-1,0,.2,.125,125000,.04)
    def test_fund_tracking(self):self.assertAlmostEqual(self.t['funds'][1]['tracking_difference'],-.0037)
    def test_simulation_quantiles(self):
        for r in self.t['simulation']:self.assertLessEqual(r['p05'],r['median']);self.assertLessEqual(r['median'],r['p95']);self.assertTrue(0<=r['success_rate']<=1)
    def test_simulation_pair(self):self.assertGreater(self.t['simulation'][1]['median'],self.t['simulation'][0]['median'])
    def test_quantile(self):self.assertEqual(pipeline.qtile([0,10],.25),2.5)
    def test_check_rows(self):self.assertTrue(all(r['status']=='PASS' for r in self.t['validation']))
    def test_cached_workbook(self):self.assertEqual(verify_workbook.verify(ROOT)[2],1466)
class Files(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name);self.root=self.base/'FIN360_Module7_Final';self.root.mkdir();shutil.copytree(ROOT/'data',self.root/'data');shutil.copytree(ROOT/'powerbi',self.root/'powerbi',ignore=shutil.ignore_patterns('native_project'));shutil.copy2(ROOT/'FIN360_Module7_Final_Master.xlsx',self.root/'FIN360_Module7_Final_Master.xlsx')
    def tearDown(self):self.tmp.cleanup()
    def alter(self,**kw):
        p=self.root/'data/config.json';c=json.loads(p.read_text());c.update(kw);p.write_text(json.dumps(c))
    def test_bad_age(self):
        self.alter(retire_age=25)
        with self.assertRaises(ValueError):pipeline.calculate(self.root)
    def test_bad_assets(self):
        self.alter(education_assets=900000)
        with self.assertRaises(ValueError):pipeline.calculate(self.root)
    def test_bad_month(self):
        p=self.root/'data/monthly_returns.csv';x=p.read_text().splitlines();x[2]=x[1];p.write_text('\n'.join(x))
        with self.assertRaises(ValueError):pipeline.calculate(self.root)
    def test_swp_depletion(self):
        self.alter(swp_initial=100,swp_monthly=10000,simulation_paths=100);t=pipeline.calculate(self.root);self.assertGreater(t['swp'][0]['shortfall'],0);self.assertEqual(t['swp'][1]['paid'],0)
    def test_snapshot_guard(self):
        self.alter(monthly_income=200000)
        with self.assertRaisesRegex(ValueError,'Inputs changed'):verify_workbook.verify(self.root)
    def test_db_cleanup_and_pbip(self):
        self.alter(simulation_paths=100);t=pipeline.run(self.root);db=self.root/'output/fin360_m7.sqlite'
        with closing(sqlite3.connect(db)) as c:self.assertEqual(c.execute('SELECT COUNT(*) FROM goals').fetchone()[0],2)
        db.unlink();pipeline.run(self.root);self.assertTrue(db.is_file());result=build_powerbi.build(self.root,self.base/'pbi',windows_root=r'C:\FIN360_AI\FIN360_Module7_Final');self.assertEqual(result['pages'],11);self.assertEqual(result['tables'],23)
        model=json.loads((self.base/'pbi'/f'{build_powerbi.NAME}.SemanticModel/model.bim').read_text());cols={c['name'].casefold() for t in model['model']['tables'] for c in t['columns']};meas=[m['name'].casefold() for t in model['model']['tables'] for m in t['measures']];self.assertFalse(cols.intersection(meas));self.assertEqual(len(meas),len(set(meas)))
    def test_launcher_preservation(self):
        l=self.base/'FIN360_Launcher';l.mkdir();(l/'modern_gui.py').write_text('original');p=l/'modules.local.json';old={str(i):{'dashboard':[str(i)]} for i in range(4,7)};p.write_text(json.dumps(old));self.assertTrue(install.register(self.base));d=json.loads(p.read_text());self.assertEqual({k:d[k] for k in old},old);self.assertEqual(d['7'],install.ENTRY);self.assertEqual((l/'modern_gui.py').read_text(),'original');before=p.read_bytes();self.assertTrue(install.register(self.base));self.assertEqual(before,p.read_bytes());self.assertEqual(len(list((self.base/'FIN360_Launcher_Backups').glob('*.json'))),1)
    def test_custom_registration(self):
        l=self.base/'FIN360_Launcher';l.mkdir();(l/'modern_gui.py').write_text('original');p=l/'modules.local.json';p.write_text('{"7":{"dashboard":["custom.html"]}}');b=p.read_bytes();self.assertFalse(install.register(self.base));self.assertEqual(b,p.read_bytes())
    def test_missing_launcher(self):self.assertFalse(install.register(self.base))
if __name__=='__main__':unittest.main()

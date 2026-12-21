import unittest,sqlite3
from lab import fixture,load,kpis,forecast
class Tests(unittest.TestCase):
    def setUp(self): self.db=sqlite3.connect(':memory:')
    def tearDown(self): self.db.close()
    def test_weighted(self):
        load(self.db,[(0,'ED',10,9,5),(1,'ED',20,10,6)]);self.assertEqual(kpis(self.db),[('ED',11,63.33,0)])
    def test_replay(self):
        load(self.db,fixture());load(self.db,fixture());self.assertEqual(self.db.execute('select count(*) from daily').fetchone()[0],360)
    def test_invalid(self):
        with self.assertRaises(ValueError):load(self.db,[(0,'ED',10,11,5)])
    def test_rollback(self):
        with self.assertRaises(ValueError):load(self.db,[(0,'ED',10,9,5),(1,'ED',10,11,5)])
        self.assertEqual(self.db.execute('select count(*) from daily').fetchone()[0],0)
    def test_forecast(self):
        load(self.db,fixture());self.assertEqual(forecast(self.db)['test_days'],29)

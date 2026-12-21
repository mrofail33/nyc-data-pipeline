"""Synthetic hospital operations dashboard and leakage-aware forecast baseline."""
import sqlite3, random, json
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
def fixture(days=120,seed=9):
    rng=random.Random(seed)
    for day in range(days):
        for unit,capacity,base in [('ED',65,40),('MED',45,30),('SURG',30,19)]:
            arrivals=max(0,round(base+(day%7<5)*7+rng.gauss(0,4)))
            occupied=min(capacity,max(0,arrivals+rng.randint(-3,9)))
            yield (day,unit,capacity,occupied,arrivals)
def load(db,rows):
    db.execute('CREATE TABLE IF NOT EXISTS daily(day INTEGER,unit TEXT,capacity INTEGER,occupied INTEGER,arrivals INTEGER, PRIMARY KEY(day,unit))')
    with db:
        for d,u,c,o,a in rows:
            if any(type(x) is not int for x in (d,c,o,a)) or d<0 or c<=0 or not 0<=o<=c or a<0 or u not in ('ED','MED','SURG'): raise ValueError('invalid daily record')
            db.execute('INSERT OR REPLACE INTO daily VALUES(?,?,?,?,?)',(d,u,c,o,a))
def kpis(db):
    return db.execute('SELECT unit, sum(arrivals), round(100.0*sum(occupied)/sum(capacity),2), sum(case when occupied>=capacity then 1 else 0 end) FROM daily GROUP BY unit ORDER BY unit').fetchall()
def forecast(db,unit='ED'):
    rows=db.execute('SELECT day, arrivals FROM daily WHERE unit=? ORDER BY day',(unit,)).fetchall()
    # Use day-of-week and prior week arrivals; split in chronological order.
    by_day=dict(rows); examples=[(d,[d%7<5,by_day[d-7]],a) for d,a in rows if d-7 in by_day]
    cut=int(.75*len(examples)); tr,te=examples[:cut],examples[cut:]
    model=LinearRegression().fit([x for d,x,a in tr],[a for d,x,a in tr])
    y=[a for d,x,a in te]; prediction=model.predict([x for d,x,a in te])
    return dict(train_days=len(tr),test_days=len(te),model_mae=float(mean_absolute_error(y,prediction)),weekly_baseline_mae=float(mean_absolute_error(y,[x[1] for d,x,a in te])))
if __name__=='__main__':
    db=sqlite3.connect(':memory:');load(db,fixture());print(json.dumps({'columns':['unit','arrivals','occupancy_pct','full_days'],'kpis':kpis(db),'forecast':forecast(db)},indent=2))

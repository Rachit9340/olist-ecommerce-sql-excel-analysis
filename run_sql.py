import sqlite3,pandas as pd,re,sys
con=sqlite3.connect('olist.db'); pd.set_option('display.width',220)
sc=open('sql/02_clean_and_model.sql').read()
print(pd.read_sql(sc.split('-- ===== MODEL')[0],con).to_string(index=False))
con.executescript('-- ===== MODEL'+sc.split('-- ===== MODEL')[1])
only=sys.argv[1:]
for b in re.split(r'\n(?=-- Q\d+\.)',open('sql/03_analysis_queries.sql').read()):
    n=re.match(r'-- (Q\d+)',b).group(1)
    if only and n not in only: continue
    df=pd.read_sql(b,con); df.to_csv(f'data/results/{n}.csv',index=False)
    print(b.split('\n')[0]); print(df.to_string(index=False)); print()

import sqlite3,pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.chart import LineChart,BarChart,Reference
from openpyxl.utils import get_column_letter
con=sqlite3.connect('olist.db')
o=pd.read_sql("select order_id,ym,customer_state,main_payment_type,review_score,delivery_days,days_vs_estimate,is_late,items_value,freight_value from v_orders",con)
cat=pd.read_sql("""select category, count(distinct order_id) orders, round(sum(price),0) revenue, round(avg(review_score),2) avg_review from v_items group by category order by revenue desc limit 15""",con)
F='Arial'; hdr=PatternFill('solid',fgColor='1F3864'); hf=Font(name=F,bold=True,color='FFFFFF'); bf=Font(name=F)
wb=Workbook(); d=wb.active; d.title='Data_Orders'
d.append(list(o.columns))
for r in o.itertuples(index=False): d.append([None if pd.isna(x) else x for x in r])
n=len(o)+1
for c in d[1]: c.fill=hdr; c.font=hf
for i,w in enumerate([34,9,8,14,8,10,10,7,11,11],1): d.column_dimensions[get_column_letter(i)].width=w
d.freeze_panes='A2'
R=lambda col:f"Data_Orders!${col}$2:${col}${n}"
def title(s,t): s['A1']=t; s['A1'].font=Font(name=F,bold=True,size=14)
def head(s,row,labels):
    for i,l in enumerate(labels,1):
        c=s.cell(row=row,column=i,value=l); c.fill=hdr; c.font=hf; c.alignment=Alignment(horizontal='center',wrap_text=True)
def put(s,r,c,v,nf=None,bold=False):
    x=s.cell(row=r,column=c,value=v); x.font=Font(name=F,bold=bold)
    if nf: x.number_format=nf
def chart(kind,s,ttl,cats,vals,anchor,w=18,h=8):
    ch=LineChart() if kind=='line' else BarChart()
    if kind!='line': ch.type='col'
    ch.title=ttl; ch.width=w; ch.height=h; ch.legend=None; ch.roundedCorners=False
    ch.add_data(vals,titles_from_data=True); ch.set_categories(cats); ch.x_axis.delete=False; ch.y_axis.delete=False
    s.add_chart(ch,anchor)
# KPI
k=wb.create_sheet('KPI Summary',0); title(k,'Olist E-Commerce - KPI Summary (delivered orders, Jan 2017 - Aug 2018)')
head(k,3,['KPI','Value'])
kp=[('Delivered orders',f'=COUNTA({R("A")})','#,##0'),('Revenue (BRL, item value)',f'=SUM({R("I")})','#,##0'),
('Average order value (BRL)','=B5/B4','#,##0.0'),('Freight as % of revenue',f'=SUM({R("J")})/B5','0.0%'),
('Average review score',f'=AVERAGE({R("E")})','0.00'),('Average delivery time (days)',f'=AVERAGE({R("F")})','0.0'),
('Late delivery rate',f'=AVERAGE({R("H")})','0.0%')]
for i,(a,f,nf) in enumerate(kp,4): put(k,i,1,a); put(k,i,2,f,nf,True)
k['A13']='Source: Olist Brazilian E-Commerce Public Dataset (Kaggle, CC BY-NC-SA 4.0). Revenue excludes freight; only delivered orders are counted.'; k['A13'].font=Font(name=F,italic=True,size=9)
k.column_dimensions['A'].width=34; k.column_dimensions['B'].width=16
# Monthly
m=wb.create_sheet('Monthly Trend'); title(m,'Monthly Revenue, Orders and MoM Growth'); head(m,3,['Month','Orders','Revenue','AOV','MoM Growth %'])
months=sorted(o.ym.unique())
for i,ym in enumerate(months,4):
    put(m,i,1,ym); put(m,i,2,f'=COUNTIFS({R("B")},A{i})','#,##0'); put(m,i,3,f'=SUMIFS({R("I")},{R("B")},A{i})','#,##0')
    put(m,i,4,f'=C{i}/B{i}','#,##0.0')
    if i>4: put(m,i,5,f'=C{i}/C{i-1}-1','0.0%')
last=3+len(months)
chart('line',m,'Monthly Revenue (BRL)',Reference(m,min_col=1,min_row=4,max_row=last),Reference(m,min_col=3,min_row=3,max_row=last),'G3')
for c,w in zip('ABCDE',[11,10,13,10,14]): m.column_dimensions[c].width=w
# State
st=wb.create_sheet('State Analysis'); title(st,'Top 10 States: Revenue vs Delivery Performance'); head(st,3,['State','Orders','Revenue','Avg Delivery Days','Late %','Avg Review'])
states=list(pd.read_csv('data/results/Q4.csv').customer_state)
for i,s_ in enumerate(states,4):
    put(st,i,1,s_); put(st,i,2,f'=COUNTIFS({R("C")},A{i})','#,##0'); put(st,i,3,f'=SUMIFS({R("I")},{R("C")},A{i})','#,##0')
    put(st,i,4,f'=AVERAGEIFS({R("F")},{R("C")},A{i})','0.0'); put(st,i,5,f'=AVERAGEIFS({R("H")},{R("C")},A{i})','0.0%'); put(st,i,6,f'=AVERAGEIFS({R("E")},{R("C")},A{i})','0.00')
chart('bar',st,'Revenue by State (BRL)',Reference(st,min_col=1,min_row=4,max_row=13),Reference(st,min_col=3,min_row=3,max_row=13),'H3',16)
for c,w in zip('ABCDEF',[8,10,13,12,9,11]): st.column_dimensions[c].width=w
# Delivery vs review
dl=wb.create_sheet('Delivery vs Reviews'); title(dl,'Does Late Delivery Hurt Customer Reviews?'); head(dl,3,['Delivery Bucket','Min days vs est.','Max days vs est.','Orders','Avg Review','% Bad Reviews (<=2)'])
bk=[('On time / early',-999,0),('Late 1-3 days',0.0001,3),('Late 4-7 days',3.0001,7),('Late 8+ days',7.0001,999)]
for i,(a,lo,hi) in enumerate(bk,4):
    put(dl,i,1,a); x=dl.cell(row=i,column=2,value=lo); x.font=Font(name=F,color='0000FF'); y=dl.cell(row=i,column=3,value=hi); y.font=Font(name=F,color='0000FF')
    cond=f'{R("G")},">="&B{i},{R("G")},"<="&C{i},{R("E")},">0"'
    put(dl,i,4,f'=COUNTIFS({cond})','#,##0'); put(dl,i,5,f'=AVERAGEIFS({R("E")},{R("G")},">="&B{i},{R("G")},"<="&C{i})','0.00')
    put(dl,i,6,f'=COUNTIFS({R("G")},">="&B{i},{R("G")},"<="&C{i},{R("E")},"<=2")/D{i}','0.0%')
dl['A9']='Blue cells are editable thresholds. Orders without a review are excluded.'; dl['A9'].font=Font(name=F,italic=True,size=9)
chart('bar',dl,'Average Review by Delivery Bucket',Reference(dl,min_col=1,min_row=4,max_row=7),Reference(dl,min_col=5,min_row=3,max_row=7),'H3',14)
for c,w in zip('ABCDEF',[18,14,14,10,12,18]): dl.column_dimensions[c].width=w
# Payment
pm=wb.create_sheet('Payment Mix'); title(pm,'Payment Method Mix'); head(pm,3,['Payment Type','Orders','Share %','AOV'])
types=['credit_card','boleto','voucher','debit_card']
for i,t in enumerate(types,4):
    put(pm,i,1,t); put(pm,i,2,f'=COUNTIFS({R("D")},A{i})','#,##0'); put(pm,i,3,f'=B{i}/SUM($B$4:$B$7)','0.0%'); put(pm,i,4,f'=SUMIFS({R("I")},{R("D")},A{i})/B{i}','#,##0.0')
for c in 'ABCD': pm.column_dimensions[c].width=15
# Category (SQL output)
ca=wb.create_sheet('Category Analysis'); title(ca,'Top 15 Categories by Revenue (output of SQL view v_items)'); head(ca,3,['Category','Orders','Revenue','Avg Review','Revenue Share %'])
for i,r in enumerate(cat.itertuples(index=False),4):
    put(ca,i,1,r.category); put(ca,i,2,int(r.orders),'#,##0'); put(ca,i,3,float(r.revenue),'#,##0'); put(ca,i,4,float(r.avg_review),'0.00')
    put(ca,i,5,f"=C{i}/'KPI Summary'!$B$5",'0.0%')
chart('bar',ca,'Revenue by Category (BRL)',Reference(ca,min_col=1,min_row=4,max_row=18),Reference(ca,min_col=3,min_row=3,max_row=18),'H3',20)
for c,w in zip('ABCDE',[24,10,12,11,16]): ca.column_dimensions[c].width=w
# SQL result sheets
for nm,f,t in [('Seller Concentration','Q9','Seller Revenue Concentration (SQL Q9)'),('Customer Segments','Q11','Customer Segments (SQL Q11)'),('Repeat Purchase','Q7','First Order Late vs On Time: Repeat Rate (SQL Q7)')]:
    s=wb.create_sheet(nm); df=pd.read_csv(f'data/results/{f}.csv'); title(s,t); head(s,3,list(df.columns))
    for r,row in enumerate(df.itertuples(index=False),4):
        for c,v in enumerate(row,1): put(s,r,c,v,'#,##0' if isinstance(v,(int,float)) and not isinstance(v,bool) and abs(v)>=1000 else None)
    for i in range(1,len(df.columns)+1): s.column_dimensions[get_column_letter(i)].width=26
wb.save('excel/Olist_Ecommerce_Analysis.xlsx'); print('saved',n)

import pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
r=lambda n:pd.read_csv(f'data/results/{n}.csv')
q1=r('Q1').iloc[0]; q2=r('Q2'); q3=r('Q3'); q4=r('Q4'); q5=r('Q5'); q8=r('Q8'); q9=r('Q9'); q11=r('Q11'); q6=r('Q6').iloc[0]
NAVY,GOLD,RED,TEAL,GREY='#1f4e9c','#e8a317','#d1495b','#2a9d8f','#6b7280'
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':11,'axes.titleweight':'bold','axes.titlelocation':'left'})
fig=plt.figure(figsize=(16,13),facecolor='#f3f4f6'); gs=GridSpec(4,6,figure=fig,height_ratios=[0.55,1.3,1.3,1.3],hspace=0.6,wspace=0.9,left=0.05,right=0.97,top=0.90,bottom=0.05)
fig.text(0.05,0.955,'Olist E-Commerce: Delivery Performance & Customer Satisfaction',fontsize=20,fontweight='bold',color='#1f2937')
fig.text(0.05,0.93,'Real data: Olist Brazilian E-Commerce (Kaggle) | Delivered orders, Jan 2017 - Aug 2018 | Revenue in BRL excl. freight | SQL + Excel analysis',fontsize=10,color=GREY)
kp=[('Orders',f'{int(q1.orders):,}'),('Revenue',f'BRL {q1.revenue/1e6:.2f}M'),('Avg order value',f'BRL {q1.aov:.0f}'),('Avg review',f'{q1.avg_review:.2f} / 5'),('Late deliveries',f'{q1.late_pct}%'),('Repeat customers',f'{q6.repeat_pct}%')]
for i,(a,b) in enumerate(kp):
    ax=fig.add_subplot(gs[0,i]); ax.axis('off'); ax.add_patch(plt.Rectangle((0,0),1,1,transform=ax.transAxes,fc='white',ec='#e5e7eb'))
    ax.text(0.5,0.58,b,ha='center',va='center',fontsize=17,fontweight='bold',color=NAVY,transform=ax.transAxes); ax.text(0.5,0.18,a,ha='center',va='center',fontsize=10,color=GREY,transform=ax.transAxes)
ax=fig.add_subplot(gs[1,:4]); ax.plot(range(len(q2)),q2.revenue/1e3,color=NAVY,lw=2.5,marker='o',ms=4); ax.set_title('Monthly revenue (BRL thousand)'); ax.set_ylim(0,1150)
ax.set_xticks(range(0,len(q2),2)); ax.set_xticklabels(q2.ym[::2],rotation=45,ha='right',fontsize=8); ax.grid(axis='y',alpha=.3)
pk=q2.revenue.idxmax(); ax.annotate(f'Peak {q2.ym[pk]}: BRL {q2.revenue[pk]/1e3:.0f}K',(pk,q2.revenue[pk]/1e3),xytext=(pk-7,1060),fontsize=9,arrowprops=dict(arrowstyle='->'))
ax=fig.add_subplot(gs[1,4:]); ax.barh(q3.category[::-1],q3.revenue[::-1]/1e3,color=NAVY); ax.set_title('Top 10 categories (BRL thousand)'); ax.tick_params(labelsize=8)
lab=[x[3:] for x in q5.delivery_bucket]; cols=[TEAL,GOLD,'#e76f51',RED]
ax=fig.add_subplot(gs[2,:2]); b=ax.bar(lab,q5.avg_review,color=cols); ax.set_title('Avg review by delivery timing'); ax.set_ylim(0,5); ax.tick_params(axis='x',labelsize=7,rotation=20)
for x,v in zip(b,q5.avg_review): ax.text(x.get_x()+x.get_width()/2,v+.08,f'{v:.2f}',ha='center',fontsize=9,fontweight='bold')
ax=fig.add_subplot(gs[2,2:4]); b=ax.bar(lab,q5.pct_bad_reviews,color=cols); ax.set_title('% bad reviews (1-2 stars)'); ax.set_ylim(0,95); ax.tick_params(axis='x',labelsize=7,rotation=20)
for x,v in zip(b,q5.pct_bad_reviews): ax.text(x.get_x()+x.get_width()/2,v+1.5,f'{v:.0f}%',ha='center',fontsize=9,fontweight='bold')
ax=fig.add_subplot(gs[2,4:]); ax.bar(q4.customer_state,q4.late_pct,color=[RED if v>10 else GOLD for v in q4.late_pct]); ax.set_title('Late delivery % by state (top 10 by revenue; red = above 10%)',fontsize=9); ax.tick_params(labelsize=8)
ax=fig.add_subplot(gs[3,:2]); ax.pie(q8.share_pct,labels=q8.main_payment_type,autopct=lambda p:f'{p:.1f}%' if p>4 else '',colors=[NAVY,GOLD,TEAL,GREY,RED][:len(q8)],textprops={'fontsize':8},wedgeprops=dict(width=.45)); ax.set_title('Payment method mix')
ax=fig.add_subplot(gs[3,2:4]); ax.bar(['Top 20%','20-40%','40-60%','60-80%','Bottom 20%'],q9.share_pct,color=GOLD); ax.set_title('Revenue share by seller group (%)'); ax.set_ylim(0,95); ax.tick_params(axis='x',labelsize=7,rotation=20)
for i,v in enumerate(q9.share_pct): ax.text(i,v+1.5,f'{v:.0f}%',ha='center',fontsize=9,fontweight='bold')
ax=fig.add_subplot(gs[3,4:]); ax.barh(q11.segment[::-1],q11.customers[::-1],color=NAVY); ax.set_title('Customer segments (customers)'); ax.tick_params(labelsize=8)
fig.savefig('images/dashboard.jpg',dpi=110,format='jpg',pil_kwargs={'quality':92})

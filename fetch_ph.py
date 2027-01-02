# 화이자 실적 · 주식수 · 공시 (코로나 사이클 추가)
src=open('fetch_fin.py').read().split('TAG=re.compile')[0]
src=src.replace("L=json.load(open('fin_list.json'))","L={'all':['PFE']}").replace("out_fin/facts.json.gz","out_fin/facts_ph.json.gz").replace("out_fin/log.json","out_fin/log_ph.json")
exec(src)
b=open('fetch_8k2.py').read().replace("json.load(open('news_key2.json'))","{'c5|PFE':{'a':'2020-01-02','b':'2022-01-31'}}").replace('news8k_b','news8k_ph')
exec(b)
y=open('fetch_yf2.py').read().replace("json.load(open('fin_list.json'))['all']","['PFE']").replace('yf2.json','yf2_ph.json')
exec(y)
# 재실행

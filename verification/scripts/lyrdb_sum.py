import sys,collections,xml.etree.ElementTree as ET,glob
cnt=collections.Counter(); desc={}
for f in glob.glob(sys.argv[1]+'/*.lyrdb'):
    r=ET.parse(f).getroot()
    for c in r.find('categories'):
        n=c.findtext('name'); desc[n]=c.findtext('description')
    for it in r.find('items'):
        cat=it.findtext('category').strip("'"); cnt[cat]+=1
for k,v in sorted(cnt.items(),key=lambda kv:-kv[1]): print(f'{v:6d} {k:28s} {desc.get(k,"")[:110]}')
print('TOTAL',sum(cnt.values()))

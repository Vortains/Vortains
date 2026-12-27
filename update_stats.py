import json, os, random, urllib.request, datetime
TOKEN=os.environ['GH_TOKEN']; USER='Vortains'
def gql(q):
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':q}).encode(),
        headers={'Authorization':f'Bearer {TOKEN}','Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(req))['data']['user']
u=gql('''{user(login:"Vortains"){followers{totalCount} repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}''')
cal=u['contributionsCollection']['contributionCalendar']
days=[d for w in cal['weeks'] for d in w['contributionDays']]
total=cal['totalContributions']; repos=u['repositories']['totalCount']; followers=u['followers']['totalCount']
active=sum(1 for d in days if d['contributionCount']>0)
busiest=max(days,key=lambda d:d['contributionCount'])
# stats strip
stats=[(str(total),'CONTRIBUTIONS'),(str(repos),'REPOS'),(str(followers),'FOLLOWERS'),(str(active),'ACTIVE DAYS')]
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="130" viewBox="0 0 1000 130"><rect width="1000" height="130" rx="18" fill="#101418"/>']
for i,(v,l) in enumerate(stats):
    x=60+i*240
    s.append(f'<text x="{x}" y="62" font-family="sans-serif" font-size="40" font-weight="bold" fill="#f0f6fc">{v}</text>')
    s.append(f'<text x="{x}" y="94" font-family="monospace" font-size="14" fill="#39d353" letter-spacing="2">{l}</text>')
s.append('</svg>'); open('stats.svg','w').write(''.join(s))
# contribution city from real calendar (weeks x 7)
weeks=cal['weeks'][-53:]
mx=max(1,max(d['contributionCount'] for w in weeks for d in w['contributionDays']))
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="400" viewBox="0 0 1000 400"><rect width="1000" height="400" rx="18" fill="#06231f"/>']
s.append('<text x="36" y="48" font-family="monospace" font-size="14" letter-spacing="3" fill="#7ee8d8">CONTRIBUTION CITY</text>')
s.append(f'<text x="36" y="92" font-family="sans-serif" font-size="34" font-weight="bold" fill="#ffffff">{total} contributions in the last year</text>')
s.append(f'<text x="36" y="122" font-family="sans-serif" font-size="16" fill="#9fd8cf">{active} active days · busiest day: {busiest["contributionCount"]}</text>')
ox,oy=120,370; dx,dy=13,6.5; sz=10.5
for y in range(7):
 for x,w in enumerate(weeks):
  if y>=len(w['contributionDays']): continue
  c=w['contributionDays'][y]['contributionCount']
  lvl=0 if c==0 else min(4,1+int(c/mx*3.99))
  h=lvl*17+2; cx=ox+(x-y)*dx; cy=oy-(x+y)*dy*0.55
  top=f"{cx},{cy-h} {cx+sz},{cy-h+dy} {cx},{cy-h+2*dy} {cx-sz},{cy-h+dy}"
  left=f"{cx-sz},{cy-h+dy} {cx},{cy-h+2*dy} {cx},{cy+2*dy} {cx-sz},{cy+dy}"
  right=f"{cx},{cy-h+2*dy} {cx+sz},{cy-h+dy} {cx+sz},{cy+dy} {cx},{cy+2*dy}"
  col=['#0b3d34','#0f766e','#14b8a6','#2dd4bf','#5eead4'][lvl]
  s.append(f'<polygon points="{left}" fill="{col}" opacity="0.5"/><polygon points="{right}" fill="{col}" opacity="0.78"/><polygon points="{top}" fill="{col}"/>')
s.append('</svg>'); open('contribution-city.svg','w').write(''.join(s))
# activity last 90 days real
last=days[-90:]; mx2=max(1,max(d['contributionCount'] for d in last))
path=' '.join(f"{36+i*10.3:.0f},{240-d['contributionCount']/mx2*140:.0f}" for i,d in enumerate(last))
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="290" viewBox="0 0 1000 290"><rect width="1000" height="290" rx="18" fill="#0a1628"/><text x="36" y="46" fill="#7dd3fc" font-family="monospace" font-size="14" letter-spacing="3">CONTRIBUTION ACTIVITY</text><text x="36" y="86" fill="#ffffff" font-family="sans-serif" font-size="30" font-weight="bold">{sum(d['contributionCount'] for d in last)} contributions · last 90 days</text><polygon points="36,250 {path} 964,250" fill="#38bdf8" opacity="0.15"/><polyline points="{path}" fill="none" stroke="#38bdf8" stroke-width="3"/></svg>'''
open('activity.svg','w').write(svg)
print('updated',total,repos,followers,active)

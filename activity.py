"""Regenerate the profile's public activity graphic with GitHub CLI."""
import collections
import html
import json
import subprocess
from pathlib import Path

query = """{user(login:"vinitpatil33"){
 repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false){
 nodes{languages(first:50){edges{size node{name}}}}}
 contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
}}"""
user = json.loads(subprocess.check_output(["gh","api","graphql","-f","query="+query]))["data"]["user"]
repos = user["repositories"]["nodes"]
languages = collections.Counter()
for repo in repos:
    for edge in repo["languages"]["edges"]:
        languages[edge["node"]["name"]] += edge["size"]
weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
days = [d for week in weeks for d in week["contributionDays"]]
streak = best = total = 0
for day in days:
    count = day["contributionCount"]
    total += count
    streak = streak + 1 if count else 0
    best = max(best, streak)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 258" font-family="Arial,sans-serif" fill="#e6f1fc"><rect width="960" height="258" rx="18" fill="#101e33"/>']
def label(x,y,value,size=18,color="#e6f1fc"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{html.escape(str(value))}</text>')
for x,n,title in [(30,total,'Contributions'),(265,best,'Longest streak (days)'),(545,len(repos),'Public non-forks')]:
    label(x,40,n,28)
    label(x,65,title,16,"#a7c1d8")
label(735,38,"Year ending",16,"#a7c1d8")
label(735,63,days[-1]["date"])
path=[]
for x,w in enumerate(weeks):
    for y,d in enumerate(w["contributionDays"]):
        a,b=30+17*x,85+17*y
        color=["#203651","#256a72","#229c91","#46d6b2","#acf6cd"][min(4,d["contributionCount"])]
        svg.append(f'<rect x="{a}" y="{b}" width="14" height="14" rx="3" fill="{color}"/>')
        if d["contributionCount"]:
            path.append(f"{a+7},{b+7}")
if path:
    track="M"+" L".join(path+path[-2::-1])
    for i in range(8):
        svg.append(f'<circle r="{6-i*.5}" fill="#ffd580" opacity="{1-i*.1}"><animateMotion dur="32s" begin="-{(8-i)*.12}s" repeatCount="indefinite" path="{track}"/></circle>')
label(30,236,"By bytes   /   "+"     ".join(f"{name} {size/sum(languages.values()):.0%}" for name,size in languages.most_common(4)),17)
Path("assets/activity.svg").write_text("\n".join(svg+["</svg>"]))

import json, os, urllib.request
from datetime import datetime, timedelta, timezone
tok = os.environ["CF_TOKEN"]; acc = os.environ["CF_ACC"]
H = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
ini = (datetime.now(timezone.utc).date() - timedelta(days=30)).isoformat()
q = """query($a:String!,$d:Date!){viewer{accounts(filter:{accountTag:$a}){
 dia:rumPageloadEventsAdaptiveGroups(limit:40,filter:{date_geq:$d},orderBy:[date_ASC]){count sum{visits} dimensions{date}}
 pais:rumPageloadEventsAdaptiveGroups(limit:8,filter:{date_geq:$d},orderBy:[count_DESC]){count sum{visits} dimensions{countryName}}
 br:rumPageloadEventsAdaptiveGroups(limit:40,filter:{date_geq:$d,countryName:"BR"},orderBy:[date_ASC]){count sum{visits} dimensions{date}}
 brdisp:rumPageloadEventsAdaptiveGroups(limit:5,filter:{date_geq:$d,countryName:"BR"},orderBy:[count_DESC]){count sum{visits} dimensions{deviceType}}
 brref:rumPageloadEventsAdaptiveGroups(limit:10,filter:{date_geq:$d,countryName:"BR"},orderBy:[count_DESC]){count dimensions{refererHost}}
 brpag:rumPageloadEventsAdaptiveGroups(limit:15,filter:{date_geq:$d,countryName:"BR"},orderBy:[count_DESC]){count dimensions{requestPath}}
 brcid:rumPageloadEventsAdaptiveGroups(limit:12,filter:{date_geq:$d,countryName:"BR"},orderBy:[count_DESC]){count sum{visits} dimensions{userAgentBrowser userAgentOS}}
}}}"""
r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql", json.dumps({"query": q, "variables": {"a": acc, "d": ini}}).encode(), H)
try:
    with urllib.request.urlopen(r, timeout=40) as x: out = json.loads(x.read().decode())
except urllib.error.HTTPError as e: out = {"erro": e.read().decode()[:800]}
ig = os.environ.get("IG", "")
if ig:
    import urllib.parse
    def g(u):
        try:
            with urllib.request.urlopen(u, timeout=30) as x: return json.loads(x.read().decode())
        except urllib.error.HTTPError as e: return {"erro": e.read().decode()[:300]}
    out["instagram"] = g("https://graph.instagram.com/v23.0/me?" + urllib.parse.urlencode({"fields": "username,followers_count,media_count", "access_token": ig}))
    out["ig_insights"] = g("https://graph.instagram.com/v23.0/me/insights?" + urllib.parse.urlencode({"metric": "reach,accounts_engaged,profile_views,website_clicks", "period": "day", "metric_type": "total_value", "since": int((datetime.now(timezone.utc)-timedelta(days=28)).timestamp()), "until": int(datetime.now(timezone.utc).timestamp()), "access_token": ig}))
json.dump(out, open("/tmp/out/acessos.json", "w"), ensure_ascii=False, indent=1)

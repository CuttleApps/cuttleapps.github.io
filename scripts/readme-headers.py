#!/usr/bin/env python3
"""Discover Android apps and render self-contained README SVGs from their actual launcher icons.
No image host or per-README app list is needed. A .shoal-app.json file can override the name,
icon path and description; Android apps with the standard launcher files are discovered too.
"""
import argparse,json,math,os,re,textwrap,urllib.request,urllib.error,xml.etree.ElementTree as ET
from pathlib import Path
from html import escape
A='{http://schemas.android.com/apk/res/android}'
ROOT=Path(__file__).resolve().parents[1]

def request(url):
    headers={'Accept':'application/vnd.github+json','User-Agent':'Shoal-README-headers'}
    if os.getenv('GH_TOKEN'):headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=30) as r:return r.read()

def plain(colour):
    """#RRGGBB, from Android's #AARRGGBB."""
    return '#'+colour[-6:] if colour else '#006B5E'

def discover(org,local=None):
    if local: repos=[{'name':p.name,'default_branch':'main'} for p in local.iterdir() if (p/'app/build.gradle.kts').is_file()]
    else:
        repos=[];page=1
        while True:
            batch=json.loads(request(f'https://api.github.com/orgs/{org}/repos?per_page=100&page={page}'))
            repos.extend(r for r in batch if not r['archived'] and not r['fork'])
            if len(batch)<100:break
            page+=1
    apps=[]
    for repo in repos:
        slug=repo['name']
        def read(path):
            return (local/slug/path).read_bytes() if local else request(f'https://raw.githubusercontent.com/{org}/{slug}/{repo["default_branch"]}/{path}')
        try:
            gradle=read('app/build.gradle.kts').decode()
        except (FileNotFoundError,urllib.error.HTTPError):continue
        try:meta=json.loads(read('.shoal-app.json'))
        except (FileNotFoundError,urllib.error.HTTPError):meta={}
        name=meta.get('name') or (re.search(r'resValue\("string",\s*"app_name",\s*"([^"]+)"',gradle).group(1))
        vector=ET.fromstring(read(meta.get('icon','app/src/main/res/drawable/ic_launcher_foreground.xml')))
        colours={e.attrib['name']:e.text for e in ET.fromstring(read(meta.get('colours','app/src/main/res/values/icon_colors.xml')))}
        paths=[]
        for node in vector.iter('path'):
            fill=node.get(A+'fillColor','#006B5E');fill=colours.get(fill.removeprefix('@color/'),fill)
            if re.fullmatch('#[0-9A-Fa-f]{8}',fill):fill='#'+fill[3:]+fill[1:3]
            if not re.fullmatch('#(?:[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})',fill):raise ValueError('Unsupported icon colour: '+fill)
            paths.append(f'<path fill="{fill}" fill-rule="{escape(node.get(A+"fillType","nonzero").lower())}" d="{escape(node.get(A+"pathData",""),quote=True)}"/>')
        apps.append({'slug':slug,'name':name,'description':meta.get('description',f'{name}: a Cuttle app for Android.'),'paths':''.join(paths),
            'back':plain(colours.get('icon_bg')),'seed':plain(colours.get('icon_shape'))})
    if not apps:raise ValueError('No Android apps found; refusing to replace the catalogue')
    return sorted(apps,key=lambda a:(a['slug'] not in('cuttleapps','shoal'),a['name'].casefold()))

def tone(seed,light,chroma):
    """A light or dark tone of a colour, like a Material You palette. A grey stays grey."""
    r,g,b=(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in (int(seed[i:i+2],16)/255 for i in (1,3,5)))
    l=(.4122214708*r+.5363325363*g+.0514459929*b)**(1/3)
    m=(.2119034982*r+.6806995451*g+.1073969566*b)**(1/3)
    s=(.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
    a=1.9779984951*l-2.428592205*m+.4505937099*s;b=.0259040371*l+.7827717662*m-.808675766*s
    if math.hypot(a,b)<.02:chroma=0
    hue=math.atan2(b,a)
    while True:
        a,b=chroma*math.cos(hue),chroma*math.sin(hue)
        l=(light+.3963377774*a+.2158037573*b)**3;m=(light-.1055613458*a-.0638541728*b)**3;s=(light-.0894841775*a-1.291485548*b)**3
        rgb=(4.0767416621*l-3.3077115913*m+.2309699292*s,-1.2684380046*l+2.6097574011*m-.3413193965*s,-.0041960863*l-.7034186147*m+1.707614701*s)
        if chroma<.001 or all(0<=x<=1 for x in rgb):break
        chroma*=.9
    rgb=(min(1,max(0,x)) for x in rgb)
    return '#'+''.join(f'{round(255*(12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055)):02x}' for x in rgb)

def render(app,dark=False):
    """The app's icon, name and what it does, in the app's own colours."""
    back,name,words=(tone(app['seed'],*v) for v in (((.30,.05),(.95,.02),(.88,.03)) if dark else ((.92,.05),(.20,.04),(.33,.05))))
    lines=textwrap.wrap(app['description'].rstrip('.'),60)
    font='font-family="Roboto, system-ui, -apple-system, Segoe UI, sans-serif"'
    top=136-(len(lines)-1)*20
    return ''.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="272" viewBox="0 0 1200 272" role="img" aria-label="{escape(app["name"],quote=True)}"><title>{escape(app["name"])}</title>',
        f'<rect width="1200" height="272" rx="56" fill="{back}"/>',
        f'<rect x="52" y="52" width="168" height="168" rx="50" fill="{app["back"]}"/><svg x="52" y="52" width="168" height="168" viewBox="18 18 72 72">{app["paths"]}</svg>',
        f'<text x="264" y="{top}" fill="{name}" {font} font-size="68" font-weight="700" letter-spacing="-1.5">{escape(app["name"])}</text>',
        *(f'<text x="267" y="{top+54+i*40}" fill="{words}" {font} font-size="31">{escape(line)}</text>' for i,line in enumerate(lines)),
        '</svg>\n'])

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--org',default=os.environ.get('GITHUB_REPOSITORY_OWNER','CuttleApps'));parser.add_argument('--local-root',type=Path);args=parser.parse_args()
    apps=discover(args.org,args.local_root);out=ROOT/'assets/readme';out.mkdir(parents=True,exist_ok=True)
    shoal=next(a for a in apps if a['slug'] in('cuttleapps','shoal'))
    family=dict(shoal,slug='cuttleapps.github.io',description='Free, open-source Android apps for YouTube, Bluesky and notes')
    # READMEs show the first of these, or the second to people who use GitHub's dark theme.
    for app in [*apps,family]:
        (out/(app['slug']+'.svg')).write_text(render(app))
        (out/(app['slug']+'-dark.svg')).write_text(render(app,dark=True))
    (ROOT/'apps.json').write_text(json.dumps([{k:v for k,v in a.items() if k not in('paths','back','seed')} for a in apps],indent=2)+'\n')
    print(f'Rendered {len(apps)+1} headers from {len(apps)} discovered apps')
if __name__=='__main__':main()

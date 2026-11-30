import re, json, subprocess
src=open('render.py').read()
lines=[l for l in re.findall(r'dict\(t="([^"]*)"',src) if l]
spoken=[l.replace('|',' ').replace('...','') for l in lines]
spoken[22]=spoken[22].replace('๒๔๘๙','สองพันสี่ร้อยแปดสิบเก้า'); spoken[25]=spoken[25].replace('๘๐','แปดสิบ')
# count Thai base chars (exclude combining marks/spaces) as syllable proxy
def w(s): return len([c for c in s if c.strip() and not ('ั'<=c<='ฺ' or '็'<=c<='๎')])
W=[w(s) for s in spoken]
out=subprocess.run(['ffmpeg','-i','vo.wav','-af','silencedetect=noise=-40dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',out)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',out)]
sil=[]
for a,b in zip(st,en):
    if sil and a-sil[-1][1]<0.05: sil[-1]=(sil[-1][0],b)
    else: sil.append((a,b))
speech_start=sil[0][1] if sil[0][0]<0.1 else 0
speech_end=sil[-1][0] if sil[-1][1]>152.7 else 152.78
cands=[(a,b) for a,b in sil if a>speech_start+0.3 and b<speech_end-0.3]
N=len(W); M=len(cands)
k=(speech_end-speech_start-sum(b-a for a,b in cands)*0.6)/sum(W)
import math
pts=[(speech_start,speech_start)]+cands+[(speech_end,speech_end)]
INF=1e18
# dp[i][j]: lines 0..i-1 done, last cut at pts[j]
dp=[[INF]*(len(pts)) for _ in range(N+1)]; bk=[[None]*len(pts) for _ in range(N+1)]
dp[0][0]=0
for i in range(1,N+1):
    for j in range(1,len(pts)):
        if i==N and j!=len(pts)-1: continue
        if i<N and j==len(pts)-1: continue
        for p in range(j):
            if dp[i-1][p]>=INF: continue
            d=pts[j][0]-pts[p][1]
            exp=k*W[i-1]
            c=((d-exp)/(0.35*exp+0.6))**2
            gap=pts[j][1]-pts[j][0]
            c-= 1.5*min(gap,1.5) if 0<j<len(pts)-1 else 0
            # penalize skipping long silences inside a line
            inner=sum(min(pts[q][1]-pts[q][0],1.5) for q in range(p+1,j))
            c+=1.2*inner
            if dp[i-1][p]+c<dp[i][j]: dp[i][j]=dp[i-1][p]+c; bk[i][j]=p
j=len(pts)-1; segs=[]
for i in range(N,0,-1):
    p=bk[i][j]; segs.append((pts[p][1],pts[j][0])); j=p
segs=segs[::-1]
for i,(a,b) in enumerate(segs): print(i, f"{a:6.2f}-{b:6.2f} {b-a:5.2f} exp {k*W[i]:5.2f}", spoken[i])
json.dump(segs,open('segs.json','w'))

"""Style clusters, corrected (2026-12-16). Run inside shot_data/cluster after cluster2_scrape.py (which calls it).
Reads and rewrites nba_analysis_<year>.csv and <year>_similar_players.csv, with zones/ and player_sheets year_totals. Safe to re-run.
The model (style_model.npz) is frozen so group numbers keep their meaning; --refit fits it again, and the group names must then be rechecked.
Zones: right season, API column names, totals -> per 36. BPM: was DBPM, original lost, blanked. Time of possession: the site's number.
Model: style rates only (no player id, age, games, minutes, points or value stats), z-scored within season, each group of inputs
given equal weight, one PCA and one k-means over all seasons. Similar players: distance on all kept axes, not the 2D map."""
import os, sys, numpy as np, pandas as pd
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
B=os.path.expanduser('~/basketball/'); Y=[y for y in range(2014,2100) if os.path.exists(f'nba_analysis_{y}.csv')]
Z=['RA','PAINT','MIDRANGE','LC3','RC3','AB3','C3']
PT=['Isolation','PRBallHandler','PRRollMan','Spotup','Postup','Transition','Handoff','Cut','OffScreen']
def fixed(y):
    d=pd.read_csv(f'nba_analysis_{y}.csv'); d=d.drop(columns=[c for c in d if c.startswith('STYLE_')]); z=pd.read_csv(f'zones/{y}.csv').set_index('PLAYER_ID')
    z['ALL']=z[[f'{k}_FGA' for k in ('RA','PAINT','MIDRANGE','C3','AB3','BC')]].sum(axis=1)
    t=pd.read_csv(f'{B}player_sheets/year_totals/{y}.csv',low_memory=False).set_index('PLAYER_ID')
    assert d.PLAYER_ID.isin(z.index).all() and d.PLAYER_ID.isin(t.index).all()
    zmin=t.MIN.reindex(d.PLAYER_ID).values   # zones and totals are from the same pull date for finished seasons; 2027 both current
    for k in Z:
        for s in ('FGM','FGA'): d[f'{k}_{s}']=36*z[f'{k}_{s}'].reindex(d.PLAYER_ID).values/zmin
        d[f'{k}_FG_PCT']=z[f'{k}_FG_PCT'].reindex(d.PLAYER_ID).values
        d[f'sh_{k}']=(z[f'{k}_FGA']/z.ALL.replace(0,np.nan)).reindex(d.PLAYER_ID).values
    share=(t.TIME_OF_POSS/t.MIN).reindex(d.PLAYER_ID).values
    d['TIME_OF_POSS']=share*d.MIN; d['TIME_OF_POSS_36']=36*share; d['OFB_PCT']=1-share
    d['OFF_DIST_PER_SEC_POSS']=np.where(d.TIME_OF_POSS>0,d.DIST_MILES_OFF/d.TIME_OF_POSS,0)
    if (d.BPM==d.DBPM).all(): d['BPM']=np.nan
    return d
def style(d):
    r=lambda a,b: d[a]/d[b].replace(0,np.nan)
    f={'shots':{**{k:d['sh_'+k] for k in ('RA','PAINT','MIDRANGE','C3','AB3')},'ftr':d.FTR},
     'plays':{p:d[p+'_POSS_PCT'] for p in PT},
     'ball':{'onball':d.TIME_OF_POSS_36,'sec_touch':r('TIME_OF_POSS_36','TOUCHES'),'drib':d.AVG_DRIB_PER_TOUCH,'usg':d.USG_PCT,'touch':d.TOUCHES,
       'drive_touch':r('DRIVES','TOUCHES'),'unast':d.PCT_UAST_FGM,'pullup':r('PULL_UP_PTS','PTS'),'cs':r('CATCH_SHOOT_PTS','PTS'),
       'post':r('POST_TOUCHES','TOUCHES'),'elbow':r('ELBOW_TOUCHES','TOUCHES')},
     'passing':{'ast':d.AST_PCT,'pot_pass':r('POTENTIAL_AST','PASSES_MADE'),'pass_touch':r('PASSES_MADE','TOUCHES'),'sec':d.SECONDARY_AST,'drive_pass':d.DRIVE_PASSES_PCT},
     'glass_screens':{'oreb':d.OREB_PCT,'dreb':d.DREB_PCT,'contest':d.REB_CONTEST_PCT,'screen':d.SCREEN_ASSISTS},
     'defense':{'stl':d.STL,'blk':d.BLK,'defl':d.DEFLECTIONS,'c2':d.CONTESTED_SHOTS_2PT,'c3':d.CONTESTED_SHOTS_3PT,'dfga':d.D_FGA},
     'movement':{'spd_o':d.AVG_SPEED_OFF,'spd_d':d.AVG_SPEED_DEF,'dist_o':d.DIST_MILES_OFF}}
    o=[]
    for g,c in f.items():
        x=pd.DataFrame(c).apply(pd.to_numeric,errors='coerce').replace([np.inf,-np.inf],np.nan)
        s=x.std().replace(0,np.nan); x=((x-x.mean())/s).clip(-3,3).fillna(0)/np.sqrt(len(c))
        x.columns=[f'{g}.{k}' for k in x]; o.append(x)
    return pd.concat(o,axis=1)
if __name__=='__main__':
    D={y:fixed(y) for y in Y}; S={y:style(D[y]) for y in Y}; X=pd.concat(S.values())
    if '--refit' in sys.argv or not os.path.exists('style_model.npz'):
        p=PCA().fit(X); k=int(np.searchsorted(p.explained_variance_ratio_.cumsum(),.85)+1)
        km=KMeans(8,random_state=42,n_init=50).fit(p.transform(X)[:,:k])
        np.savez('style_model.npz',inputs=np.array(X.columns,dtype=str),mean=p.mean_,axes=p.components_[:k],centers=km.cluster_centers_)
    M=np.load('style_model.npz'); assert list(M['inputs'])==list(X.columns),'inputs changed: use --refit'
    V=(X.values-M['mean'])@M['axes'].T; k=V.shape[1]; n=0
    L=((V[:,None]-M['centers'][None])**2).sum(-1).argmin(1)
    print('style clusters:',len(X),'player-seasons,',k,'axes')
    for y in Y:
        d=D[y]; m=len(d); v=V[n:n+m]; d['Cluster']=L[n:n+m]; n+=m
        d=d.drop(columns=[c for c in d if c.startswith('sh_')]).copy(); d['PCA_1'],d['PCA_2']=v[:,0],v[:,1]
        d=pd.concat([d,pd.DataFrame(v,columns=[f'STYLE_{i+1}' for i in range(k)]).round(4)],axis=1); d.to_csv(f'nba_analysis_{y}.csv',index=False)
        Q=np.sqrt(((v[:,None]-v[None])**2).sum(-1)); rows=[]
        for i in range(m):
            o=[j for j in np.argsort(Q[i]) if j!=i]; row={'PLAYER_NAME':d.PLAYER_NAME[i],'PLAYER_ID':d.PLAYER_ID[i]}
            for lab,js in (('SIMILAR',o[:5]),('OPPOSITE',o[-5:][::-1])):
                for a,j in enumerate(js,1): row.update({f'{lab}_{a}_NAME':d.PLAYER_NAME[j],f'{lab}_{a}_ID':d.PLAYER_ID[j],f'{lab}_{a}_DISTANCE':Q[i,j]})
            rows.append(row)
        pd.DataFrame(rows).to_csv(f'{y}_similar_players.csv',index=False)

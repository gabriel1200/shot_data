#!/usr/bin/env python
# Generated from cluster2_scrape.ipynb by nb2py.py; edit the notebook.


import pandas as pd
import numpy as np
import unidecode
import requests
import json
import time
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import scipy.cluster.hierarchy as shc
from kneed import KneeLocator
#!/usr/bin/env python
from sklearn.metrics.pairwise import euclidean_distances
from scipy.cluster.hierarchy import fcluster
from scipy.spatial.distance import pdist, squareform
import os
import sys
sys.path.insert(0, os.path.expanduser('~/basketball'))
from nba_headers import NBA_HEADERS as headers, NBA_TIMEOUT  # shared, kept current
# End year of the season: first argument, else season.sh's NBA_SEASON_YEAR, else by date (rolls over Oct 1).
_now = time.localtime()
year = int(next((a for a in sys.argv[1:] if a.isdigit()), '') or os.environ.get('NBA_SEASON_YEAR')
           or (_now.tm_year + 1 if _now.tm_mon >= 10 else _now.tm_year))
df_list = []
#,'2014-15','2015-16','2016-17','2017-18','2018-19','2019-20','2020-21','2021-22','2022-23'
seasons=[str(i-1)+'-'+str(i)[-2:] for i in range(year,year+1)]
print(seasons)
for ssn in seasons:


    # retrieve the 22 data sets that will be merged to include all of our final 189 features

    #############################
    # basic stats

    url = 'https://stats.nba.com/stats/leaguedashplayerstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&GameSegment=&Height=&LastNGames=0&LeagueID=00&Location=&MeasureType=Base&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PaceAdjust=N&PerMode=Totals&Period=0&PlayerExperience=&PlayerPosition=&PlusMinus=N&Rank=N&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&ShotClockRange=&StarterBench=&TeamID=0&TwoWay=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df = pd.DataFrame.from_records(data, columns=columns) 
    df.head()

    #############################
    # height / weight

    url = 'https://stats.nba.com/stats/leaguedashplayerbiostats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&GameSegment=&Height=&LastNGames=0&LeagueID=00&Location=&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PerMode=PerGame&Period=0&PlayerExperience=&PlayerPosition=&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&ShotClockRange=&StarterBench=&TeamID=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    db = pd.DataFrame.from_records(data, columns=columns) 
    db.head()

    #############################
    # deflections

    url = 'https://stats.nba.com/stats/leaguehustlestatsplayer?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&Height=&LastNGames=0&LeagueID=00&Location=&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PaceAdjust=N&PerMode=Totals&PlayerExperience=&PlayerPosition=&PlusMinus=N&Rank=N&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&TeamID=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df2 = pd.DataFrame.from_records(data, columns=columns) 

    #############################
    # passing

    url = 'https://stats.nba.com/stats/leaguedashptstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&Height=&LastNGames=0&LeagueID=00&Location=&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PerMode=Totals&PlayerExperience=&PlayerOrTeam=Player&PlayerPosition=&PtMeasureType=Passing&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&StarterBench=&TeamID=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df3 = pd.DataFrame.from_records(data, columns=columns) 

    #############################
    # speed / distance

    url = 'https://stats.nba.com/stats/leaguedashptstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&Height=&LastNGames=0&LeagueID=00&Location=&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PerMode=Totals&PlayerExperience=&PlayerOrTeam=Player&PlayerPosition=&PtMeasureType=SpeedDistance&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&StarterBench=&TeamID=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df4 = pd.DataFrame.from_records(data, columns=columns) 

    #############################
    # touches

    url = 'https://stats.nba.com/stats/leaguedashptstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&Height=&LastNGames=0&LeagueID=00&Location=&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PerMode=Totals&PlayerExperience=&PlayerOrTeam=Player&PlayerPosition=&PtMeasureType=Possessions&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&StarterBench=&TeamID=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)
    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df5 = pd.DataFrame.from_records(data, columns=columns) 

    #############################
    # scoring

    url = 'https://stats.nba.com/stats/leaguedashptstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&Height=&LastNGames=0&LeagueID=00&Location=&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PerMode=Totals&PlayerExperience=&PlayerOrTeam=Player&PlayerPosition=&PtMeasureType=Efficiency&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&StarterBench=&TeamID=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df6 = pd.DataFrame.from_records(data, columns=columns) 

    #############################
    # defense

    url = 'https://stats.nba.com/stats/leaguedashptdefend?College=&Conference=&Country=&DateFrom=&DateTo=&DefenseCategory=Overall&Division=&DraftPick=&DraftYear=&GameSegment=&Height=&LastNGames=0&LeagueID=00&Location=&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PerMode=Totals&Period=0&PlayerExperience=&PlayerPosition=&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&StarterBench=&TeamID=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df7 = pd.DataFrame.from_records(data, columns=columns) 

    #############################
    # advanced

    url = 'https://stats.nba.com/stats/leaguedashplayerstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&GameSegment=&Height=&LastNGames=0&LeagueID=00&Location=&MeasureType=Advanced&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PaceAdjust=N&PerMode=PerGame&Period=0&PlayerExperience=&PlayerPosition=&PlusMinus=N&Rank=N&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&ShotClockRange=&StarterBench=&TeamID=0&TwoWay=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df8 = pd.DataFrame.from_records(data, columns=columns) 

    #############################
    # misc scoring

    url = 'https://stats.nba.com/stats/leaguedashplayerstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&GameSegment=&Height=&LastNGames=0&LeagueID=00&Location=&MeasureType=Misc&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PaceAdjust=N&PerMode=Totals&Period=0&PlayerExperience=&PlayerPosition=&PlusMinus=N&Rank=N&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&ShotClockRange=&StarterBench=&TeamID=0&TwoWay=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df9 = pd.DataFrame.from_records(data, columns=columns) 

    #############################
    # dws

    url = 'https://stats.nba.com/stats/leaguedashplayerstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&GameSegment=&Height=&LastNGames=0&LeagueID=00&Location=&MeasureType=Defense&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PaceAdjust=N&PerMode=Totals&Period=0&PlayerExperience=&PlayerPosition=&PlusMinus=N&Rank=N&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&ShotClockRange=&StarterBench=&TeamID=0&TwoWay=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df10 = pd.DataFrame.from_records(data, columns=columns) 

    #############################
    # rebounding

    url = 'https://stats.nba.com/stats/leaguedashptstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&Height=&LastNGames=0&LeagueID=00&Location=&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PerMode=Totals&PlayerExperience=&PlayerOrTeam=Player&PlayerPosition=&PtMeasureType=Rebounding&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&StarterBench=&TeamID=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df11 = pd.DataFrame.from_records(data, columns=columns) # rebounding

    #############################
    # shooting zones

    url = 'https://stats.nba.com/stats/leaguedashplayershotlocations?College=&Conference=&Country=&DateFrom=&DateTo=&DistanceRange=By%20Zone&Division=&DraftPick=&DraftYear=&GameScope=&GameSegment=&Height=&ISTRound=&LastNGames=0&Location=&MeasureType=Base&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PaceAdjust=N&PerMode=PerGame&Period=0&PlayerExperience=&PlayerPosition=&PlusMinus=N&Rank=N&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular%20Season&ShotClockRange=&StarterBench=&TeamID=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets']['rowSet']
    columns = json['resultSets']['headers'][1]['columnNames']

    df12 = pd.DataFrame.from_records(data, columns=columns) 
    #print(df12.columns)

    df12.columns = [
    'PLAYER_ID', 'PLAYER_NAME', 'TEAM_ID', 'TEAM_ABBREVIATION', 'AGE', 'NICKNAME',
    'RA_FGM', 'RA_FGA', 'RA_FG_PCT', 
    'PAINT_FGM', 'PAINT_FGA', 'PAINT_FG_PCT', 
    'MIDRANGE_FGM', 'MIDRANGE_FGA', 'MIDRANGE_FG_PCT', 
    'LC3_FGM', 'LC3_FGA', 'LC3_FG_PCT', 
    'RC3_FGM', 'RC3_FGA', 'RC3_FG_PCT', 
    'C3_FGM', 'C3_FGA', 'C3_FG_PCT', 
    'AB3_FGM', 'AB3_FGA', 'AB3_FG_PCT', 
    'OTHER_FGM', 'OTHER_FGA', 'OTHER_FG_PCT'
]

    #############################
    # assisted / unassisted scoring

    url = 'https://stats.nba.com/stats/leaguedashplayerstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&GameSegment=&Height=&LastNGames=0&LeagueID=00&Location=&MeasureType=Scoring&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PaceAdjust=N&PerMode=PerGame&Period=0&PlayerExperience=&PlayerPosition=&PlusMinus=N&Rank=N&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&ShotClockRange=&StarterBench=&TeamID=0&TwoWay=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df13 = pd.DataFrame.from_records(data, columns=columns) 

    #############################
    # usage stats

    url = 'https://stats.nba.com/stats/leaguedashplayerstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&GameSegment=&Height=&LastNGames=0&LeagueID=00&Location=&MeasureType=Usage&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PaceAdjust=N&PerMode=PerGame&Period=0&PlayerExperience=&PlayerPosition=&PlusMinus=N&Rank=N&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&ShotClockRange=&StarterBench=&TeamID=0&TwoWay=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df14 = pd.DataFrame.from_records(data, columns=columns) 

    #############################
    # isolation plays



    # drives

    url = 'https://stats.nba.com/stats/leaguedashptstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&Height=&LastNGames=0&LeagueID=00&Location=&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PerMode=Totals&PlayerExperience=&PlayerOrTeam=Player&PlayerPosition=&PtMeasureType=Drives&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&StarterBench=&TeamID=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    df19 = pd.DataFrame.from_records(data, columns=columns) 

    #############################
    # advanced value stats

    df20 = pd.read_html('https://www.basketball-reference.com/leagues/NBA_' + str(ssn[0:2] + ssn[-2:]) + '_advanced.html', header=0)[0][['Player','PER','OWS','DWS','WS','WS/48','OBPM','DBPM','BPM','VORP']]

    df20.columns = ['PLAYER_NAME','PER','OWS','DWS','WS','WS/48','OBPM','DBPM','BPM','VORP']

    df20 = df20[df20.PLAYER_NAME !='Player'].reset_index(drop=True)

    df20 = df20.drop_duplicates(subset=['PLAYER_NAME'],keep='first').reset_index(drop=True)
    df20.head()

    # basketball-reference names sometime differ from stats.nba.com names, so these discrepancies must be fixed

    def remove_accents(a):
        return unidecode.unidecode(a).strip('*')
    df20['PLAYER_NAME'] = df20['PLAYER_NAME'].apply(remove_accents)

    df20['PLAYER_NAME'].replace({'Robert Williams':'Robert Williams III','Marcus Morris':'Marcus Morris Sr.','Derrick Walton':'Derrick Walton Jr.','Juan Hernangomez':'Juancho Hernangomez','Sviatoslav Mykhailiuk':'Svi Mykhailiuk','Zach Norvell':'Zach Norvell Jr.','Lonnie Walker':'Lonnie Walker IV','Charlie Brown':'Charles Brown Jr.','C.J. Miles':'CJ Miles','Wesley Iwundu':'Wes Iwundu','J.J. Redick':'JJ Redick','B.J. Johnson':'BJ Johnson','Melvin Frazier':'Melvin Frazier Jr.','Otto Porter':'Otto Porter Jr.','James Ennis':'James Ennis III','Danuel House':'Danuel House Jr.','Brian Bowen':'Brian Bowen II','Kevin Knox':'Kevin Knox II','Frank Mason III':'Frank Mason','Harry Giles':'Harry Giles III','T.J. Leaf':'TJ Leaf','J.R. Smith':'JR Smith','Vince Edwards':'Vincent Edwards','D.J. Stephens':'DJ Stephens','Mitch Creek':'Mitchell Creek','R.J. Hunter':'RJ Hunter','Wade Baldwin':'Wade Baldwin IV','J.J. Hickson':'JJ Hickson','D.J. White':'DJ White','Glen Rice Jr.':'Glen Rice','A.J. Price':'AJ Price','Jeff Taylor':'Jeffery Taylor','Perry Jones':'Perry Jones III','Vitor Luiz Faverani':'Vitor Faverani','Hamady N\'Diaye':'Hamady Ndiaye','Roger Mason':'Roger Mason Jr.','K.J. McDaniels':'KJ McDaniels','P.J. Hairston':'PJ Hairston','Johnny O\'Bryant':'Johnny O\'Bryant III','J.J. O\'Brien':'JJ O\'Brien','A.J. Hammons':'AJ Hammons','Vince Hunter':'Vincent Hunter','Andrew White':'Andrew White III','Matt Williams':'Matt Williams Jr.'},inplace=True)

    #############################
    # positions

    url = 'https://stats.nba.com/stats/leaguedashplayerstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&GameSegment=&Height=&LastNGames=0&LeagueID=00&Location=&MeasureType=Base&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PaceAdjust=N&PerMode=Totals&Period=0&PlayerExperience=&PlayerPosition=C&PlusMinus=N&Rank=N&Season=' +str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&ShotClockRange=&StarterBench=&TeamID=0&TwoWay=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    c_df = pd.DataFrame.from_records(data, columns=columns) # CENTERS

    ###

    url = 'https://stats.nba.com/stats/leaguedashplayerstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&GameSegment=&Height=&LastNGames=0&LeagueID=00&Location=&MeasureType=Base&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PaceAdjust=N&PerMode=Totals&Period=0&PlayerExperience=&PlayerPosition=G&PlusMinus=N&Rank=N&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&ShotClockRange=&StarterBench=&TeamID=0&TwoWay=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    g_df = pd.DataFrame.from_records(data, columns=columns) # GUARDS

    ###

    url = 'https://stats.nba.com/stats/leaguedashplayerstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&GameSegment=&Height=&LastNGames=0&LeagueID=00&Location=&MeasureType=Base&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PaceAdjust=N&PerMode=Totals&Period=0&PlayerExperience=&PlayerPosition=F&PlusMinus=N&Rank=N&Season=' + str(ssn) + '&SeasonSegment=&SeasonType=Regular+Season&ShotClockRange=&StarterBench=&TeamID=0&TwoWay=0&VsConference=&VsDivision=&Weight='

    json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
    time.sleep(1)

    data = json['resultSets'][0]['rowSet']
    columns = json['resultSets'][0]['headers']

    f_df = pd.DataFrame.from_records(data, columns=columns) # FORWARDS

    c_df['position'] = 'C'
    g_df['position'] = 'G'
    f_df['position'] = 'F'

    pf = pd.concat([c_df,g_df,f_df]).reset_index(drop=True)
    pf = pf[['PLAYER_NAME','PLAYER_ID','AGE','MIN','position']]
    pf.columns = ['player','player_id','age','mp','position']

    row_list = []

    for n in pf.player.unique():

        tf = pf[pf.player == n].reset_index(drop=True)
        posf = pd.DataFrame(tf.groupby('position')['mp'].sum()).sort_values(by='mp',ascending=False).reset_index(drop=False)

        pos1 = posf.position[0]

        if posf.shape[0] > 1:
            pos2 = posf.position[1]
        else:
            pos2 = None
        if posf.shape[0] > 2:
            pos3 = posf.position[2]
        else:
            pos3 = None

        dict1 = {'player':n,'pos1':pos1,'pos2':pos2,'pos3':pos3}

        row_list.append(dict1)

    pfin = pd.DataFrame(row_list)[['player','pos1','pos2','pos3']]
    pfin.columns = ['PLAYER_NAME','POSITION','pos2','pos3']

    #############################
    # now, all 22 dataframes can be merged into one: df

    df = df[['PLAYER_ID','PLAYER_NAME','AGE','GP','MIN','FGM','FGA','FG3M','FG3A','FTM','FTA','OREB','DREB','REB','AST','TOV','STL','BLK','BLKA','PF','PFD','PTS']]

    df = pd.merge(df,pfin[['PLAYER_NAME','POSITION']],on='PLAYER_NAME')

    df = pd.merge(df,pd.get_dummies(df.POSITION), left_index=True, right_index=True) # one-hot encoding on position to create three columns: C, G, F

    df = pd.merge(df, db[['PLAYER_NAME', 'NET_RATING', 'OREB_PCT', 'DREB_PCT', 'USG_PCT', 'TS_PCT', 'AST_PCT']], on='PLAYER_NAME', how='left')

    df = pd.merge(df,df2[['PLAYER_NAME','CONTESTED_SHOTS','CONTESTED_SHOTS_2PT','CONTESTED_SHOTS_3PT','DEFLECTIONS','CHARGES_DRAWN','SCREEN_ASSISTS','SCREEN_AST_PTS','OFF_LOOSE_BALLS_RECOVERED','DEF_LOOSE_BALLS_RECOVERED','LOOSE_BALLS_RECOVERED','OFF_BOXOUTS','DEF_BOXOUTS','BOX_OUT_PLAYER_TEAM_REBS','BOX_OUT_PLAYER_REBS','BOX_OUTS']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df3[['PLAYER_NAME','PASSES_MADE','PASSES_RECEIVED','FT_AST','SECONDARY_AST','POTENTIAL_AST','AST_PTS_CREATED']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df4[['PLAYER_NAME','DIST_MILES','DIST_MILES_OFF','DIST_MILES_DEF','AVG_SPEED','AVG_SPEED_OFF','AVG_SPEED_DEF']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df5[['PLAYER_NAME','TOUCHES','FRONT_CT_TOUCHES','TIME_OF_POSS','AVG_SEC_PER_TOUCH','AVG_DRIB_PER_TOUCH','PTS_PER_TOUCH','ELBOW_TOUCHES','POST_TOUCHES']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df6[['PLAYER_NAME','DRIVE_PTS','DRIVE_FG_PCT','CATCH_SHOOT_PTS','CATCH_SHOOT_FG_PCT','PULL_UP_PTS','PULL_UP_FG_PCT','PAINT_TOUCH_PTS','PAINT_TOUCH_FG_PCT','POST_TOUCH_PTS','POST_TOUCH_FG_PCT','ELBOW_TOUCH_PTS','ELBOW_TOUCH_FG_PCT']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df7[['PLAYER_NAME','D_FGM','D_FGA','D_FG_PCT']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df8[['PLAYER_NAME','OFF_RATING','DEF_RATING','AST_RATIO','PACE','PIE']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df9[['PLAYER_NAME','PTS_OFF_TOV','PTS_2ND_CHANCE','PTS_FB','PTS_PAINT']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df10[['PLAYER_NAME','DEF_WS']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df11[['PLAYER_NAME','AVG_REB_DIST','REB_CHANCE_PCT','REB_CHANCE_PCT_ADJ','REB_CHANCES','REB_CONTEST_PCT']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df12[['PLAYER_NAME','RA_FGM', 'RA_FGA', 'RA_FG_PCT', 
    'PAINT_FGM', 'PAINT_FGA', 'PAINT_FG_PCT', 
    'MIDRANGE_FGM', 'MIDRANGE_FGA', 'MIDRANGE_FG_PCT', 
    'LC3_FGM', 'LC3_FGA', 'LC3_FG_PCT', 
    'RC3_FGM', 'RC3_FGA', 'RC3_FG_PCT', 
    'C3_FGM', 'C3_FGA', 'C3_FG_PCT', 
    'AB3_FGM', 'AB3_FGA', 'AB3_FG_PCT']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df13[['PLAYER_NAME','PCT_FGA_2PT','PCT_FGA_3PT','PCT_PTS_2PT','PCT_PTS_2PT_MR','PCT_PTS_3PT','PCT_PTS_FB','PCT_PTS_FT','PCT_PTS_OFF_TOV','PCT_PTS_PAINT','PCT_AST_2PM','PCT_UAST_2PM','PCT_AST_3PM','PCT_UAST_3PM', 'PCT_AST_FGM', 'PCT_UAST_FGM']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df14[['PLAYER_NAME','PCT_FGM','PCT_FGA','PCT_FG3M','PCT_FG3A','PCT_FTM','PCT_FTA','PCT_OREB','PCT_DREB','PCT_REB','PCT_AST','PCT_TOV','PCT_STL','PCT_BLK','PCT_BLKA','PCT_PF','PCT_PFD','PCT_PTS']],on='PLAYER_NAME',how='left')

    #df = pd.merge(df,df15[['PLAYER_NAME','ISO_POSS_PCT','ISO_EFG_PCT','ISO_PTS']],on='PLAYER_NAME',how='left')

    #df = pd.merge(df,df16[['PLAYER_NAME','PRBH_POSS_PCT','PRBH_EFG_PCT','PRBH_PTS']],on='PLAYER_NAME',how='left')

    #df = pd.merge(df,df17[['PLAYER_NAME','PRRM_POSS_PCT','PRRM_EFG_PCT','PRRM_PTS']],on='PLAYER_NAME',how='left')

    #df = pd.merge(df,df18[['PLAYER_NAME','SU_POSS_PCT','SU_EFG_PCT','SU_PTS']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df19[['PLAYER_NAME','DRIVES','DRIVE_AST_PCT','DRIVE_PASSES_PCT']],on='PLAYER_NAME',how='left')

    df = pd.merge(df,df20[['PLAYER_NAME','PER','OWS','WS','WS/48','OBPM','DBPM','BPM','VORP']],on='PLAYER_NAME',how='left')

    #############################
    # feature engineering

    df['TIME_OF_POSS_36'] = 36*(df['TIME_OF_POSS']/df.MIN)
    df['OFB_PCT'] = 1-(df['TIME_OF_POSS']/df.MIN)
    #df['PCT_PTS_ISO'] = df.ISO_PTS / df.PTS
    #df['PCT_PTS_PRBH'] = df.PRBH_PTS / df.PTS
    #df['PCT_PTS_PRRM'] = df.PRRM_PTS / df.PTS
    #df['PCT_PTS_SU'] = df.SU_PTS / df.PTS
    df['PCT_PTS_DRIVES'] = df.DRIVE_PTS / df.PTS

    df['FG2M'] = df.FGM - df.FG3M
    df['FG2A'] = df.FGA - df.FG3A

    df['FG_PCT'] = df.FGM/df.FGA
    df['FG2_PCT'] = df.FG2M/df.FG2A
    df['FG3_PCT'] = df.FG3M/df.FG3A
    df['FT_PCT'] = df.FTM/df.FTA

    df['AST_TO'] = df.AST/df.TOV
    df['MPG'] = df.MIN/df.GP
    df['EFG'] = (df.FG2M + 1.5*df.FG3M) / df.FGA
    df['FTR'] = df.FTA/df.FGA
    playtypes = [
        'Isolation', 'PRBallHandler', 'PRRollMan', 'Spotup', 'Postup', 
        'Transition', 'Handoff', 'Cut', 'OffScreen', 'Misc'
    ]
    
    for playtype in playtypes:
        url = 'https://stats.nba.com/stats/synergyplaytypes?LeagueID=00&PerMode=Totals&PlayType=' + playtype + '&PlayerOrTeam=P&SeasonType=Regular+Season&SeasonYear=' + str(ssn) + '&TypeGrouping=offensive'
    
        json = requests.get(url, headers=headers, timeout=NBA_TIMEOUT).json()
        time.sleep(1)
    
        data = json['resultSets'][0]['rowSet']
        columns = json['resultSets'][0]['headers']
    
        df_playtypes = pd.DataFrame.from_records(data, columns=columns)
        
        # Dynamically rename columns
        df_playtypes.rename(columns={
            'POSS_PCT': f'{playtype}_POSS_PCT',
            'EFG_PCT': f'{playtype}_EFG_PCT',
            'PTS': f'{playtype}_PTS'
        }, inplace=True)
    
        g = df_playtypes.groupby(['PLAYER_NAME'])
    
        processed_df = pd.merge(
            g.apply(lambda x: pd.Series(
                np.average(x[[f'{playtype}_POSS_PCT',f'{playtype}_EFG_PCT']],
                           weights=x['POSS'], axis=0),
                [f'{playtype}_POSS_PCT',f'{playtype}_EFG_PCT']
            )).reset_index(drop=False),
            pd.DataFrame(g.sum()[f'{playtype}_PTS']).reset_index(drop=False),
            on='PLAYER_NAME'
        )
    
        # Merge processed play type data into main dataframe
        df = pd.merge(df, processed_df, on='PLAYER_NAME', how='left')
        
    
    # Add feature engineering for new play types
    playtype_pts=[]
    for playtype in playtypes:
        playtype_pts.append(f'{playtype}_PTS')
        df[f'PCT_PTS_{playtype.upper()}'] = df[f'{playtype}_PTS'] / df.PTS

    # convert volume stats to per-36 stats
    nlist= ['FGM','FGA','FG2M','FG2A','FG3M','FG3A','FTM','FTA','OREB','DREB','REB','AST','TOV','STL','BLK','BLKA','PF','PFD','PTS','CONTESTED_SHOTS','CONTESTED_SHOTS_2PT','CONTESTED_SHOTS_3PT','DEFLECTIONS','CHARGES_DRAWN','SCREEN_ASSISTS','SCREEN_AST_PTS','OFF_LOOSE_BALLS_RECOVERED','DEF_LOOSE_BALLS_RECOVERED','LOOSE_BALLS_RECOVERED','OFF_BOXOUTS','DEF_BOXOUTS','BOX_OUT_PLAYER_TEAM_REBS','BOX_OUT_PLAYER_REBS','BOX_OUTS','PASSES_MADE','PASSES_RECEIVED','FT_AST','SECONDARY_AST','POTENTIAL_AST','AST_PTS_CREATED','DIST_MILES','DIST_MILES_OFF','DIST_MILES_DEF','TOUCHES','FRONT_CT_TOUCHES','ELBOW_TOUCHES','POST_TOUCHES','DRIVE_PTS','CATCH_SHOOT_PTS','PULL_UP_PTS','PAINT_TOUCH_PTS','POST_TOUCH_PTS','ELBOW_TOUCH_PTS','D_FGM','D_FGA','PTS_OFF_TOV','PTS_2ND_CHANCE','PTS_FB','PTS_PAINT','REB_CHANCES','RA_FGM','RA_FGA','PAINT_FGM','PAINT_FGA','MIDRANGE_FGM','MIDRANGE_FGA','LC3_FGM','LC3_FGA','RC3_FGM','RC3_FGA','C3_FGM','C3_FGA','AB3_FGM','AB3_FGA','DRIVES','DRIVE_PTS']
    nlist= nlist+playtype_pts
    for n in nlist:
    
    #for n in ['FGM','FGA','FG2M','FG2A','FG3M','FG3A','FTM','FTA','OREB','DREB','REB','AST','TOV','STL','BLK','BLKA','PF','PFD','PTS','CONTESTED_SHOTS','CONTESTED_SHOTS_2PT','CONTESTED_SHOTS_3PT','DEFLECTIONS','CHARGES_DRAWN','SCREEN_ASSISTS','SCREEN_AST_PTS','OFF_LOOSE_BALLS_RECOVERED','DEF_LOOSE_BALLS_RECOVERED','LOOSE_BALLS_RECOVERED','OFF_BOXOUTS','DEF_BOXOUTS','BOX_OUT_PLAYER_TEAM_REBS','BOX_OUT_PLAYER_REBS','BOX_OUTS','PASSES_MADE','PASSES_RECEIVED','FT_AST','SECONDARY_AST','POTENTIAL_AST','AST_PTS_CREATED','DIST_MILES','DIST_MILES_OFF','DIST_MILES_DEF','TOUCHES','FRONT_CT_TOUCHES','ELBOW_TOUCHES','POST_TOUCHES','DRIVE_PTS','CATCH_SHOOT_PTS','PULL_UP_PTS','PAINT_TOUCH_PTS','POST_TOUCH_PTS','ELBOW_TOUCH_PTS','D_FGM','D_FGA','PTS_OFF_TOV','PTS_2ND_CHANCE','PTS_FB','PTS_PAINT','REB_CHANCES','ISO_PTS','PRBH_PTS','PRRM_PTS','SU_PTS','DRIVES','DRIVE_PTS']:

        df[n] = 36*(df[n]/df.MIN)

    # final cleaning up

    #df['PLAYER_WEIGHT'] = pd.to_numeric(df['PLAYER_WEIGHT'])
    df['PER'] = pd.to_numeric(df['PER'])
    df['OWS'] = pd.to_numeric(df['OWS'])
    df['WS'] = pd.to_numeric(df['WS'])
    df['WS/48'] = pd.to_numeric(df['WS/48'])
    df['OBPM'] = pd.to_numeric(df['OBPM'])
    df['BPM'] = pd.to_numeric(df['DBPM'])
    df['DBPM'] = pd.to_numeric(df['BPM'])
    df['VORP'] = pd.to_numeric(df['VORP'])
    df['AST_RATIO'] = df.apply(lambda x: x['AST'] if x['AST_RATIO'] == np.inf else x['AST_RATIO'], axis=1)
    df['OFF_DIST_PER_SEC_POSS'] = np.where(df['TIME_OF_POSS'] != 0, df['DIST_MILES_OFF'] / df['TIME_OF_POSS'], 0)
    df['TS%'] = df['PTS'] / (2 * (df['FGA'] + 0.44 * df['FTA']))
    df['eFG%'] = (df['FGM'] + 0.5 * df['FG3M']) / df['FGA']
    df['PASS_EFF'] = df['AST'] / df['PASSES_MADE']
    
    df['SEASON'] = ssn
    df['year']=int(ssn.split('-')[0])+1
    
    df = df.drop_duplicates(subset=['PLAYER_NAME','AGE'])

    df.fillna(0, inplace=True)

    df_list.append(df)
    print(f"Year {ssn} is finished.")
    
df = pd.concat(df_list).reset_index(drop=True)
for year in range (df['year'].min(),df['year'].max()+1):
    yeardf = df[df.year==year]
    yeardf.to_csv('cluster_'+str(year)+'.csv',index=False)
    print('Year Saved')



def save_cluster_data(year):
    df = pd.read_csv(f'cluster_{year}.csv')
 
    season = str(year-1)+'-'+str(year)[-2:]
    print(season)
    testdf = df[(df.MPG > 10) & (df.GP > 10) & (df.SEASON == season)].reset_index(drop=True)
 
    # ── STEP 1: Standardize ──────────────────────────────────────────────────
    features = [x for x in df.columns if x not in ('PLAYER_NAME', 'POSITION', 'SEASON')]
    x = testdf.loc[:, features].apply(pd.to_numeric, errors='coerce').values
    x = np.nan_to_num(x, nan=0.0, posinf=0.0, neginf=0.0)
    x = StandardScaler().fit_transform(x)
 
    # ── STEP 2: 2D PCA ───────────────────────────────────────────────────────
    pca = PCA(n_components=2)
    principalComponents = pca.fit_transform(x)
 
    testdf['PCA_1'] = principalComponents[:, 0]
    testdf['PCA_2'] = principalComponents[:, 1]
 
    # ── STEP 3: KMeans clustering ────────────────────────────────────────────
    inertia, silhouette_scores = [], []
    k_range = range(2, 15)
 
    for k in k_range:
        kmeans = KMeans(n_clusters=k, random_state=42)
        kmeans.fit(principalComponents)
        inertia.append(kmeans.inertia_)
        silhouette_scores.append(silhouette_score(principalComponents, kmeans.labels_))
 
    knee_locator = KneeLocator(k_range, inertia, curve="convex", direction="decreasing")
    print(f"Optimal clusters (Elbow): {knee_locator.knee}")
    print(f"Optimal clusters (Silhouette): {k_range[np.argmax(silhouette_scores)]}")
 
    user_clusters = 8
    kmeans_final = KMeans(n_clusters=user_clusters, random_state=42)
    kmeans_final.fit(principalComponents)
    testdf['Cluster'] = kmeans_final.labels_
 
    # ── STEP 4: Similar + Opposite players in 2D PCA space ──────────────────
    # Both computed from the same sorted distance array — no extra work.
    player_cluster_mapping = pd.DataFrame({
        'PLAYER_NAME': testdf['PLAYER_NAME'].values,
        'PLAYER_ID':   testdf['PLAYER_ID'].values,
        'CLUSTER':     testdf['Cluster'].values,
    })
 
    similar_players_df = pd.DataFrame()
 
    for idx, player in enumerate(testdf['PLAYER_NAME']):
        player_row     = player_cluster_mapping[player_cluster_mapping['PLAYER_NAME'] == player]
        base_player_id = player_row['PLAYER_ID'].iloc[0]
 
        # Full league distances in 2D space
        all_distances = euclidean_distances(
            principalComponents, [principalComponents[idx]]
        ).flatten()
 
        sorted_indices = np.argsort(all_distances)
 
        # 5 closest (exclude self at index 0)
        closest_indices  = [i for i in sorted_indices if i != idx][:5]
        closest_players  = player_cluster_mapping.iloc[closest_indices]
        closest_distances = all_distances[closest_indices]
 
        # 5 farthest (tail of sorted array, reversed so farthest is first)
        farthest_indices   = [i for i in sorted_indices if i != idx][-5:][::-1]
        farthest_players   = player_cluster_mapping.iloc[farthest_indices]
        farthest_distances = all_distances[farthest_indices]
 
        new_row = pd.DataFrame([{
            'PLAYER_NAME': player,
            'PLAYER_ID':   base_player_id,
            # Similar
            'SIMILAR_1_NAME':     closest_players['PLAYER_NAME'].iloc[0] if len(closest_players) > 0 else '',
            'SIMILAR_1_ID':       closest_players['PLAYER_ID'].iloc[0]   if len(closest_players) > 0 else '',
            'SIMILAR_1_DISTANCE': closest_distances[0]                   if len(closest_distances) > 0 else '',
            'SIMILAR_2_NAME':     closest_players['PLAYER_NAME'].iloc[1] if len(closest_players) > 1 else '',
            'SIMILAR_2_ID':       closest_players['PLAYER_ID'].iloc[1]   if len(closest_players) > 1 else '',
            'SIMILAR_2_DISTANCE': closest_distances[1]                   if len(closest_distances) > 1 else '',
            'SIMILAR_3_NAME':     closest_players['PLAYER_NAME'].iloc[2] if len(closest_players) > 2 else '',
            'SIMILAR_3_ID':       closest_players['PLAYER_ID'].iloc[2]   if len(closest_players) > 2 else '',
            'SIMILAR_3_DISTANCE': closest_distances[2]                   if len(closest_distances) > 2 else '',
            'SIMILAR_4_NAME':     closest_players['PLAYER_NAME'].iloc[3] if len(closest_players) > 3 else '',
            'SIMILAR_4_ID':       closest_players['PLAYER_ID'].iloc[3]   if len(closest_players) > 3 else '',
            'SIMILAR_4_DISTANCE': closest_distances[3]                   if len(closest_distances) > 3 else '',
            'SIMILAR_5_NAME':     closest_players['PLAYER_NAME'].iloc[4] if len(closest_players) > 4 else '',
            'SIMILAR_5_ID':       closest_players['PLAYER_ID'].iloc[4]   if len(closest_players) > 4 else '',
            'SIMILAR_5_DISTANCE': closest_distances[4]                   if len(closest_distances) > 4 else '',
            # Opposite
            'OPPOSITE_1_NAME':     farthest_players['PLAYER_NAME'].iloc[0] if len(farthest_players) > 0 else '',
            'OPPOSITE_1_ID':       farthest_players['PLAYER_ID'].iloc[0]   if len(farthest_players) > 0 else '',
            'OPPOSITE_1_DISTANCE': farthest_distances[0]                   if len(farthest_distances) > 0 else '',
            'OPPOSITE_2_NAME':     farthest_players['PLAYER_NAME'].iloc[1] if len(farthest_players) > 1 else '',
            'OPPOSITE_2_ID':       farthest_players['PLAYER_ID'].iloc[1]   if len(farthest_players) > 1 else '',
            'OPPOSITE_2_DISTANCE': farthest_distances[1]                   if len(farthest_distances) > 1 else '',
            'OPPOSITE_3_NAME':     farthest_players['PLAYER_NAME'].iloc[2] if len(farthest_players) > 2 else '',
            'OPPOSITE_3_ID':       farthest_players['PLAYER_ID'].iloc[2]   if len(farthest_players) > 2 else '',
            'OPPOSITE_3_DISTANCE': farthest_distances[2]                   if len(farthest_distances) > 2 else '',
            'OPPOSITE_4_NAME':     farthest_players['PLAYER_NAME'].iloc[3] if len(farthest_players) > 3 else '',
            'OPPOSITE_4_ID':       farthest_players['PLAYER_ID'].iloc[3]   if len(farthest_players) > 3 else '',
            'OPPOSITE_4_DISTANCE': farthest_distances[3]                   if len(farthest_distances) > 3 else '',
            'OPPOSITE_5_NAME':     farthest_players['PLAYER_NAME'].iloc[4] if len(farthest_players) > 4 else '',
            'OPPOSITE_5_ID':       farthest_players['PLAYER_ID'].iloc[4]   if len(farthest_players) > 4 else '',
            'OPPOSITE_5_DISTANCE': farthest_distances[4]                   if len(farthest_distances) > 4 else '',
        }])
 
        similar_players_df = pd.concat([similar_players_df, new_row], ignore_index=True)
 
    similar_players_df.to_csv(f'{year}_similar_players.csv', index=False)
    print(f"Similar + opposite players CSV saved for {year}.")
 
    # ── STEP 5: Save main analysis file ─────────────────────────────────────
    testdf.to_csv(f'nba_analysis_{year}.csv', index=False)
    print(f"Analysis CSV saved for {year}.")
 

# Process the specified year range
for year in range(year, year+1):
    save_cluster_data(year)

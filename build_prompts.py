from engine import *
import json
jobs=[]
for k,(_,scene,fixed) in stories.items():
    for g,p in compose(dict(scene=scene,fixed=fixed,genres=list(genres),angle=angles[0],mood=moods[0])).items():
        jobs.append(['static/frames/'+k+'-'+g,p,'references/'+k+'.png'])
p=jobs[0][1].replace('Используй приложенный образец, если он есть, для сохранения внешности и расположения персонажей. ','')
jobs+=[['experiments/03',p],['experiments/04',p+' Примеры расстановки акцентов: среди серых машин цветным остаётся такси, на белом снегу — только красная варежка. Примени тот же принцип к чемодану.']]
open('prompts/frames.json','w').write(json.dumps(jobs,ensure_ascii=False,indent=2))

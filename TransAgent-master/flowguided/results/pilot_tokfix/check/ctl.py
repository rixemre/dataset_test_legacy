import sys,json,time
FG="/mnt/c/Users/urald/OneDrive/Desktop/masaüstü/7. dönem ders notları/Software Engineering/TransAgent-master/flowguided"
sys.path.insert(0,FG); import common
c=common.client()
old={}
for l in open(FG+"/results/pilot/llm_calls.jsonl",encoding="utf-8"):
    r=json.loads(l)
    if r["stage"]=="ict_v0" and r["direction"]=="python2java": old[r["task_id"]]=r
new={json.loads(l)["task_id"]:json.loads(l)["response"] for l in open(sys.argv[1]+"/toktest2.jsonl",encoding="utf-8")}
for tid,fixed,ref in (("distMoney",False,old["distMoney"]["response"]),("distMoney",True,new["distMoney"]),("chocolateDistribution",True,new["chocolateDistribution"])):
    t=time.time(); o=c.complete(old[tid]["prompt"],1024,3600,fixed=fixed)
    print(f"CHECK {tid} fixed={fixed}: identical={o['content']==ref} same_stripped={o['content'].strip()==ref.strip()} in={o['prompt_tokens']} (old pilot {old[tid]['prompt_tokens']}) out={o['output_tokens']} {o['done_reason']} {time.time()-t:.0f}s",flush=True)

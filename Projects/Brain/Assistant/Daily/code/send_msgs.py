import sys,json,time
sys.path.insert(0,r"C:\Users\Jinwo\Documents\storage")
from storage.config import load_env
from storage import notify
env=load_env()
for i,m in enumerate(json.load(open("surge_msgs.json",encoding="utf-8")),1):
    ok=notify.send(env,m); print(i,ok)
    if not ok: break
    time.sleep(1.5)

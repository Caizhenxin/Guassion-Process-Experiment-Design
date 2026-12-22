from restart import *
import time
if __name__=='__main__':
    (out/'restart').mkdir(exist_ok=True)
    scheduled=set()
    with ProcessPoolExecutor(3,initializer=initialize) as pool:
        pending=[]
        while True:
            files=list(out.glob('*.json'))
            for f in files:
                if f not in scheduled and not json.loads(f.read_text())['success']:
                    pending.append(pool.submit(retry,f));scheduled.add(f)
            if len(files)>=44:break
            time.sleep(15)
        for job in pending:job.result()

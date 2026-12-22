from smooth import *
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        for t in as_completed([pool.submit(run,(split,g)) for split in [1,2] for g in [3,4]]):print(t.result(),flush=True)

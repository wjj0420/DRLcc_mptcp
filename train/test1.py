import os
import gym
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from envwrapper import TCP_Env_Wrapper
from stable_baselines.common.policies import MlpPolicy
from stable_baselines.common.policies import LstmPolicy
from stable_baselines.bench import Monitor
from stable_baselines.results_plotter import load_results, ts2xy
from stable_baselines import A2C
import sysv_ipc
import time

shrmem_r = sysv_ipc.SharedMemory(12345)
shrmem_w = sysv_ipc.SharedMemory(123456)
env=TCP_Env_Wrapper(name="drl",shrmem_r=shrmem_r,shrmem_w=shrmem_w)
f=open("pythonlog.txt","w")
f1=open("pythonlogw.txt","w")
count=0
while(1):
    action=[2,2]
    time.sleep(2)
    env.write_action(action)
    memory_value = shrmem_r.read()
    m = memory_value.decode()
    i=m.find('\0')
    if i !=-1:
        m=m[:i]
    f.write(str(count)+" "+m+'\n')
    action1="2"+"2"
    f1.write(str(count)+" "+action1+'\n')
    count+=1
    #time.sleep(100)
# action=[5,5]
# env.write_action(action)
f.close()
f1.close()
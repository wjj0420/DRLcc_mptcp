import os
import gym
import numpy as np
import json
import matplotlib.pyplot as plt
import tensorflow as tf
from envwrapper import TCP_Env_Wrapper
from stable_baselines.common.policies import MlpPolicy
from stable_baselines.common.policies import FeedForwardPolicy
from stable_baselines.bench import Monitor
from stable_baselines.results_plotter import load_results, ts2xy
from stable_baselines import PPO1
import sysv_ipc
import time
import sys
import math

shrmem_r = sysv_ipc.SharedMemory(12345)
shrmem_w = sysv_ipc.SharedMemory(123456)
# shrmem_pp = sysv_ipc.SharedMemory(1234567)
shrmem_pp = open('../../../id.txt','w')
ppwid = 0

wid = 1
rid = 0


def write_action(wid, action):
    # self.f.write(str(self.wid)+'\n')
    msg = str(wid) + " " + str(action[0]) + " " + str(action[1]) + " "
    # msg = str(action[0]) + "," + str(action[1]) + ","
    # print("msg:%s",msg)
    shrmem_w.write(msg)
    wid = (wid + 1) % 100
    pass

def map_action0(action):
    out = 0.0
    if action >= 0.0:
        out = (1 + action) * cwnd0
    else:
        out = cwnd0 / (1 - action)
    return int(out)

def map_action1(action):
    out = 0.0
    if action >= 0.0:
        out = (1 + action) * cwnd1
    else:
        out = cwnd1 / (1 - action)
    return int(out)

shrmem_pp.write(str(ppwid)+' ')
shrmem_pp.flush()
shrmem_pp.close()
# print(shrmem_pp.read())
last_time = time.time()
new_time = last_time
filepath='step/drl_model'
# model_name = os.listdir(filepath)
# model_num = 0
# model = PPO1.load('step/'+model_name[model_num])
model_num = 3034
num_max=3034
testt=0
model = PPO1.load(filepath+str(model_num))
#model = PPO1.load('bandwidth/drl_5002')
while (1):
    memory_value = shrmem_r.read()
    while (memory_value.decode().split(" ")[0] != str((rid + 1) % 100)):
        new_time = time.time()
        if int(new_time - last_time) >= 310:
            print("??")
            ppwid += 1
            shrmem_pp = open('../../../id.txt', 'w')
            shrmem_pp.write(str(ppwid) + " ")
            shrmem_pp.flush()
            shrmem_pp.close()
            model_num += 1
            last_time = new_time
            # if model_num < len(model_name):
            #     model = PPO1.load(model_name[model_num])
            if model_num < num_max:
                model = PPO1.load(filepath + str(model_num))
        memory_value = shrmem_r.read()
    #memory_value = shrmem_r.read()
    m = memory_value.decode().split(" ")
    print(m)
    observation = []
    print('############',model_num)
    rid = int(m[0])
    try:
        for i in range(1, 11):
            observation.append(float(m[i]))
        cwnd0 = observation[1]
        cwnd1 = observation[6]
        observation = np.array(observation, dtype=np.float32)
        # model_num += 1
    except:
        testt = -1
        # rid += 1
    # print("model_num:"+str(model_num))
    # try:
    #     # print("drl_model_%d" % model_num)
    #     model = PPO1.load("drl_model_%d" % model_num)
    # except ValueError:
    #     model_num -= 1

    if (testt != -1):
        observation = np.array(observation, dtype=np.float32)
        action = model.predict(observation)[0]
        action[0] = map_action0(action[0])
        action[1] = map_action1(action[1])
        write_action(wid, action)
        wid = (wid + 1) % 100
        #print("wid:%d ",wid)
    else:
        write_action(wid, [0,0])
        wid = (wid + 1) % 100
        testt=0
        #print("wid1:%d ",wid)

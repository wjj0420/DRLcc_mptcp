import numpy as np
import gym
import math
import collections
# from utils import logger
import os
import sysv_ipc
import signal
import sys
from time import sleep
from gym import spaces
import time

class TCP_Env_Wrapper(gym.Env):
    def __init__(self,name, config=None, for_init_only=True, shrmem_r=None, shrmem_w=None,use_normalizer=True,alpha = 1,wid=1,rid=1):
        #self.params = params
        self.alpha = alpha
        self.sending_rate=0
        #定义动作空间
        self.action_space=spaces.Box(np.array([-2, -2]), np.array([2, 2]))
        #定义观察空间
        single_ob_low=np.array([-1e12, -1e12,-1e12,-1e12,-1e12])
        single_ob_high=np.array([1e12, 1e12,1e12,1e12,1e12])
        self.observation_space=spaces.Box(np.tile(single_ob_low,2),np.tile(single_ob_high,2))

        self.reward_sum = 0.0
        self.reward_ewma = 0.0

        self.event_record = {"Events":[]}
        self.episodes_run = -1

        #共享内存
        self.shrmem_r = shrmem_r
        self.shrmem_w = shrmem_w

        self.cwnd0=100
        self.cwnd1 = 100
        self.wid=wid
        self.rid=rid
        #self.f=open("ok.txt", "w")
        self.steps=0
        self.max_step=100
        self.re = []

    def step(self, actions):
        action=actions
        action[0]=self.map_action0(action[0])
        action[1]=self.map_action1(action[1])
        #print("action is: ")
        #print(action)
        #print("shrmem_w:%s\n", self.shrmem_w.read().decode())
        self.write_action(action)
        ##########wait for get observation######
        memory_value = self.shrmem_r.read()

        while(memory_value.decode().split(" ")[0]!=str((self.rid+1)%100)):
            memory_value = self.shrmem_r.read()
        while (len(memory_value.decode().split(" ")) % 7 != 5):
            memory_value = self.shrmem_r.read()
        memory_value = self.shrmem_r.read()
        print(memory_value)
        m = memory_value.decode().split(" ")
        print(m)
        self.rid = int(m[0])
        print("11111111")
        observation = []
        for i in range(1,11):
           # print(i,i+5)
            observation.append(float(m[i]))

        self.cwnd0 = observation[1]
        self.cwnd1 = observation[6]
        # print("cwnd:")
        # print([self.cwnd0,self.cwnd1])
        reward1 = math.log(observation[0]/1.0) if observation[0]>0 else 0
        reward2 = math.log(observation[5]/1.0) if observation[5]>0 else 0
        # reward3 = math.log((30-observation[5]) / 1.0) if (30-observation[5]) > 0 else 0
        # rtt0=float(observation[2])
        # rtt1=float(observation[7])
        # reward1=float(observation[1])*100.0-rtt0
        # reward2=float(observation[6])*100.0-rtt1
        # reward= reward1 + reward2 + reward3
        reward = reward1 + reward2
        self.re.append(reward)
        self.re = np.array(self.re)
        np.save('reward.npy',self.re)
        self.re = list(self.re)
        self.reward_sum += reward
        print(reward)
        self.steps+=1
        info = {}
        observation=np.array(observation,dtype=np.float32)
        return observation, reward, (self.steps>=self.max_step), info


    def reset(self):
        # start signal
        self.reward_sum = 0.0
        observation=np.tile([0],10)
        self.steps=0
        return observation

    def write_action(self, action):
        #self.f.write(str(self.wid)+'\n')
        msg = str(self.wid)+" "+str(action[0])+" "+str(action[1])+" "
        #msg = str(action[0]) + "," + str(action[1]) + ","
        #print("msg:%s",msg)
        self.shrmem_w.write(msg)

        self.wid= (self.wid + 1) % 100
        pass

    def map_action0(self, action):
        out = 0.0

        action = action *self.alpha
        if action >= 0.0:
            out = (1 + action) * self.cwnd0
        else:
            out = self.cwnd0 / (1 - action)
        # out = math.pow(4, action)
        # print("out:%f" % out)
        # out *= self.cwnd0
        # out = int(out)
        return int(out)

    def map_action1(self, action):
        out = 0.0

        action = action *self.alpha
        if action >= 0.0:
            out = (1 + action) * self.cwnd1
        else:
            out = self.cwnd1 / (1 - action)
        # out = math.pow(4, action)
        # print("out:%f" % out)
        # out *= self.cwnd1
        # out = int(out)
        return int(out)

# arch
import os
import gym
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from envwrapper import TCP_Env_Wrapper
from stable_baselines.common.policies import MlpPolicy
from stable_baselines.common.policies import LstmPolicy
from stable_baselines.common.policies import FeedForwardPolicy
from stable_baselines.bench import Monitor
from stable_baselines.results_plotter import load_results, ts2xy
from stable_baselines import A2C
from stable_baselines import PPO1
import sysv_ipc
import time
arch = [128,128]
training_sess=None
class MyMlpPolicy(MlpPolicy):

    def __init__(self, sess, ob_space, ac_space, n_env, n_steps, n_batch, reuse=False, **_kwargs):
        super(MyMlpPolicy, self).__init__(sess, ob_space, ac_space, n_env, n_steps, n_batch, reuse, net_arch=[{"pi":arch, "vf":arch}],
                                         **_kwargs)

#设置环境
shrmem_r = sysv_ipc.SharedMemory(12345)
shrmem_w = sysv_ipc.SharedMemory(123456)
env=TCP_Env_Wrapper(name="drl",shrmem_r=shrmem_r,shrmem_w=shrmem_w)

#设置模型
gamma =0.99
print("gamma = %f" % gamma)
#model = A2C(MyLstmPolicy, env, verbose=1, param_noise=None, action_noise=None)
model = PPO1(MlpPolicy, env, verbose=1)
model.load('step/drl_model3034',env)
for i in range(4000,10000):
    model.learn(total_timesteps=(1000))
    model.save('step/drl_model'+ str(i))
